"""
Vowel Classification Module
Classifies vowel openness using formant frequencies
"""

import logging
from typing import List, Optional

import numpy as np

from app.vmal.models import (
    SyllableWithStress,
    VocalSyllable,
    VMALConfig,
    VowelClassVMAL,
)

logger = logging.getLogger(__name__)


class VowelClassifier:
    """Classifies vowel openness using formant (F1) frequencies."""
    
    def __init__(self, config: VMALConfig):
        self.open_threshold = config.open_threshold_hz
        self.closed_threshold = config.closed_threshold_hz
    
    def classify_vowels(
        self,
        syllables: List[SyllableWithStress],
        audio: np.ndarray,
        sr: int
    ) -> List[VocalSyllable]:
        """
        Classify vowel openness for each syllable.
        
        Args:
            syllables: List of syllables with stress info
            audio: Raw audio samples (normalized, mono)
            sr: Sample rate
        
        Returns:
            List of syllables with vowel classification
        """
        if not syllables:
            logger.warning("No syllables to classify")
            return []
        
        result = []
        
        for syl in syllables:
            vowel_class = self._classify_syllable(audio, sr, syl)
            
            result.append(
                VocalSyllable(
                    syllable_id=syl.syllable_id,
                    t0_ms=syl.t0_ms,
                    t1_ms=syl.t1_ms,
                    duration_ms=syl.duration_ms,
                    stress=syl.stress,
                    energy=syl.energy,
                    vowel_class=vowel_class,
                    continuity=False,  # Set later by DurationNormalizer
                    source_units=syl.source_units,
                )
            )
        
        # Log statistics
        vowel_counts = {}
        for s in result:
            vowel_counts[s.vowel_class.value] = vowel_counts.get(s.vowel_class.value, 0) + 1
        
        logger.info(
            f"Vowel classification: {vowel_counts} "
            f"(open>={self.open_threshold}Hz, "
            f"closed<={self.closed_threshold}Hz)"
        )
        
        return result
    
    def _classify_syllable(
        self,
        audio: np.ndarray,
        sr: int,
        syllable: SyllableWithStress
    ) -> VowelClassVMAL:
        """
        Classify vowel class for a single syllable.
        
        Args:
            audio: Raw audio samples
            sr: Sample rate
            syllable: Syllable with stress info
        
        Returns:
            Vowel class (open, mid, closed, neutral)
        """
        # Extract audio segment
        t0_sample = int(syllable.t0_ms * sr / 1000)
        t1_sample = int(syllable.t1_ms * sr / 1000)
        segment = audio[t0_sample:t1_sample]
        
        # Too short for analysis
        if len(segment) < 256:
            logger.debug(
                f"Syllable {syllable.syllable_id} too short "
                f"({len(segment)} samples), marking neutral"
            )
            return self._get_vowel_class("neutral")
        
        # Extract first formant (F1)
        f1 = self._extract_f1(segment, sr)
        
        if f1 is None:
            logger.debug(
                f"Could not extract F1 for {syllable.syllable_id}, "
                f"marking neutral"
            )
            return self._get_vowel_class("neutral")
        
        # Classify based on F1
        if f1 >= self.open_threshold:
            logger.debug(f"F1={f1:.0f}Hz (open)")
            return self._get_vowel_class("open")
        elif f1 <= self.closed_threshold:
            logger.debug(f"F1={f1:.0f}Hz (closed)")
            return self._get_vowel_class("closed")
        else:
            logger.debug(f"F1={f1:.0f}Hz (mid)")
            return self._get_vowel_class("mid")
    
    def _extract_f1(
        self,
        audio: np.ndarray,
        sr: int
    ) -> Optional[float]:
        """
        Extract first formant (F1) using LPC.
        
        Simplified implementation - in production, use more robust method.
        
        Args:
            audio: Audio segment
            sr: Sample rate
        
        Returns:
            F1 frequency in Hz, or None if extraction fails
        """
        try:
            # Pre-emphasis (high-pass filter)
            preemph = 0.97
            emphasized = np.append(audio[0], audio[1:] - preemph * audio[:-1])
            
            # Window (Hann window)
            windowed = emphasized * np.hanning(len(emphasized))
            
            # LPC order: 2 + sr/1000 (rule of thumb)
            order = int(2 + sr / 1000)
            order = max(order, 12)  # Minimum order
            order = min(order, len(windowed) // 2 - 1)  # Maximum
            
            if order >= len(windowed):
                return None
            
            # Compute LPC coefficients using numpy's correlate
            # Autocorrelation method
            autocorr = np.correlate(windowed, windowed, mode='full')
            autocorr = autocorr[len(autocorr)//2:]
            
            # Levinson-Durbin recursion
            if len(autocorr) <= 1:
                return None
            
            # Toeplitz matrix approach
            R = np.array([autocorr[:order] for _ in range(order)], dtype=float)
            r = np.array(autocorr[1:order+1])
            
            # Solve R * a = r
            try:
                coeffs = np.linalg.solve(R, r)
            except np.linalg.LinAlgError:
                return None
            
            # Add leading 1.0
            lpc_coeffs = np.concatenate([[1.0], -coeffs])
            
            # Find roots of LPC polynomial
            roots = np.roots(lpc_coeffs)
            
            # Keep only complex roots (conjugate pairs)
            roots = roots[np.imag(roots) >= 0]
            
            # Convert to frequencies
            angles = np.arctan2(np.imag(roots), np.real(roots))
            frequencies = np.sort(angles * (sr / (2 * np.pi)))
            
            # Filter to formant range (typically 200-900 Hz for vowels)
            for f in frequencies:
                if 200 <= f <= 900:
                    return f
            
            return None
            
        except Exception as e:
            logger.debug(f"Error extracting F1: {str(e)}")
            return None
    
    def _get_vowel_class(self, value: str) -> VowelClassVMAL:
        """
        Get VowelClassVMAL enum from string value.
        
        Args:
            value: String value ("open", "mid", "closed", "neutral")
        
        Returns:
            VowelClassVMAL enum value
        """
        from app.vmal.models import VowelClassVMAL
        
        return VowelClassVMAL(value)
