"""
VMAL Data Models
Intermediate models for VMAL processing pipeline
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum as PyEnum

from app.core.models import VowelClass


class VowelClassVMAL(str, PyEnum):
    """Vowel openness classification for VMAL processing."""
    OPEN = "open"
    MID = "mid"
    CLOSED = "closed"
    NEUTRAL = "neutral"


@dataclass
class ProtoSyllable:
    """Proto-syllable after unit grouping (before stress/vowel analysis)."""
    syllable_id: str
    t0_ms: int
    t1_ms: int
    duration_ms: int
    source_units: List[str] = field(default_factory=list)
    unit_codes: List[int] = field(default_factory=list)


@dataclass
class SyllableWithStress:
    """Syllable with stress estimation (before vowel classification)."""
    syllable_id: str
    t0_ms: int
    t1_ms: int
    duration_ms: int
    stress: int  # 0 or 1
    energy: float
    stress_score: float  # 0.0 - 1.0 (continuous)
    source_units: List[str] = field(default_factory=list)


@dataclass
class VocalSyllable:
    """Final syllable with all VMAL features."""
    syllable_id: str
    t0_ms: int
    t1_ms: int
    duration_ms: int
    stress: int  # 0 or 1
    energy: float
    vowel_class: VowelClassVMAL
    continuity: bool = False  # Whether syllable is continuous with previous
    source_units: List[str] = field(default_factory=list)


@dataclass
class VocalLine:
    """A line/phrase containing multiple syllables."""
    line_id: str
    line_number: int
    t0_ms: int
    t1_ms: int
    duration_ms: int
    confidence: float  # 0.0 - 1.0
    syllables: List[VocalSyllable] = field(default_factory=list)
    pause_to_next_ms: Optional[int] = None  # Pause until next line


@dataclass
class VocalTake:
    """Complete VMAL output for a vocal take."""
    take_id: str
    audio_ref: str
    duration_ms: int
    lines: List[VocalLine] = field(default_factory=list)
    tempo_bpm: Optional[float] = None
    key_guess: Optional[str] = None
    statistics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VMALConfig:
    """Configuration for VMAL processing pipeline."""
    
    # Unit grouping
    min_syllable_duration_ms: int = 80
    max_syllable_duration_ms: int = 500
    pause_threshold_ms: int = 100
    energy_drop_threshold: float = 0.3
    
    # Stress estimation
    stress_threshold_percentile: float = 60.0
    
    # Vowel classification
    open_threshold_hz: float = 600
    closed_threshold_hz: float = 350
    
    # Line segmentation
    line_pause_threshold_ms: int = 400
    
    # Duration normalization
    normalize_durations: bool = True
    tied_threshold_ms: int = 50  # Duration below which syllables are tied