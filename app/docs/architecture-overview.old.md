# Architecture Overview

## High-Level Pipeline

Raw Audio
 → Vocal / Instrument Separation
 → Harmonic Analysis (optional, auxiliary)
 → Speech-to-Units Model (paper 2601.10547)
 → Vocal Musical Abstraction Layer (VMAL)
 → Lyric Generation (LLM)
 → Variations / Selection

## Key Architectural Decision
All creative intelligence is downstream of VMAL.
VMAL is the single source of musical truth.

## Module Responsibilities

### ingest/
- audio loading
- normalization
- metadata extraction

### vocal_units/
- interface with speech-to-units model
- preserve unit timing and confidence

### vmal/
- grouping units into proto-syllables
- computing duration, stress, energy
- assigning vowel class
- producing structured abstraction

### lyrics/
- receives VMAL output
- generates text under strict constraints
- must not modify structure

### api/
- orchestration only
- no musical logic
