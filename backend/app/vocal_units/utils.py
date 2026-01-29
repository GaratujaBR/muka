"""
Vocal Units Extraction Utilities
Helper functions for frame alignment and timestamp conversion
"""

import logging
from typing import List, Tuple
import numpy as np

logger = logging.getLogger(__name__)


def frames_to_ms(
    frame_indices: List[int],
    sample_rate: int,
    hop_length: int,
) -> List[Tuple[int, int]]:
    """
    Convert frame indices to millisecond timestamps.
    
    Args:
        frame_indices: List of frame indices
        sample_rate: Audio sample rate
        hop_length: Hop length in samples between frames
    
    Returns:
        List of (start_ms, end_ms) tuples
    """
    timestamps = []
    
    for frame_idx in frame_indices:
        start_sample = frame_idx * hop_length
        start_ms = int(start_sample * 1000 / sample_rate)
        
        end_sample = (frame_idx + 1) * hop_length
        end_ms = int(end_sample * 1000 / sample_rate)
        
        timestamps.append((start_ms, end_ms))
    
    return timestamps


def align_timestamps(
    units: List[dict],
    audio_duration_ms: int,
    sample_rate: int,
    hop_length: int = 320,
) -> List[Tuple[int, int]]:
    """
    Align unit timestamps to frame grid.
    
    Args:
        units: List of unit dictionaries with timing info
        audio_duration_ms: Total audio duration in ms
        sample_rate: Audio sample rate
        hop_length: Hop length in samples
    
    Returns:
        List of aligned (start_ms, end_ms) tuples
    """
    aligned = []
    
    for unit in units:
        # Get original timing
        t0 = unit.get('t0_ms', 0)
        t1 = unit.get('t1_ms', t0)
        
        # Convert to samples
        t0_sample = int(t0 * sample_rate / 1000)
        t1_sample = int(t1 * sample_rate / 1000)
        
        # Align to nearest frame
        t0_frame = round(t0_sample / hop_length)
        t1_frame = round(t1_sample / hop_length)
        
        # Convert back to ms
        t0_aligned = int(t0_frame * hop_length * 1000 / sample_rate)
        t1_aligned = int(t1_frame * hop_length * 1000 / sample_rate)
        
        aligned.append((t0_aligned, t1_aligned))
    
    return aligned


def merge_units(
    units: List[Tuple[int, int]],
    min_duration_ms: int = 50,
) -> List[Tuple[int, int]]:
    """
    Merge units shorter than minimum duration.
    
    Args:
        units: List of (start_ms, end_ms) tuples
        min_duration_ms: Minimum duration in ms
    
    Returns:
        List of merged units
    """
    if not units:
        return []
    
    merged = []
    current_start, current_end = units[0]
    
    for start, end in units[1:]:
        duration = end - start
        
        # Merge with previous if too short
        if duration < min_duration_ms:
            # Extend current unit
            current_end = end
            logger.debug(
                f"Merging short unit: {start}-{end}ms "
                f"into {current_start}-{current_end}ms"
            )
        else:
            # Add current unit to merged list
            merged.append((current_start, current_end))
            current_start, current_end = start, end
    
    # Add last unit
    merged.append((current_start, current_end))
    
    return merged


def smooth_confidence(
    confidences: List[float],
    window_size: int = 5,
) -> List[float]:
    """
    Apply moving average smoothing to confidence scores.
    
    Args:
        confidences: List of confidence scores
        window_size: Size of smoothing window
    
    Returns:
        List of smoothed confidence scores
    """
    if len(confidences) < window_size:
        return confidences
    
    smoothed = []
    
    for i in range(len(confidences)):
        # Get window
        start = max(0, i - window_size // 2)
        end = min(len(confidences), i + window_size // 2 + 1)
        window = confidences[start:end]
        
        # Calculate average
        avg = sum(window) / len(window)
        smoothed.append(avg)
    
    return smoothed


def filter_low_confidence(
    units: List[Tuple[int, int, float]],
    min_confidence: float = 0.1,
) -> List[Tuple[int, int, float]]:
    """
    Filter units with confidence below threshold.
    
    Args:
        units: List of (start_ms, end_ms, confidence) tuples
        min_confidence: Minimum confidence threshold
    
    Returns:
        List of filtered units
    """
    filtered = [(s, e, c) for s, e, c in units if c >= min_confidence]
    
    removed = len(units) - len(filtered)
    if removed > 0:
        logger.info(
            f"Filtered out {removed} units "
            f"with confidence < {min_confidence}"
        )
    
    return filtered


def calculate_unit_density(
    units: List[Tuple[int, int]],
    duration_ms: int,
) -> float:
    """
    Calculate units per second.
    
    Args:
        units: List of (start_ms, end_ms) tuples
        duration_ms: Total duration in ms
    
    Returns:
        Units per second (float)
    """
    if duration_ms == 0:
        return 0.0
    
    num_units = len(units)
    units_per_second = (num_units / duration_ms) * 1000
    
    return units_per_second