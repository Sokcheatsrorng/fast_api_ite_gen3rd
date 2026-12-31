
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INTERNAL_SOURCE_FILE = BASE_DIR / "internal" / "source_files"

class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env.example", extra="ignore")

    DATABASE_URL: str
    SECRET_KEY: SecretStr
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 20
    REFRESH_TOKEN_EXPIRE_DAYS: int = 1
    INTERNAL_SOURCE_FILE: str 

settings = Settings()
print("Settings: ", settings)