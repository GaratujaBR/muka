# Tasks Roadmap (MVP-Oriented)

## Phase 0 — Validation (manual)
- [ ] Record 2 short glossolalia takes
- [ ] Manually annotate syllables, stress, duration
- [ ] Validate lyric singability

## Phase 1 — Core Pipeline
- [ ] Audio ingest and segmentation
- [ ] Integrate speech-to-units model
- [ ] Preserve unit timing and confidence

## Phase 2 — VMAL Implementation
- [ ] Unit grouping heuristic
- [ ] Duration calculation
- [ ] Stress heuristic (energy + duration)
- [ ] Vowel class estimation
- [ ] Line segmentation (pauses)

## Phase 3 — Lyric Generation
- [ ] Prompt template enforcing constraints
- [ ] Generate 3–5 lyric variants
- [ ] Reject outputs that violate syllable count

## Phase 4 — Minimal Interface
- [ ] CLI or simple UI
- [ ] Display syllable patterns and lyrics
