from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://blog:blogpass@localhost:5432/blog"
    secret_key: str = "change-me"
    ip_salt: str = "change-me-too"

    admin_username: str = "admin"
    admin_password_hash: str = ""

    site_title: str = "My Personal Website"
    site_url: str = "http://localhost:8000"
    site_description: str = "Personal blog and resume"

    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24


settings = Settings()
