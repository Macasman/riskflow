import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import List

# Load .env file before creating settings
env_file = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_file)

class Settings(BaseSettings):
    """Application configuration"""
    
    # Database components (will be read from environment variables)
    DB_USER: str = "sa"
    DB_PASSWORD: str = "YourPassword"
    DB_HOST: str = "localhost"
    DB_PORT: str = "1433"
    DB_NAME: str = "RiskFlow"
    DB_DRIVER: str = "ODBC Driver 17 for SQL Server"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # App
    APP_NAME: str = "RiskFlow"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    
    class Config:
        case_sensitive = True
        # Don't forbid extra inputs
        extra = "ignore"

# Create singleton instance
_settings = Settings()

# Build DATABASE_URL after settings initialization
def get_database_url() -> str:
    """Build DATABASE_URL from components"""
    password = _settings.DB_PASSWORD.replace("@", "%40")
    return f"mssql+pyodbc://{_settings.DB_USER}:{password}@{_settings.DB_HOST},{_settings.DB_PORT}/{_settings.DB_NAME}?driver={_settings.DB_DRIVER}"

# Export both
settings = _settings
DATABASE_URL = get_database_url()
