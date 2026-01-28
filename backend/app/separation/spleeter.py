"""
Spleeter-based Vocal Separation
Implementation using Spleeter library for vocal/instrumental separation
"""

import logging
import os
from pathlib import Path
from typing import Optional

from .models import SeparationConfig, SeparationResult

logger = logging.getLogger(__name__)


def separate_with_spleeter(
    audio_path: str,
    config: SeparationConfig,
) -> SeparationResult:
    """
    Separate audio using Spleeter.

    Args:
        audio_path: Path to input audio file
        config: Separation configuration

    Returns:
        SeparationResult with paths to separated tracks
    """
    try:
        import spleeter
        from spleeter.separator import Separator
    except ImportError:
        return SeparationResult(
            success=False,
            model_used=config.model,
            error="Spleeter not installed. Install with: pip install spleeter",
            processing_time_seconds=0.0,
        )
    
    logger.info(f"Initializing Spleeter separator with {config.num_stems} stems")
    
    try:
        # Create output directory
        output_dir = Path(config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize separator
        stem_mapping = {
            2: "spleeter:2stems-16kHz",
            4: "spleeter:4stems-16kHz",
            5: "spleeter:5stems-16kHz",
        }
        
        model_name = stem_mapping.get(config.num_stems, "spleeter:2stems-16kHz")
        separator = Separator(model_name, stft_backend="librosa")
        
        logger.info(f"Separating audio with Spleeter model: {model_name}")
        
        # Perform separation
        separator.separate_to_file(
            audio_path,
            destination=output_dir,
            codec=config.output_format,
            duration=None,
            offset=0,
            synchronous=True,
        )
        
        # Determine output paths
        audio_filename = Path(audio_path).stem
        stem_dir = output_dir / audio_filename
        
        if config.num_stems == 2:
            vocal_path = stem_dir / f"vocals.{config.output_format}"
            instrumental_path = stem_dir / f"accompaniment.{config.output_format}"
        else:  # 4 or 5 stems
            vocal_path = stem_dir / f"vocals.{config.output_format}"
            instrumental_path = stem_dir / f"other.{config.output_format}"  # Approximation
        
        # Verify files exist
        if not vocal_path.exists():
            logger.error(f"Vocal track not found: {vocal_path}")
            return SeparationResult(
                success=False,
                model_used=config.model,
                error=f"Vocal track not generated: {vocal_path}",
                processing_time_seconds=0.0,
            )
        
        if not instrumental_path.exists():
            logger.warning(f"Instrumental track not found: {instrumental_path}")
            # Continue without instrumental
        
        logger.info(f"Spleeter separation successful")
        
        return SeparationResult(
            success=True,
            model_used=config.model,
            vocal_path=str(vocal_path),
            instrumental_path=str(instrumental_path) if instrumental_path.exists() else None,
            processing_time_seconds=0.0,  # Will be set by caller
        )
        
    except Exception as e:
        logger.error(f"Spleeter separation failed: {str(e)}")
        return SeparationResult(
            success=False,
            model_used=config.model,
            error=str(e),
            processing_time_seconds=0.0,
        )