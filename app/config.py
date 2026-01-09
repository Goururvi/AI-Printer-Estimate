from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Print Estimator API"
    api_key: str = "dev-api-key-change-in-production"
    openai_api_key: str = ""
    openai_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4"
    mock_mode: bool = True  # Use mock LLM extraction (no API calls)
    database_url: str = "sqlite:///./print_estimator.db"

    # Email configuration
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    email_enabled: bool = False

    # Pricing configuration
    digital_threshold: int = 500  # Below this = digital, above = offset
    rush_multiplier: float = 1.5
    rush_days_threshold: int = 3
    margin_percent: float = 0.30

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
