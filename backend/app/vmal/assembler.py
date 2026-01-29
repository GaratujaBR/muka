"""
VMAL Assembler
Integrates all VMAL components into final VocalTake
"""

import logging
from typing import List

import numpy as np

from app.vocal_units.models import UnitSequence
from app.vmal.models import (
    VocalTake,
    VocalLine,
    VMALConfig,
)
from app.vmal.grouper import UnitGrouper
from app.vmal.duration import DurationNormalizer
from app.vmal.stress import StressEstimator
from app.vmal.vowel import VowelClassifier
from app.vmal.lines import LineSegmenter

logger = logging.getLogger(__name__)


class VMALAssembler:
    """
    Main VMAL pipeline orchestrator.
    
    Integrates all VMAL components:
    1. Unit → Syllable grouping
    2. Duration normalization
    3. Stress estimation
    4. Vowel classification
    5. Line segmentation
    6. Final assembly
    """
    
    def __init__(self, config: VMALConfig):
        self.config = config
        
        # Initialize components
        self.grouper = UnitGrouper(config)
        self.duration_normalizer = DurationNormalizer(config)
        self.stress_estimator = StressEstimator(config)
        self.vowel_classifier = VowelClassifier(config)
        self.line_segmenter = LineSegmenter(config)
    
    def assemble(
        self,
        take_id: str,
        audio_ref: str,
        audio: np.ndarray,
        sr: int,
        unit_sequence: UnitSequence
    ) -> VocalTake:
        """
        Run complete VMAL pipeline.
        
        Args:
            take_id: Vocal take identifier
            audio_ref: Reference to audio file
            audio: Raw audio samples (normalized, mono)
            sr: Sample rate
            unit_sequence: Extracted units from speech-to-units
        
        Returns:
            Complete VocalTake with all VMAL features
        """
        logger.info(
            f"Starting VMAL assembly for {take_id}: "
            f"{len(unit_sequence.units)} units, "
            f"{unit_sequence.total_duration_ms}ms duration"
        )
        
        # Step 1: Group units into proto-syllables
        logger.info("Step 1: Grouping units into syllables...")
        proto_syllables = self.grouper.group_units(
            unit_sequence,
            audio,
            sr,
        )
        
        # Step 2: Duration normalization
        logger.info("Step 2: Normalizing durations...")
        normalized_syllables = self.duration_normalizer.normalize_proto_syllables(
            proto_syllables
        )
        
        # Step 3: Estimate stress
        logger.info("Step 3: Estimating stress...")
        syllables_with_stress = self.stress_estimator.estimate_stress(
            normalized_syllables,
            audio,
            sr,
        )
        
        # Step 4: Classify vowels
        logger.info("Step 4: Classifying vowels...")
        syllables_with_vowel = self.vowel_classifier.classify_vowels(
            syllables_with_stress,
            audio,
            sr,
        )
        
        # Step 5: Mark tied syllables
        logger.info("Step 5: Marking tied syllables...")
        final_syllables = self.duration_normalizer.mark_tied_syllables(
            syllables_with_vowel
        )
        
        # Step 6: Segment into lines
        logger.info("Step 6: Segmenting into lines...")
        lines = self.line_segmenter.segment_lines(final_syllables)
        
        # Step 7: Assemble final VocalTake
        logger.info("Step 7: Assembling final VocalTake...")
        take = self._create_take(
            take_id,
            audio_ref,
            unit_sequence.total_duration_ms,
            lines,
        )
        
        logger.info(
            f"VMAL assembly complete: {len(lines)} lines, "
            f"{sum(len(line.syllables) for line in lines)} syllables"
        )
        
        return take
    
    def _create_take(
        self,
        take_id: str,
        audio_ref: str,
        duration_ms: int,
        lines: List[VocalLine]
    ) -> VocalTake:
        """
        Create final VocalTake with statistics.
        
        Args:
            take_id: Vocal take identifier
            audio_ref: Reference to audio file
            duration_ms: Total duration in ms
            lines: List of vocal lines
        
        Returns:
            Complete VocalTake object
        """
        # Calculate statistics
        all_syllables = []
        for line in lines:
            all_syllables.extend(line.syllables)
        
        stress_pattern = [syl.stress for syl in all_syllables]
        
        # Vowel distribution
        vowel_distribution = {}
        for syl in all_syllables:
            vclass = syl.vowel_class.value
            vowel_distribution[vclass] = vowel_distribution.get(vclass, 0) + 1
        
        # Line statistics
        avg_line_duration = duration_ms / len(lines) if lines else 0
        line_durations = [line.duration_ms for line in lines]
        
        # Stress statistics
        stressed_count = sum(1 for s in stress_pattern if s == 1)
        stress_ratio = stressed_count / len(stress_pattern) if stress_pattern else 0
        
        # Continuity statistics
        tied_count = sum(1 for syl in all_syllables if syl.continuity)
        continuity_ratio = tied_count / len(all_syllables) if all_syllables else 0
        
        # Energy statistics
        energies = [syl.energy for syl in all_syllables]
        avg_energy = sum(energies) / len(energies) if energies else 0
        std_energy = np.std(energies) if energies else 0
        
        statistics = {
            "total_lines": len(lines),
            "total_syllables": len(all_syllables),
            "avg_line_duration_ms": avg_line_duration,
            "avg_syllables_per_line": len(all_syllables) / len(lines) if lines else 0,
            "stress_pattern": stress_pattern,
            "stressed_count": stressed_count,
            "unstressed_count": len(stress_pattern) - stressed_count,
            "stress_ratio": stress_ratio,
            "vowel_distribution": vowel_distribution,
            "tied_syllables_count": tied_count,
            "continuity_ratio": continuity_ratio,
            "avg_energy": avg_energy,
            "std_energy": std_energy,
            "energy_range": {
                "min": min(energies) if energies else 0,
                "max": max(energies) if energies else 0,
            },
            "line_durations_ms": line_durations,
        }
        
        logger.info(
            f"Statistics: {len(lines)} lines, {len(all_syllables)} syllables, "
            f"{stressed_count}/{len(stress_pattern)} stressed, "
            f"{tied_count}/{len(all_syllables)} tied, "
            f"avg_energy={avg_energy:.3f}, "
            f"stress_ratio={stress_ratio:.2%}"
        )
        
        return VocalTake(
            take_id=take_id,
            audio_ref=audio_ref,
            duration_ms=duration_ms,
            lines=lines,
            tempo_bpm=None,  # Not implemented in this version
            key_guess=None,  # Not implemented in this version
            statistics=statistics,
        )