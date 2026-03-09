from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv() -> None:
    env_path = Path(".env")
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.lower() == "true"


_load_dotenv()


@dataclass(frozen=True)
class Settings:
    base_url: str
    headed: bool
    slow_mo: int
    timeout: int
    browsers: list[str]
    selected_scenarios: list[str]


settings = Settings(
    base_url=os.getenv("BASE_URL", "https://app.staging.shipsticks.com"),
    headed=_as_bool(os.getenv("HEADED")),
    slow_mo=int(os.getenv("SLOW_MO", "0")),
    timeout=int(os.getenv("TIMEOUT", "30000")),
    browsers=[name.strip() for name in os.getenv("BROWSERS", "chromium").split(",") if name.strip()],
    selected_scenarios=[name.strip() for name in os.getenv("SCENARIOS", "").split(",") if name.strip()],
)
