"""
Vocal Units Extraction Models
Configuration and result models for speech-to-units extraction
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ModelType(str, Enum):
    """Available unit extraction models."""
    WAVLM_BASE = "microsoft/wavlm-base"
    WAVLM_BASE_PLUS = "microsoft/wavlm-base-plus"
    WAVLM_LARGE = "microsoft/wavlm-large"


class DeviceType(str, Enum):
    """Device options for model execution."""
    AUTO = "auto"  # CUDA if available, else CPU
    CPU = "cpu"
    CUDA = "cuda"


class UnitConfig(BaseModel):
    """Configuration for unit extraction."""
    
    model_type: ModelType = Field(
        default=ModelType.WAVLM_BASE,
        description="WavLM model to use"
    )
    
    device: DeviceType = Field(
        default=DeviceType.AUTO,
        description="Device to run model on"
    )
    
    sample_rate: int = Field(
        default=16000,
        description="Audio sample rate (should match WavLM input)"
    )
    
    chunk_length_s: float = Field(
        default=30.0,
        description="Length of audio chunks in seconds"
    )
    
    stride: float = Field(
        default=0.05,
        description="Stride in seconds between unit frames"
    )
    
    min_confidence: float = Field(
        default=0.1,
        description="Minimum confidence threshold for units (0.0 to 1.0)"
    )
    
    use_gpu: bool = Field(
        default=True,
        description="Enable GPU acceleration if available"
    )
    
    batch_size: int = Field(
        default=1,
        description="Batch size for processing"
    )


class UnitFrame(BaseModel):
    """Single unit frame with timing and confidence."""
    
    unit_id: int = Field(description="Unit index in sequence")
    
    t0_ms: int = Field(description="Start time in milliseconds")
    
    t1_ms: int = Field(description="End time in milliseconds")
    
    duration_ms: int = Field(description="Duration in milliseconds")
    
    confidence: float = Field(
        description="Confidence score (0.0 to 1.0)",
        ge=0.0,
        le=1.0,
    )
    
    frame_index: int = Field(description="Frame index in output")
    
    embedding: Optional[List[float]] = Field(
        default=None,
        description="Optional embedding vector (future use)"
    )


class UnitSequence(BaseModel):
    """Sequence of units extracted from audio."""
    
    units: List[UnitFrame] = Field(description="List of unit frames")
    
    num_units: int = Field(description="Total number of units")
    
    total_duration_ms: int = Field(description="Total duration in milliseconds")
    
    avg_confidence: float = Field(description="Average confidence score")
    
    model_used: str = Field(description="Model used for extraction")
    
    audio_path: str = Field(description="Path to source audio")
    
    sample_rate: int = Field(description="Sample rate of source audio")
    
    processing_time_seconds: float = Field(
        description="Time taken for extraction in seconds"
    )


class ExtractionResult(BaseModel):
    """Result of unit extraction operation."""
    
    success: bool = Field(description="Whether extraction succeeded")
    
    sequence: Optional[UnitSequence] = Field(
        default=None,
        description="Extracted unit sequence (if successful)"
    )
    
    error: Optional[str] = Field(
        default=None,
        description="Error message (if failed)"
    )
    
    processing_time_seconds: float = Field(
        description="Total processing time in seconds"
    )
    
    device_used: str = Field(description="Device used (cuda/cpu)")
    
    model_loaded: bool = Field(description="Whether model loaded successfully")