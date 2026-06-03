from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.shared.models import Term
from app.features.terms.schemas import TermCreate, TermUpdate


async def search_terms(
    db: AsyncSession,
    q: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[Term]:
    query = select(Term)
    if q:
        pattern = f"%{q}%"
        query = query.where(or_(Term.title.ilike(pattern), Term.definition.ilike(pattern)))
    query = query.offset(skip).limit(limit).order_by(Term.title)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_term(db: AsyncSession, term_id: int) -> Optional[Term]:
    result = await db.execute(select(Term).where(Term.id == term_id))
    return result.scalar_one_or_none()


async def create_term(db: AsyncSession, data: TermCreate) -> Term:
    term = Term(**data.model_dump())
    db.add(term)
    await db.commit()
    await db.refresh(term)
    return term


async def update_term(db: AsyncSession, term: Term, data: TermUpdate) -> Term:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(term, field, value)
    await db.commit()
    await db.refresh(term)
    return term


async def delete_term(db: AsyncSession, term: Term) -> None:
    await db.delete(term)
    await db.commit()
