from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..db import get_session
from ..security import require_service_token
from ..config import admin_ids
from ..system_state import maintenance as get_maint, outage as get_out, set_kv
from ..schemas import MaintenanceOut, OutageOut

router = APIRouter(prefix="/system", tags=["system"], dependencies=[Depends(require_service_token)])

def require_admin(tg_user_id: int):
    if tg_user_id not in admin_ids():
        raise HTTPException(403, "admin only")

@router.get("/maintenance", response_model=MaintenanceOut)
async def maintenance(session: AsyncSession = Depends(get_session)):
    en, msg = await get_maint(session)
    return MaintenanceOut(enabled=en, message=msg)

@router.post("/maintenance", response_model=MaintenanceOut)
async def set_maintenance(tg_user_id: int, enabled: bool, message: str = "", session: AsyncSession = Depends(get_session)):
    require_admin(tg_user_id)
    await set_kv(session, "maintenance_enabled", "1" if enabled else "0")
    await set_kv(session, "maintenance_message", message or "")
    en, msg = await get_maint(session)
    return MaintenanceOut(enabled=en, message=msg)

@router.get("/outage", response_model=OutageOut)
async def outage(session: AsyncSession = Depends(get_session)):
    en, msg = await get_out(session)
    return OutageOut(enabled=en, message=msg)

@router.post("/outage", response_model=OutageOut)
async def set_outage(tg_user_id: int, enabled: bool, message: str = "", session: AsyncSession = Depends(get_session)):
    require_admin(tg_user_id)
    await set_kv(session, "outage_enabled", "1" if enabled else "0")
    await set_kv(session, "outage_message", message or "")
    en, msg = await get_out(session)
    return OutageOut(enabled=en, message=msg)
