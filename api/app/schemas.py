from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class HealthOut(BaseModel):
    ok: bool = True

class UserOut(BaseModel):
    tg_user_id: int
    username: Optional[str] = None
    is_banned: bool

class BalanceOut(BaseModel):
    amount: float

class PlanOut(BaseModel):
    code: str
    name: str
    price: float
    cpu: int
    memory_mb: int
    disk_mb: int
    enabled: bool

class ServerOut(BaseModel):
    id: int
    name: str
    backend: str
    external_id: str
    image: str
    status: str
    ports: Dict[str, Any] = Field(default_factory=dict)

class ServerCreateIn(BaseModel):
    name: str
    plan_code: str
    image: str = "nginx:alpine"

class InvoiceOut(BaseModel):
    id: int
    amount: float
    currency: str
    provider: str
    status: str
    comment: Optional[str] = None

class InvoiceCreateIn(BaseModel):
    amount: float
    currency: str = "RUB"
    provider: str = "manual"
    comment: Optional[str] = None

class MaintenanceOut(BaseModel):
    enabled: bool
    message: str = ""

class OutageOut(BaseModel):
    enabled: bool
    message: str = ""
