"""
Vocal Separator Interface
Main interface for vocal/instrumental separation with fallback
"""

import logging
import time
from pathlib import Path
from typing import Optional

from .models import SeparationConfig, SeparationResult, SeparationModel
from .spleeter import separate_with_spleeter
from .demucs import separate_with_demucs
from .metrics import calculate_snr, calculate_energy_ratio

logger = logging.getLogger(__name__)


def separate_audio(
    audio_path: str,
    config: Optional[SeparationConfig] = None,
) -> SeparationResult:
    """
    Separate audio into vocal and instrumental tracks.

    Args:
        audio_path: Path to input audio file
        config: Separation configuration (default: use Spleeter with 2 stems)

    Returns:
        SeparationResult with paths to separated tracks and metrics
    """
    if config is None:
        config = SeparationConfig()
    
    logger.info(f"Starting separation with {config.model.value} model")
    start_time = time.time()
    
    try:
        if config.model == SeparationModel.SPLEETER:
            result = separate_with_spleeter(audio_path, config)
        elif config.model == SeparationModel.DEMUCS:
            result = separate_with_demucs(audio_path, config)
        else:
            return SeparationResult(
                success=False,
                model_used=config.model,
                error=f"Unsupported model: {config.model}",
                processing_time_seconds=time.time() - start_time,
            )
        
        # Calculate quality metrics
        if result.success and result.vocal_path and result.instrumental_path:
            try:
                from app.ingest.loader import load_audio
                from app.separation.metrics import calculate_snr, calculate_energy_ratio
                
                vocal, sr = load_audio(result.vocal_path)
                instrumental, _ = load_audio(result.instrumental_path)
                
                metrics = {
                    "snr_db": calculate_snr(vocal, instrumental),
                    "energy_ratio": calculate_energy_ratio(vocal, instrumental),
                }
                result.quality_metrics = metrics
                logger.info(f"Quality metrics: {metrics}")
            except Exception as e:
                logger.warning(f"Failed to calculate quality metrics: {str(e)}")
        
        result.processing_time_seconds = time.time() - start_time
        
        if result.success:
            logger.info(
                f"Separation completed successfully in {result.processing_time_seconds:.2f}s. "
                f"Vocal: {result.vocal_path}, "
                f"Instrumental: {result.instrumental_path}"
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Error during separation: {str(e)}")
        return SeparationResult(
            success=False,
            model_used=config.model,
            error=str(e),
            processing_time_seconds=time.time() - start_time,
        )


def separate_audio_with_fallback(
    audio_path: str,
    config: Optional[SeparationConfig] = None,
) -> SeparationResult:
    """
    Separate audio with automatic fallback to secondary model.

    Args:
        audio_path: Path to input audio file
        config: Separation configuration (fallback model will be used if primary fails)

    Returns:
        SeparationResult from first successful model
    """
    if config is None:
        config = SeparationConfig()
    
    logger.info(
        f"Starting separation with fallback. Primary: {config.model.value}, "
        f"Fallback: {config.fallback_model.value if config.fallback_model else None}"
    )
    
    # Try primary model
    result = separate_audio(audio_path, config)
    
    # If failed and fallback enabled, try fallback model
    if not result.success and config.use_fallback and config.fallback_model:
        logger.warning(f"Primary model failed, attempting fallback to {config.fallback_model.value}")
        
        # Create new config with fallback as primary
        fallback_config = config.copy()
        fallback_config.model = config.fallback_model
        fallback_config.use_fallback = False  # Don't fallback again
        
        result = separate_audio(audio_path, fallback_config)
        
        if result.success:
            logger.info(f"Fallback model succeeded: {config.fallback_model.value}")
        else:
            logger.error("Both primary and fallback models failed")
    
    return result