from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..models import Plan
from ..schemas import PlanOut
from ..security import require_service_token

router = APIRouter(prefix="/plans", tags=["plans"], dependencies=[Depends(require_service_token)])

@router.get("", response_model=list[PlanOut])
async def list_plans(session: AsyncSession = Depends(get_session)):
    rows = (await session.scalars(select(Plan).order_by(Plan.id))).all()
    return [PlanOut(code=p.code, name=p.name, price=float(p.price), cpu=p.cpu, memory_mb=p.memory_mb, disk_mb=p.disk_mb, enabled=p.enabled) for p in rows]
