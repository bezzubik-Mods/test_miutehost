from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from .models import SystemState

async def get_kv(session: AsyncSession, key: str, default: str = "") -> str:
    row = await session.scalar(select(SystemState).where(SystemState.key == key))
    return row.value if row else default

async def set_kv(session: AsyncSession, key: str, value: str) -> None:
    row = await session.scalar(select(SystemState).where(SystemState.key == key))
    if row:
        row.value = value
        row.updated_at = datetime.utcnow()
    else:
        session.add(SystemState(key=key, value=value))
    await session.commit()

async def maintenance(session: AsyncSession) -> tuple[bool, str]:
    enabled = (await get_kv(session, "maintenance_enabled", "0")) == "1"
    msg = await get_kv(session, "maintenance_message", "")
    return enabled, msg

async def outage(session: AsyncSession) -> tuple[bool, str]:
    enabled = (await get_kv(session, "outage_enabled", "0")) == "1"
    msg = await get_kv(session, "outage_message", "")
    return enabled, msg
