"""
Line Segmentation Module
Segments syllables into lines/phrases based on pauses
"""

import logging
from typing import List

import numpy as np

from app.vmal.models import VocalSyllable, VocalLine, VMALConfig

logger = logging.getLogger(__name__)


class LineSegmenter:
    """Segments syllables into lines based on pauses."""
    
    def __init__(self, config: VMALConfig):
        self.pause_threshold = config.line_pause_threshold_ms
    
    def segment_lines(
        self,
        syllables: List[VocalSyllable]
    ) -> List[VocalLine]:
        """
        Segment syllables into lines based on pauses.
        
        Args:
            syllables: List of syllables with complete features
        
        Returns:
            List of vocal lines
        """
        if not syllables:
            logger.warning("No syllables to segment")
            return []
        
        lines = []
        current_line = [syllables[0]]
        
        for i in range(1, len(syllables)):
            prev_syl = current_line[-1]
            curr_syl = syllables[i]
            
            # Calculate pause between syllables
            pause = curr_syl.t0_ms - prev_syl.t1_ms
            
            # Split if pause is above threshold
            if pause >= self.pause_threshold:
                line = self._create_line(current_line, len(lines) + 1)
                lines.append(line)
                current_line = [curr_syl]
                
                logger.debug(
                    f"Split line {len(lines)}: pause={pause}ms >= "
                    f"{self.pause_threshold}ms"
                )
            else:
                current_line.append(curr_syl)
        
        # Don't forget last line
        if current_line:
            line = self._create_line(current_line, len(lines) + 1)
            lines.append(line)
        
        # Calculate pause_to_next for each line
        for i in range(len(lines) - 1):
            pause = lines[i + 1].t0_ms - lines[i].t1_ms
            lines[i].pause_to_next_ms = pause
        
        # Log statistics
        logger.info(
            f"Segmented {len(syllables)} syllables into {len(lines)} lines "
            f"(threshold: {self.pause_threshold}ms)"
        )
        
        return lines
    
    def _create_line(
        self,
        syllables: List[VocalSyllable],
        line_number: int
    ) -> VocalLine:
        """
        Create a VocalLine from syllables.
        
        Args:
            syllables: List of syllables in the line
            line_number: Line number
        
        Returns:
            VocalLine object
        """
        # Calculate timing
        t0_ms = syllables[0].t0_ms
        t1_ms = syllables[-1].t1_ms
        duration_ms = t1_ms - t0_ms
        
        # Calculate confidence
        confidence = self._calculate_line_confidence(syllables)
        
        # Create line ID
        line_id = f"line-{line_number:03d}"
        
        # Count syllables by stress
        stressed_count = sum(1 for s in syllables if s.stress == 1)
        unstressed_count = len(syllables) - stressed_count
        
        logger.debug(
            f"Line {line_number}: {len(syllables)} syllables "
            f"({stressed_count} stressed, {unstressed_count} unstressed), "
            f"duration={duration_ms}ms, confidence={confidence:.2f}"
        )
        
        return VocalLine(
            line_id=line_id,
            line_number=line_number,
            t0_ms=t0_ms,
            t1_ms=t1_ms,
            duration_ms=duration_ms,
            confidence=confidence,
            syllables=syllables,
            pause_to_next_ms=None,  # Set later
        )
    
    def _calculate_line_confidence(
        self,
        syllables: List[VocalSyllable]
    ) -> float:
        """
        Calculate confidence score for a line.
        
        Args:
            syllables: List of syllables in the line
        
        Returns:
            Confidence score (0.0 - 1.0)
        """
        if not syllables:
            return 1.0
        
        # Method 1: Energy consistency
        # Higher confidence if energy is consistent across syllables
        energies = [s.energy for s in syllables]
        mean_energy = np.mean(energies)
        std_energy = np.std(energies)
        
        # Normalize: lower std = higher confidence
        energy_confidence = 1.0 - min(std_energy * 2, 1.0)
        
        # Method 2: Duration consistency
        # Higher confidence if syllables have consistent duration
        durations = [s.duration_ms for s in syllables]
        mean_duration = np.mean(durations)
        std_duration = np.std(durations)
        
        # Normalize: lower std = higher confidence
        duration_confidence = 1.0 - min(std_duration / mean_duration, 1.0) if mean_duration > 0 else 1.0
        
        # Method 3: Vowel diversity
        # Higher confidence if there's vowel diversity (not all same)
        vowel_classes = [s.vowel_class.value for s in syllables]
        unique_vowels = len(set(vowel_classes))
        vowel_diversity = min(float(unique_vowels) / 4.0, 1.0)  # Max 4 unique vowels
        
        # Weighted combination
        confidence = (
            energy_confidence * 0.5 +
            duration_confidence * 0.3 +
            vowel_diversity * 0.2
        )
        
        logger.debug(
            f"Line confidence: energy={energy_confidence:.2f}, "
            f"duration={duration_confidence:.2f}, "
            f"vowel={vowel_diversity:.2f}, "
            f"combined={confidence:.2f}"
        )
        
        return max(0.0, min(1.0, confidence))