# Vocalytics Platform

> Turn voice into words.

A vocal-first system that transforms improvised vocalizations (glossolalia) into singable lyrics by analyzing rhythm, stress, and energy patterns.

---

## What This Is

**Vocalytics** is a vocal-first composition assistant that:

1. **Captures** any vocal input — words, mumbles, or melody
2. **Analyzes** timing, stress, and energy patterns using the Vocal Musical Abstraction Layer (VMAL)
3. **Generates** lyrics that fit the original vocal structure exactly

Unlike speech recognition, we preserve the voice's natural rhythm and feel. The words adapt to the voice, never the opposite.

---

## Architecture

```
Raw Audio
    ↓
[Audio Ingest] → Load, normalize, segment
    ↓
[Vocal Separation] → Isolate vocals (optional)
    ↓
[Speech-to-Units] → Discrete unit extraction
    ↓
[VMAL Engine] → Syllables, stress, vowel class
    ↓
[Lyric Generator] → LLM with strict constraints
    ↓
Lyrics (3 variants)
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [PLATFORM_ROADMAP.md](PLATFORM_ROADMAP.md) | Complete development roadmap |
| [TASKS_MASTER.md](TASKS_MASTER.md) | Master task list with status |
| [docs/api-contract.md](docs/api-contract.md) | API specification |
| [docs/database-schema.md](docs/database-schema.md) | Database design |
| [docs/vmal-algorithms.md](docs/vmal-algorithms.md) | VMAL algorithm details |
| [docs/llm-prompts.md](docs/llm-prompts.md) | LLM prompt templates |
| [docs/deployment.md](docs/deployment.md) | Production deployment |
| [docs/development.md](docs/development.md) | Local development guide |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### Run Locally

```bash
# 1. Clone repository
git clone https://github.com/vocalytics/platform.git
cd platform

# 2. Start infrastructure
docker-compose up -d postgres redis minio

# 3. Setup backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head

# 4. Run backend
uvicorn app.main:app --reload

# 5. Setup frontend (new terminal)
cd ../frontend
npm install
npm run dev

# 6. Open http://localhost:5173
```

---

## Project Structure

```
vocalytics/
├── backend/              # FastAPI application
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Models & database
│   │   ├── ingest/       # Audio ingestion
│   │   ├── vocal_units/  # Speech-to-units
│   │   ├── vmal/         # VMAL engine
│   │   ├── lyrics/       # Lyric generation
│   │   └── pipeline/     # Processing pipeline
│   ├── tests/
│   └── alembic/          # Database migrations
├── frontend/             # React application
│   └── src/
├── docs/                 # Documentation
└── docker-compose.yml
```

---

## Core Concepts

### Voice Before Language
The improvised voice defines structure. Language must adapt to the voice.

### Glossolalia Is Valid Input
Non-lexical vocalizations are treated as meaningful musical material, not noise.

### The LLM Is a Translator
The language model translates vocal structure into text. It must not invent rhythm, meter, or stress.

### Abstraction Over Precision
We prefer coarse but musical abstractions (syllables, stress, duration) over precise but musically irrelevant detail (exact IPA, phonemes).

---

## VMAL Specification

The Vocal Musical Abstraction Layer provides a minimal, language-agnostic, singable representation of improvised vocal input.

### Core Entities

**VocalTake**
- `take_id`: UUID
- `audio_ref`: Path to audio file
- `tempo_bpm`: Optional tempo guess
- `key_guess`: Optional key guess
- `lines`: List of VocalLine

**VocalLine**
- `line_id`: UUID
- `t0`, `t1`: Start/end timestamps (ms)
- `duration_ms`: Total duration
- `confidence`: Quality score (0-1)
- `syllables`: List of VocalSyllable

**VocalSyllable**
- `t0`, `t1`: Start/end timestamps (ms)
- `duration_ms`: Duration
- `stress`: 0 (unstressed) or 1 (stressed)
- `energy`: Energy level (0-1)
- `vowel_class`: open | mid | closed | neutral
- `continuity`: Tied to next syllable
- `source_units`: Reference to original units

---

## API Overview

```
POST   /api/v1/upload              # Upload audio file
GET    /api/v1/takes/{id}          # Get processing status
GET    /api/v1/takes/{id}/vmal     # Get VMAL output
GET    /api/v1/takes/{id}/lyrics   # Get generated lyrics
POST   /api/v1/takes/{id}/lyrics/select     # Select variant
POST   /api/v1/takes/{id}/lyrics/regenerate # Regenerate lyrics
WS     /ws/takes/{id}              # Real-time updates
```

See [docs/api-contract.md](docs/api-contract.md) for full specification.

---

## Development Phases

| Phase | Duration | Focus |
|-------|----------|-------|
| 1 | 2-3 weeks | Backend API, DB, file storage |
| 2 | 3-4 weeks | Audio ingest, speech-to-units |
| 3 | 3-4 weeks | VMAL engine (core innovation) |
| 4 | 2-3 weeks | LLM integration, lyric generation |
| 5 | 2 weeks | Frontend-backend integration |
| 6 | 1-2 weeks | Testing, optimization, deployment |

**Total**: 13-18 weeks

See [PLATFORM_ROADMAP.md](PLATFORM_ROADMAP.md) for detailed breakdown.

---

## Technology Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL 15 + SQLAlchemy 2.0
- **Queue**: Celery + Redis
- **Storage**: MinIO (S3-compatible)
- **Audio**: librosa, torchaudio
- **ML**: PyTorch, Transformers
- **LLM**: OpenAI GPT-4 (configurable)

### Frontend
- **Framework**: React 18 + TypeScript
- **Build**: Vite
- **Styling**: Tailwind CSS
- **Animation**: GSAP
- **UI Components**: shadcn/ui

### Infrastructure
- **Container**: Docker
- **Orchestration**: Docker Compose / Kubernetes
- **Monitoring**: Prometheus + Grafana
- **Logging**: Structured JSON

---

## Key Algorithms

### Unit-to-Syllable Grouping
Groups discrete speech units into syllable-like segments based on:
- Duration thresholds
- Energy drops (pauses)
- Unit transition patterns

### Stress Estimation
Estimates musical stress (not grammatical) based on:
- Energy level (60% weight)
- Duration (40% weight)

### Vowel Classification
Classifies vowel openness using formant frequencies:
- **Open**: Low F1 (e.g., /a/, /æ/)
- **Mid**: Mid F1 (e.g., /e/, /o/)
- **Closed**: High F1 (e.g., /i/, /u/)
- **Neutral**: Schwa-like or consonant-only

See [docs/vmal-algorithms.md](docs/vmal-algorithms.md) for full details.

---

## Environment Variables

### Required
```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/vocalytics
REDIS_URL=redis://localhost:6379/0
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
OPENAI_API_KEY=sk-...
```

### Optional
```bash
ENVIRONMENT=development
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=50
MAX_AUDIO_DURATION_MIN=10
```

---

## Testing

```bash
# Backend tests
pytest
cd backend && pytest --cov=app

# Frontend tests
cd frontend && npm test

# Manual test
python scripts/test_upload.py tests/fixtures/sample.wav
```

---

## Deployment

### Docker Compose (Single Server)
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Kubernetes
```bash
kubectl apply -f k8s/
```

See [docs/deployment.md](docs/deployment.md) for full guide.

---

## Contributing

1. Create branch: `git checkout -b feature/my-feature`
2. Make changes with tests
3. Run checks: `make lint && make test`
4. Commit: `git commit -m "feat: add my feature"`
5. Push and open PR

See [docs/development.md](docs/development.md) for detailed guide.

---

## Resources

### Papers
- [HuBERT: Self-Supervised Speech Representation Learning](https://arxiv.org/abs/2106.07447)
- [Speech-to-Units for Unsupervised Speech Recognition](https://arxiv.org/abs/2107.05604)

### Documentation
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [librosa](https://librosa.org/doc/latest/)

---

## License

MIT License - See [LICENSE](LICENSE)

---

## Acknowledgments

This project is built on the principle that **the human voice is correct and the model is wrong**. We preserve the artist's intent above all else.

---

## Contact

- Website: [vocalytics.io](https://vocalytics.io)
- Email: hello@vocalytics.io
- Twitter: [@vocalytics](https://twitter.com/vocalytics)
