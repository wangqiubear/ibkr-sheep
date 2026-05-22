from __future__ import annotations

import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class GoAnalysisClient:
    """调用 Go Analysis 服务进行数据计算。"""

    def __init__(self) -> None:
        self._client: httpx.Client | None = None

    @property
    def base_url(self) -> str:
        return settings.go_analysis_base_url.rstrip("/")

    def _get_client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(
                base_url=self.base_url,
                timeout=settings.go_analysis_timeout_seconds,
            )
        return self._client

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def enrich_positions(
        self,
        positions: list[dict[str, Any]],
        quotes: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """将原始持仓和行情数据发送到 Go 服务，返回含当日盈亏的持仓。"""
        try:
            resp = self._get_client().post(
                "/api/analysis/positions/pnl",
                json={
                    "positions": positions,
                    "quotes": quotes,
                },
            )
            resp.raise_for_status()
            body = resp.json()
            data = body.get("data", {})
            return data.get("positions", positions)
        except Exception as exc:
            logger.warning("Go enrich_positions 调用失败，返回原始数据: %s", exc)
            return positions


go_client = GoAnalysisClient()
