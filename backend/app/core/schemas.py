"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.core.models import ProcessingStatus, VowelClass


# ============ VMAL Schemas ============

class VMALSyllable(BaseModel):
    """VMAL data for a single syllable."""
    syllable_number: int
    t0_ms: int
    t1_ms: int
    duration_ms: int
    stress: int = Field(..., ge=0, le=1)
    energy: float = Field(..., ge=0, le=1)
    vowel_class: VowelClass
    source_units: Optional[list] = None


class VMALLine(BaseModel):
    """VMAL data for a vocal line."""
    line_number: int
    t0_ms: int
    t1_ms: int
    duration_ms: int
    confidence: float = Field(..., ge=0, le=1)
    syllables: List[VMALSyllable]


class VMALOutput(BaseModel):
    """Complete VMAL output for a vocal take."""
    version: str = "1.0"
    total_duration_ms: int
    total_syllables: int
    total_lines: int
    lines: List[VMALLine]


# ============ Lyric Schemas ============

class LyricLine(BaseModel):
    """A single line of lyrics."""
    line_number: int
    text: str
    syllable_count: int


class LyricVariantCreate(BaseModel):
    """Schema for creating a lyric variant."""
    theme: Optional[str] = None
    style: Optional[str] = None


class LyricVariantResponse(BaseModel):
    """Response schema for a lyric variant."""
    id: UUID
    variant_id: str
    selected: bool
    llm_model: str
    lyrics: Optional[List[LyricLine]] = None
    full_text: Optional[str] = None
    created_at: datetime


# ============ Take Schemas ============

class TakeCreate(BaseModel):
    """Schema for creating a new vocal take."""
    title: str = Field(..., min_length=1, max_length=255)


class TakeUploadResponse(BaseModel):
    """Response after successful file upload."""
    id: UUID
    title: str
    audio_filename: str
    duration_seconds: float
    status: ProcessingStatus
    upload_url: str


class TakeStatusResponse(BaseModel):
    """Response for take status check."""
    id: UUID
    title: str
    status: ProcessingStatus
    status_message: Optional[str] = None
    progress_percent: int
    duration_seconds: float
    created_at: datetime
    completed_at: Optional[datetime] = None


class TakeResponse(BaseModel):
    """Full response for a vocal take."""
    id: UUID
    title: str
    audio_ref: str
    duration_seconds: float
    status: ProcessingStatus
    progress_percent: int
    vmal_output: Optional[VMALOutput] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TakeListResponse(BaseModel):
    """Response for listing vocal takes."""
    takes: List[TakeStatusResponse]
    total: int


# ============ Health Schemas ============

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    app: str
    version: str
    environment: str


# ============ Error Schemas ============

class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str
    error_code: Optional[str] = None


class ValidationErrorResponse(BaseModel):
    """Validation error response."""
    detail: List[dict]
