"""
Vocal Units Extraction Module
Handles speech-to-units extraction using WavLM via HuggingFace
"""

from .models import UnitConfig, UnitFrame, UnitSequence, ExtractionResult
from .extractor import extract_units
from .utils import frames_to_ms, align_timestamps

__all__ = [
    "UnitConfig",
    "UnitFrame",
    "UnitSequence",
    "ExtractionResult",
    "extract_units",
    "frames_to_ms",
    "align_timestamps",
]