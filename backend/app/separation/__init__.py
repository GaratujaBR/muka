"""
Vocal Separation Module
Handles vocal/instrumental separation with fallback options
"""

from .models import SeparationModel, SeparationConfig
from .separator import separate_audio, separate_audio_with_fallback
from .metrics import calculate_snr, calculate_energy_ratio

__all__ = [
    "SeparationModel",
    "SeparationConfig",
    "separate_audio",
    "separate_audio_with_fallback",
    "calculate_snr",
    "calculate_energy_ratio",
]