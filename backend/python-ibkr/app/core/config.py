from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_project_root = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    """运行配置。

    注意：真实 .env 不允许提交 Git；这里只读取本地环境。
    """

    model_config = SettingsConfigDict(
        env_file=str(_project_root / ".env"),
        extra="ignore",
    )

    app_env: Literal["debug", "release"] = Field(default="debug", alias="APP_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    cors_origins: list[str] = [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:5174",
        "http://localhost:5174",
    ]

    ibkr_env: Literal["paper", "live"] = Field(default="paper", alias="IBKR_ENV")
    ibkr_account_id: str = Field(default="", alias="IBKR_ACCOUNT_ID")
    ibkr_api_base_url: str = Field(default="", alias="IBKR_API_BASE_URL")
    ibkr_api_timeout_seconds: float = Field(default=15.0, alias="IBKR_API_TIMEOUT_SECONDS")

    go_analysis_base_url: str = Field(default="http://127.0.0.1:8010", alias="GO_ANALYSIS_BASE_URL")
    go_analysis_timeout_seconds: float = Field(default=10.0, alias="GO_ANALYSIS_TIMEOUT_SECONDS")

    ibkr_gateway_port: int = Field(default=5000, alias="IBKR_GATEWAY_PORT")
    ibkr_gateway_startup_timeout: float = Field(default=60.0, alias="IBKR_GATEWAY_STARTUP_TIMEOUT")
    ibkr_gateway_health_interval: float = Field(default=2.0, alias="IBKR_GATEWAY_HEALTH_INTERVAL")

    enable_live_trading: bool = Field(default=False, alias="ENABLE_LIVE_TRADING")
    enable_log_export: bool = Field(default=False, alias="ENABLE_LOG_EXPORT")
    enable_mock_data: bool = Field(default=True, alias="ENABLE_MOCK_DATA")
    auto_start_gateway: bool = Field(default=True, alias="AUTO_START_GATEWAY")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
