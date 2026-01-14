from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    BOT_TOKEN: str
    API_BASE_URL: str = "http://api:8080"
    SERVICE_TOKEN: str
    ADMIN_IDS: str = ""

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
