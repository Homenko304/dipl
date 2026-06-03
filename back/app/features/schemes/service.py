from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.models import Scheme
from app.features.schemes.schemas import SchemeCreate, SchemeUpdate


async def get_schemes_by_topic(db: AsyncSession, topic_id: int) -> List[Scheme]:
    result = await db.execute(select(Scheme).where(Scheme.topic_id == topic_id))
    return list(result.scalars().all())


async def get_scheme(db: AsyncSession, scheme_id: int) -> Optional[Scheme]:
    result = await db.execute(select(Scheme).where(Scheme.id == scheme_id))
    return result.scalar_one_or_none()


async def create_scheme(db: AsyncSession, topic_id: int, data: SchemeCreate) -> Scheme:
    scheme = Scheme(
        topic_id=topic_id,
        title=data.title,
        description=data.description,
        nodes_data=data.nodes_data.model_dump(),
    )
    db.add(scheme)
    await db.commit()
    await db.refresh(scheme)
    return scheme


async def update_scheme(db: AsyncSession, scheme: Scheme, data: SchemeUpdate) -> Scheme:
    if data.title is not None:
        scheme.title = data.title
    if data.description is not None:
        scheme.description = data.description
    if data.nodes_data is not None:
        scheme.nodes_data = data.nodes_data.model_dump()
    await db.commit()
    await db.refresh(scheme)
    return scheme


async def delete_scheme(db: AsyncSession, scheme: Scheme) -> None:
    await db.delete(scheme)
    await db.commit()
