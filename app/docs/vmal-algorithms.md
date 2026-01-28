# VMAL Algorithms Documentation

## Overview

This document describes the algorithms used in the Vocal Musical Abstraction Layer (VMAL) to transform raw audio into structured vocal data.

---

## 1. Audio Preprocessing

### 1.1 Loading

```python
def load_audio(audio_path: str, target_sr: int = 16000) -> tuple[np.ndarray, int]:
    """
    Load audio file and convert to target sample rate.
    
    Returns:
        audio: numpy array of audio samples (float32, -1 to 1)
        sr: sample rate
    """
    audio, sr = librosa.load(audio_path, sr=target_sr, mono=True)
    return audio, sr
```

### 1.2 Normalization

```python
def normalize_audio(audio: np.ndarray, method: str = "peak") -> np.ndarray:
    """
    Normalize audio to prevent clipping and ensure consistent levels.
    
    Methods:
        - peak: Scale to max amplitude of 0.95
        - rms: Normalize to target RMS energy
    """
    if method == "peak":
        peak = np.max(np.abs(audio))
        if peak > 0:
            return audio * (0.95 / peak)
    elif method == "rms":
        rms = np.sqrt(np.mean(audio ** 2))
        target_rms = 0.1
        if rms > 0:
            return audio * (target_rms / rms)
    return audio
```

---

## 2. Speech-to-Units Extraction

### 2.1 Overview

Uses a self-supervised speech representation model to convert audio into discrete units.

**Paper Reference**: 2601.10547 (HuBERT-based speech-to-unit)

### 2.2 Implementation

```python
class UnitExtractor:
    def __init__(self, model_name: str = "facebook/hubert-large-ls960-ft"):
        self.model = HubertModel.from_pretrained(model_name)
        self.kmeans = self._load_kmeans("kmeans_100.bin")  # 100 clusters
        
    def extract_units(
        self, 
        audio: np.ndarray, 
        sr: int = 16000
    ) -> list[Unit]:
        """
        Extract discrete units from audio with timing.
        
        Returns:
            List of Unit objects with timing and confidence
        """
        # Convert to torch tensor
        waveform = torch.tensor(audio).unsqueeze(0)
        
        # Extract features
        with torch.no_grad():
            features = self.model(waveform).last_hidden_state
        
        # Convert to discrete units via k-means
        units = self.kmeans.predict(features.squeeze().numpy())
        
        # Calculate timing (20ms per frame for HuBERT)
        frame_duration_ms = 20
        
        # Group consecutive identical units
        grouped_units = self._group_consecutive(units)
        
        result = []
        for i, (unit_id, count) in enumerate(grouped_units):
            t0 = i * frame_duration_ms
            t1 = (i + count) * frame_duration_ms
            
            # Calculate confidence based on distance to cluster center
            confidence = self._calculate_confidence(features, unit_id)
            
            result.append(Unit(
                unit_id=f"unit-{i:04d}",
                unit_code=int(unit_id),
                t0_ms=t0,
                t1_ms=t1,
                duration_ms=t1 - t0,
                confidence=confidence
            ))
        
        return result
    
    def _group_consecutive(self, units: np.ndarray) -> list[tuple[int, int]]:
        """Group consecutive identical unit codes."""
        grouped = []
        current = units[0]
        count = 1
        
        for unit in units[1:]:
            if unit == current:
                count += 1
            else:
                grouped.append((current, count))
                current = unit
                count = 1
        grouped.append((current, count))
        
        return grouped
```

### 2.3 Output Format

```python
@dataclass
class Unit:
    unit_id: str          # Unique identifier
    unit_code: int        # Discrete unit code (0-99)
    t0_ms: int            # Start time
    t1_ms: int            # End time
    duration_ms: int      # Duration
    confidence: float     # 0.0 - 1.0
```

---

## 3. Unit-to-Syllable Grouping

### 3.1 Algorithm Overview

Groups discrete units into syllable-like segments based on:
1. Duration thresholds
2. Energy drops (pauses)
3. Unit transition patterns

### 3.2 Implementation

```python
class UnitGrouper:
    def __init__(
        self,
        min_syllable_duration_ms: int = 80,
        max_syllable_duration_ms: int = 500,
        pause_threshold_ms: int = 100,
        energy_drop_threshold: float = 0.3
    ):
        self.min_duration = min_syllable_duration_ms
        self.max_duration = max_syllable_duration_ms
        self.pause_threshold = pause_threshold_ms
        self.energy_drop = energy_drop_threshold
    
    def group_units(
        self,
        units: list[Unit],
        audio: np.ndarray,
        sr: int
    ) -> list[ProtoSyllable]:
        """
        Group units into proto-syllables.
        """
        syllables = []
        current_group = [units[0]]
        
        for i in range(1, len(units)):
            prev_unit = current_group[-1]
            curr_unit = units[i]
            
            # Check for pause (gap between units)
            gap = curr_unit.t0_ms - prev_unit.t1_ms
            
            # Check for energy drop in audio
            energy_drop = self._check_energy_drop(
                audio, sr, prev_unit.t1_ms, curr_unit.t0_ms
            )
            
            # Decide: continue group or start new syllable
            should_split = self._should_split(
                current_group, gap, energy_drop
            )
            
            if should_split:
                syllable = self._create_syllable(current_group)
                syllables.append(syllable)
                current_group = [curr_unit]
            else:
                current_group.append(curr_unit)
        
        # Don't forget the last group
        if current_group:
            syllables.append(self._create_syllable(current_group))
        
        return syllables
    
    def _should_split(
        self,
        current_group: list[Unit],
        gap_ms: int,
        energy_drop: float
    ) -> bool:
        """
        Determine if we should start a new syllable.
        """
        current_duration = sum(u.duration_ms for u in current_group)
        
        # Split if gap is large enough (pause)
        if gap_ms >= self.pause_threshold:
            return True
        
        # Split if energy drops significantly
        if energy_drop >= self.energy_drop:
            return True
        
        # Split if current group is getting too long
        if current_duration >= self.max_duration:
            return True
        
        # Don't split if group is too short
        if current_duration < self.min_duration:
            return False
        
        # Check for unit pattern change (simplified)
        # In practice, you'd use more sophisticated phonetic patterns
        return False
    
    def _check_energy_drop(
        self,
        audio: np.ndarray,
        sr: int,
        t0_ms: int,
        t1_ms: int
    ) -> float:
        """
        Calculate energy drop in the gap between units.
        """
        # Convert ms to samples
        t0_sample = int(t0_ms * sr / 1000)
        t1_sample = int(t1_ms * sr / 1000)
        
        if t1_sample <= t0_sample:
            return 0.0
        
        gap_audio = audio[t0_sample:t1_sample]
        rms = np.sqrt(np.mean(gap_audio ** 2))
        
        # Normalize to 0-1 range (lower is more silence)
        return 1.0 - min(rms * 10, 1.0)
    
    def _create_syllable(self, units: list[Unit]) -> ProtoSyllable:
        """Create a ProtoSyllable from a group of units."""
        return ProtoSyllable(
            syllable_id=f"syl-{units[0].unit_id}",
            t0_ms=units[0].t0_ms,
            t1_ms=units[-1].t1_ms,
            duration_ms=units[-1].t1_ms - units[0].t0_ms,
            source_units=[u.unit_id for u in units],
            unit_codes=[u.unit_code for u in units]
        )
```

### 3.3 Output Format

```python
@dataclass
class ProtoSyllable:
    syllable_id: str
    t0_ms: int
    t1_ms: int
    duration_ms: int
    source_units: list[str]
    unit_codes: list[int]
```

---

## 4. Stress Estimation

### 4.1 Algorithm Overview

Estimates musical stress (not grammatical stress) based on:
1. Energy level (60% weight)
2. Duration (40% weight)

### 4.2 Implementation

```python
class StressEstimator:
    def __init__(self, stress_threshold_percentile: float = 60.0):
        self.threshold = stress_threshold_percentile
    
    def estimate_stress(
        self,
        syllables: list[ProtoSyllable],
        audio: np.ndarray,
        sr: int
    ) -> list[SyllableWithStress]:
        """
        Estimate stress for each syllable.
        """
        # Calculate energy for each syllable
        energies = []
        for syl in syllables:
            energy = self._calculate_energy(audio, sr, syl.t0_ms, syl.t1_ms)
            energies.append(energy)
        
        # Calculate durations
        durations = [s.duration_ms for s in syllables]
        
        # Normalize to percentiles (0-1)
        energy_percentiles = self._to_percentiles(energies)
        duration_percentiles = self._to_percentiles(durations)
        
        # Combine scores
        result = []
        for i, syl in enumerate(syllables):
            # Weighted combination
            stress_score = (
                energy_percentiles[i] * 0.6 +
                duration_percentiles[i] * 0.4
            )
            
            # Threshold to binary stress
            stress = 1 if stress_score >= (self.threshold / 100) else 0
            
            result.append(SyllableWithStress(
                syllable_id=syl.syllable_id,
                t0_ms=syl.t0_ms,
                t1_ms=syl.t1_ms,
                duration_ms=syl.duration_ms,
                stress=stress,
                energy=energies[i],
                stress_score=stress_score,
                source_units=syl.source_units
            ))
        
        return result
    
    def _calculate_energy(
        self,
        audio: np.ndarray,
        sr: int,
        t0_ms: int,
        t1_ms: int
    ) -> float:
        """Calculate RMS energy of audio segment."""
        t0_sample = int(t0_ms * sr / 1000)
        t1_sample = int(t1_ms * sr / 1000)
        
        segment = audio[t0_sample:t1_sample]
        if len(segment) == 0:
            return 0.0
        
        rms = np.sqrt(np.mean(segment ** 2))
        return min(rms, 1.0)  # Clamp to 1.0
    
    def _to_percentiles(self, values: list[float]) -> list[float]:
        """Convert values to percentiles (0-1)."""
        if not values or len(values) == 1:
            return [0.5] * len(values)
        
        sorted_indices = np.argsort(values)
        percentiles = np.zeros(len(values))
        
        for percentile, idx in enumerate(sorted_indices):
            percentiles[idx] = percentile / (len(values) - 1)
        
        return percentiles.tolist()
```

### 4.3 Output Format

```python
@dataclass
class SyllableWithStress:
    syllable_id: str
    t0_ms: int
    t1_ms: int
    duration_ms: int
    stress: int           # 0 or 1
    energy: float         # 0.0 - 1.0
    stress_score: float   # 0.0 - 1.0 (continuous)
    source_units: list[str]
```

---

## 5. Vowel Class Estimation

### 5.1 Algorithm Overview

Classifies vowel openness using formant frequencies:
- **Open**: Low F1 (e.g., /a/, /æ/)
- **Mid**: Mid F1 (e.g., /e/, /o/)
- **Closed**: High F1 (e.g., /i/, /u/)
- **Neutral**: Schwa-like or consonant-only

### 5.2 Implementation

```python
class VowelClassifier:
    def __init__(
        self,
        open_threshold_hz: float = 600,
        closed_threshold_hz: float = 350
    ):
        self.open_threshold = open_threshold_hz
        self.closed_threshold = closed_threshold_hz
    
    def classify_vowels(
        self,
        syllables: list[SyllableWithStress],
        audio: np.ndarray,
        sr: int
    ) -> list[VocalSyllable]:
        """
        Classify vowel openness for each syllable.
        """
        result = []
        
        for syl in syllables:
            vowel_class = self._classify_syllable(audio, sr, syl)
            
            result.append(VocalSyllable(
                syllable_id=syl.syllable_id,
                t0_ms=syl.t0_ms,
                t1_ms=syl.t1_ms,
                duration_ms=syl.duration_ms,
                stress=syl.stress,
                energy=syl.energy,
                vowel_class=vowel_class,
                continuity=False,  # Set later
                source_units=syl.source_units
            ))
        
        return result
    
    def _classify_syllable(
        self,
        audio: np.ndarray,
        sr: int,
        syllable: SyllableWithStress
    ) -> str:
        """
        Classify vowel class for a single syllable.
        """
        # Extract audio segment
        t0_sample = int(syllable.t0_ms * sr / 1000)
        t1_sample = int(syllable.t1_ms * sr / 1000)
        segment = audio[t0_sample:t1_sample]
        
        if len(segment) < 256:  # Too short for analysis
            return "neutral"
        
        # Extract formants using LPC
        try:
            f1 = self._extract_f1(segment, sr)
            
            if f1 is None:
                return "neutral"
            
            # Classify based on F1
            if f1 >= self.open_threshold:
                return "open"
            elif f1 <= self.closed_threshold:
                return "closed"
            else:
                return "mid"
                
        except Exception:
            return "neutral"
    
    def _extract_f1(self, audio: np.ndarray, sr: int) -> Optional[float]:
        """
        Extract first formant (F1) using LPC.
        
        Simplified implementation - in production, use more robust method.
        """
        # Pre-emphasis
        preemph = 0.97
        emphasized = np.append(audio[0], audio[1:] - preemph * audio[:-1])
        
        # Window
        windowed = emphasized * np.hanning(len(emphasized))
        
        # LPC analysis
        order = int(2 + sr / 1000)  # Rule of thumb
        
        try:
            # Compute LPC coefficients
            coeffs = librosa.lpc(windowed, order=order)
            
            # Find roots (formants)
            roots = np.roots(coeffs)
            roots = roots[np.imag(roots) >= 0]  # Keep positive frequencies
            
            # Convert to frequencies
            angles = np.arctan2(np.imag(roots), np.real(roots))
            frequencies = np.sort(angles * (sr / (2 * np.pi)))
            
            # Return first formant (usually 200-900 Hz for vowels)
            for f in frequencies:
                if 200 <= f <= 900:
                    return f
            
            return None
            
        except Exception:
            return None
```

---

## 6. Line Segmentation

### 6.1 Algorithm Overview

Segments syllables into lines (phrases) based on pauses between syllables.

### 6.2 Implementation

```python
class LineSegmenter:
    def __init__(self, line_pause_threshold_ms: int = 400):
        self.pause_threshold = line_pause_threshold_ms
    
    def segment_lines(
        self,
        syllables: list[VocalSyllable]
    ) -> list[VocalLine]:
        """
        Segment syllables into lines based on pauses.
        """
        if not syllables:
            return []
        
        lines = []
        current_line = [syllables[0]]
        
        for i in range(1, len(syllables)):
            prev_syl = current_line[-1]
            curr_syl = syllables[i]
            
            # Calculate pause between syllables
            pause = curr_syl.t0_ms - prev_syl.t1_ms
            
            if pause >= self.pause_threshold:
                # End current line, start new one
                line = self._create_line(current_line, len(lines) + 1)
                lines.append(line)
                current_line = [curr_syl]
            else:
                current_line.append(curr_syl)
        
        # Don't forget the last line
        if current_line:
            line = self._create_line(current_line, len(lines) + 1)
            lines.append(line)
        
        # Calculate pause_to_next for each line
        for i in range(len(lines) - 1):
            pause = lines[i + 1].t0_ms - lines[i].t1_ms
            lines[i].pause_to_next_ms = pause
        
        return lines
    
    def _create_line(
        self,
        syllables: list[VocalSyllable],
        line_number: int
    ) -> VocalLine:
        """Create a VocalLine from syllables."""
        return VocalLine(
            line_id=f"line-{line_number:03d}",
            line_number=line_number,
            t0_ms=syllables[0].t0_ms,
            t1_ms=syllables[-1].t1_ms,
            duration_ms=syllables[-1].t1_ms - syllables[0].t0_ms,
            confidence=self._calculate_line_confidence(syllables),
            syllables=syllables,
            pause_to_next_ms=None
        )
    
    def _calculate_line_confidence(
        self,
        syllables: list[VocalSyllable]
    ) -> float:
        """Calculate average confidence for a line."""
        # In practice, you'd use unit confidence
        # For now, use energy consistency as proxy
        energies = [s.energy for s in syllables]
        if not energies:
            return 1.0
        
        # Higher confidence if energy is consistent
        mean_energy = np.mean(energies)
        std_energy = np.std(energies)
        
        # Normalize: lower std = higher confidence
        confidence = 1.0 - min(std_energy * 2, 1.0)
        return confidence
```

---

## 7. VMAL Assembly

### 7.1 Final Assembly

```python
class VMALAssembler:
    def assemble(
        self,
        take_id: str,
        audio_ref: str,
        lines: list[VocalLine]
    ) -> VocalTake:
        """
        Assemble final VMAL output.
        """
        total_duration = sum(line.duration_ms for line in lines)
        
        # Calculate statistics
        all_syllables = []
        for line in lines:
            all_syllables.extend(line.syllables)
        
        stress_pattern = [s.stress for s in all_syllables]
        
        return VocalTake(
            take_id=take_id,
            audio_ref=audio_ref,
            duration_ms=total_duration,
            tempo_bpm=None,  # Could estimate from duration patterns
            key_guess=None,  # Would need pitch detection
            lines=lines,
            statistics={
                "total_lines": len(lines),
                "total_syllables": len(all_syllables),
                "avg_line_duration_ms": total_duration / len(lines) if lines else 0,
                "stress_pattern": stress_pattern
            }
        )
```

---

## 8. Configuration

```python
@dataclass
class VMALConfig:
    """Configuration for VMAL processing."""
    
    # Unit extraction
    unit_model: str = "facebook/hubert-large-ls960-ft"
    kmeans_clusters: int = 100
    
    # Grouping
    min_syllable_duration_ms: int = 80
    max_syllable_duration_ms: int = 500
    pause_threshold_ms: int = 100
    energy_drop_threshold: float = 0.3
    
    # Stress
    stress_threshold_percentile: float = 60.0
    
    # Vowel
    open_threshold_hz: float = 600
    closed_threshold_hz: float = 350
    
    # Lines
    line_pause_threshold_ms: int = 400
```

---

## 9. Testing

### 9.1 Unit Tests

```python
def test_unit_grouping():
    """Test that units are grouped correctly."""
    units = [
        Unit(unit_id="u1", unit_code=1, t0_ms=0, t1_ms=50, duration_ms=50, confidence=0.9),
        Unit(unit_id="u2", unit_code=1, t0_ms=50, t1_ms=100, duration_ms=50, confidence=0.9),
        Unit(unit_id="u3", unit_code=2, t0_ms=250, t1_ms=300, duration_ms=50, confidence=0.9),
    ]
    
    grouper = UnitGrouper(pause_threshold_ms=100)
    syllables = grouper.group_units(units, np.zeros(16000), 16000)
    
    assert len(syllables) == 2  # Gap > threshold creates new syllable
    assert syllables[0].duration_ms == 100
    assert syllables[1].duration_ms == 50

def test_stress_estimation():
    """Test stress estimation."""
    syllables = [
        ProtoSyllable("s1", 0, 200, 200, ["u1"], [1]),
        ProtoSyllable("s2", 200, 800, 600, ["u2"], [2]),  # Longer = more stress
    ]
    
    # Create audio with different energy levels
    audio = np.concatenate([
        np.ones(3200) * 0.3,   # Low energy
        np.ones(9600) * 0.9,   # High energy
    ])
    
    estimator = StressEstimator(stress_threshold_percentile=50.0)
    result = estimator.estimate_stress(syllables, audio, 16000)
    
    assert result[0].stress == 0  # Low energy, short
    assert result[1].stress == 1  # High energy, long
```

---

## 10. Performance Considerations

1. **Caching**: Cache unit extraction results
2. **Batching**: Process multiple files in parallel
3. **Model Optimization**: Use quantized models for faster inference
4. **Memory**: Stream large audio files instead of loading entirely

---

## 11. Known Limitations

1. **Formant extraction**: Simplified LPC may fail for noisy audio
2. **Stress detection**: Energy-based only, no pitch contour
3. **Language agnostic**: No phonetic knowledge, purely acoustic
4. **Tempo/Key**: Not implemented in current version
