from .docker_backend import DockerBackend
from .pterodactyl_backend import PterodactylBackend
from ..config import settings

def get_backend():
    b = (settings.PROVISION_BACKEND or "docker").lower()
    if b == "docker":
        return DockerBackend()
    if b == "pterodactyl":
        return PterodactylBackend()
    raise ValueError("Unknown PROVISION_BACKEND")
