import logging
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://blog:blogpass@localhost:5432/blog"
    secret_key: str
    ip_salt: str

    admin_username: str = "admin"
    admin_password_hash: str

    site_title: str = "My Personal Website"
    site_url: str = "http://localhost:8000"
    site_description: str = "Personal blog and resume"

    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24

    log_dir: Path = Path("logs")
    log_file: str = "app.log"
    log_format: str = "%(asctime)s %(levelname)-8s %(name)s  %(message)s"
    log_date_format: str = "%Y-%m-%d %H:%M:%S"
    log_max_bytes: int = 10 * 1024 * 1024  # 10 MB
    log_backup_count: int = 5
    log_level: int | str = 20  # 10=DEBUG, 20=INFO, 30=WARNING, 40=ERROR

    @field_validator("log_level", mode="before")
    @classmethod
    def parse_log_level(cls, v: int | str) -> int:
        if isinstance(v, int):
            return v

        level = logging.getLevelNamesMapping().get(v.upper())
        if level:
            return level
        if v.isdigit():
            return int(v)

        raise ValueError(f"Invalid log level {v!r}: use an integer (20) or name (INFO)")


settings = Settings()
