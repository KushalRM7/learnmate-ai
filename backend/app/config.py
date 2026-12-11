from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LEARNMATE AI"
    app_env: str = "development"
    debug: bool = True

    database_url: str = "sqlite:///./learnmate.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    ai_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    speech_provider: str = "browser"
    bhashini_user_id: str = ""
    bhashini_api_key: str = ""
    bhashini_inference_api_key: str = ""

    max_upload_size_mb: int = 20
    upload_dir: str = "./uploads"
    static_dir: str = ""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def has_gemini_key(self) -> bool:
        return bool(self.gemini_api_key and self.gemini_api_key.strip())


settings = Settings()
