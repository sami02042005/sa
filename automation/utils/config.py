"""Configuration centralisée; aucune donnée secrète n'est codée en dur."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - dotenv est installé par requirements.txt
    pass


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    headless: bool
    username: str
    password: str
    locked_username: str
    performance_username: str
    page_load_threshold_ms: int
    page_load_timeout_seconds: int
    wait_timeout_seconds: int
    screenshot_dir: Path
    remote_url: str | None


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    return Settings(
        base_url=os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/"),
        browser=os.getenv("BROWSER", "chrome").strip().lower(),
        headless=_bool_env("HEADLESS", True),
        username=os.getenv("STANDARD_USERNAME", "standard_user"),
        password=os.getenv("STANDARD_PASSWORD", "secret_sauce"),
        locked_username=os.getenv("LOCKED_USERNAME", "locked_out_user"),
        performance_username=os.getenv("PERFORMANCE_USERNAME", "performance_glitch_user"),
        page_load_threshold_ms=int(os.getenv("PAGE_LOAD_THRESHOLD_MS", "10000")),
        page_load_timeout_seconds=int(os.getenv("PAGE_LOAD_TIMEOUT_SECONDS", "45")),
        wait_timeout_seconds=int(os.getenv("WAIT_TIMEOUT_SECONDS", "15")),
        screenshot_dir=Path(os.getenv("SCREENSHOT_DIR", "reports/screenshots")),
        remote_url=os.getenv("SELENIUM_REMOTE_URL") or None,
    )


settings = load_settings()
