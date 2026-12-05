from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    app_env: Literal['development', 'test', 'production'] = 'development'
    database_url: str = f'sqlite:///{(ROOT / "data/webintentos.db").as_posix()}'
    session_secret: SecretStr
    session_ttl_seconds: int = Field(default=28800, ge=60, le=86400)
    cookie_secure: bool = False
    frontend_origin: str = 'http://localhost:5173'
    simulated_payments_only: bool = True
    approval_ttl_seconds: int = Field(default=300, ge=1, le=900)

    @model_validator(mode='after')
    def safe_configuration(self):
        if len(self.session_secret.get_secret_value()) < 32:
            raise ValueError('SESSION_SECRET must contain at least 32 characters')
        if not self.simulated_payments_only:
            raise ValueError('Only simulated payments are supported')
        if not self.database_url.startswith('sqlite:///'):
            raise ValueError('Only SQLite is tested and supported in Task 01')
        if self.frontend_origin not in {'http://localhost:5173', 'http://localhost:8000'}:
            if self.app_env != 'production' or not self.frontend_origin.startswith('https://'):
                raise ValueError('Use the documented localhost origin or an exact HTTPS production origin')
        if self.app_env == 'production' and (not self.cookie_secure or not self.frontend_origin.startswith('https://')):
            raise ValueError('Production requires HTTPS origin and Secure cookies')
        return self
