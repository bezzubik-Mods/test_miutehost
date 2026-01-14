from __future__ import annotations
import httpx
from .base import ProvisionBackend, ProvisionedServer
from ..config import settings

class PterodactylBackend(ProvisionBackend):
    def __init__(self):
        if not settings.PTERO_URL or not settings.PTERO_APP_KEY:
            raise RuntimeError("Pterodactyl not configured (PTERO_URL/PTERO_APP_KEY)")
        self.base = settings.PTERO_URL.rstrip("/")
        self.key = settings.PTERO_APP_KEY

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=f"{self.base}/api/application",
            headers={
                "Authorization": f"Bearer {self.key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    async def create(self, *, name: str, image: str, limits: dict, owner_tag: str) -> ProvisionedServer:
        payload = {
            "name": name,
            "external_id": owner_tag,
            "user": 1,  # TODO: map tg user -> panel user
            "egg": settings.PTERO_DEFAULT_EGG,
            "docker_image": settings.PTERO_DEFAULT_DOCKER_IMAGE,
            "startup": settings.PTERO_DEFAULT_STARTUP,
            "environment": {"SERVER_JARFILE": "server.jar"},
            "limits": {
                "memory": int(limits.get("memory_mb", 512)),
                "swap": 0,
                "disk": int(limits.get("disk_mb", 1024)),
                "io": 500,
                "cpu": int(limits.get("cpu", 1)) * 100,
            },
            "feature_limits": {"databases": 0, "allocations": 1, "backups": 0},
            "deploy": {"locations": [settings.PTERO_DEFAULT_LOCATION], "dedicated_ip": False, "port_range": []},
            "start_on_completion": True,
        }
        async with self._client() as c:
            r = await c.post("/servers", json=payload)
            r.raise_for_status()
            a = r.json()["attributes"]
            return ProvisionedServer({"id": str(a["id"]), "name": a["name"], "status": "creating", "image": a.get("docker_image",""), "ports": {}})

    async def get(self, external_id: str) -> ProvisionedServer:
        async with self._client() as c:
            r = await c.get(f"/servers/{external_id}")
            r.raise_for_status()
            a = r.json()["attributes"]
            return ProvisionedServer({"id": str(a["id"]), "name": a["name"], "status": a.get("status") or "unknown", "image": "", "ports": {}})

    async def list(self, *, owner_tag: str | None = None) -> list[ProvisionedServer]:
        async with self._client() as c:
            r = await c.get("/servers")
            r.raise_for_status()
            out = []
            for item in r.json().get("data", []):
                a = item.get("attributes", {})
                if owner_tag and str(a.get("external_id")) != owner_tag:
                    continue
                out.append(ProvisionedServer({"id": str(a.get("id")), "name": a.get("name",""), "status": a.get("status") or "unknown", "image": "", "ports": {}}))
            return out

    async def delete(self, external_id: str) -> None:
        async with self._client() as c:
            r = await c.delete(f"/servers/{external_id}")
            r.raise_for_status()

    async def power(self, external_id: str, action: str) -> None:
        raise NotImplementedError("Power actions need Client API/websocket integration for your panel.")

    async def logs(self, external_id: str, tail: int = 100) -> str:
        raise NotImplementedError("Logs need Client API/websocket integration for your panel.")
