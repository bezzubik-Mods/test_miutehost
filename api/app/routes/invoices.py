from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..security import require_service_token
from ..models import Invoice, User
from ..schemas import InvoiceOut, InvoiceCreateIn
from ..config import admin_ids

router = APIRouter(prefix="/invoices", tags=["billing"], dependencies=[Depends(require_service_token)])

@router.post("/{tg_user_id}", response_model=InvoiceOut)
async def create_invoice(tg_user_id: int, data: InvoiceCreateIn, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        raise HTTPException(404, "user not found")
    inv = Invoice(user_id=user.id, amount=data.amount, currency=data.currency, provider=data.provider, comment=data.comment)
    session.add(inv)
    await session.commit()
    await session.refresh(inv)
    return InvoiceOut(id=inv.id, amount=float(inv.amount), currency=inv.currency, provider=inv.provider, status=inv.status, comment=inv.comment)

@router.get("/{tg_user_id}", response_model=list[InvoiceOut])
async def list_invoices(tg_user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
    if not user:
        return []
    rows = (await session.scalars(select(Invoice).where(Invoice.user_id == user.id).order_by(Invoice.id.desc()))).all()
    return [InvoiceOut(id=i.id, amount=float(i.amount), currency=i.currency, provider=i.provider, status=i.status, comment=i.comment) for i in rows]

@router.post("/mark_paid")
async def mark_paid(admin_tg_user_id: int, invoice_id: int, session: AsyncSession = Depends(get_session)):
    if admin_tg_user_id not in admin_ids():
        raise HTTPException(403, "admin only")
    inv = await session.get(Invoice, invoice_id)
    if not inv:
        raise HTTPException(404, "invoice not found")
    inv.status = "paid"
    await session.commit()
    return {"ok": True}
