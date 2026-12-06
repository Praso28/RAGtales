from pydantic_settings import BaseSettings, SettingsConfigDict
import os
import logging
from pydantic import field_validator, model_validator
from typing import List, Optional, Any

logger = logging.getLogger(__name__)

INSECURE_DEFAULT_SECRET_KEY = "default_secret_key_change_in_production"

class Settings(BaseSettings):
    PROJECT_NAME: str = "RAGtales RAG System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # "production" enforces a real SECRET_KEY. Render sets RENDER=true on every
    # service, so deployments there count as production unless overridden.
    ENVIRONMENT: str = "production" if os.getenv("RENDER") else "development"

    # Comma-separated list of origins allowed to call the API from a browser.
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,https://frontend-eight-eosin-72.vercel.app"

    # Upload limits
    MAX_UPLOAD_MB: int = 20
    
    # Database
    POSTGRES_USER: Optional[str] = "postgres"
    POSTGRES_PASSWORD: Optional[str] = "postgres"
    POSTGRES_DB: Optional[str] = "pensive_db"
    DATABASE_URL: str
    
    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Any) -> Any:
        if isinstance(v, str):
            if v.startswith("postgres://"):
                return v.replace("postgres://", "postgresql+asyncpg://", 1)
            elif v.startswith("postgresql://") and not v.startswith("postgresql+asyncpg://"):
                return v.replace("postgresql://", "postgresql+asyncpg://", 1)
        return v
    
    # ChromaDB
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    
    # Security
    SECRET_KEY: str = INSECURE_DEFAULT_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Azure Phi-4 Configuration
    PHI4_API_KEY: Optional[str] = None
    PHI4_ENDPOINT: str = "https://apistoopen.services.ai.azure.com/openai/v1"
    PHI4_DEPLOYMENT: str = "Phi-4"

    # Multi-LLM Configuration
    LLM_PROVIDER: str = "phi4" # Default provider: phi4, gemini, openai, ollama
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"

    # Humanizer Configuration
    HUMANIZER_API_KEY: Optional[str] = None
    HUMANIZER_API_URL: Optional[str] = None
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @model_validator(mode="after")
    def check_secret_key(self) -> "Settings":
        insecure = self.SECRET_KEY == INSECURE_DEFAULT_SECRET_KEY or len(self.SECRET_KEY) < 32
        if insecure:
            if self.ENVIRONMENT.lower() == "production":
                raise ValueError(
                    "SECRET_KEY must be set to a random value of at least 32 characters in production "
                    "(e.g. `python -c \"import secrets; print(secrets.token_urlsafe(48))\"`)."
                )
            logger.warning("Using an insecure SECRET_KEY; set SECRET_KEY before deploying.")
        return self

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
