"""
Configuration centralisée de l'API, lue depuis les variables d'environnement.
Ne jamais mettre de secret en dur ici : tout passe par .env (voir .env.example).
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    api_port: int = 8000

    # Base de données
    database_url: str = "postgresql+asyncpg://welyne:changeme@db:5432/welyne_one"

    # Redis / Celery
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"

    # Auth
    jwt_secret: str = "changeme-generate-a-real-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480

    # LLM (passerelle — voir worker/llm_gateway)
    groq_api_key: str | None = None
    gemini_api_key: str | None = None
    mistral_api_key: str | None = None
    ollama_base_url: str = "http://ollama:11434"
    model_judge: str = "llama-3.3-70b-versatile"
    model_extract: str = "llama-3.1-8b-instant"

    # Observabilité
    langfuse_host: str = "http://langfuse:3000"
    langfuse_public_key: str | None = None
    langfuse_secret_key: str | None = None

    # Conformité (§7)
    pii_mask_salt: str = "changeme-random-salt"


@lru_cache
def get_settings() -> Settings:
    return Settings()
