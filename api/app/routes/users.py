from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..models import User, Balance
from ..schemas import UserOut, BalanceOut
from ..security import require_service_token

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(require_service_token)])

@router.post("/ensure", response_model=UserOut)
async def ensure_user(tg_user_id: int, username: str | None = None, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        user = User(tg_user_id=tg_user_id, username=username)
        session.add(user)
        session.add(Balance(user=user, amount=0))
        await session.commit()
        await session.refresh(user)
    else:
        if username and user.username != username:
            user.username = username
            await session.commit()
    return UserOut(tg_user_id=user.tg_user_id, username=user.username, is_banned=user.is_banned)

@router.get("/{tg_user_id}", response_model=UserOut)
async def get_user(tg_user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        raise HTTPException(404, "user not found")
    return UserOut(tg_user_id=user.tg_user_id, username=user.username, is_banned=user.is_banned)

@router.get("/{tg_user_id}/balance", response_model=BalanceOut)
async def get_balance(tg_user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user or not user.balance:
        raise HTTPException(404, "user not found")
    return BalanceOut(amount=float(user.balance.amount))
