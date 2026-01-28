"""
Audio Loader Module
Handles loading audio files and extracting metadata
"""

import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

import librosa
import soundfile as sf
import numpy as np

logger = logging.getLogger(__name__)


def load_audio(
    file_path: str,
    sr: int = 16000,
    mono: bool = True,
    offset: float = 0.0,
    duration: Optional[float] = None,
) -> Tuple[np.ndarray, int]:
    """
    Load audio file and return waveform and sample rate.

    Args:
        file_path: Path to audio file
        sr: Target sample rate (default: 16000 for speech processing)
        mono: Convert to mono if True
        offset: Start offset in seconds
        duration: Duration in seconds (None = full file)

    Returns:
        Tuple of (audio_array, sample_rate)

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If audio format is unsupported
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    if not path.suffix.lower() in [".wav", ".mp3", ".m4a", ".flac", ".ogg"]:
        raise ValueError(f"Unsupported audio format: {path.suffix}")

    try:
        logger.info(f"Loading audio from {file_path}")
        y, sr_loaded = librosa.load(
            file_path,
            sr=sr,
            mono=mono,
            offset=offset,
            duration=duration,
        )

        logger.info(f"Loaded audio: shape={y.shape}, sr={sr_loaded}, duration={len(y)/sr_loaded:.2f}s")
        return y, sr_loaded

    except Exception as e:
        logger.error(f"Error loading audio file {file_path}: {str(e)}")
        raise


def extract_metadata(file_path: str) -> Dict[str, any]:
    """
    Extract metadata from audio file.

    Args:
        file_path: Path to audio file

    Returns:
        Dictionary containing metadata:
        - duration: float (seconds)
        - sample_rate: int
        - channels: int
        - bit_depth: Optional[int]
        - format: str
        - size_bytes: int
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    metadata = {}

    try:
        # Get info using soundfile
        info = sf.info(file_path)
        metadata["duration"] = info.duration
        metadata["sample_rate"] = info.samplerate
        metadata["channels"] = info.channels
        metadata["format"] = info.format
        metadata["subtype"] = info.subtype
        metadata["size_bytes"] = path.stat().st_size

        # Try to get bit depth from subtype
        bit_depth_map = {
            "PCM_16": 16,
            "PCM_24": 24,
            "PCM_32": 32,
            "FLOAT": 32,
            "DOUBLE": 64,
            "PCM_U8": 8,
        }
        metadata["bit_depth"] = bit_depth_map.get(info.subtype, None)

        logger.info(f"Extracted metadata from {file_path}: {metadata}")
        return metadata

    except Exception as e:
        logger.error(f"Error extracting metadata from {file_path}: {str(e)}")
        # Fallback: use librosa for basic info
        try:
            y, sr = librosa.load(file_path, sr=None, mono=False)
            metadata["duration"] = len(y) / sr
            metadata["sample_rate"] = sr
            metadata["channels"] = 1 if len(y.shape) == 1 else y.shape[0]
            metadata["size_bytes"] = path.stat().st_size
            return metadata
        except Exception as fallback_error:
            logger.error(f"Fallback metadata extraction failed: {str(fallback_error)}")
            raise


def convert_format(
    input_path: str,
    output_path: str,
    target_sr: int = 16000,
    mono: bool = True,
) -> None:
    """
    Convert audio file to different format/sample rate.

    Args:
        input_path: Input audio file path
        output_path: Output audio file path
        target_sr: Target sample rate
        mono: Convert to mono if True
    """
    try:
        logger.info(f"Converting {input_path} to {output_path} (sr={target_sr}, mono={mono})")

        # Load audio with target parameters
        y, sr = load_audio(input_path, sr=target_sr, mono=mono)

        # Save as WAV
        sf.write(output_path, y, sr)

        logger.info(f"Successfully converted to {output_path}")

    except Exception as e:
        logger.error(f"Error converting audio file: {str(e)}")
        raise