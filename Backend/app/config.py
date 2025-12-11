"""
Configuration settings for the application.
Uses environment variables with sensible defaults.
"""
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # OpenAI API
    openai_api_key: str

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # File Upload
    max_file_size_mb: int = 10
    allowed_extensions: list[str] = [".pdf", ".txt"]

    # Chunking
    chunk_size: int = 500
    chunk_overlap: int = 100

    # Retrieval
    top_k_chunks: int = 3

    # Embedding
    embedding_model: Literal["openai", "local"] = "local"
    local_embedding_model: str = "all-MiniLM-L6-v2"
    vector_dimension: int = 384
    embedding_dimension: int | None = None  # actual dimension detected or override

    # Vector store backend
    use_pgvector: bool = False
    pg_dsn: str | None = None

    # JWT auth
    jwt_secret: str = "changeme"
    jwt_expires_minutes: int = 60

    # LLM
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.1

    # Paths
    upload_dir: str = "uploads"
    vector_store_dir: str = "vector_store"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()

