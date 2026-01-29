"""
Vocal Musical Abstraction Layer (VMAL) Module
Transforms speech units into structured vocal data (syllables, stress, vowels, lines)
"""

from .models import (
    ProtoSyllable,
    SyllableWithStress,
    VocalSyllable,
    VocalLine,
    VocalTake,
    VMALConfig,
)
from .grouper import UnitGrouper
from .duration import DurationNormalizer
from .stress import StressEstimator
from .vowel import VowelClassifier
from .lines import LineSegmenter
from .assembler import VMALAssembler

__all__ = [
    # Models
    "ProtoSyllable",
    "SyllableWithStress",
    "VocalSyllable",
    "VocalLine",
    "VocalTake",
    "VMALConfig",
    # Components
    "UnitGrouper",
    "DurationNormalizer",
    "StressEstimator",
    "VowelClassifier",
    "LineSegmenter",
    "VMALAssembler",
]