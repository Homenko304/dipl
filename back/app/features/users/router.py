from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.shared.deps import get_db, require_admin
from app.shared.models import User, UserRole
from app.features.users import schemas, service

router = APIRouter(prefix="/users", tags=["users"])

VALID_ROLES = {r.value for r in UserRole}


@router.get("", response_model=List[schemas.UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return await service.get_all_users(db)


@router.put("/{user_id}/role", response_model=schemas.UserResponse)
async def update_role(
    user_id: int,
    data: schemas.RoleUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if data.role not in VALID_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Valid roles: {', '.join(VALID_ROLES)}",
        )
    if user_id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role",
        )
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return await service.update_user_role(db, user, UserRole(data.role))
