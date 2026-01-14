from __future__ import annotations
import json
import httpx
from .base import ProvisionBackend, ProvisionedServer
from ..config import settings

DOCKER_API_VERSION = "v1.41"

class DockerBackend(ProvisionBackend):
    def __init__(self):
        self.base_url = settings.DOCKER_BASE_URL

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=f"{self.base_url}/{DOCKER_API_VERSION}", timeout=30.0)

    async def create(self, *, name: str, image: str, limits: dict, owner_tag: str) -> ProvisionedServer:
        async with self._client() as c:
            await c.post("/images/create", params={"fromImage": image})
            labels = {"mutehost.owner": owner_tag}
            host_cfg = {}
            if limits.get("memory_mb"):
                host_cfg["Memory"] = int(limits["memory_mb"]) * 1024 * 1024
            if limits.get("cpu"):
                host_cfg["CpuQuota"] = int(limits["cpu"]) * 100000
                host_cfg["CpuPeriod"] = 100000

            r = await c.post("/containers/create", json={
                "Image": image,
                "name": name,
                "Labels": labels,
                "HostConfig": host_cfg,
                "ExposedPorts": {"80/tcp": {}},
            }, params={"name": name})
            r.raise_for_status()
            cid = r.json()["Id"]
            await c.post(f"/containers/{cid}/start")
            return await self.get(cid)

    async def get(self, external_id: str) -> ProvisionedServer:
        async with self._client() as c:
            r = await c.get(f"/containers/{external_id}/json")
            r.raise_for_status()
            data = r.json()
            ports = (data.get("NetworkSettings", {}).get("Ports") or {})
            normalized_ports = {}
            for k, v in ports.items():
                if v and isinstance(v, list) and v[0].get("HostPort"):
                    normalized_ports[k] = int(v[0]["HostPort"])
            return ProvisionedServer({
                "id": external_id,
                "name": data.get("Name", "").lstrip("/"),
                "status": (data.get("State") or {}).get("Status", "unknown"),
                "image": data.get("Config", {}).get("Image", ""),
                "ports": normalized_ports,
            })

    async def list(self, *, owner_tag: str | None = None) -> list[ProvisionedServer]:
        filters = {}
        if owner_tag:
            filters = {"label": [f"mutehost.owner={owner_tag}"]}
        async with self._client() as c:
            params = {"all": 1}
            if filters:
                params["filters"] = json.dumps(filters)
            r = await c.get("/containers/json", params=params)
            r.raise_for_status()
            items = r.json()
            out = []
            for it in items:
                out.append(ProvisionedServer({
                    "id": it.get("Id"),
                    "name": (it.get("Names") or [""])[0].lstrip("/"),
                    "status": it.get("State") or it.get("Status") or "unknown",
                    "image": it.get("Image", ""),
                    "ports": {},
                }))
            return out

    async def delete(self, external_id: str) -> None:
        async with self._client() as c:
            await c.delete(f"/containers/{external_id}", params={"force": 1})

    async def power(self, external_id: str, action: str) -> None:
        action = action.lower()
        async with self._client() as c:
            if action == "start":
                await c.post(f"/containers/{external_id}/start")
            elif action == "stop":
                await c.post(f"/containers/{external_id}/stop")
            elif action == "restart":
                await c.post(f"/containers/{external_id}/restart")
            else:
                raise ValueError("unsupported action")

    async def logs(self, external_id: str, tail: int = 100) -> str:
        async with self._client() as c:
            r = await c.get(f"/containers/{external_id}/logs", params={"stdout": 1, "stderr": 1, "tail": tail})
            r.raise_for_status()
            return r.text
