from fastapi import APIRouter
from ..schemas import HealthOut

router = APIRouter()

@router.get("/health", response_model=HealthOut)
async def health():
    return {"ok": True}
