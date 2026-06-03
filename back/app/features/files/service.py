import uuid
from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.models import Attachment
from app.shared.config import settings


async def save_file(topic_id: int, file: UploadFile) -> str:
    topic_dir = Path(settings.uploads_dir) / f"topic_{topic_id}"
    topic_dir.mkdir(parents=True, exist_ok=True)

    original_name = file.filename or "file"
    ext = Path(original_name).suffix
    stored_name = f"{uuid.uuid4().hex}{ext}"
    file_path = topic_dir / stored_name

    content = await file.read()
    file_path.write_bytes(content)

    return f"/uploads/topic_{topic_id}/{stored_name}"


async def create_attachment(
    db: AsyncSession,
    topic_id: int,
    file_url: str,
    file_name: str,
    file_type: str,
) -> Attachment:
    attachment = Attachment(topic_id=topic_id, file_url=file_url, file_name=file_name, file_type=file_type)
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)
    return attachment


async def get_attachments_by_topic(db: AsyncSession, topic_id: int):
    result = await db.execute(select(Attachment).where(Attachment.topic_id == topic_id))
    return list(result.scalars().all())


async def delete_attachment(db: AsyncSession, attachment: Attachment) -> None:
    file_path = Path(attachment.file_url.lstrip("/"))
    if file_path.exists():
        file_path.unlink()
    await db.delete(attachment)
    await db.commit()
