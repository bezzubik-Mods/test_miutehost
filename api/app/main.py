from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .db import engine, SessionLocal
from .models import Base, Plan
from .routes.health import router as health_router
from .routes.users import router as users_router
from .routes.plans import router as plans_router
from .routes.servers import router as servers_router
from .routes.invoices import router as invoices_router
from .routes.system import router as system_router
from .routes.admin import router as admin_router

app = FastAPI(title="MuteHost API", version="0.2.0")

app.include_router(health_router)
app.include_router(users_router)
app.include_router(plans_router)
app.include_router(servers_router)
app.include_router(invoices_router)
app.include_router(system_router)
app.include_router(admin_router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:  # type: AsyncSession
        exists = await session.scalar(select(Plan).limit(1))
        if not exists:
            session.add_all([
                Plan(code="small", name="Small", price=0, cpu=1, memory_mb=512, disk_mb=1024, enabled=True),
                Plan(code="medium", name="Medium", price=0, cpu=2, memory_mb=1024, disk_mb=2048, enabled=True),
                Plan(code="large", name="Large", price=0, cpu=4, memory_mb=2048, disk_mb=4096, enabled=True),
            ])
            await session.commit()
