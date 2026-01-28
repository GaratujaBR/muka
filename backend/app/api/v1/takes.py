"""API endpoints for vocal takes."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.models import ProcessingStatus, VocalTake
from app.core.schemas import (
    TakeListResponse,
    TakeResponse,
    TakeStatusResponse,
    VMALOutput,
)


router = APIRouter(prefix="/takes", tags=["Takes"])


@router.get("", response_model=TakeListResponse)
async def list_takes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[ProcessingStatus] = None,
    db: AsyncSession = Depends(get_db),
):
    """List all vocal takes with pagination."""
    # Build query
    query = select(VocalTake)
    count_query = select(func.count()).select_from(VocalTake)
    
    if status_filter:
        query = query.where(VocalTake.status == status_filter)
        count_query = count_query.where(VocalTake.status == status_filter)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Get takes with pagination
    query = query.offset(skip).limit(limit).order_by(VocalTake.created_at.desc())
    result = await db.execute(query)
    takes = result.scalars().all()
    
    return TakeListResponse(
        takes=[
            TakeStatusResponse(
                id=take.id,
                title=take.title,
                status=take.status,
                status_message=take.status_message,
                progress_percent=take.progress_percent,
                duration_seconds=take.duration_seconds,
                created_at=take.created_at,
                completed_at=take.completed_at,
            )
            for take in takes
        ],
        total=total,
    )


@router.get("/{take_id}", response_model=TakeResponse)
async def get_take(take_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a vocal take by ID."""
    result = await db.execute(select(VocalTake).where(VocalTake.id == take_id))
    take = result.scalar_one_or_none()
    
    if not take:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vocal take {take_id} not found",
        )
    
    # Parse VMAL output if exists
    vmal_output = None
    if take.vmal_output:
        vmal_output = VMALOutput(**take.vmal_output)
    
    return TakeResponse(
        id=take.id,
        title=take.title,
        audio_ref=take.audio_ref,
        duration_seconds=take.duration_seconds,
        status=take.status,
        progress_percent=take.progress_percent,
        vmal_output=vmal_output,
        created_at=take.created_at,
        completed_at=take.completed_at,
    )


@router.get("/{take_id}/status", response_model=TakeStatusResponse)
async def get_take_status(take_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get processing status for a vocal take."""
    result = await db.execute(select(VocalTake).where(VocalTake.id == take_id))
    take = result.scalar_one_or_none()
    
    if not take:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vocal take {take_id} not found",
        )
    
    return TakeStatusResponse(
        id=take.id,
        title=take.title,
        status=take.status,
        status_message=take.status_message,
        progress_percent=take.progress_percent,
        duration_seconds=take.duration_seconds,
        created_at=take.created_at,
        completed_at=take.completed_at,
    )


@router.get("/{take_id}/vmal")
async def get_take_vmal(take_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get VMAL output for a vocal take."""
    result = await db.execute(select(VocalTake).where(VocalTake.id == take_id))
    take = result.scalar_one_or_none()
    
    if not take:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vocal take {take_id} not found",
        )
    
    if not take.vmal_output:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VMAL output not available for take {take_id}",
        )
    
    return take.vmal_output


@router.delete("/{take_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_take(take_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a vocal take and its associated files."""
    result = await db.execute(select(VocalTake).where(VocalTake.id == take_id))
    take = result.scalar_one_or_none()
    
    if not take:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vocal take {take_id} not found",
        )
    
    # TODO: Also delete audio file from storage
    
    await db.delete(take)
    await db.commit()
    
    return None
