"""
Duration Normalization and Handling
Handles syllable duration calculations and tied syllables
"""

import logging
from typing import List

import numpy as np

from app.vmal.models import ProtoSyllable, SyllableWithStress, VocalSyllable, VMALConfig

logger = logging.getLogger(__name__)


class DurationNormalizer:
    """Normalizes durations and handles tied syllables."""
    
    def __init__(self, config: VMALConfig):
        self.normalize = config.normalize_durations
        self.tied_threshold = config.tied_threshold_ms
    
    def normalize_proto_syllables(
        self,
        syllables: List[ProtoSyllable]
    ) -> List[ProtoSyllable]:
        """
        Normalize proto-syllable durations.
        
        Args:
            syllables: List of proto-syllables
        
        Returns:
            List with normalized durations (if enabled)
        """
        if not self.normalize or not syllables:
            return syllables
        
        # Calculate duration statistics
        durations = [s.duration_ms for s in syllables]
        mean_duration = np.mean(durations)
        std_duration = np.std(durations)
        
        logger.info(
            f"Duration stats: mean={mean_duration:.1f}ms, "
            f"std={std_duration:.1f}ms"
        )
        
        # Normalize to standard deviation
        normalized = []
        for syl in syllables:
            if std_duration > 0:
                # Z-score normalization
                normalized_duration = (
                    (syl.duration_ms - mean_duration) / std_duration
                )
                # Scale back to reasonable range (0.5x to 2x)
                scaled_duration = syl.duration_ms * (1 + normalized_duration * 0.5)
                scaled_duration = max(50, min(500, scaled_duration))
            else:
                scaled_duration = syl.duration_ms
            
            normalized.append(
                ProtoSyllable(
                    syllable_id=syl.syllable_id,
                    t0_ms=syl.t0_ms,
                    t1_ms=syl.t0_ms + int(scaled_duration),
                    duration_ms=int(scaled_duration),
                    source_units=syl.source_units,
                    unit_codes=syl.unit_codes,
                )
            )
        
        return normalized
    
    def mark_tied_syllables(
        self,
        syllables: List[VocalSyllable]
    ) -> List[VocalSyllable]:
        """
        Mark syllables as tied if duration is below threshold.
        
        Args:
            syllables: List of syllables with stress/vowel info
        
        Returns:
            List with continuity marking
        """
        if not syllables:
            return syllables
        
        marked = []
        
        for i, syl in enumerate(syllables):
            # Check if previous syllable exists and gap is small
            if i > 0:
                prev_syl = syllables[i - 1]
                gap_ms = syl.t0_ms - prev_syl.t1_ms
                
                # Mark as tied if gap is very small
                is_tied = gap_ms < self.tied_threshold
            else:
                is_tied = False
            
            # Create new syllable with continuity marked
            marked.append(
                VocalSyllable(
                    syllable_id=syl.syllable_id,
                    t0_ms=syl.t0_ms,
                    t1_ms=syl.t1_ms,
                    duration_ms=syl.duration_ms,
                    stress=syl.stress,
                    energy=syl.energy,
                    vowel_class=syl.vowel_class,
                    continuity=is_tied,
                    source_units=syl.source_units,
                )
            )
        
        # Count tied syllables
        tied_count = sum(1 for s in marked if s.continuity)
        logger.info(f"Marked {tied_count}/{len(marked)} syllables as tied")
        
        return marked
    
    def merge_short_syllables(
        self,
        syllables: List[ProtoSyllable],
        min_duration_ms: int = 50
    ) -> List[ProtoSyllable]:
        """
        Merge syllables shorter than minimum duration.
        
        Args:
            syllables: List of proto-syllables
            min_duration_ms: Minimum duration threshold
        
        Returns:
            List with merged syllables
        """
        if not syllables:
            return syllables
        
        merged = []
        current_group = [syllables[0]]
        
        for i in range(1, len(syllables)):
            current_duration = sum(s.duration_ms for s in current_group)
            
            if current_duration >= min_duration_ms:
                # Current group is long enough, add it
                merged.append(self._merge_group(current_group))
                current_group = [syllables[i]]
            else:
                # Group is too short, extend it
                current_group.append(syllables[i])
        
        # Add last group
        if current_group:
            merged.append(self._merge_group(current_group))
        
        logger.info(
            f"Merged {len(syllables)} syllables into {len(merged)} "
            f"(threshold: {min_duration_ms}ms)"
        )
        
        return merged
    
    def _merge_group(
        self,
        syllables: List[ProtoSyllable]
    ) -> ProtoSyllable:
        """
        Merge a group of syllables into one.
        
        Args:
            syllables: List of syllables to merge
        
        Returns:
            Merged proto-syllable
        """
        # Timing
        t0_ms = syllables[0].t0_ms
        t1_ms = syllables[-1].t1_ms
        duration_ms = t1_ms - t0_ms
        
        # Combine source units
        source_units = []
        unit_codes = []
        for syl in syllables:
            source_units.extend(syl.source_units)
            unit_codes.extend(syl.unit_codes)
        
        # Use ID from first syllable
        syllable_id = syllables[0].syllable_id
        
        return ProtoSyllable(
            syllable_id=syllable_id,
            t0_ms=t0_ms,
            t1_ms=t1_ms,
            duration_ms=duration_ms,
            source_units=source_units,
            unit_codes=unit_codes,
        )