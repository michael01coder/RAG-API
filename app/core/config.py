import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

DEFAULT_CORS_ORIGINS = (  
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173"
)


def _get_float_env(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return float(raw.strip())


def _get_int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return int(raw.strip())


def _get_cors_origins_env(name: str, default: str) -> tuple[str, ...]:  
    raw = os.getenv(name)
    source = raw if raw is not None and raw.strip() else default
    origins = tuple(origin.strip().rstrip("/") for origin in source.split(",") if origin.strip())
    return origins or tuple(origin.strip().rstrip("/") for origin in default.split(","))


@dataclass(frozen=True)
class Settings:
    database_url: str
    ollama_base_url: str
    ollama_model: str
    ollama_timeout_seconds: float
    ollama_temperature: float
    default_chunk_size: int
    default_chunk_overlap: int
    default_search_limit: int
    default_ask_limit: int
    cors_origins: tuple[str, ...]  


def load_settings() -> Settings:
    database_url = (os.getenv("DATABASE_URL") or "").strip()
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set.")

    ollama_base_url = (os.getenv("OLLAMA_BASE_URL") or "http://localhost:11434").strip().rstrip("/")
    ollama_model = (os.getenv("OLLAMA_MODEL") or "llama3.2:3b").strip()

    return Settings(
        database_url=database_url,
        ollama_base_url=ollama_base_url,
        ollama_model=ollama_model,
        ollama_timeout_seconds=_get_float_env("OLLAMA_TIMEOUT_SECONDS", 120.0),
        ollama_temperature=_get_float_env("OLLAMA_TEMPERATURE", 0.2),
        default_chunk_size=_get_int_env("DEFAULT_CHUNK_SIZE", 500),
        default_chunk_overlap=_get_int_env("DEFAULT_CHUNK_OVERLAP", 50),
        default_search_limit=_get_int_env("DEFAULT_SEARCH_LIMIT", 5),
        default_ask_limit=_get_int_env("DEFAULT_ASK_LIMIT", 4),
        cors_origins=_get_cors_origins_env("CORS_ORIGINS", DEFAULT_CORS_ORIGINS),  
    )


settings = load_settings()