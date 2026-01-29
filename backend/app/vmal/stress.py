"""
Stress Estimation Module
Estimates musical stress based on energy and duration
"""

import logging
from typing import List

import numpy as np

from app.vmal.models import ProtoSyllable, SyllableWithStress, VMALConfig

logger = logging.getLogger(__name__)


class StressEstimator:
    """Estimates musical stress (not grammatical) for syllables."""
    
    def __init__(self, config: VMALConfig):
        self.threshold_percentile = config.stress_threshold_percentile
        self.threshold = config.stress_threshold_percentile / 100.0
    
    def estimate_stress(
        self,
        syllables: List[ProtoSyllable],
        audio: np.ndarray,
        sr: int
    ) -> List[SyllableWithStress]:
        """
        Estimate stress for each syllable.
        
        Args:
            syllables: List of proto-syllables
            audio: Raw audio samples (normalized, mono)
            sr: Sample rate
        
        Returns:
            List of syllables with stress information
        """
        if not syllables:
            logger.warning("No syllables to estimate stress")
            return []
        
        # Calculate energy for each syllable
        energies = []
        for syl in syllables:
            energy = self._calculate_energy(
                audio, sr, syl.t0_ms, syl.t1_ms
            )
            energies.append(energy)
        
        # Get durations
        durations = [float(syl.duration_ms) for syl in syllables]
        
        # Normalize to percentiles (0-1)
        energy_percentiles = self._to_percentiles(energies)
        duration_percentiles = self._to_percentiles(durations)
        
        # Combine scores with weighted average
        result = []
        for i, syl in enumerate(syllables):
            # Weighted combination: 60% energy, 40% duration
            stress_score = (
                energy_percentiles[i] * 0.6 +
                duration_percentiles[i] * 0.4
            )
            
            # Threshold to binary stress (0 or 1)
            stress = 1 if stress_score >= self.threshold else 0
            
            result.append(
                SyllableWithStress(
                    syllable_id=syl.syllable_id,
                    t0_ms=syl.t0_ms,
                    t1_ms=syl.t1_ms,
                    duration_ms=syl.duration_ms,
                    stress=stress,
                    energy=energies[i],
                    stress_score=stress_score,
                    source_units=syl.source_units,
                )
            )
        
        # Log statistics
        stressed_count = sum(1 for s in result if s.stress == 1)
        logger.info(
            f"Estimated stress: {stressed_count}/{len(result)} syllables "
            f"stressed (threshold: {self.threshold_percentile:.1f}%)"
        )
        
        return result
    
    def _calculate_energy(
        self,
        audio: np.ndarray,
        sr: int,
        t0_ms: int,
        t1_ms: int
    ) -> float:
        """
        Calculate RMS energy of audio segment.
        
        Args:
            audio: Raw audio samples
            sr: Sample rate
            t0_ms: Start time in ms
            t1_ms: End time in ms
        
        Returns:
            Energy value (0.0 - 1.0, clamped)
        """
        # Convert ms to samples
        t0_sample = int(t0_ms * sr / 1000)
        t1_sample = int(t1_ms * sr / 1000)
        
        # Extract segment
        segment = audio[t0_sample:t1_sample]
        
        if len(segment) == 0:
            return 0.0
        
        # Calculate RMS energy
        rms = np.sqrt(np.mean(segment ** 2))
        
        # Clamp to 1.0
        energy = min(rms, 1.0)
        
        return energy
    
    def _to_percentiles(
        self,
        values: List[float]
    ) -> List[float]:
        """
        Convert values to percentiles (0-1).
        
        Args:
            values: List of values to normalize
        
        Returns:
            List of percentile values (0.0 - 1.0)
        """
        if not values:
            return []
        
        if len(values) == 1:
            return [0.5]
        
        # Sort values with indices
        sorted_indices = np.argsort(values)
        percentiles = np.zeros(len(values))
        
        # Assign percentiles (0 to 1)
        for percentile, idx in enumerate(sorted_indices):
            percentiles[idx] = percentile / (len(values) - 1)
        
        return percentiles.tolist()