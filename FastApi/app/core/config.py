from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Always resolve .env relative to this file's location (FastApi/.env)
_ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"

class Settings(BaseSettings):
    APP_NAME: str = "Warehouse"
    APP_VERSION: str = "0.1.0"

    DEBUG: bool = False
    DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        extra="ignore"
    )
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()


