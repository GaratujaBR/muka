"""
Vocal Units Extractor
Main implementation using WavLM via HuggingFace
"""

import logging
import time
from pathlib import Path
from typing import Optional, List

import numpy as np
import torch

from .models import (
    UnitConfig,
    UnitFrame,
    UnitSequence,
    ExtractionResult,
    ModelType,
    DeviceType,
)
from .utils import frames_to_ms, smooth_confidence

logger = logging.getLogger(__name__)


# Global model cache
_model_cache = {}


def extract_units(
    audio_path: str,
    config: Optional[UnitConfig] = None,
) -> ExtractionResult:
    """
    Extract discrete speech units from audio using WavLM.
    
    Args:
        audio_path: Path to audio file (should be mono, 16kHz)
        config: Extraction configuration (default: use WavLM-base with auto device)
    
    Returns:
        ExtractionResult with unit sequence and metadata
    """
    if config is None:
        config = UnitConfig()
    
    start_time = time.time()
    
    try:
        # Determine device
        device = _get_device(config.device, config.use_gpu)
        logger.info(f"Using device: {device}")
        
        # Load model
        model, feature_extractor = _load_model(
            config.model_type,
            device,
        )
        
        if model is None or feature_extractor is None:
            return ExtractionResult(
                success=False,
                error="Failed to load model",
                processing_time_seconds=time.time() - start_time,
                device_used=device,
                model_loaded=False,
            )
        
        # Load audio
        audio_data = _load_audio(audio_path, config.sample_rate)
        
        if audio_data is None:
            return ExtractionResult(
                success=False,
                error="Failed to load audio",
                processing_time_seconds=time.time() - start_time,
                device_used=device,
                model_loaded=True,
            )
        
        audio, sr = audio_data
        
        # Extract features
        features = _extract_features(
            model,
            feature_extractor,
            audio,
            device,
            config,
        )
        
        if features is None:
            return ExtractionResult(
                success=False,
                error="Failed to extract features",
                processing_time_seconds=time.time() - start_time,
                device_used=device,
                model_loaded=True,
            )
        
        # Discretize features to units
        unit_sequence = _discretize_units(
            features,
            config,
            sr,
        )
        
        # Create result
        duration_ms = int(len(audio) * 1000 / sr)
        avg_confidence = sum(u.confidence for u in unit_sequence) / len(unit_sequence) if unit_sequence else 0.0
        
        sequence = UnitSequence(
            units=unit_sequence,
            num_units=len(unit_sequence),
            total_duration_ms=duration_ms,
            avg_confidence=avg_confidence,
            model_used=config.model_type.value,
            audio_path=audio_path,
            sample_rate=sr,
            processing_time_seconds=time.time() - start_time,
        )
        
        logger.info(
            f"Extracted {len(unit_sequence)} units "
            f"in {duration_ms}ms (avg confidence: {avg_confidence:.3f})"
        )
        
        return ExtractionResult(
            success=True,
            sequence=sequence,
            processing_time_seconds=time.time() - start_time,
            device_used=device,
            model_loaded=True,
        )
        
    except Exception as e:
        logger.error(f"Error during unit extraction: {str(e)}")
        return ExtractionResult(
            success=False,
            error=str(e),
            processing_time_seconds=time.time() - start_time,
            device_used="unknown",
            model_loaded=False,
        )


def _get_device(device_type: DeviceType, use_gpu: bool) -> str:
    """Determine device for model execution."""
    if device_type == DeviceType.CPU:
        return "cpu"
    
    if device_type == DeviceType.CUDA:
        if not torch.cuda.is_available():
            logger.warning("CUDA requested but not available, using CPU")
            return "cpu"
        return "cuda"
    
    # Auto - try CUDA first
    if use_gpu and torch.cuda.is_available():
        return "cuda"
    
    return "cpu"


def _load_model(
    model_type: ModelType,
    device: str,
):
    """Load WavLM model with caching."""
    global _model_cache
    
    cache_key = f"{model_type.value}_{device}"
    
    # Check cache
    if cache_key in _model_cache:
        logger.debug(f"Using cached model: {cache_key}")
        return _model_cache[cache_key]
    
    try:
        logger.info(f"Loading model: {model_type.value}")
        
        from transformers import WavLMModel, Wav2Vec2FeatureExtractor
        
        # Load model
        model = WavLMModel.from_pretrained(
            model_type.value,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        )
        model.to(device)
        model.eval()
        
        # Load feature extractor
        feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(
            model_type.value,
        )
        
        # Cache model
        _model_cache[cache_key] = (model, feature_extractor)
        
        logger.info(f"Model loaded successfully on {device}")
        return model, feature_extractor
        
    except ImportError:
        logger.error("transformers not installed")
        return None, None
    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        return None, None


def _load_audio(audio_path: str, target_sr: int) -> Optional[tuple]:
    """Load audio file."""
    try:
        from app.ingest.loader import load_audio, extract_metadata
        
        audio, sr = load_audio(audio_path)
        
        # Resample if needed
        if sr != target_sr:
            import librosa
            audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
            logger.info(f"Resampled from {sr}Hz to {target_sr}Hz")
        
        # Ensure mono
        if len(audio.shape) > 1:
            audio = audio.mean(axis=0)
        
        return audio, sr
        
    except Exception as e:
        logger.error(f"Failed to load audio: {str(e)}")
        return None


def _extract_features(
    model,
    feature_extractor,
    audio: np.ndarray,
    device: str,
    config: UnitConfig,
) -> Optional[np.ndarray]:
    """Extract features from audio."""
    try:
        # Prepare input
        inputs = feature_extractor(
            audio,
            sampling_rate=config.sample_rate,
            return_tensors="pt",
        )
        
        # Move to device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Extract features
        with torch.no_grad():
            outputs = model(**inputs)
        
        # Get hidden states from last layer
        hidden_states = outputs.last_hidden_state
        hidden_states = hidden_states.squeeze(0)  # Remove batch dim
        
        # Move to CPU and convert to numpy
        features = hidden_states.cpu().numpy()
        
        logger.info(f"Extracted features: {features.shape}")
        return features
        
    except Exception as e:
        logger.error(f"Failed to extract features: {str(e)}")
        return None


def _discretize_units(
    features: np.ndarray,
    config: UnitConfig,
    sample_rate: int,
) -> List[UnitFrame]:
    """Discretize features to unit frames."""
    try:
        # Simple discretization: use feature norm as proxy
        # In production, this would use k-means clustering
        
        # Calculate feature norms
        feature_norms = np.linalg.norm(features, axis=1)
        
        # Normalize to [0, 1]
        min_val = feature_norms.min()
        max_val = feature_norms.max()
        if max_val > min_val:
            normalized = (feature_norms - min_val) / (max_val - min_val)
        else:
            normalized = np.ones_like(feature_norms)
        
        # Discretize to units (simple thresholding for now)
        # In production, use k-means clustering on features
        num_units = len(normalized)
        unit_ids = (normalized * 100).astype(int)  # Scale to 0-100 range
        
        # Calculate hop length in samples
        stride_samples = int(config.stride * config.sample_rate)
        
        # Generate unit frames
        units = []
        timestamps = frames_to_ms(
            list(range(num_units)),
            config.sample_rate,
            stride_samples,
        )
        
        # Smooth confidence
        confidences = smooth_confidence(normalized.tolist())
        
        for i, ((t0_ms, t1_ms), unit_id, conf) in enumerate(
            zip(timestamps, unit_ids, confidences)
        ):
            # Filter by min confidence
            if conf < config.min_confidence:
                continue
            
            # Create unit frame
            unit = UnitFrame(
                unit_id=int(unit_id),
                t0_ms=t0_ms,
                t1_ms=t1_ms,
                duration_ms=t1_ms - t0_ms,
                confidence=float(conf),
                frame_index=i,
            )
            units.append(unit)
        
        logger.info(f"Discretized {len(units)} units from {num_units} frames")
        return units
        
    except Exception as e:
        logger.error(f"Failed to discretize units: {str(e)}")
        return []