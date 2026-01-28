# Development Guide

## Quick Start

Get the full platform running locally in 5 minutes.

```bash
# 1. Clone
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
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI entry point
│   │   ├── config.py          # Settings & configuration
│   │   ├── dependencies.py    # FastAPI dependencies
│   │   ├── api/               # API routes
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── takes.py
│   │   │       ├── upload.py
│   │   │       └── lyrics.py
│   │   ├── core/              # Core models & database
│   │   │   ├── __init__.py
│   │   │   ├── models.py      # SQLAlchemy models
│   │   │   ├── schemas.py     # Pydantic schemas
│   │   │   └── database.py    # Database connection
│   │   ├── ingest/            # Audio ingestion
│   │   │   ├── __init__.py
│   │   │   ├── loader.py
│   │   │   ├── normalizer.py
│   │   │   └── segmenter.py
│   │   ├── vocal_units/       # Speech-to-units
│   │   │   ├── __init__.py
│   │   │   ├── extractor.py
│   │   │   └── models.py
│   │   ├── vmal/              # VMAL engine
│   │   │   ├── __init__.py
│   │   │   ├── grouper.py
│   │   │   ├── duration.py
│   │   │   ├── stress.py
│   │   │   ├── vowel.py
│   │   │   ├── lines.py
│   │   │   └── assembler.py
│   │   ├── lyrics/            # Lyric generation
│   │   │   ├── __init__.py
│   │   │   ├── prompts.py
│   │   │   ├── generator.py
│   │   │   ├── validator.py
│   │   │   └── variants.py
│   │   └── pipeline/          # Processing pipeline
│   │       ├── __init__.py
│   │       └── orchestrator.py
│   ├── tests/                 # Test suite
│   │   ├── __init__.py
│   │   ├── test_ingest.py
│   │   ├── test_vmal.py
│   │   ├── test_lyrics.py
│   │   └── conftest.py
│   ├── alembic/               # Database migrations
│   ├── Dockerfile
│   ├── Dockerfile.prod
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── pytest.ini
├── frontend/                   # React application
│   ├── src/
│   │   ├── api/               # API client
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom hooks
│   │   ├── store/             # State management
│   │   ├── sections/          # Page sections
│   │   └── utils/             # Utilities
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
├── docs/                       # Documentation
├── docker-compose.yml
├── docker-compose.prod.yml
└── README.md
```

---

## Backend Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_vmal.py

# Run specific test
pytest tests/test_vmal.py::test_stress_estimation

# Run with verbose output
pytest -v

# Run in watch mode
ptw
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "add user table"

# Run migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View current version
alembic current

# View history
alembic history
```

### Code Style

```bash
# Format with black
black app tests

# Lint with ruff
ruff check app tests

# Type check with mypy
mypy app

# Run all checks
make lint
```

### Adding a New API Endpoint

1. **Create route file** (`app/api/v1/new_feature.py`):

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.schemas import NewFeatureCreate, NewFeatureResponse

router = APIRouter()

@router.post("/new-feature", response_model=NewFeatureResponse)
async def create_new_feature(
    data: NewFeatureCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new feature."""
    # Implementation
    return NewFeatureResponse(id="123", ...)
```

2. **Register in API** (`app/api/v1/__init__.py`):

```python
from fastapi import APIRouter
from . import new_feature

api_router = APIRouter()
api_router.include_router(
    new_feature.router,
    prefix="/new-feature",
    tags=["new-feature"]
)
```

3. **Add tests** (`tests/test_new_feature.py`):

```python
def test_create_new_feature(client):
    response = client.post("/api/v1/new-feature", json={"name": "test"})
    assert response.status_code == 200
    assert response.json()["id"] is not None
```

---

## Frontend Development

### Running Tests

```bash
# Run tests
npm test

# Run in watch mode
npm test -- --watch

# Run with coverage
npm test -- --coverage
```

### Code Style

```bash
# Lint
npm run lint

# Fix lint issues
npm run lint:fix

# Format
npm run format
```

### Adding a New Component

1. **Create component** (`src/components/NewComponent.tsx`):

```typescript
import { useState } from 'react';

interface NewComponentProps {
  title: string;
  onAction: () => void;
}

export function NewComponent({ title, onAction }: NewComponentProps) {
  const [count, setCount] = useState(0);

  return (
    <div className="p-4">
      <h2>{title}</h2>
      <button onClick={() => { setCount(c => c + 1); onAction(); }}>
        Count: {count}
      </button>
    </div>
  );
}
```

2. **Add story** (optional, `src/components/NewComponent.stories.tsx`):

```typescript
import type { Meta, StoryObj } from '@storybook/react';
import { NewComponent } from './NewComponent';

const meta: Meta<typeof NewComponent> = {
  component: NewComponent,
};

export default meta;
type Story = StoryObj<typeof NewComponent>;

export const Default: Story = {
  args: {
    title: 'Hello',
    onAction: () => console.log('clicked'),
  },
};
```

3. **Add test** (`src/components/NewComponent.test.tsx`):

```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { NewComponent } from './NewComponent';

test('increments count on click', () => {
  render(<NewComponent title="Test" onAction={() => {}} />);
  const button = screen.getByRole('button');
  fireEvent.click(button);
  expect(button).toHaveTextContent('Count: 1');
});
```

---

## Debugging

### Backend Debugging

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use ipdb for better experience
import ipdb; ipdb.set_trace()

# Or use built-in breakpoint()
breakpoint()
```

Run with debugger:
```bash
python -m pdb -m pytest tests/test_vmal.py
```

### Frontend Debugging

```typescript
// Add console logs
console.log('Debug:', value);

// Or use debugger statement
debugger;
```

Use React DevTools browser extension for component inspection.

---

## Environment Variables

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql://vocalytics:vocalytics@localhost:5432/vocalytics

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO/S3
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=vocalytics

# OpenAI
OPENAI_API_KEY=sk-...

# App
ENVIRONMENT=development
LOG_LEVEL=DEBUG
SECRET_KEY=your-secret-key-here

# Limits
MAX_FILE_SIZE_MB=50
MAX_AUDIO_DURATION_MIN=10
```

### Frontend (.env)

```bash
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
```

---

## Common Tasks

### Reset Database

```bash
# Drop and recreate
docker-compose exec postgres psql -U vocalytics -c "DROP DATABASE vocalytics;"
docker-compose exec postgres psql -U vocalytics -c "CREATE DATABASE vocalytics;"

# Run migrations
alembic upgrade head

# Or use make command
make reset-db
```

### Clear Redis Cache

```bash
docker-compose exec redis redis-cli FLUSHALL
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f worker
```

### Rebuild Containers

```bash
# Rebuild after Dockerfile changes
docker-compose up -d --build

# Force rebuild
docker-compose build --no-cache
```

---

## Testing with Real Audio

### Sample Audio Files

Place test audio files in `backend/tests/fixtures/`:

```
fixtures/
├── short_vocal.wav      # 5-10 seconds
├── medium_vocal.mp3     # 30-60 seconds
├── long_vocal.m4a       # 3-5 minutes
└── glossolalia.wav      # Non-lexical vocalization
```

### Manual Testing Script

```python
# test_manual.py
import requests
import time

API_URL = "http://localhost:8000/api/v1"

def test_upload():
    # Upload audio
    with open("tests/fixtures/short_vocal.wav", "rb") as f:
        response = requests.post(
            f"{API_URL}/upload",
            files={"file": ("test.wav", f, "audio/wav")},
            data={"title": "Test Vocal"}
        )
    
    take_id = response.json()["take_id"]
    print(f"Uploaded: {take_id}")
    
    # Poll for completion
    while True:
        status = requests.get(f"{API_URL}/takes/{take_id}").json()
        print(f"Status: {status['status']} ({status.get('progress_percent', 0)}%)")
        
        if status["status"] == "completed":
            break
        elif status["status"] == "failed":
            print("Processing failed!")
            return
        
        time.sleep(2)
    
    # Get results
    vmal = requests.get(f"{API_URL}/takes/{take_id}/vmal").json()
    print(f"Lines: {len(vmal['lines'])}")
    
    lyrics = requests.get(f"{API_URL}/takes/{take_id}/lyrics").json()
    for variant in lyrics["variants"]:
        print(f"\nVariant {variant['variant_id']}:")
        print(variant["full_text"])

if __name__ == "__main__":
    test_upload()
```

Run:
```bash
python test_manual.py
```

---

## Performance Profiling

### Backend Profiling

```python
# Profile a function
from cProfile import Profile
from pstats import Stats

profiler = Profile()
profiler.enable()

# Your code here
result = process_audio(audio_path)

profiler.disable()
stats = Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)
```

### Frontend Profiling

Use React DevTools Profiler tab to identify slow components.

---

## Contributing

### Pull Request Process

1. **Create branch**: `git checkout -b feature/my-feature`
2. **Make changes**: Write code + tests
3. **Run checks**: `make lint && make test`
4. **Commit**: `git commit -m "feat: add my feature"`
5. **Push**: `git push origin feature/my-feature`
6. **Open PR**: Fill out PR template

### Commit Message Format

```
type(scope): subject

body (optional)

footer (optional)
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (formatting)
- `refactor`: Code refactoring
- `test`: Tests
- `chore`: Build/process

Examples:
```
feat(vmal): add vowel classification
fix(api): handle upload timeout
 docs: update deployment guide
```

---

## Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [React Docs](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)

### Papers
- [HuBERT](https://arxiv.org/abs/2106.07447)
- [Speech-to-Units](https://arxiv.org/abs/2107.05604)

### Tools
- [DB Diagram](https://dbdiagram.io/) - For database diagrams
- [Excalidraw](https://excalidraw.com/) - For architecture diagrams
