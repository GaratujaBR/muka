# Architecture Overview

## High-Level Pipeline

Raw Audio
 → Vocal / Instrument Separation
 → Harmonic Analysis (optional, auxiliary)
 → Acoustic–Phonetic Encoder (**WavLM Large** recommended)
 → Unitization (frame → discrete units; e.g., k-means / vector-quantization)
 → Vocal Musical Abstraction Layer (VMAL)
 → Lyric Generation (LLM, multilingual)
 → Variations / Selection

### Notes
- **Why WavLM here:** we want a representation that stays *phonetic + prosodic* and avoids injecting language-specific semantics too early. WavLM is also robust to real-world audio (noise/reverb/overlap) and expressive voice, which helps with singing-like inputs.
- The **“paper 2601.10547 speech-to-units”** path can still be plugged in as an *alternative encoder+unitizer*, but the default backbone should be WavLM for the project’s goals (multilingual + neutral units).

## Key Architectural Decisions

1. **All creative intelligence is downstream of VMAL.**
2. **VMAL is the single source of musical truth** (structure, timing, stress, energy, vowel-class hints).
3. **Units must be language-agnostic.** Any language mapping happens only in the Lyric Generation stage.

## Module Responsibilities

### ingest/
- audio loading
- normalization
- metadata extraction

### vocal_units/
- run the **acoustic–phonetic encoder** (WavLM Large by default)
- convert frame-level features into **discrete units** (unitization)
- preserve unit timing, confidence, and alignment metadata
- expose a stable interface so we can swap:
  - WavLM → unitizer (default)
  - paper 2601.10547 model (optional alternative)
  - HuBERT/Data2Vec (research baselines)

### vmal/
- grouping units into proto-syllables
- computing duration, stress, energy
- assigning vowel class / vocalic hints
- producing a structured abstraction (strict schema)

### lyrics/
- receives VMAL output
- generates text under strict constraints (multilingual)
- must not modify structure (only fill within VMAL constraints)

### api/
- orchestration only
- no musical logic
