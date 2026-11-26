from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# .env كاين فجذر المشروع
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    app_env: str = Field(default="development", alias="APP_ENV")
    mysql_host: str = Field(default="localhost", alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, alias="MYSQL_PORT")
    mysql_user: str = Field(default="reclasense", alias="MYSQL_USER")
    mysql_password: str = Field(default="", alias="MYSQL_PASSWORD")
    mysql_db: str = Field(default="reclasense", alias="MYSQL_DB")
    jwt_secret: str = Field(default="change-me-super-secret", alias="JWT_SECRET")
    confidence_threshold: float = Field(default=0.75, alias="CONFIDENCE_THRESHOLD")
    seed_admin_password: str = Field(default="", alias="SEED_ADMIN_PASSWORD")

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()