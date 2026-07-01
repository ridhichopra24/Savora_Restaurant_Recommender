from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://postgres:postgres@localhost:5432/restaurant_db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    app_name: str = "Hybrid Restaurant Recommendation Platform"

    # ML artifact paths
    model_dir: str = "app/ml/artifacts"
    embedding_model: str = "all-MiniLM-L6-v2"

    # Hybrid weights (must sum to 1.0)
    w_collaborative: float = 0.35
    w_content: float = 0.30
    w_sentiment: float = 0.20
    w_location: float = 0.15

    # Auth
    jwt_secret: str = "change-me-in-production-please-use-a-long-random-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 30

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
