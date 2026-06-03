from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.deps import get_db, require_admin
from app.shared.models import User, Scheme, Topic
from app.features.schemes import schemas, service

router = APIRouter(tags=["schemes"])


@router.get("/topics/{topic_id}/schemes", response_model=List[schemas.SchemeResponse])
async def list_schemes(topic_id: int, db: AsyncSession = Depends(get_db)):
    return await service.get_schemes_by_topic(db, topic_id)


@router.get("/schemes/{scheme_id}", response_model=schemas.SchemeResponse)
async def get_scheme(scheme_id: int, db: AsyncSession = Depends(get_db)):
    scheme = await service.get_scheme(db, scheme_id)
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    return scheme


@router.post("/topics/{topic_id}/schemes", response_model=schemas.SchemeResponse, status_code=status.HTTP_201_CREATED)
async def create_scheme(
    topic_id: int,
    data: schemas.SchemeCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    return await service.create_scheme(db, topic_id, data)


@router.put("/schemes/{scheme_id}", response_model=schemas.SchemeResponse)
async def update_scheme(
    scheme_id: int,
    data: schemas.SchemeUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    scheme = await service.get_scheme(db, scheme_id)
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    return await service.update_scheme(db, scheme, data)


@router.delete("/schemes/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scheme(
    scheme_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    scheme = await service.get_scheme(db, scheme_id)
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    await service.delete_scheme(db, scheme)
