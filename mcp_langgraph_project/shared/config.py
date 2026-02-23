from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', case_sensitive=False, extra='ignore')
    openai_api_key: str = 'sk-change-me'
    openai_model: str = 'gpt-4o'
    openai_api_base: str = 'https://openrouter.ai/api/v1'
    mcp_server_host: str = 'localhost'
    mcp_server_port: int = 8000
    mcp_server_url: str = 'http://localhost:8000/sse'
    database_url: str = 'sqlite+aiosqlite:///./data/assistant.db'
    search_api_key: str = 'change-me'
    search_provider: str = 'tavily'
    custom_api_url: str = 'https://api.example.com/v1'
    custom_api_key: str = 'change-me'
    log_level: str = 'INFO'
    max_iterations: int = 10

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
settings = get_settings()
