"""API endpoints for file upload."""
import os
import uuid
from pathlib import Path
from typing import Optional

import aiofiles
from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydub import AudioSegment

from app.config import settings


router = APIRouter(prefix="/upload", tags=["Upload"])

# Supported audio formats
SUPPORTED_FORMATS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}


def get_audio_duration(file_path: str) -> float:
    """Get duration of audio file in seconds."""
    try:
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0  # Convert to seconds
    except Exception:
        return 0.0


@router.post("")
async def upload_audio(file: UploadFile = File(...)):
    """
    Upload an audio file for processing.
    
    This endpoint validates the file and returns a pre-signed URL
    for actual upload to storage (or direct upload in development).
    """
    # Validate file format
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported audio format. Supported: {', '.join(SUPPORTED_FORMATS)}",
        )
    
    # Validate file size
    # Note: For streaming uploads, we check content-length header
    content_length = file.headers.get("content-length")
    if content_length:
        size_mb = int(content_length) / (1024 * 1024)
        if size_mb > settings.max_file_size_mb:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size: {settings.max_file_size_mb}MB",
            )
    
    # Generate unique filename
    take_id = uuid.uuid4()
    safe_filename = f"{take_id}_{file.filename}"
    file_path = Path(settings.upload_dir) / safe_filename
    
    try:
        # Save file
        content = await file.read()
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)
        
        # Get duration
        duration = get_audio_duration(str(file_path))
        
        if duration == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not determine audio duration. File may be corrupted.",
            )
        
        # Return upload info
        return {
            "id": str(take_id),
            "audio_filename": file.filename,
            "audio_ref": f"/uploads/{safe_filename}",
            "duration_seconds": duration,
            "status": "pending",
            "upload_url": f"/api/v1/takes/{take_id}/audio",  # Direct serving for dev
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # Clean up partial file
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process upload: {str(e)}",
        )
    finally:
        await file.close()


@router.get("/formats")
async def get_supported_formats():
    """Get list of supported audio formats."""
    return {
        "supported_formats": list(SUPPORTED_FORMATS),
        "max_size_mb": settings.max_file_size_mb,
        "recommended_sample_rate": settings.sample_rate,
    }
