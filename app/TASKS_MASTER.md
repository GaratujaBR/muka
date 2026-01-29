# Vocalytics Platform — Master Task List

## Quick Navigation

| Document | Purpose |
|----------|---------|
| `PLATFORM_ROADMAP.md` | High-level roadmap and phases |
| `docs/api-contract.md` | API specification |
| `docs/database-schema.md` | Database design |
| `docs/vmal-algorithms.md` | VMAL algorithm details |
| `docs/llm-prompts.md` | LLM prompt templates |
| `docs/deployment.md` | Production deployment |
| `docs/development.md` | Local development guide |

---

## Task Status Legend

- [ ] **Not Started**
- [~] **In Progress**
- [x] **Completed**
- [!] **Blocked/Issue**

---

## PHASE 0: Demo Visual (COMPLETED)
- [x] Frontend React + TypeScript + Vite
- [x] Tailwind CSS + shadcn/ui components
- [x] GSAP animations with ScrollTrigger
- [x] Landing page with 5 sections (Hero, Processing, Lyrics Reveal, How It Works, Get Started)
- [x] All documentation (PLATFORM_ROADMAP.md, docs/*.md)
- [x] Project configuration files

## PHASE 1: Foundation (Weeks 1-3) - IN PROGRESS

### 1.1 Project Setup
- [ ] Initialize monorepo structure
- [ ] Set up Python virtual environment (3.11+)
- [ ] Configure FastAPI application structure
- [ ] Set up Docker Compose for local development
- [ ] Configure environment variables (.env templates)
- [ ] Set up logging infrastructure

**Files to Create**:
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   └── dependencies.py
├── Dockerfile
├── Dockerfile.prod
├── requirements.txt
├── requirements-dev.txt
└── pytest.ini
docker-compose.yml
docker-compose.prod.yml
.env.example
```

---

### 1.2 Database Layer
- [ ] Design database schema
- [ ] Set up PostgreSQL with SQLAlchemy 2.0
- [ ] Create migration system (Alembic)
- [ ] Implement `VocalTake` model
- [ ] Implement `VocalLine` model
- [ ] Implement `VocalSyllable` model
- [ ] Implement `LyricVariant` model
- [ ] Add database connection pooling
- [ ] Implement repository pattern

**Files to Create**:
```
backend/app/core/
├── __init__.py
├── models.py
├── schemas.py
└── database.py
backend/alembic/
├── versions/
└── env.py
```

**Key Models**:
```python
# VocalTake
- id: UUID
- title: str
- audio_ref: str
- duration_seconds: float
- status: str
- vmal_output: JSONB
- created_at: datetime

# VocalLine
- id: UUID
- take_id: UUID (FK)
- line_number: int
- t0_ms, t1_ms: int
- duration_ms: int
- confidence: float

# VocalSyllable
- id: UUID
- line_id: UUID (FK)
- syllable_number: int
- t0_ms, t1_ms: int
- duration_ms: int
- stress: int (0 or 1)
- energy: float
- vowel_class: str
- source_units: JSONB

# LyricVariant
- id: UUID
- take_id: UUID (FK)
- variant_id: str (A, B, C)
- selected: bool
- llm_model: str
- lyrics: JSONB
- full_text: str
```

---

### 1.3 File Storage
- [ ] Evaluate storage options
- [ ] Implement audio file upload endpoint
- [ ] Add file validation (format, size, duration)
- [ ] Implement secure file serving
- [ ] Add audio metadata extraction
- [ ] Set up file cleanup

**Endpoint**: `POST /api/v1/upload`

---

### 1.4 API Foundation
- [ ] Design REST API contract
- [ ] Implement API versioning
- [ ] Add request/response validation
- [ ] Set up error handling middleware
- [ ] Add API documentation (OpenAPI/Swagger)
- [ ] Implement rate limiting
- [ ] Add CORS configuration

**Endpoints to Implement**:
```
POST   /api/v1/upload
GET    /api/v1/takes
GET    /api/v1/takes/{id}
GET    /api/v1/takes/{id}/vmal
GET    /api/v1/takes/{id}/lyrics
POST   /api/v1/takes/{id}/lyrics/select
POST   /api/v1/takes/{id}/lyrics/regenerate
DELETE /api/v1/takes/{id}
GET    /api/v1/takes/{id}/audio
WS     /ws/takes/{id}
```

---

## PHASE 2: Audio Processing Pipeline (Weeks 4-7)

### 2.1 Audio Ingest Module (COMPLETED)
- [x] Implement audio loading (librosa/soundfile)
- [x] Add audio normalization
- [x] Implement format conversion
- [x] Add silence trimming
- [x] Implement audio segmentation
- [x] Add audio quality checks

**Files Created**:
```
backend/app/ingest/
├── __init__.py
├── loader.py
├── normalizer.py
└── segmenter.py
```

**Functions Implemented**:
- `load_audio()`: Load audio with configurable sample rate
- `extract_metadata()`: Extract duration, sample rate, channels, format
- `convert_format()`: Convert to target format/sample rate
- `normalize_audio()`: Peak/RMS normalization with clipping detection
- `detect_clipping()`: Identify clipped regions
- `pad_or_trim()`: Adjust to target duration
- `split_on_silence()`: Split on silent regions
- `segment_by_duration()`: Fixed-duration segmentation
- `detect_voiced_regions()`: Energy-based voiced/unvoiced detection

---

### 2.2 Vocal Separation (COMPLETED)
- [x] Evaluate separation models
- [x] Implement vocal/instrumental separation
- [x] Add quality metrics
- [x] Implement fallback

**Models Implemented**:
- Spleeter (Deezer) - Primary model
- Demucs (Meta) - Fallback model

**Files Created**:
```
backend/app/separation/
├── __init__.py
├── models.py
├── separator.py
├── spleeter.py
├── demucs.py
└── metrics.py
```

**Functions Implemented**:
- `SeparationConfig`: Configuration for separation (model, fallback, stems, etc.)
- `SeparationResult`: Result object with paths, metrics, and processing time
- `separate_audio()`: Main interface for single-model separation
- `separate_audio_with_fallback()`: Automatic fallback from Spleeter to Demucs
- `separate_with_spleeter()`: Spleeter implementation (2, 4, or 5 stems)
- `separate_with_demucs()`: Demucs implementation (2, 4, or 5 stems)
- `calculate_snr()`: Signal-to-Noise Ratio in dB
- `calculate_energy_ratio()`: Vocal/instrumental energy balance
- `calculate_sdr()`: Signal-to-Distortion Ratio in dB
- `calculate_spectral_convergence()`: Spectral difference metric

---

### 2.3 Speech-to-Units Integration (COMPLETED)
- [x] Research paper 2601.10547
- [x] Evaluate Fairseq/HuggingFace implementation
- [x] Set up unit extraction model (WavLM)
- [x] Implement unit extraction with timing
- [x] Add confidence scores
- [x] Store unit sequence

**Critical Requirements**:
- [x] MUST preserve exact timing ✅
- [x] MUST output confidence scores ✅
- [x] MUST handle glossolalia ✅

**Technology Choice**:
- Model: WavLM (HuggingFace)
- Implementation: WavLM-base (default), WavLM-base-plus, WavLM-large
- Device: GPU-first with CPU fallback
- Output: Discrete units + timestamps + confidence

**Files Created**:
```
backend/app/vocal_units/
├── __init__.py
├── models.py
├── extractor.py
└── utils.py
```

**Functions Implemented**:
- `UnitConfig`: Configuration (model type, device, sample rate, stride, min confidence)
- `UnitFrame`: Single unit with unit_id, t0_ms, t1_ms, duration_ms, confidence
- `UnitSequence`: Complete sequence with units, num_units, avg_confidence
- `ExtractionResult`: Result wrapper with success, sequence, error, timing
- `extract_units()`: Main interface for unit extraction
- `frames_to_ms()`: Convert frame indices to ms timestamps
- `align_timestamps()`: Align units to frame grid
- `merge_units()`: Merge short units
- `smooth_confidence()`: Moving average smoothing
- `filter_low_confidence()`: Filter by confidence threshold
- `calculate_unit_density()`: Units per second metric

**Key Features**:
- GPU acceleration with CPU fallback
- Model caching for efficiency
- Automatic resampling to 16kHz
- Mono channel handling
- Frame-aligned timestamps
- Confidence-based filtering
- Processing time tracking

---

## PHASE 3: VMAL Engine (Weeks 8-11) - COMPLETED

### 3.1 Unit Grouping (COMPLETED)
- [x] Implement unit-to-syllable grouping
- [x] Add configurable parameters
- [x] Implement boundary detection
- [x] Add continuity tracking
- [ ] Write tests

**Algorithm**:
```python
def group_units(units, config):
    # Group by duration thresholds
    # Detect pauses
    # Track source_units
    return syllables
```

---

### 3.2 Duration Calculation (COMPLETED)
- [x] Implement syllable duration
- [x] Add tied/continuous syllables
- [x] Calculate line durations
- [x] Add duration normalization

---

### 3.3 Stress Estimation (COMPLETED)
- [x] Implement energy-based detection
- [x] Add duration-based weighting
- [x] Implement stress pattern extraction
- [x] Add confidence scoring

**Heuristic**:
```python
stress_score = (energy_percentile * 0.6) + (duration_percentile * 0.4)
stress = 1 if stress_score > threshold else 0
```

---

### 3.4 Vowel Class Estimation (COMPLETED)
- [x] Research formant-based classification
- [x] Implement vowel openness detection
- [x] Add confidence scoring
- [x] Handle consonant-only units

**Classes**:
- open (low F1)
- mid (mid F1)
- closed (high F1)
- neutral (schwa/consonant)

---

### 3.5 Line Segmentation (COMPLETED)
- [x] Implement pause-based detection
- [x] Add configurable threshold
- [x] Handle breath noises
- [x] Add line confidence

---

### 3.6 VMAL Assembler (COMPLETED)
- [x] Integrate all components
- [x] Implement VocalTake assembly
- [x] Add VMAL validation
- [x] Implement serialization

**Files Created**:
```
backend/app/vmal/
├── __init__.py
├── models.py
├── grouper.py
├── duration.py
├── stress.py
├── vowel.py
├── lines.py
└── assembler.py
```

**Functions Implemented**:
- `ProtoSyllable`, `SyllableWithStress`, `VocalSyllable`, `VocalLine`, `VocalTake`: Data models
- `VMALConfig`: Configuration with parameters for all components
- `UnitGrouper.group_units()`: Group units based on duration, gaps, energy drops
- `DurationNormalizer`: Normalize durations, mark tied syllables, merge short syllables
- `StressEstimator.estimate_stress()`: Energy + duration weighted stress detection (60/40)
- `VowelClassifier.classify_vowels()`: F1 formant-based vowel classification (open/mid/closed/neutral)
- `LineSegmenter.segment_lines()`: Pause-based line segmentation with confidence scoring
- `VMALAssembler.assemble()`: Complete 7-step pipeline orchestration with statistics

---

## PHASE 4: Lyric Generation (Weeks 12-14)

### 4.1 Prompt Engineering
- [ ] Design prompt template
- [ ] Implement syllable count constraint
- [ ] Add stress pattern constraint
- [ ] Add vowel openness constraint
- [ ] Implement few-shot examples

**Files**:
```
backend/app/lyrics/
├── __init__.py
├── prompts.py
├── generator.py
├── validator.py
└── variants.py
```

---

### 4.2 LLM Integration
- [ ] Evaluate LLM options
- [ ] Implement LLM client
- [ ] Add retry logic
- [ ] Implement streaming
- [ ] Add cost tracking

**Options**:
- OpenAI GPT-4
- Anthropic Claude
- Local models

---

### 4.3 Constraint Validation
- [ ] Implement syllable validator
- [ ] Add stress pattern validator
- [ ] Implement vowel validator
- [ ] Add rejection/retry logic

---

### 4.4 Variant Generation
- [ ] Implement multiple variants
- [ ] Add temperature variation
- [ ] Implement variant ranking
- [ ] Add user feedback

---

## PHASE 5: Integration (Weeks 15-16)

### 5.1 Backend Integration
- [ ] Implement pipeline orchestrator
- [ ] Add job queue (Celery)
- [ ] Implement WebSocket
- [ ] Add processing status
- [ ] Implement result caching

**Files**:
```
backend/app/pipeline/
├── __init__.py
└── orchestrator.py
backend/app/worker.py
```

---

### 5.2 Frontend Integration
- [ ] Replace mock data with API
- [ ] Implement file upload
- [ ] Add status polling/WebSocket
- [ ] Implement lyrics display
- [ ] Add variant switching

---

### 5.3 Testing
- [ ] Unit tests for all modules
- [ ] Integration tests
- [ ] End-to-end tests
- [ ] Load testing

---

## PHASE 6: Polish & Deployment (Weeks 17-18)

### 6.1 Performance Optimization
- [ ] Optimize audio processing
- [ ] Add caching
- [ ] Implement model quantization
- [ ] Optimize database queries

---

### 6.2 Monitoring
- [ ] Set up Sentry
- [ ] Add Prometheus metrics
- [ ] Implement structured logging
- [ ] Add processing time tracking

---

### 6.3 Deployment
- [ ] Create production Docker images
- [ ] Configure CI/CD
- [ ] Set up staging environment
- [ ] Configure production environment

---

## Quick Reference

### Commands

```bash
# Start infrastructure
docker-compose up -d postgres redis minio

# Run backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Run frontend
cd frontend
npm run dev

# Run tests
pytest                    # Backend
npm test                 # Frontend

# Database migrations
alembic revision --autogenerate -m "message"
alembic upgrade head

# Format/lint
black app tests
ruff check app tests
npm run lint
```

### Environment Variables

```bash
# Required
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
MINIO_ENDPOINT=...
MINIO_ACCESS_KEY=...
MINIO_SECRET_KEY=...
OPENAI_API_KEY=sk-...

# Optional
ENVIRONMENT=development
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=50
```

### API Endpoints

```
POST   /api/v1/upload              # Upload audio
GET    /api/v1/takes/{id}          # Get status
GET    /api/v1/takes/{id}/vmal     # Get VMAL
GET    /api/v1/takes/{id}/lyrics   # Get lyrics
WS     /ws/takes/{id}              # Real-time updates
```

---

## Success Criteria

### Technical
- [ ] Audio processing < 30s for 3min file
- [ ] API response < 200ms (non-processing)
- [ ] 99% uptime
- [ ] Support MP3, WAV, M4A

### Quality
- [ ] Syllable accuracy > 95%
- [ ] Stress pattern match > 80%
- [ ] User satisfaction > 4/5

---

## Next Actions (This Week)

1. [ ] Set up backend project structure
2. [ ] Create database models
3. [ ] Implement file upload endpoint
4. [ ] Research speech-to-units models
5. [ ] Write VMAL data structures

---

## Resources

- **Paper**: 2601.10547 (Speech-to-Units)
- **Models**: HuBERT, Fairseq
- **Libraries**: librosa, torchaudio, SQLAlchemy 2.0, FastAPI
- **Docs**: See `/docs/` directory
