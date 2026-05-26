from functools import lru_cache

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Re:Forma"
    environment: str = "development"
    database_url: str = Field(default="postgresql+psycopg://reforma:reforma@db:5432/reforma")
    bot_token: str = ""
    webapp_url: AnyHttpUrl | str = "http://localhost:5173"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    admin_token: str = "change-me"
    telegram_bot_username: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
