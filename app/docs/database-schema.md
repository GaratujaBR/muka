# Vocalytics Database Schema

## Overview

PostgreSQL database with SQLAlchemy 2.0 ORM.

---

## Entity Relationship Diagram

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   vocal_takes   │────<│  vocal_lines    │────<│ vocal_syllables │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │
         │
         v
┌─────────────────┐
│ lyric_variants  │
└─────────────────┘
```

---

## Tables

### 1. vocal_takes

Main table for uploaded vocal recordings.

```sql
CREATE TABLE vocal_takes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Metadata
    title VARCHAR(255),
    original_filename VARCHAR(500) NOT NULL,
    audio_ref VARCHAR(500) NOT NULL,  -- Path to stored file
    
    -- Audio properties
    duration_seconds FLOAT,
    sample_rate INTEGER DEFAULT 16000,
    channels INTEGER DEFAULT 1,
    
    -- Processing status
    status VARCHAR(50) NOT NULL DEFAULT 'uploaded',
    progress_percent INTEGER DEFAULT 0,
    current_step VARCHAR(100),
    
    -- Optional musical info
    tempo_bpm FLOAT,
    key_guess VARCHAR(10),
    
    -- VMAL output (stored as JSON for flexibility)
    vmal_output JSONB,
    
    -- Error handling
    error_message TEXT,
    error_code VARCHAR(100),
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Indexes
CREATE INDEX idx_vocal_takes_status ON vocal_takes(status);
CREATE INDEX idx_vocal_takes_created_at ON vocal_takes(created_at DESC);
CREATE INDEX idx_vocal_takes_deleted_at ON vocal_takes(deleted_at) WHERE deleted_at IS NULL;
```

**SQLAlchemy Model**:
```python
class VocalTake(Base):
    __tablename__ = "vocal_takes"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    
    title: Mapped[Optional[str]] = mapped_column(String(255))
    original_filename: Mapped[str] = mapped_column(String(500))
    audio_ref: Mapped[str] = mapped_column(String(500))
    
    duration_seconds: Mapped[Optional[float]]
    sample_rate: Mapped[int] = mapped_column(default=16000)
    channels: Mapped[int] = mapped_column(default=1)
    
    status: Mapped[str] = mapped_column(String(50), default="uploaded")
    progress_percent: Mapped[int] = mapped_column(default=0)
    current_step: Mapped[Optional[str]] = mapped_column(String(100))
    
    tempo_bpm: Mapped[Optional[float]]
    key_guess: Mapped[Optional[str]] = mapped_column(String(10))
    
    vmal_output: Mapped[Optional[dict]] = mapped_column(JSONB)
    
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    error_code: Mapped[Optional[str]] = mapped_column(String(100))
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Relationships
    lines: Mapped[List["VocalLine"]] = relationship(back_populates="take")
    lyric_variants: Mapped[List["LyricVariant"]] = relationship(back_populates="take")
```

---

### 2. vocal_lines

Lines (phrases) within a vocal take.

```sql
CREATE TABLE vocal_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    take_id UUID NOT NULL REFERENCES vocal_takes(id) ON DELETE CASCADE,
    
    -- Timing
    line_number INTEGER NOT NULL,  -- Order within take
    t0_ms BIGINT NOT NULL,         -- Start time in milliseconds
    t1_ms BIGINT NOT NULL,         -- End time in milliseconds
    duration_ms BIGINT NOT NULL,
    
    -- Quality
    confidence FLOAT NOT NULL DEFAULT 1.0,
    
    -- Pause info (gap to next line)
    pause_to_next_ms BIGINT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_vocal_lines_take_id ON vocal_lines(take_id);
CREATE INDEX idx_vocal_lines_line_number ON vocal_lines(take_id, line_number);
```

**SQLAlchemy Model**:
```python
class VocalLine(Base):
    __tablename__ = "vocal_lines"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    take_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vocal_takes.id"))
    
    line_number: Mapped[int]
    t0_ms: Mapped[int]
    t1_ms: Mapped[int]
    duration_ms: Mapped[int]
    
    confidence: Mapped[float] = mapped_column(default=1.0)
    pause_to_next_ms: Mapped[Optional[int]]
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    
    # Relationships
    take: Mapped["VocalTake"] = relationship(back_populates="lines")
    syllables: Mapped[List["VocalSyllable"]] = relationship(back_populates="line")
```

---

### 3. vocal_syllables

Syllables within a vocal line.

```sql
CREATE TABLE vocal_syllables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    line_id UUID NOT NULL REFERENCES vocal_lines(id) ON DELETE CASCADE,
    
    -- Timing
    syllable_number INTEGER NOT NULL,  -- Order within line
    t0_ms BIGINT NOT NULL,
    t1_ms BIGINT NOT NULL,
    duration_ms BIGINT NOT NULL,
    
    -- Stress (musical, not grammatical)
    stress INTEGER NOT NULL CHECK (stress IN (0, 1)),
    
    -- Energy level (0.0 - 1.0)
    energy FLOAT NOT NULL CHECK (energy >= 0.0 AND energy <= 1.0),
    
    -- Vowel classification
    vowel_class VARCHAR(20) NOT NULL CHECK (
        vowel_class IN ('open', 'mid', 'closed', 'neutral')
    ),
    
    -- Continuity (tied to next syllable)
    continuity BOOLEAN DEFAULT FALSE,
    
    -- Source units (for traceability)
    source_units JSONB,  -- Array of unit IDs
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_vocal_syllables_line_id ON vocal_syllables(line_id);
CREATE INDEX idx_vocal_syllables_syllable_number ON vocal_syllables(line_id, syllable_number);
```

**SQLAlchemy Model**:
```python
class VocalSyllable(Base):
    __tablename__ = "vocal_syllables"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    line_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vocal_lines.id"))
    
    syllable_number: Mapped[int]
    t0_ms: Mapped[int]
    t1_ms: Mapped[int]
    duration_ms: Mapped[int]
    
    stress: Mapped[int] = mapped_column(Integer)
    energy: Mapped[float]
    vowel_class: Mapped[str] = mapped_column(String(20))
    continuity: Mapped[bool] = mapped_column(default=False)
    source_units: Mapped[Optional[list]] = mapped_column(JSONB)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    
    # Relationships
    line: Mapped["VocalLine"] = relationship(back_populates="syllables")
```

---

### 4. lyric_variants

Generated lyric variants for a take.

```sql
CREATE TABLE lyric_variants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    take_id UUID NOT NULL REFERENCES vocal_takes(id) ON DELETE CASCADE,
    
    -- Variant info
    variant_id VARCHAR(10) NOT NULL,  -- A, B, C, etc.
    selected BOOLEAN DEFAULT FALSE,
    
    -- Generation info
    llm_model VARCHAR(100) NOT NULL,
    temperature FLOAT NOT NULL,
    
    -- Lyrics (stored as JSON array of lines)
    lyrics JSONB NOT NULL,
    full_text TEXT NOT NULL,
    
    -- Metadata
    theme VARCHAR(100),
    style VARCHAR(100),
    
    -- Constraint validation results
    validation_results JSONB,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_lyric_variants_take_id ON lyric_variants(take_id);
CREATE INDEX idx_lyric_variants_selected ON lyric_variants(take_id, selected);
CREATE UNIQUE INDEX idx_lyric_variants_take_variant 
    ON lyric_variants(take_id, variant_id);
```

**SQLAlchemy Model**:
```python
class LyricVariant(Base):
    __tablename__ = "lyric_variants"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    take_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vocal_takes.id"))
    
    variant_id: Mapped[str] = mapped_column(String(10))  # A, B, C
    selected: Mapped[bool] = mapped_column(default=False)
    
    llm_model: Mapped[str] = mapped_column(String(100))
    temperature: Mapped[float]
    
    lyrics: Mapped[list] = mapped_column(JSONB)
    full_text: Mapped[str] = mapped_column(Text)
    
    theme: Mapped[Optional[str]] = mapped_column(String(100))
    style: Mapped[Optional[str]] = mapped_column(String(100))
    
    validation_results: Mapped[Optional[dict]] = mapped_column(JSONB)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    
    # Relationships
    take: Mapped["VocalTake"] = relationship(back_populates="lyric_variants")
    
    __table_args__ = (
        UniqueConstraint("take_id", "variant_id"),
    )
```

---

### 5. processing_jobs (Optional - for job queue)

Track async processing jobs.

```sql
CREATE TABLE processing_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    take_id UUID NOT NULL REFERENCES vocal_takes(id) ON DELETE CASCADE,
    
    job_type VARCHAR(50) NOT NULL,  -- 'full_pipeline', 'regenerate_lyrics'
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    
    -- Celery/RQ tracking
    celery_task_id VARCHAR(255),
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Error info
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_processing_jobs_take_id ON processing_jobs(take_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);
```

---

## JSON Schemas

### VMAL Output (vocal_takes.vmal_output)

```json
{
  "version": "0.1",
  "lines": [
    {
      "line_id": "line-uuid",
      "line_number": 1,
      "t0_ms": 0,
      "t1_ms": 3450,
      "duration_ms": 3450,
      "confidence": 0.92,
      "syllables": [
        {
          "syllable_id": "syl-uuid",
          "syllable_number": 1,
          "t0_ms": 0,
          "t1_ms": 420,
          "duration_ms": 420,
          "stress": 0,
          "energy": 0.34,
          "vowel_class": "open",
          "continuity": false,
          "source_units": ["unit-001", "unit-002"]
        }
      ]
    }
  ],
  "statistics": {
    "total_lines": 12,
    "total_syllables": 87,
    "avg_line_duration_ms": 3200,
    "stress_pattern": [0, 1, 0, 1, ...]
  }
}
```

### Lyrics (lyric_variants.lyrics)

```json
[
  {
    "line_number": 1,
    "text": "Silver lanes under streetlit rain",
    "syllable_count": 7,
    "stress_pattern": [0, 1, 0, 1, 0, 1, 0],
    "vowel_pattern": ["open", "mid", "open", "closed", "mid", "open", "closed"],
    "confidence": 0.88
  }
]
```

### Validation Results (lyric_variants.validation_results)

```json
{
  "syllable_count_match": true,
  "stress_pattern_match": 0.85,
  "vowel_pattern_match": 0.72,
  "overall_score": 0.82,
  "issues": []
}
```

---

## Migrations

Use Alembic for migrations:

```bash
# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "create initial tables"

# Run migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## Query Examples

### Get take with all related data

```python
stmt = (
    select(VocalTake)
    .options(
        joinedload(VocalTake.lines)
        .joinedload(VocalLine.syllables),
        joinedload(VocalTake.lyric_variants)
    )
    .where(VocalTake.id == take_id)
)
result = await session.execute(stmt)
take = result.scalar_one()
```

### Get syllable pattern for lyric generation

```python
stmt = (
    select(VocalSyllable)
    .join(VocalLine)
    .where(VocalLine.take_id == take_id)
    .order_by(VocalLine.line_number, VocalSyllable.syllable_number)
)
```

---

## Backup Strategy

1. **Daily full backup** at 2 AM UTC
2. **Point-in-time recovery** enabled
3. **Retention**: 30 days
4. **Test restore** monthly
