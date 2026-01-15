from pydantic_settings import BaseSettings
from typing import Optional, List
import os
import json


class Settings(BaseSettings):
    # API Settings
    API_TITLE: str = "WhisperX API Service"
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/v1"

    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = False
    WORKERS: int = 1

    # WhisperX Settings
    WHISPERX_DEVICE: str = "cuda"
    WHISPERX_COMPUTE_TYPE: str = "float16"
    WHISPERX_DEFAULT_MODEL: str = "large-v2"
    WHISPERX_BATCH_SIZE: int = 16

    # Diarization Settings
    ENABLE_DIARIZATION: bool = False
    HF_TOKEN: Optional[str] = None

    # File Upload Settings
    MAX_FILE_SIZE: int = 5368709120  # 5G 限制
    ALLOWED_EXTENSIONS: set = {
        # Audio formats
        "mp3", "wav", "flac", "ogg", "m4a", "aac", "wma", "mpga",
        # Video formats (audio will be extracted)
        "mp4", "avi", "mov", "mkv", "flv", "wmv", "webm",
        "m4v", "mpg", "mpeg", "3gp", "ts"
    }
    UPLOAD_DIR: str = "uploads"

    # Model Cache
    MODEL_CACHE_DIR: str = "models"

    # CORS Settings
    ALLOWED_ORIGINS: str = '["*"]'

    # Logging
    LOG_LEVEL: str = "INFO"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse ALLOWED_ORIGINS JSON string to list"""
        try:
            return json.loads(self.ALLOWED_ORIGINS)
        except:
            return ["*"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
