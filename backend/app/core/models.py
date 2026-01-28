"""SQLAlchemy models for Vocalytics."""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ProcessingStatus(str, PyEnum):
    """Status of vocal take processing."""
    PENDING = "pending"
    UPLOADING = "uploading"
    INGESTING = "ingesting"
    SEPARATING = "separating"
    EXTRACTING_UNITS = "extracting_units"
    GROUPING = "grouping"
    ESTIMATING_STRESS = "estimating_stress"
    ESTIMATING_VOWELS = "estimating_vowels"
    SEGMENTING_LINES = "segmenting_lines"
    ASSEMBLING = "assembling"
    GENERATING_LYRICS = "generating_lyrics"
    COMPLETED = "completed"
    FAILED = "failed"


class VowelClass(str, PyEnum):
    """Vowel openness classification."""
    OPEN = "open"      # Low F1: /a/, /æ/
    MID = "mid"        # Mid F1: /e/, /o/
    CLOSED = "closed"  # High F1: /i/, /u/
    NEUTRAL = "neutral"  # Schwa-like or consonant


class VocalTake(Base):
    """Main entity representing an uploaded vocal take."""
    
    __tablename__ = "vocal_takes"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    audio_filename: Mapped[str] = mapped_column(String(512), nullable=False)
    audio_ref: Mapped[str] = mapped_column(String(512), nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Processing status
    status: Mapped[ProcessingStatus] = mapped_column(
        Enum(ProcessingStatus), 
        default=ProcessingStatus.PENDING,
        nullable=False
    )
    status_message: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0)
    
    # VMAL output (JSON)
    vmal_output: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    lines: Mapped[List["VocalLine"]] = relationship(
        "VocalLine", 
        back_populates="take", 
        cascade="all, delete-orphan",
        order_by="VocalLine.line_number"
    )
    lyric_variants: Mapped[List["LyricVariant"]] = relationship(
        "LyricVariant", 
        back_populates="take",
        cascade="all, delete-orphan"
    )


class VocalLine(Base):
    """A line/phrase within a vocal take."""
    
    __tablename__ = "vocal_lines"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    take_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("vocal_takes.id", ondelete="CASCADE"),
        nullable=False
    )
    
    line_number: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Timing in milliseconds
    t0_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    t1_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Confidence score (0-1)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    
    # Relationships
    take: Mapped["VocalTake"] = relationship("VocalTake", back_populates="lines")
    syllables: Mapped[List["VocalSyllable"]] = relationship(
        "VocalSyllable",
        back_populates="line",
        cascade="all, delete-orphan",
        order_by="VocalSyllable.syllable_number"
    )


class VocalSyllable(Base):
    """A syllable within a vocal line."""
    
    __tablename__ = "vocal_syllables"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    line_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("vocal_lines.id", ondelete="CASCADE"),
        nullable=False
    )
    
    syllable_number: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Timing in milliseconds
    t0_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    t1_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # VMAL features
    stress: Mapped[int] = mapped_column(Integer, default=0)  # 0 or 1
    energy: Mapped[float] = mapped_column(Float, default=0.0)
    vowel_class: Mapped[VowelClass] = mapped_column(
        Enum(VowelClass), 
        default=VowelClass.NEUTRAL
    )
    
    # Reference to source units from speech-to-units model
    source_units: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    
    # Relationships
    line: Mapped["VocalLine"] = relationship("VocalLine", back_populates="syllables")


class LyricVariant(Base):
    """A lyric variant generated by the LLM."""
    
    __tablename__ = "lyric_variants"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    take_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("vocal_takes.id", ondelete="CASCADE"),
        nullable=False
    )
    
    variant_id: Mapped[str] = mapped_column(String(10), nullable=False)  # A, B, C, etc.
    selected: Mapped[bool] = mapped_column(default=False)
    
    # LLM metadata
    llm_model: Mapped[str] = mapped_column(String(100), nullable=False)
    llm_prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    llm_completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    
    # Lyrics structure (JSON)
    lyrics: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    
    # Full text representation
    full_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    take: Mapped["VocalTake"] = relationship("VocalTake", back_populates="lyric_variants")
