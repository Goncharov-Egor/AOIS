from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_key: str = "dev-api-key"
    
    # Database
    database_url: str = "postgresql+asyncpg://aois:aois_password@localhost:5432/aois_db"
    database_url_sync: str = "postgresql://aois:aois_password@localhost:5432/aois_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # OpenAI
    openai_api_key: str = ""
    agent_model: str = "gpt-4o-mini"
    spec_model: str = "gpt-4o"
    
    # External APIs
    newsapi_key: str = ""
    producthunt_token: str = ""
    
    # Pipeline settings
    min_signals_for_opportunity: int = 1
    min_sources_for_opportunity: int = 1
    max_raw_items_per_story: int = 10
    
    class Config:
        env_file = "../.env"
        extra = "ignore"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
