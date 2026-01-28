"""
Audio Segmenter Module
Handles silence detection and audio segmentation
"""

import logging
from typing import List, Tuple

import librosa
import numpy as np

logger = logging.getLogger(__name__)


def split_on_silence(
    y: np.ndarray,
    sr: int,
    min_silence_duration: float = 0.5,
    silence_threshold_db: float = -40.0,
    min_segment_duration: float = 1.0,
    frame_length: int = 2048,
    hop_length: int = 512,
) -> List[Tuple[int, int]]:
    """
    Split audio on silent regions.

    Args:
        y: Audio array
        sr: Sample rate
        min_silence_duration: Minimum duration (in seconds) to consider as silence
        silence_threshold_db: Threshold in dB below peak to consider as silence
        min_segment_duration: Minimum duration (in seconds) for a segment
        frame_length: FFT frame length for spectral analysis
        hop_length: Hop length for spectral analysis

    Returns:
        List of (start_sample, end_sample) tuples for each non-silent segment
    """
    try:
        logger.info(
            f"Splitting on silence: threshold={silence_threshold_db}dB, "
            f"min_silence={min_silence_duration}s"
        )

        # Use librosa's split function which uses spectral contrast
        intervals = librosa.effects.split(
            y,
            top_db=-silence_threshold_db,
            frame_length=frame_length,
            hop_length=hop_length,
        )

        # Filter out segments shorter than min_segment_duration
        min_samples = int(min_segment_duration * sr)
        filtered_intervals = [
            (start, end)
            for start, end in intervals
            if (end - start) >= min_samples
        ]

        logger.info(
            f"Found {len(intervals)} intervals, "
            f"{len(filtered_intervals)} after filtering (< {min_segment_duration}s)"
        )

        return filtered_intervals

    except Exception as e:
        logger.error(f"Error splitting on silence: {str(e)}")
        raise


def segment_by_duration(
    y: np.ndarray,
    sr: int,
    segment_duration: float,
    overlap: float = 0.0,
) -> List[Tuple[int, int]]:
    """
    Segment audio into fixed-duration chunks.

    Args:
        y: Audio array
        sr: Sample rate
        segment_duration: Duration of each segment in seconds
        overlap: Overlap between segments (0.0 to 1.0)

    Returns:
        List of (start_sample, end_sample) tuples for each segment
    """
    try:
        segment_samples = int(segment_duration * sr)
        overlap_samples = int(segment_samples * overlap)
        hop_samples = segment_samples - overlap_samples

        if hop_samples <= 0:
            raise ValueError("Overlap cannot be 100% (hop_samples must be > 0)")

        total_samples = len(y)
        segments = []

        for start in range(0, total_samples - segment_samples + 1, hop_samples):
            end = min(start + segment_samples, total_samples)
            segments.append((start, end))

        # Handle last segment if it doesn't reach the end
        if segments[-1][1] < total_samples:
            last_start = total_samples - segment_samples
            if last_start > segments[-1][0]:
                segments.append((last_start, total_samples))

        logger.info(
            f"Segmented audio into {len(segments)} segments "
            f"({segment_duration}s each, {overlap*100:.1f}% overlap)"
        )

        return segments

    except Exception as e:
        logger.error(f"Error segmenting by duration: {str(e)}")
        raise


def detect_voiced_regions(
    y: np.ndarray,
    sr: int,
    frame_length: int = 2048,
    hop_length: int = 512,
    threshold: float = 0.1,
) -> np.ndarray:
    """
    Detect voiced vs unvoiced regions using energy-based method.

    Args:
        y: Audio array
        sr: Sample rate
        frame_length: Frame length in samples
        hop_length: Hop length in samples
        threshold: Energy threshold (0.0 to 1.0 relative to max)

    Returns:
        Boolean array indicating voiced frames
    """
    try:
        # Compute RMS energy
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]

        # Normalize to [0, 1]
        rms_normalized = rms / np.max(rms) if np.max(rms) > 0 else rms

        # Threshold
        voiced_frames = rms_normalized > threshold

        logger.info(
            f"Detected {np.sum(voiced_frames)} voiced frames "
            f"({np.sum(voiced_frames)/len(voiced_frames)*100:.1f}%)"
        )

        return voiced_frames

    except Exception as e:
        logger.error(f"Error detecting voiced regions: {str(e)}")
        raise


def extract_segments(
    y: np.ndarray,
    segments: List[Tuple[int, int]],
) -> List[np.ndarray]:
    """
    Extract audio segments from audio array.

    Args:
        y: Audio array
        segments: List of (start_sample, end_sample) tuples

    Returns:
        List of audio arrays
    """
    try:
        segment_audios = []
        for start, end in segments:
            segment_audios.append(y[start:end])

        logger.info(f"Extracted {len(segment_audios)} audio segments")
        return segment_audios

    except Exception as e:
        logger.error(f"Error extracting segments: {str(e)}")
        raise


def get_segment_durations(
    segments: List[Tuple[int, int]],
    sr: int,
) -> List[float]:
    """
    Calculate durations of segments.

    Args:
        segments: List of (start_sample, end_sample) tuples
        sr: Sample rate

    Returns:
        List of durations in seconds
    """
    try:
        durations = [(end - start) / sr for start, end in segments]
        logger.info(f"Calculated durations for {len(durations)} segments")
        return durations

    except Exception as e:
        logger.error(f"Error calculating segment durations: {str(e)}")
        raise