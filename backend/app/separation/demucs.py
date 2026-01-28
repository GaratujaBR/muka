"""
Demucs-based Vocal Separation
Implementation using Demucs library for vocal/instrumental separation
"""

import logging
import os
from pathlib import Path
from typing import Optional

from .models import SeparationConfig, SeparationResult

logger = logging.getLogger(__name__)


def separate_with_demucs(
    audio_path: str,
    config: SeparationConfig,
) -> SeparationResult:
    """
    Separate audio using Demucs.

    Args:
        audio_path: Path to input audio file
        config: Separation configuration

    Returns:
        SeparationResult with paths to separated tracks
    """
    try:
        import demucs.separate
        import torch
    except ImportError:
        return SeparationResult(
            success=False,
            model_used=config.model,
            error="Demucs not installed. Install with: pip install demucs",
            processing_time_seconds=0.0,
        )
    
    logger.info(f"Initializing Demucs separator with {config.num_stems} stems")
    
    try:
        # Create output directory
        output_dir = Path(config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Determine model name based on stems
        model_mapping = {
            2: "htdemucs",  # 2-stems: vocals+other
            4: "htdemucs",  # 4-stems: vocals+drums+bass+other
            5: "htdemucs",  # 5-stems: vocals+drums+bass+other+piano
        }
        
        model_name = model_mapping.get(config.num_stems, "htdemucs")
        logger.info(f"Using Demucs model: {model_name}")
        
        # Build command for demucs
        import sys
        cmd = [
            sys.executable,
            "-m",
            "demucs.separate",
            "--out", str(output_dir),
            "--name", model_name,
            "--filename", f"{{track}}.{config.output_format}",
            "-n", "demucs",
            audio_path,
        ]
        
        # Add stem count if needed
        if config.num_stems == 2:
            cmd.extend(["--samplerate", str(config.sample_rate)])
        
        logger.info(f"Running Demucs command: {' '.join(cmd)}")
        
        # Execute demucs separation
        import subprocess
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr if result.stderr else "Unknown error"
            logger.error(f"Demucs failed: {error_msg}")
            return SeparationResult(
                success=False,
                model_used=config.model,
                error=f"Demucs failed: {error_msg}",
                processing_time_seconds=0.0,
            )
        
        # Determine output paths
        audio_filename = Path(audio_path).stem
        stem_dir = output_dir / model_name / audio_filename
        
        if config.num_stems == 2:
            vocal_path = stem_dir / f"vocals.{config.output_format}"
            instrumental_path = stem_dir / f"no_vocals.{config.output_format}"
        else:  # 4 or 5 stems
            vocal_path = stem_dir / f"vocals.{config.output_format}"
            # For 4/5 stems, use "other" as approximation for instrumental
            instrumental_path = stem_dir / f"other.{config.output_format}"
        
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
        
        logger.info(f"Demucs separation successful")
        
        return SeparationResult(
            success=True,
            model_used=config.model,
            vocal_path=str(vocal_path),
            instrumental_path=str(instrumental_path) if instrumental_path.exists() else None,
            processing_time_seconds=0.0,  # Will be set by caller
        )
        
    except subprocess.TimeoutExpired:
        logger.error("Demucs separation timed out after 5 minutes")
        return SeparationResult(
            success=False,
            model_used=config.model,
            error="Separation timed out (5 minutes)",
            processing_time_seconds=0.0,
        )
    except Exception as e:
        logger.error(f"Demucs separation failed: {str(e)}")
        return SeparationResult(
            success=False,
            model_used=config.model,
            error=str(e),
            processing_time_seconds=0.0,
        )