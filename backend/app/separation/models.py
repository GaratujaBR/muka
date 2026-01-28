"""
Vocal Separation Models and Configuration
"""

from enum import Enum
from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field


class SeparationModel(str, Enum):
    """Available separation models."""
    SPLEETER = "spleeter"
    DEMUCS = "demucs"


class SeparationConfig(BaseModel):
    """Configuration for vocal separation."""
    
    model: SeparationModel = Field(
        default=SeparationModel.SPLEETER,
        description="Primary separation model to use"
    )
    
    fallback_model: Optional[SeparationModel] = Field(
        default=SeparationModel.DEMUCS,
        description="Fallback model if primary fails"
    )
    
    use_fallback: bool = Field(
        default=True,
        description="Enable automatic fallback to secondary model"
    )
    
    num_stems: int = Field(
        default=2,
        description="Number of stems to separate (2: vocals+accompaniment, 4: vocals+drums+bass+other)"
    )
    
    output_format: str = Field(
        default="wav",
        description="Output audio format"
    )
    
    sample_rate: int = Field(
        default=44100,
        description="Output sample rate"
    )
    
    output_dir: str = Field(
        default="./separated",
        description="Directory to save separated tracks"
    )


class SeparationResult(BaseModel):
    """Result of vocal separation operation."""
    
    success: bool
    model_used: SeparationModel
    vocal_path: Optional[str] = None
    instrumental_path: Optional[str] = None
    error: Optional[str] = None
    processing_time_seconds: float
    quality_metrics: Optional[dict] = None
    
    class Config:
        json_encoders = {
            SeparationModel: lambda v: v.value
        }