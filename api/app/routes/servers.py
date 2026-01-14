from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..security import require_service_token
from ..models import User, Server, Plan
from ..schemas import ServerOut, ServerCreateIn
from ..provision.factory import get_backend
from ..system_state import maintenance as get_maint
from ..config import settings

router = APIRouter(prefix="/servers", tags=["servers"], dependencies=[Depends(require_service_token)])

def _owner_tag(tg_user_id: int) -> str:
    return f"tg:{tg_user_id}"

@router.get("/{tg_user_id}", response_model=list[ServerOut])
async def list_servers(tg_user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        return []
    if user.is_banned:
        raise HTTPException(403, "banned")

    rows = (await session.scalars(select(Server).where(Server.user_id == user.id).order_by(Server.id.desc()))).all()
    backend = get_backend()
    out = []
    for s in rows:
        try:
            ps = await backend.get(s.external_id)
            s.status = ps.get("status", "unknown")
            await session.commit()
            out.append(ServerOut(id=s.id, name=s.name, backend=s.backend, external_id=s.external_id, image=s.image, status=s.status, ports=ps.get("ports") or {}))
        except Exception:
            out.append(ServerOut(id=s.id, name=s.name, backend=s.backend, external_id=s.external_id, image=s.image, status=s.status, ports={}))
    return out

@router.post("/{tg_user_id}", response_model=ServerOut)
async def create_server(tg_user_id: int, data: ServerCreateIn, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        raise HTTPException(404, "user not found")
    if user.is_banned:
        raise HTTPException(403, "banned")

    maint, msg = await get_maint(session)
    if maint:
        raise HTTPException(503, f"maintenance: {msg}")

    plan = await session.scalar(select(Plan).where(Plan.code == data.plan_code, Plan.enabled == True))
    if not plan:
        raise HTTPException(400, "plan not found or disabled")

    backend = get_backend()
    limits = {"cpu": plan.cpu, "memory_mb": plan.memory_mb, "disk_mb": plan.disk_mb}
    ps = await backend.create(name=data.name, image=data.image, limits=limits, owner_tag=_owner_tag(tg_user_id))
    srv = Server(user_id=user.id, name=data.name, backend=settings.PROVISION_BACKEND, external_id=str(ps["id"]), image=data.image, status=ps.get("status", "unknown"))
    session.add(srv)
    await session.commit()
    await session.refresh(srv)
    return ServerOut(id=srv.id, name=srv.name, backend=srv.backend, external_id=srv.external_id, image=srv.image, status=srv.status, ports=ps.get("ports") or {})

@router.get("/by_id/{server_id}", response_model=ServerOut)
async def get_server(server_id: int, session: AsyncSession = Depends(get_session)):
    srv = await session.get(Server, server_id)
    if not srv:
        raise HTTPException(404, "server not found")
    backend = get_backend()
    ps = await backend.get(srv.external_id)
    return ServerOut(id=srv.id, name=srv.name, backend=srv.backend, external_id=srv.external_id, image=srv.image, status=ps.get("status", "unknown"), ports=ps.get("ports") or {})

@router.post("/by_id/{server_id}/power")
async def power(server_id: int, action: str, session: AsyncSession = Depends(get_session)):
    srv = await session.get(Server, server_id)
    if not srv:
        raise HTTPException(404, "server not found")
    backend = get_backend()
    await backend.power(srv.external_id, action)
    return {"ok": True}

@router.get("/by_id/{server_id}/logs")
async def logs(server_id: int, tail: int = 100, session: AsyncSession = Depends(get_session)):
    srv = await session.get(Server, server_id)
    if not srv:
        raise HTTPException(404, "server not found")
    backend = get_backend()
    txt = await backend.logs(srv.external_id, tail=tail)
    return {"logs": txt}

@router.delete("/by_id/{server_id}")
async def delete(server_id: int, session: AsyncSession = Depends(get_session)):
    srv = await session.get(Server, server_id)
    if not srv:
        raise HTTPException(404, "server not found")
    backend = get_backend()
    try:
        await backend.delete(srv.external_id)
    finally:
        await session.delete(srv)
        await session.commit()
    return {"ok": True}
