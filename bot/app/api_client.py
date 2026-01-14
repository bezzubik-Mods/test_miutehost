from __future__ import annotations
import httpx
from .config import settings

class ApiClient:
    def __init__(self):
        self.base = settings.API_BASE_URL.rstrip("/")
        self.headers = {"X-Service-Token": settings.SERVICE_TOKEN}

    def _c(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self.base, headers=self.headers, timeout=30.0)

    async def ensure_user(self, tg_user_id: int, username: str | None):
        async with self._c() as c:
            r = await c.post("/users/ensure", params={"tg_user_id": tg_user_id, "username": username})
            r.raise_for_status()
            return r.json()

    async def get_balance(self, tg_user_id: int):
        async with self._c() as c:
            r = await c.get(f"/users/{tg_user_id}/balance")
            r.raise_for_status()
            return r.json()

    async def list_plans(self):
        async with self._c() as c:
            r = await c.get("/plans")
            r.raise_for_status()
            return r.json()

    async def list_servers(self, tg_user_id: int):
        async with self._c() as c:
            r = await c.get(f"/servers/{tg_user_id}")
            r.raise_for_status()
            return r.json()

    async def create_server(self, tg_user_id: int, name: str, plan_code: str, image: str):
        async with self._c() as c:
            r = await c.post(f"/servers/{tg_user_id}", json={"name": name, "plan_code": plan_code, "image": image})
            r.raise_for_status()
            return r.json()

    async def get_server(self, server_id: int):
        async with self._c() as c:
            r = await c.get(f"/servers/by_id/{server_id}")
            r.raise_for_status()
            return r.json()

    async def power(self, server_id: int, action: str):
        async with self._c() as c:
            r = await c.post(f"/servers/by_id/{server_id}/power", params={"action": action})
            r.raise_for_status()
            return r.json()

    async def logs(self, server_id: int, tail: int = 50):
        async with self._c() as c:
            r = await c.get(f"/servers/by_id/{server_id}/logs", params={"tail": tail})
            r.raise_for_status()
            return r.json()

    async def delete(self, server_id: int):
        async with self._c() as c:
            r = await c.delete(f"/servers/by_id/{server_id}")
            r.raise_for_status()
            return r.json()

    async def admin_users(self, admin_tg_user_id: int):
        async with self._c() as c:
            r = await c.get("/admin/users", params={"tg_user_id": admin_tg_user_id})
            r.raise_for_status()
            return r.json()

    async def ban(self, admin_tg_user_id: int, target_tg_user_id: int, banned: bool):
        async with self._c() as c:
            r = await c.post("/admin/ban", params={"tg_user_id": admin_tg_user_id, "target_tg_user_id": target_tg_user_id, "banned": banned})
            r.raise_for_status()
            return r.json()

    async def set_maintenance(self, admin_tg_user_id: int, enabled: bool, message: str=""):
        async with self._c() as c:
            r = await c.post("/system/maintenance", params={"tg_user_id": admin_tg_user_id, "enabled": enabled, "message": message})
            r.raise_for_status()
            return r.json()

    async def set_outage(self, admin_tg_user_id: int, enabled: bool, message: str=""):
        async with self._c() as c:
            r = await c.post("/system/outage", params={"tg_user_id": admin_tg_user_id, "enabled": enabled, "message": message})
            r.raise_for_status()
            return r.json()
