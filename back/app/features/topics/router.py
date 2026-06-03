from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.deps import get_db, get_optional_user, require_admin, require_teacher_or_admin
from app.shared.models import User, Topic, TopicStatus, UserRole
from app.features.topics import schemas, service

router = APIRouter(prefix="/topics", tags=["topics"])


@router.get("/categories", response_model=List[str])
async def list_categories(db: AsyncSession = Depends(get_db)):
    return await service.get_categories(db)


@router.get("/pending", response_model=List[schemas.TopicResponse])
async def list_pending_topics(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return await service.get_pending_topics(db)


@router.get("", response_model=List[schemas.TopicResponse])
async def list_topics(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    return await service.get_topics(
        db, current_user=current_user, category=category, skip=skip, limit=min(limit, 100)
    )


@router.get("/{topic_id}", response_model=schemas.TopicDetailResponse)
async def get_topic(
    topic_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    topic = await service.get_topic_detail(db, topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    if topic.status != TopicStatus.approved:
        if current_user is None or current_user.role == UserRole.student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
        if current_user.role == UserRole.teacher and topic.created_by_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    terms_count = await service.get_terms_count(db, topic_id)
    return {
        "id": topic.id,
        "title": topic.title,
        "description": topic.description,
        "category": topic.category,
        "cover_image_url": topic.cover_image_url,
        "created_by_id": topic.created_by_id,
        "created_at": topic.created_at,
        "status": topic.status,
        "rejection_reason": topic.rejection_reason,
        "schemes": topic.schemes,
        "attachments": topic.attachments,
        "presentations": topic.presentations,
        "terms_count": terms_count,
    }


@router.post("", response_model=schemas.TopicResponse, status_code=status.HTTP_201_CREATED)
async def create_topic(
    data: schemas.TopicCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher_or_admin),
):
    initial_status = TopicStatus.approved if current_user.role == UserRole.admin else TopicStatus.pending
    return await service.create_topic(db, data, current_user.id, initial_status)


@router.put("/{topic_id}", response_model=schemas.TopicResponse)
async def update_topic(
    topic_id: int,
    data: schemas.TopicUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    topic = result.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    return await service.update_topic(db, topic, data)


@router.post("/{topic_id}/approve", response_model=schemas.TopicResponse)
async def approve_topic(
    topic_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    topic = await service.get_topic_detail(db, topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    if topic.status == TopicStatus.approved:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Topic already approved")
    return await service.approve_topic(db, topic)


@router.post("/{topic_id}/reject", response_model=schemas.TopicResponse)
async def reject_topic(
    topic_id: int,
    data: schemas.TopicReject,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    topic = await service.get_topic_detail(db, topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    return await service.reject_topic(db, topic, data.reason)


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topic(
    topic_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    topic = result.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    await service.delete_topic(db, topic)
