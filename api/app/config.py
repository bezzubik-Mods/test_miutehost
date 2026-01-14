from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    SERVICE_TOKEN: str
    ADMIN_IDS: str = ""

    DATABASE_URL: str = "sqlite+aiosqlite:////data/db.sqlite3"
    PUBLIC_BASE_URL: str = "http://localhost:8080"

    PROVISION_BACKEND: str = "docker"  # docker | pterodactyl

    DOCKER_BASE_URL: str = "unix:///var/run/docker.sock"

    PTERO_URL: str | None = None
    PTERO_APP_KEY: str | None = None
    PTERO_DEFAULT_LOCATION: int = 1
    PTERO_DEFAULT_NEST: int = 1
    PTERO_DEFAULT_EGG: int = 1
    PTERO_DEFAULT_DOCKER_IMAGE: str = "ghcr.io/pterodactyl/yolks:alpine"
    PTERO_DEFAULT_STARTUP: str = "sh /entrypoint.sh"

settings = Settings()

def admin_ids() -> set[int]:
    ids: set[int] = set()
    for part in (settings.ADMIN_IDS or "").split(","):
        part = part.strip()
        if part:
            try:
                ids.add(int(part))
            except ValueError:
                pass
    return ids
