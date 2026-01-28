"""
Audio Ingest Module
Handles audio loading, normalization, and segmentation
"""

from .loader import load_audio, extract_metadata
from .normalizer import normalize_audio, detect_clipping
from .segmenter import split_on_silence, segment_by_duration

__all__ = [
    "load_audio",
    "extract_metadata",
    "normalize_audio",
    "detect_clipping",
    "split_on_silence",
    "segment_by_duration",
]