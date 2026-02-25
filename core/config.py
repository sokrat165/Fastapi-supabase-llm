# src/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, HTTPBearer
from typing import Optional
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
http_bearer = HTTPBearer()

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    SUPABASE_DB_URL: str

    # Authentication
    SECRET_KEY: str | None = "change-this-to-a-very-long-random-string-64+chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    GROQ_API_BASE_URL : str="https://api.groq.com/v1"

    # External clients / APIs
    COHERE_API_KEY: str
    GROQ_API_KEY: str

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

def get_settings():
    return Settings()


# Create settings instance
settings = get_settings()

# Aliases for convenience
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

print("DATABASE_URL =", settings.DATABASE_URL)
print("GROQ_API_KEY =", settings.GROQ_API_KEY)