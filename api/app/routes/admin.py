from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..security import require_service_token
from ..config import admin_ids
from ..models import User

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_service_token)])

def require_admin(tg_user_id: int):
    if tg_user_id not in admin_ids():
        raise HTTPException(403, "admin only")

@router.post("/ban")
async def ban(tg_user_id: int, target_tg_user_id: int, banned: bool, session: AsyncSession = Depends(get_session)):
    require_admin(tg_user_id)
    user = await session.scalar(select(User).where(User.tg_user_id == target_tg_user_id))
    if not user:
        raise HTTPException(404, "user not found")
    user.is_banned = banned
    await session.commit()
    return {"ok": True, "banned": user.is_banned}

@router.get("/users")
async def users(tg_user_id: int, session: AsyncSession = Depends(get_session)):
    require_admin(tg_user_id)
    rows = (await session.scalars(select(User).order_by(User.id))).all()
    return [{"tg_user_id": u.tg_user_id, "username": u.username, "is_banned": u.is_banned} for u in rows]
