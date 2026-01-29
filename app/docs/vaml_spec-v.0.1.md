# VMAL Spec v0.1 — Vocal Musical Abstraction Layer

## Purpose
Provide a minimal, language-agnostic, singable representation
of improvised vocal input.

## Core Entities

### VocalTake
- take_id
- audio_ref
- tempo_bpm (optional)
- key_guess (optional)
- lines: VocalLine[]

### VocalLine
- line_id
- t0 / t1
- duration_ms
- confidence
- syllables: VocalSyllable[]

### VocalSyllable
- t0 / t1
- duration_ms
- stress: 0 | 1
- energy: float (0–1)
- vowel_class: open | mid | closed | neutral
- continuity: bool
- source_units: list[str]

## Notes
- No IPA
- No language assumptions
- Stress is musical, not grammatical
