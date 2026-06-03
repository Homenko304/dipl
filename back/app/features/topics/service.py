from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from app.shared.models import Topic, Term, TopicStatus, User, UserRole
from app.features.topics.schemas import TopicCreate, TopicUpdate


async def get_categories(db: AsyncSession) -> List[str]:
    result = await db.execute(
        select(Topic.category)
        .where(Topic.category.isnot(None))
        .where(Topic.status == TopicStatus.approved)
        .distinct()
        .order_by(Topic.category)
    )
    return [row[0] for row in result.all()]


async def get_topics(
    db: AsyncSession,
    current_user: Optional[User] = None,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> List[Topic]:
    q = select(Topic)

    if current_user is None or current_user.role == UserRole.student:
        q = q.where(Topic.status == TopicStatus.approved)
    elif current_user.role == UserRole.teacher:
        q = q.where(
            or_(
                Topic.status == TopicStatus.approved,
                Topic.created_by_id == current_user.id,
            )
        )
    # admin sees all

    if category:
        q = q.where(Topic.category == category)

    q = q.offset(skip).limit(limit).order_by(Topic.created_at.desc())
    result = await db.execute(q)
    return list(result.scalars().all())


async def get_pending_topics(db: AsyncSession) -> List[Topic]:
    result = await db.execute(
        select(Topic)
        .where(Topic.status == TopicStatus.pending)
        .order_by(Topic.created_at.asc())
    )
    return list(result.scalars().all())


async def get_topic_detail(db: AsyncSession, topic_id: int) -> Optional[Topic]:
    result = await db.execute(
        select(Topic)
        .options(
            selectinload(Topic.schemes),
            selectinload(Topic.attachments),
            selectinload(Topic.presentations),
        )
        .where(Topic.id == topic_id)
    )
    return result.scalar_one_or_none()


async def get_terms_count(db: AsyncSession, topic_id: int) -> int:
    result = await db.execute(
        select(func.count()).select_from(Term).where(Term.topic_id == topic_id)
    )
    return result.scalar_one()


async def create_topic(
    db: AsyncSession,
    data: TopicCreate,
    user_id: int,
    initial_status: TopicStatus = TopicStatus.approved,
) -> Topic:
    topic = Topic(**data.model_dump(), created_by_id=user_id, status=initial_status)
    db.add(topic)
    await db.commit()
    await db.refresh(topic)
    return topic


async def update_topic(db: AsyncSession, topic: Topic, data: TopicUpdate) -> Topic:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(topic, field, value)
    await db.commit()
    await db.refresh(topic)
    return topic


async def approve_topic(db: AsyncSession, topic: Topic) -> Topic:
    topic.status = TopicStatus.approved
    topic.rejection_reason = None
    await db.commit()
    await db.refresh(topic)
    return topic


async def reject_topic(db: AsyncSession, topic: Topic, reason: Optional[str]) -> Topic:
    topic.status = TopicStatus.rejected
    topic.rejection_reason = reason
    await db.commit()
    await db.refresh(topic)
    return topic


async def delete_topic(db: AsyncSession, topic: Topic) -> None:
    await db.delete(topic)
    await db.commit()
