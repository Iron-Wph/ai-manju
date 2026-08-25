from __future__ import annotations

import os
from dataclasses import dataclass


def load_user_environment(name: str) -> str | None:
    value = os.getenv(name)
    if value:
        return value.strip()
    if os.name != "nt":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            value, _ = winreg.QueryValueEx(key, name)
            return str(value).strip() or None
    except (FileNotFoundError, OSError):
        return None


@dataclass(frozen=True)
class Settings:
    api_key: str
    api_base: str = "https://apihub.agnes-ai.com"
    request_timeout_s: float = 90.0
    poll_interval_s: float = 10.0
    video_timeout_s: float = 1800.0

    @classmethod
    def from_environment(cls) -> "Settings":
        api_key = load_user_environment("AGNES_API_KEY")
        if not api_key:
            raise RuntimeError(
                "AGNES_API_KEY 未配置。请设置 Windows 用户环境变量后重试。"
            )
        api_base = (
            load_user_environment("AGNES_API_BASE")
            or "https://apihub.agnes-ai.com"
        )
        return cls(api_key=api_key, api_base=api_base.rstrip("/"))
