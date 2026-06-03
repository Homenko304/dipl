import uuid
from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.models import Presentation
from app.shared.config import settings


async def save_file(topic_id: int, file: UploadFile) -> str:
    topic_dir = Path(settings.uploads_dir) / f"topic_{topic_id}" / "presentations"
    topic_dir.mkdir(parents=True, exist_ok=True)

    original_name = file.filename or "file"
    ext = Path(original_name).suffix
    stored_name = f"{uuid.uuid4().hex}{ext}"
    file_path = topic_dir / stored_name

    content = await file.read()
    file_path.write_bytes(content)

    return f"/uploads/topic_{topic_id}/presentations/{stored_name}"


async def create_presentation(
    db: AsyncSession,
    topic_id: int,
    title: str,
    file_url: str,
    file_name: str,
    file_type: str,
) -> Presentation:
    presentation = Presentation(
        topic_id=topic_id,
        title=title,
        file_url=file_url,
        file_name=file_name,
        file_type=file_type,
    )
    db.add(presentation)
    await db.commit()
    await db.refresh(presentation)
    return presentation


async def get_presentations_by_topic(db: AsyncSession, topic_id: int):
    result = await db.execute(
        select(Presentation)
        .where(Presentation.topic_id == topic_id)
        .order_by(Presentation.created_at.desc())
    )
    return list(result.scalars().all())


async def delete_presentation(db: AsyncSession, presentation: Presentation) -> None:
    file_path = Path(presentation.file_url.lstrip("/"))
    if file_path.exists():
        file_path.unlink()
    await db.delete(presentation)
    await db.commit()
