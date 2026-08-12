from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    username: str
    password: str
    log_file: str
    max_workers: int = Field(default=8, gt=0, le=32)

    model_config = {
        'env_file': Path(__file__).parent / '.env',
        'env_file_encoding': 'utf-8'
    }



settings = Settings()