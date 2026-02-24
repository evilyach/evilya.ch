import logging
from pathlib import Path

from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseModel):
    url: str = "postgresql+asyncpg://blog:blogpass@localhost:5432/blog"


class LogSettings(BaseModel):
    dir: Path = Path("logs")
    file: str = "app.log"
    format: str = "%(asctime)s %(levelname)-8s %(name)s  %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    max_bytes: int = 10 * 1024 * 1024  # 10 MB
    backup_count: int = 5
    level: int | str = 20  # 10=DEBUG, 20=INFO, 30=WARNING, 40=ERROR

    @field_validator("level", mode="before")
    @classmethod
    def parse_log_level(cls, v: int | str) -> int:
        if isinstance(v, int):
            return v
        level = logging.getLevelNamesMapping().get(v.upper())
        if level is not None:
            return level
        if v.isdigit():
            return int(v)
        raise ValueError(f"Invalid log level {v!r}: use an integer (20) or name (INFO)")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(yaml_file="config.yaml", extra="ignore")

    database: DatabaseSettings = DatabaseSettings()
    log: LogSettings = LogSettings()

    secret_key: str
    ip_salt: str

    admin_username: str = "admin"
    admin_password_hash: str

    site_title: str = "My Personal Website"
    site_url: str = "http://localhost:8000"
    site_description: str = "Personal blog and resume"

    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24


settings = Settings()
