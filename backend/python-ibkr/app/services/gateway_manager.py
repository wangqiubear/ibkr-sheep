from __future__ import annotations

import logging
import os
import subprocess
import time
from pathlib import Path

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

_project_root = Path(__file__).resolve().parents[4]
_gateway_root = _project_root / "private" / "ibkr" / "gateway"


class GatewayManager:
    """管理 IBKR Client Portal Gateway 的完整生命周期。"""

    def __init__(self) -> None:
        self._process: subprocess.Popen | None = None

    # ------------------------------------------------------------------
    # 路径与 URL
    # ------------------------------------------------------------------

    @property
    def gateway_root(self) -> Path:
        return _gateway_root

    @property
    def config_file(self) -> str:
        return str(_gateway_root / "root" / "conf.yaml")

    @property
    def base_url(self) -> str:
        return f"https://localhost:{settings.ibkr_gateway_port}"

    @property
    def login_url(self) -> str:
        """用户在浏览器中打开此地址完成 IBKR 登录。"""
        return f"{self.base_url}/"

    # ------------------------------------------------------------------
    # 安装检测
    # ------------------------------------------------------------------

    def is_installed(self) -> bool:
        return _gateway_root.exists() and (self.gateway_root / "bin").exists()

    # ------------------------------------------------------------------
    # 进程状态
    # ------------------------------------------------------------------

    def is_running(self) -> bool:
        if self._process is not None:
            return self._process.poll() is None
        return False

    @property
    def pid(self) -> int | None:
        if self._process is not None and self._process.poll() is None:
            return self._process.pid
        return None

    # ------------------------------------------------------------------
    # 启动
    # ------------------------------------------------------------------

    def start(self) -> bool:
        """启动 Gateway 进程。返回 True 表示进程已启动（或已在运行）。"""
        if not self.is_installed():
            logger.warning("Gateway not found at %s", _gateway_root)
            return False

        if self.is_running():
            logger.info("Gateway is already running (pid=%s)", self._process.pid)
            return True

        config_path = str(_gateway_root / "root") + os.sep
        runtime_path = (
            f"{config_path};"
            f"dist\\ibgroup.web.core.iblink.router.clientportal.gw.jar;"
            f"build\\lib\\runtime\\*"
        )

        cmd = [
            "java",
            "-server",
            "-Dvertx.disableDnsResolver=true",
            "-Djava.net.preferIPv4Stack=true",
            "-Dvertx.logger-delegate-factory-class-name=io.vertx.core.logging.SLF4JLogDelegateFactory",
            "-Dnologback.statusListenerClass=ch.qos.logback.core.status.OnConsoleStatusListener",
            "-Dnolog4j.debug=true",
            "-Dnolog4j2.debug=true",
            "-classpath", runtime_path,
            "ibgroup.web.core.clientportal.gw.GatewayStart",
        ]

        log_dir = _project_root / "private" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        gateway_log = open(str(log_dir / "gateway.log"), "w")

        logger.info("Starting IBKR Gateway: %s", _gateway_root)
        try:
            self._process = subprocess.Popen(
                cmd,
                cwd=str(_gateway_root),
                stdin=subprocess.DEVNULL,
                stdout=gateway_log,
                stderr=gateway_log,
            )
            logger.info("Gateway started (pid=%s), waiting for it to be ready...", self._process.pid)
            return True
        except Exception as exc:
            logger.error("Failed to start Gateway: %s", exc)
            return False

    # ------------------------------------------------------------------
    # 停止
    # ------------------------------------------------------------------

    def stop(self) -> None:
        if self._process is None:
            return
        if self._process.poll() is None:
            logger.info("Stopping Gateway (pid=%s)...", self._process.pid)
            self._process.terminate()
            try:
                self._process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self._process.kill()
        self._process = None

    # ------------------------------------------------------------------
    # 健康探测
    # ------------------------------------------------------------------

    def health_check(self) -> dict:
        """快速探测 Gateway 是否可达。不检查 IBKR 认证状态。"""
        try:
            client = httpx.Client(
                base_url=self.base_url,
                timeout=5.0,
                verify=False,
                follow_redirects=False,
            )
            resp = client.get("/")
            client.close()
            return {
                "reachable": resp.status_code < 500,
                "status_code": resp.status_code,
                "message": "Gateway 可达。" if resp.status_code < 500 else f"Gateway 返回 {resp.status_code}。",
            }
        except httpx.ConnectError:
            return {"reachable": False, "status_code": None, "message": "无法连接 Gateway，进程可能尚未就绪。"}
        except Exception as exc:
            return {"reachable": False, "status_code": None, "message": str(exc)}

    def wait_ready(self, timeout: float | None = None) -> dict:
        """阻塞等待 Gateway 就绪，可设置超时（秒）。默认使用配置值。"""
        if timeout is None:
            timeout = settings.ibkr_gateway_startup_timeout

        interval = settings.ibkr_gateway_health_interval
        deadline = time.monotonic() + timeout

        logger.info("Waiting for Gateway readiness (timeout=%.0fs, interval=%.1fs)...", timeout, interval)

        while time.monotonic() < deadline:
            result = self.health_check()
            if result["reachable"]:
                logger.info("Gateway is reachable after %.1fs.", timeout - (deadline - time.monotonic()))
                return result
            time.sleep(interval)

        logger.warning("Gateway did not become reachable within %.0fs.", timeout)
        return {"reachable": False, "status_code": None, "message": f"Gateway 在 {timeout}s 内未就绪。"}

    # ------------------------------------------------------------------
    # 综合状态
    # ------------------------------------------------------------------

    def full_status(self) -> dict:
        """返回完整的 Gateway 状态快照，供 API 和日志使用。"""
        installed = self.is_installed()
        running = self.is_running()
        pid = self.pid

        if not installed:
            return {
                "installed": False,
                "running": False,
                "pid": None,
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "login_url": self.login_url,
                "message": "IBKR Gateway 未安装。请将 Gateway 放入 private/ibkr/gateway/。",
            }

        if not running:
            return {
                "installed": True,
                "running": False,
                "pid": None,
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "login_url": self.login_url,
                "message": "Gateway 进程未运行。请启动 Gateway 或设置 AUTO_START_GATEWAY=true。",
            }

        health = self.health_check()
        if not health["reachable"]:
            return {
                "installed": True,
                "running": True,
                "pid": pid,
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "login_url": self.login_url,
                "message": f"Gateway 进程运行中 (pid={pid})，但 HTTP 服务尚未就绪。请稍候。",
            }

        return {
            "installed": True,
            "running": True,
            "pid": pid,
            "reachable": True,
            "authenticated": False,
            "connected": False,
            "login_url": self.login_url,
            "message": f"Gateway 已就绪。请在浏览器中打开 {self.login_url} 完成 IBKR 登录。",
        }


gateway_manager = GatewayManager()
