from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.deps import get_db, require_admin
from app.shared.models import User, Topic, Attachment
from app.features.files import schemas, service

router = APIRouter(tags=["files"])


@router.get("/topics/{topic_id}/attachments", response_model=List[schemas.AttachmentResponse])
async def list_attachments(topic_id: int, db: AsyncSession = Depends(get_db)):
    return await service.get_attachments_by_topic(db, topic_id)


@router.post(
    "/topics/{topic_id}/attachments",
    response_model=schemas.AttachmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_attachment(
    topic_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    file_url = await service.save_file(topic_id, file)
    return await service.create_attachment(
        db, topic_id, file_url, file.filename or "file", file.content_type or "application/octet-stream"
    )


@router.post("/topics/{topic_id}/cover", response_model=schemas.CoverResponse)
async def upload_cover(
    topic_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    topic = result.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    file_url = await service.save_file(topic_id, file)
    topic.cover_image_url = file_url
    await db.commit()
    return {"cover_image_url": file_url}


@router.delete("/attachments/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attachment(
    attachment_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Attachment).where(Attachment.id == attachment_id))
    attachment = result.scalar_one_or_none()
    if not attachment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found")
    await service.delete_attachment(db, attachment)
