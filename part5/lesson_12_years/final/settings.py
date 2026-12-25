"""All settings of StayDesk in one place, checked at the start."""

from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Each name here is also the name of the variable."""

    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    stage: Literal["laptop", "test", "live"]
    google_cloud_location: str = "global"
    chats_db: str = "sqlite+aiosqlite:///chats.db"
    desk_password: SecretStr

    @field_validator("desk_password")
    @classmethod
    def long_enough(cls, value):
        if len(value.get_secret_value()) < 16:
            raise ValueError("use at least 16 characters")
        return value


settings = Settings()
