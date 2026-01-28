"""
Audio Normalizer Module
Handles audio normalization and quality checks
"""

import logging
from typing import Tuple

import numpy as np

logger = logging.getLogger(__name__)


def normalize_audio(
    y: np.ndarray,
    method: str = "peak",
    target_level: float = 0.95,
    clip_threshold: float = 1.0,
) -> Tuple[np.ndarray, dict]:
    """
    Normalize audio to target level.

    Args:
        y: Audio array
        method: Normalization method ("peak" or "rms")
        target_level: Target amplitude level (0.0 to 1.0)
        clip_threshold: Threshold to detect clipping (default: 1.0)

    Returns:
        Tuple of (normalized_audio, stats)

    Raises:
        ValueError: If method is not "peak" or "rms"
    """
    if method not in ["peak", "rms"]:
        raise ValueError(f"Invalid normalization method: {method}. Use 'peak' or 'rms'.")

    stats = {
        "original_peak": float(np.max(np.abs(y))),
        "original_rms": float(np.sqrt(np.mean(y**2))),
        "method": method,
    }

    try:
        if method == "peak":
            # Peak normalization
            current_peak = np.max(np.abs(y))
            if current_peak > 0:
                scale_factor = target_level / current_peak
                y_norm = y * scale_factor
            else:
                y_norm = y
                scale_factor = 0.0
                logger.warning("Audio has zero peak amplitude, skipping normalization")

        elif method == "rms":
            # RMS normalization
            current_rms = np.sqrt(np.mean(y**2))
            if current_rms > 0:
                scale_factor = target_level / current_rms
                y_norm = y * scale_factor
            else:
                y_norm = y
                scale_factor = 0.0
                logger.warning("Audio has zero RMS, skipping normalization")

        stats["scale_factor"] = float(scale_factor)
        stats["normalized_peak"] = float(np.max(np.abs(y_norm)))
        stats["normalized_rms"] = float(np.sqrt(np.mean(y_norm**2)))

        # Check for clipping after normalization
        if stats["normalized_peak"] > clip_threshold:
            stats["clipping"] = True
            stats["clipped_samples"] = int(np.sum(np.abs(y_norm) > clip_threshold))
            logger.warning(
                f"Audio clipping detected after normalization: "
                f"{stats['clipped_samples']} samples"
            )
        else:
            stats["clipping"] = False
            stats["clipped_samples"] = 0

        logger.info(
            f"Normalized audio using {method} method: "
            f"peak {stats['original_peak']:.4f} -> {stats['normalized_peak']:.4f}, "
            f"rms {stats['original_rms']:.4f} -> {stats['normalized_rms']:.4f}"
        )

        return y_norm, stats

    except Exception as e:
        logger.error(f"Error normalizing audio: {str(e)}")
        raise


def detect_clipping(
    y: np.ndarray,
    threshold: float = 0.99,
    min_clipped_samples: int = 10,
) -> dict:
    """
    Detect clipping in audio signal.

    Args:
        y: Audio array
        threshold: Amplitude threshold to consider as clipped (default: 0.99)
        min_clipped_samples: Minimum consecutive samples to flag as clipping

    Returns:
        Dictionary with clipping information:
        - has_clipping: bool
        - clipped_samples: int
        - clipping_percentage: float
        - clip_regions: list of (start_sample, end_sample)
    """
    result = {
        "has_clipping": False,
        "clipped_samples": 0,
        "clipping_percentage": 0.0,
        "clip_regions": [],
    }

    try:
        # Find samples above threshold
        clipped_indices = np.where(np.abs(y) > threshold)[0]

        if len(clipped_indices) == 0:
            return result

        # Group consecutive clipped samples into regions
        clip_regions = []
        if len(clipped_indices) > 0:
            start = clipped_indices[0]
            prev = start

            for idx in clipped_indices[1:]:
                if idx == prev + 1:
                    prev = idx
                else:
                    # End of region
                    if prev - start + 1 >= min_clipped_samples:
                        clip_regions.append((start, prev))
                    start = idx
                    prev = idx

            # Add last region
            if prev - start + 1 >= min_clipped_samples:
                clip_regions.append((start, prev))

        result["clip_regions"] = [(int(s), int(e)) for s, e in clip_regions]
        result["clipped_samples"] = len(clipped_indices)
        result["clipping_percentage"] = (len(clipped_indices) / len(y)) * 100
        result["has_clipping"] = len(clip_regions) > 0

        if result["has_clipping"]:
            logger.warning(
                f"Clipping detected: {result['clipping_samples']} samples "
                f"({result['clipping_percentage']:.2f}%) in {len(clip_regions)} regions"
            )

        return result

    except Exception as e:
        logger.error(f"Error detecting clipping: {str(e)}")
        raise


def pad_or_trim(
    y: np.ndarray,
    sr: int,
    target_duration: float,
    position: str = "center",
) -> np.ndarray:
    """
    Pad or trim audio to target duration.

    Args:
        y: Audio array
        sr: Sample rate
        target_duration: Target duration in seconds
        position: Where to trim if too long ("center", "start", "end")

    Returns:
        Audio array with target duration
    """
    target_samples = int(target_duration * sr)
    current_samples = len(y)

    if current_samples == target_samples:
        return y

    try:
        if current_samples < target_samples:
            # Pad with zeros
            padding = target_samples - current_samples
            if position == "center":
                pad_before = padding // 2
                pad_after = padding - pad_before
                y_padded = np.pad(y, (pad_before, pad_after), mode="constant")
            elif position == "start":
                y_padded = np.pad(y, (0, padding), mode="constant")
            else:  # end
                y_padded = np.pad(y, (padding, 0), mode="constant")

            logger.info(f"Padded audio from {current_samples/sr:.2f}s to {target_duration:.2f}s")
            return y_padded

        else:
            # Trim
            if position == "center":
                start = (current_samples - target_samples) // 2
                end = start + target_samples
            elif position == "start":
                start = 0
                end = target_samples
            else:  # end
                start = current_samples - target_samples
                end = current_samples

            y_trimmed = y[start:end]
            logger.info(f"Trimmed audio from {current_samples/sr:.2f}s to {target_duration:.2f}s")
            return y_trimmed

    except Exception as e:
        logger.error(f"Error padding/trimming audio: {str(e)}")
        raise