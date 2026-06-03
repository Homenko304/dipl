from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.deps import get_db, require_admin
from app.shared.models import User
from app.features.terms import schemas, service

router = APIRouter(prefix="/terms", tags=["terms"])


@router.get("", response_model=List[schemas.TermResponse])
async def search_terms(
    q: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    return await service.search_terms(db, q=q, skip=skip, limit=min(limit, 100))


@router.get("/{term_id}", response_model=schemas.TermResponse)
async def get_term(term_id: int, db: AsyncSession = Depends(get_db)):
    term = await service.get_term(db, term_id)
    if not term:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Term not found")
    return term


@router.post("", response_model=schemas.TermResponse, status_code=status.HTTP_201_CREATED)
async def create_term(
    data: schemas.TermCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return await service.create_term(db, data)


@router.put("/{term_id}", response_model=schemas.TermResponse)
async def update_term(
    term_id: int,
    data: schemas.TermUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    term = await service.get_term(db, term_id)
    if not term:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Term not found")
    return await service.update_term(db, term, data)


@router.delete("/{term_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_term(
    term_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    term = await service.get_term(db, term_id)
    if not term:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Term not found")
    await service.delete_term(db, term)
