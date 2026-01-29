"""
Unit to Syllable Grouper
Groups discrete speech units into syllable-like segments
"""

import logging
from typing import List

import numpy as np

from app.vocal_units.models import UnitFrame, UnitSequence
from app.vmal.models import ProtoSyllable, VMALConfig

logger = logging.getLogger(__name__)


class UnitGrouper:
    """Groups units into proto-syllables based on timing and energy."""
    
    def __init__(self, config: VMALConfig):
        self.min_duration = config.min_syllable_duration_ms
        self.max_duration = config.max_syllable_duration_ms
        self.pause_threshold = config.pause_threshold_ms
        self.energy_drop = config.energy_drop_threshold
    
    def group_units(
        self,
        unit_sequence: UnitSequence,
        audio: np.ndarray,
        sr: int
    ) -> List[ProtoSyllable]:
        """
        Group units into proto-syllables.
        
        Args:
            unit_sequence: Sequence of units from speech-to-units
            audio: Raw audio samples (normalized, mono)
            sr: Sample rate of audio
        
        Returns:
            List of proto-syllables
        """
        if not unit_sequence.units:
            logger.warning("No units to group")
            return []
        
        units = unit_sequence.units
        syllables = []
        current_group = [units[0]]
        
        for i in range(1, len(units)):
            prev_unit = current_group[-1]
            curr_unit = units[i]
            
            # Check for pause (gap between units)
            gap_ms = curr_unit.t0_ms - prev_unit.t1_ms
            
            # Check for energy drop in audio
            energy_drop = self._check_energy_drop(
                audio, sr, prev_unit.t1_ms, curr_unit.t0_ms
            )
            
            # Decide: continue group or start new syllable
            should_split = self._should_split(
                current_group, gap_ms, energy_drop
            )
            
            if should_split:
                syllable = self._create_syllable(current_group)
                syllables.append(syllable)
                current_group = [curr_unit]
            else:
                current_group.append(curr_unit)
        
        # Don't forget last group
        if current_group:
            syllable = self._create_syllable(current_group)
            syllables.append(syllable)
        
        logger.info(
            f"Grouped {len(units)} units into {len(syllables)} syllables"
        )
        
        return syllables
    
    def _should_split(
        self,
        current_group: List[UnitFrame],
        gap_ms: int,
        energy_drop: float
    ) -> bool:
        """
        Determine if we should start a new syllable.
        
        Args:
            current_group: Current group of units
            gap_ms: Gap between last unit of current group and next unit
            energy_drop: Energy drop in gap (0-1, higher = more drop)
        
        Returns:
            True if should split, False otherwise
        """
        current_duration = sum(u.duration_ms for u in current_group)
        
        # Split if gap is large enough (pause)
        if gap_ms >= self.pause_threshold:
            logger.debug(f"Split: gap {gap_ms}ms >= {self.pause_threshold}ms")
            return True
        
        # Split if energy drops significantly
        if energy_drop >= self.energy_drop:
            logger.debug(
                f"Split: energy drop {energy_drop:.2f} >= {self.energy_drop}"
            )
            return True
        
        # Split if current group is getting too long
        if current_duration >= self.max_duration:
            logger.debug(
                f"Split: duration {current_duration}ms >= {self.max_duration}ms"
            )
            return True
        
        # Don't split if group is too short
        if current_duration < self.min_duration:
            logger.debug(
                f"Don't split: duration {current_duration}ms < {self.min_duration}ms"
            )
            return False
        
        # Default: split if conditions met
        return False
    
    def _check_energy_drop(
        self,
        audio: np.ndarray,
        sr: int,
        t0_ms: int,
        t1_ms: int
    ) -> float:
        """
        Calculate energy drop in gap between units.
        
        Args:
            audio: Raw audio samples
            sr: Sample rate
            t0_ms: Start time of gap
            t1_ms: End time of gap
        
        Returns:
            Energy drop (0-1, higher = more drop)
        """
        # Convert ms to samples
        t0_sample = int(t0_ms * sr / 1000)
        t1_sample = int(t1_ms * sr / 1000)
        
        if t1_sample <= t0_sample:
            return 0.0
        
        # Extract gap audio
        gap_audio = audio[t0_sample:t1_sample]
        
        if len(gap_audio) == 0:
            return 0.0
        
        # Calculate RMS
        rms = np.sqrt(np.mean(gap_audio ** 2))
        
        # Normalize to 0-1 range (higher = more energy, lower = more silence)
        # Use threshold to normalize
        energy = min(rms * 10, 1.0)
        
        # Energy drop = 1 - energy (higher = more drop)
        energy_drop = 1.0 - energy
        
        return energy_drop
    
    def _create_syllable(self, units: List[UnitFrame]) -> ProtoSyllable:
        """
        Create a ProtoSyllable from a group of units.
        
        Args:
            units: List of units to group
        
        Returns:
            ProtoSyllable
        """
        # Create syllable ID
        syllable_id = f"syl-{units[0].unit_id}"
        
        # Calculate timing
        t0_ms = units[0].t0_ms
        t1_ms = units[-1].t1_ms
        duration_ms = t1_ms - t0_ms
        
        # Collect source unit IDs and codes
        source_units = [f"unit-{u.unit_id}" for u in units]
        unit_codes = [u.unit_id for u in units]
        
        return ProtoSyllable(
            syllable_id=syllable_id,
            t0_ms=t0_ms,
            t1_ms=t1_ms,
            duration_ms=duration_ms,
            source_units=source_units,
            unit_codes=unit_codes,
        )