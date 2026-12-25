from enum import StrEnum
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "Dellivery NDR Rescue"
    ENVIRONMENT: Environment = Environment.LOCAL
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    MONGODB_URI: SecretStr = SecretStr("mongodb://localhost:27017")
    MONGODB_DATABASE: str = "ndr_rescue"

    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173"]


settings = Settings()
