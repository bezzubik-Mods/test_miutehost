from fastapi import Header, HTTPException
from .config import settings

def require_service_token(x_service_token: str | None = Header(default=None, alias="X-Service-Token")) -> None:
    if not x_service_token or x_service_token != settings.SERVICE_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid service token")
