# Vocalytics Platform — Complete Development Roadmap

## Current State

**Completed**: Landing page/UI (Phase 0 visual demo)
**Status**: Frontend-only, no actual audio processing

---

## Phase Overview

| Phase | Name | Duration | Output |
|-------|------|----------|--------|
| 1 | Foundation | 2-3 weeks | Backend API, DB, file storage |
| 2 | Audio Pipeline | 3-4 weeks | Ingest, separation, speech-to-units |
| 3 | VMAL Engine | 3-4 weeks | Syllable grouping, stress, vowel class |
| 4 | Lyric Generation | 2-3 weeks | LLM integration, constraint enforcement |
| 5 | Integration | 2 weeks | Connect frontend to backend |
| 6 | Polish | 1-2 weeks | Testing, optimization, deployment |

**Total Estimated Duration**: 13-18 weeks

---

## Detailed Task Breakdown

### PHASE 1: Foundation (Backend Infrastructure)

#### 1.1 Project Setup
- [ ] Initialize monorepo structure (backend + frontend)
- [ ] Set up Python virtual environment (3.11+)
- [ ] Configure FastAPI application structure
- [ ] Set up Docker Compose for local development
- [ ] Configure environment variables (.env templates)
- [ ] Set up logging infrastructure (structured JSON logs)

**Deliverables**:
- `/backend/` directory with FastAPI app
- `docker-compose.yml` for local dev
- `.env.example` with all required variables
- Working health check endpoint

---

#### 1.2 Database Layer
- [ ] Design database schema (see `docs/database-schema.md`)
- [ ] Set up PostgreSQL with SQLAlchemy 2.0
- [ ] Create migration system (Alembic)
- [ ] Implement models:
  - `VocalTake`
  - `VocalLine`
  - `VocalSyllable`
  - `LyricVariant`
  - `User` (optional for MVP)
- [ ] Add database connection pooling
- [ ] Implement repository pattern for data access

**Deliverables**:
- Migration files for all tables
- CRUD operations for all entities
- Database seeding for testing

---

#### 1.3 File Storage
- [ ] Evaluate storage options (local/S3/MinIO)
- [ ] Implement audio file upload endpoint
- [ ] Add file validation (format, size, duration)
- [ ] Implement secure file serving
- [ ] Add audio metadata extraction (duration, sample rate, channels)
- [ ] Set up file cleanup for failed processing

**Deliverables**:
- `POST /api/v1/upload` endpoint
- File validation middleware
- Audio metadata extraction utility

---

#### 1.4 API Foundation
- [ ] Design REST API contract (see `docs/api-contract.md`)
- [ ] Implement API versioning (/api/v1/)
- [ ] Add request/response validation (Pydantic v2)
- [ ] Set up error handling middleware
- [ ] Add API documentation (OpenAPI/Swagger)
- [ ] Implement rate limiting
- [ ] Add CORS configuration

**Deliverables**:
- Documented API endpoints
- Error response standardization
- Working API docs at `/docs`

---

### PHASE 2: Audio Processing Pipeline

#### 2.1 Audio Ingest Module (`ingest/`)
- [ ] Implement audio loading (librosa/soundfile)
- [ ] Add audio normalization (peak/RMS)
- [ ] Implement format conversion (to WAV 16kHz mono)
- [ ] Add silence trimming (optional)
- [ ] Implement audio segmentation for long files
- [ ] Add audio quality checks (clipping detection)

**Deliverables**:
- `AudioLoader` class
- `AudioNormalizer` class
- `AudioSegmenter` class

---

#### 2.2 Vocal Separation (Optional but Recommended)
- [ ] Evaluate vocal separation models:
  - Spleeter (Deezer)
  - Demucs (Meta)
  - Open-Unmix
- [ ] Implement vocal/instrumental separation
- [ ] Add quality metrics for separation
- [ ] Implement fallback (skip separation if quality low)

**Deliverables**:
- `VocalSeparator` class
- Configurable separation quality

---

#### 2.3 Speech-to-Units Integration (`vocal_units/`)
- [ ] Research paper 2601.10547 implementation
- [ ] Evaluate existing implementations:
  - Fairseq speech-to-unit
  - Hugging Face hub models
- [ ] Set up unit extraction model
- [ ] Implement unit extraction with timing preservation
- [ ] Add confidence scores per unit
- [ ] Store unit sequence with timestamps

**Critical Requirements**:
- MUST preserve exact timing information
- MUST output confidence scores
- MUST handle non-speech (glossolalia) gracefully

**Deliverables**:
- `UnitExtractor` class
- Unit sequence output format
- Timing preservation verification tests

---

### PHASE 3: VMAL Engine (Core Innovation)

#### 3.1 Unit Grouping (`vmal/grouping.py`)
- [ ] Implement unit-to-syllable grouping heuristic
- [ ] Research: duration thresholds, pause detection
- [ ] Add configurable grouping parameters
- [ ] Implement boundary detection algorithm
- [ ] Add unit continuity tracking
- [ ] Write tests with known examples

**Algorithm Considerations**:
- Group units separated by < X ms (configurable)
- Detect syllable boundaries by energy drops
- Preserve source_units reference for traceability

**Deliverables**:
- `UnitGrouper` class
- Grouping heuristic documentation
- Unit tests with edge cases

---

#### 3.2 Duration Calculation (`vmal/duration.py`)
- [ ] Implement syllable duration calculation
- [ ] Add support for tied/continuous syllables
- [ ] Calculate line-level durations
- [ ] Implement tempo estimation (optional)
- [ ] Add duration normalization

**Deliverables**:
- `DurationCalculator` class
- Duration output in milliseconds

---

#### 3.3 Stress Estimation (`vmal/stress.py`)
- [ ] Implement energy-based stress detection
- [ ] Add duration-based stress weighting
- [ ] Research: relative stress vs absolute
- [ ] Implement stress pattern extraction
- [ ] Add stress confidence scoring
- [ ] Handle edge cases (whispered sections)

**Stress Heuristic**:
```python
stress_score = (energy_percentile * 0.6) + (duration_percentile * 0.4)
stress = 1 if stress_score > threshold else 0
```

**Deliverables**:
- `StressEstimator` class
- Stress pattern output
- Validation tests

---

#### 3.4 Vowel Class Estimation (`vmal/vowel.py`)
- [ ] Research formant-based vowel classification
- [ ] Implement simplified vowel openness detection:
  - Open (low F1): /a/, /æ/
  - Mid (mid F1): /e/, /o/
  - Closed (high F1): /i/, /u/
  - Neutral (schwa-like)
- [ ] Add vowel class confidence scoring
- [ ] Handle consonant-only units (mark as neutral)

**Deliverables**:
- `VowelClassifier` class
- Vowel class assignment per syllable

---

#### 3.5 Line Segmentation (`vmal/lines.py`)
- [ ] Implement pause-based line detection
- [ ] Add configurable pause threshold
- [ ] Handle breath noises
- [ ] Implement line confidence scoring
- [ ] Add verse/chorus detection (stretch goal)

**Deliverables**:
- `LineSegmenter` class
- Line structure output

---

#### 3.6 VMAL Assembler (`vmal/assembler.py`)
- [ ] Integrate all VMAL components
- [ ] Implement `VocalTake` assembly from components
- [ ] Add VMAL validation
- [ ] Implement VMAL serialization (JSON)
- [ ] Add VMAL export/import

**Deliverables**:
- `VMALAssembler` class
- Complete VMAL JSON output
- Validation schema

---

### PHASE 4: Lyric Generation

#### 4.1 Prompt Engineering (`lyrics/prompts.py`)
- [ ] Design constraint-aware prompt template
- [ ] Implement syllable count constraint
- [ ] Add stress pattern constraint
- [ ] Add vowel openness constraint (optional)
- [ ] Add theme/style parameters
- [ ] Implement few-shot examples

**Prompt Template Structure**:
```
You are a lyricist. Write lyrics that fit this vocal structure:

Syllable pattern: [3, 4, 5, 4]
Stress pattern:   [0, 1, 0, 1]
Vowel pattern:    [open, mid, closed, mid]
Theme: [user-provided or auto-generated]

Rules:
1. EXACT syllable count per line
2. Match stress pattern (stressed words on stressed syllables)
3. Maintain vowel openness for singability
4. Do not change the rhythm or timing

Write 4 lines of lyrics:
```

**Deliverables**:
- `PromptBuilder` class
- Validated prompt templates

---

#### 4.2 LLM Integration (`lyrics/generator.py`)
- [ ] Evaluate LLM options:
  - OpenAI GPT-4
  - Anthropic Claude
  - Local models (Llama 3, etc.)
- [ ] Implement LLM client with retry logic
- [ ] Add streaming response support
- [ ] Implement timeout handling
- [ ] Add cost tracking (for API models)
- [ ] Implement fallback models

**Deliverables**:
- `LyricGenerator` class
- Configurable LLM backend
- Error handling for LLM failures

---

#### 4.3 Constraint Validation (`lyrics/validator.py`)
- [ ] Implement syllable count validator
- [ ] Add stress pattern validator
- [ ] Implement vowel openness validator
- [ ] Add rhyme scheme validator (optional)
- [ ] Implement rejection/retry logic
- [ ] Add validation error reporting

**Deliverables**:
- `LyricValidator` class
- Validation report format

---

#### 4.4 Variant Generation (`lyrics/variants.py`)
- [ ] Implement multiple variant generation (3-5)
- [ ] Add temperature variation for diversity
- [ ] Implement variant ranking
- [ ] Add user feedback collection
- [ ] Implement variant selection API

**Deliverables**:
- `VariantGenerator` class
- Variant comparison interface

---

### PHASE 5: Integration

#### 5.1 Backend Integration
- [ ] Implement main processing pipeline orchestrator
- [ ] Add job queue (Celery/RQ) for async processing
- [ ] Implement WebSocket for real-time progress
- [ ] Add processing status endpoints
- [ ] Implement result caching
- [ ] Add error recovery mechanisms

**API Endpoints to Implement**:
- `POST /api/v1/takes` - Upload and start processing
- `GET /api/v1/takes/{id}` - Get processing status
- `GET /api/v1/takes/{id}/vmal` - Get VMAL output
- `GET /api/v1/takes/{id}/lyrics` - Get generated lyrics
- `POST /api/v1/takes/{id}/regenerate` - Regenerate lyrics
- `DELETE /api/v1/takes/{id}` - Delete take

---

#### 5.2 Frontend Integration
- [ ] Replace mock data with real API calls
- [ ] Implement file upload with progress
- [ ] Add processing status polling/WebSocket
- [ ] Implement lyrics display from API
- [ ] Add variant switching
- [ ] Implement error handling UI
- [ ] Add loading states

---

#### 5.3 Testing
- [ ] Unit tests for all modules
- [ ] Integration tests for pipeline
- [ ] End-to-end tests for API
- [ ] Load testing for concurrent uploads
- [ ] Audio quality testing

---

### PHASE 6: Polish & Deployment

#### 6.1 Performance Optimization
- [ ] Optimize audio processing speed
- [ ] Add caching for repeated processing
- [ ] Implement model quantization (if using local)
- [ ] Add CDN for static assets
- [ ] Optimize database queries

#### 6.2 Monitoring
- [ ] Set up application monitoring (Sentry)
- [ ] Add metrics collection (Prometheus)
- [ ] Implement structured logging
- [ ] Add processing time tracking
- [ ] Set up alerting

#### 6.3 Deployment
- [ ] Set up production Docker images
- [ ] Configure CI/CD pipeline
- [ ] Set up staging environment
- [ ] Configure production environment
- [ ] Add database backup strategy
- [ ] Implement SSL/certificates

---

## Technical Decisions to Make

### Audio Processing
| Decision | Options | Recommendation |
|----------|---------|----------------|
| Vocal Separation | Spleeter / Demucs / None | Start with Demucs, allow skip |
| Speech-to-Units | Fairseq / Custom / HuggingFace | Fairseq speech_to_text_v2 |
| Audio Library | librosa / torchaudio | librosa for analysis, torchaudio for IO |

### VMAL Engine
| Decision | Options | Recommendation |
|----------|---------|----------------|
| Stress Detection | Energy / Pitch / Combined | Energy + Duration |
| Vowel Classification | Formants / ML / Heuristic | Formant-based heuristic |
| Line Detection | Pause / ML / Manual | Pause-based with threshold |

### Lyric Generation
| Decision | Options | Recommendation |
|----------|---------|----------------|
| LLM Provider | OpenAI / Anthropic / Local | OpenAI GPT-4 for MVP, add local later |
| Constraint Enforcement | Prompt-only / Post-process / Both | Both for reliability |
| Variant Count | 3 / 5 / Configurable | 3 for MVP |

### Infrastructure
| Decision | Options | Recommendation |
|----------|---------|----------------|
| Database | PostgreSQL / SQLite | PostgreSQL |
| Job Queue | Celery / RQ / None | Celery with Redis |
| File Storage | S3 / MinIO / Local | MinIO for dev, S3 for prod |
| Deployment | Docker / Bare / K8s | Docker Compose for MVP |

---

## File Structure

```
vocalytics/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── takes.py     # Take endpoints
│   │   │   │   ├── upload.py    # Upload endpoints
│   │   │   │   └── lyrics.py    # Lyrics endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── models.py        # SQLAlchemy models
│   │   │   ├── schemas.py       # Pydantic schemas
│   │   │   └── database.py      # DB connection
│   │   ├── ingest/
│   │   │   ├── __init__.py
│   │   │   ├── loader.py
│   │   │   ├── normalizer.py
│   │   │   └── segmenter.py
│   │   ├── vocal_units/
│   │   │   ├── __init__.py
│   │   │   ├── extractor.py
│   │   │   └── models.py
│   │   ├── vmal/
│   │   │   ├── __init__.py
│   │   │   ├── grouper.py
│   │   │   ├── duration.py
│   │   │   ├── stress.py
│   │   │   ├── vowel.py
│   │   │   ├── lines.py
│   │   │   └── assembler.py
│   │   ├── lyrics/
│   │   │   ├── __init__.py
│   │   │   ├── prompts.py
│   │   │   ├── generator.py
│   │   │   ├── validator.py
│   │   │   └── variants.py
│   │   └── pipeline/
│   │       ├── __init__.py
│   │       └── orchestrator.py
│   ├── tests/
│   ├── alembic/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── docker-compose.yml
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/
│   │   ├── hooks/               # Custom React hooks
│   │   ├── store/               # State management
│   │   └── utils/
│   └── package.json
├── docs/
│   ├── api-contract.md
│   ├── database-schema.md
│   ├── vmal-spec.md
│   └── deployment.md
└── README.md
```

---

## Success Metrics

### Technical
- [ ] Audio processing < 30 seconds for 3-minute file
- [ ] API response time < 200ms (non-processing)
- [ ] 99% uptime
- [ ] Support for MP3, WAV, M4A formats

### Quality
- [ ] Syllable count accuracy > 95%
- [ ] Stress pattern match > 80%
- [ ] User satisfaction > 4/5

### Business
- [ ] Process 100 takes/day
- [ ] Cost < $0.10 per take (LLM costs)

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Speech-to-units model unavailable | High | Research alternatives early, have fallback |
| LLM costs too high | Medium | Implement caching, add local model option |
| Processing too slow | Medium | Add job queue, optimize models |
| Quality not good enough | High | Extensive testing, iterative improvement |
| Audio format issues | Low | Robust validation, clear error messages |

---

## Next Immediate Actions (Week 1)

1. **Set up backend project structure**
   - Initialize FastAPI app
   - Configure Docker Compose
   - Set up PostgreSQL

2. **Implement file upload**
   - Create upload endpoint
   - Add file validation
   - Implement storage

3. **Research speech-to-units**
   - Read paper 2601.10547 thoroughly
   - Test Fairseq implementation
   - Document findings

4. **Design VMAL data structures**
   - Create Pydantic models
   - Design JSON schema
   - Write validation tests

---

## Documentation to Create

- [ ] `docs/api-contract.md` - Full API specification
- [ ] `docs/database-schema.md` - Entity relationships
- [ ] `docs/vmal-algorithms.md` - Algorithm details
- [ ] `docs/llm-prompts.md` - Prompt templates
- [ ] `docs/deployment.md` - Deployment guide
- [ ] `docs/development.md` - Local setup guide
