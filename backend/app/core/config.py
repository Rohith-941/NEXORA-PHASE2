
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./nexora.db"
    redis_url: str | None = None

    frontend_origin: str = "http://localhost:5173"

    nexora_secret_key: str

    groq_api_key: str | None = None
    openai_api_key: str | None = None

    llm_model: str = "openai/gpt-oss-120b"

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str
    smtp_password: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()

