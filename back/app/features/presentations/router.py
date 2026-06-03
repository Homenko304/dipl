from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.deps import get_db, require_admin, require_teacher_or_admin
from app.shared.models import User, Topic, Presentation
from app.features.presentations import schemas, service

router = APIRouter(tags=["presentations"])

ALLOWED_TYPES = {
    "application/pdf",
    "application/vnd.ms-powerpoint",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}


@router.get("/topics/{topic_id}/presentations", response_model=List[schemas.PresentationResponse])
async def list_presentations(topic_id: int, db: AsyncSession = Depends(get_db)):
    return await service.get_presentations_by_topic(db, topic_id)


@router.post(
    "/topics/{topic_id}/presentations",
    response_model=schemas.PresentationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_presentation(
    topic_id: int,
    title: str = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher_or_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    file_url = await service.save_file(topic_id, file)
    return await service.create_presentation(
        db,
        topic_id,
        title,
        file_url,
        file.filename or "file",
        file.content_type or "application/octet-stream",
    )


@router.delete("/presentations/{presentation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_presentation(
    presentation_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Presentation).where(Presentation.id == presentation_id))
    presentation = result.scalar_one_or_none()
    if not presentation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Presentation not found")
    await service.delete_presentation(db, presentation)
