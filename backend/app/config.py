from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    deepseek_api_key: str
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com"
    whisper_model: str = "small"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    data_dir: Path = Path("data/tasks")


def _read_env_file(env_path: Path) -> dict[str, str]:
    if not env_path.exists():
        return {}

    values: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def load_settings(env_path: str | Path = ".env") -> Settings:
    env_values = _read_env_file(Path(env_path))

    def get(name: str, default: str = "") -> str:
        return os.getenv(name) or env_values.get(name, default)

    return Settings(
        deepseek_api_key=get("DEEPSEEK_API_KEY"),
        deepseek_model=get("DEEPSEEK_MODEL", "deepseek-chat"),
        deepseek_base_url=get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/"),
        whisper_model=get("WHISPER_MODEL", "small"),
        whisper_device=get("WHISPER_DEVICE", "cpu"),
        whisper_compute_type=get("WHISPER_COMPUTE_TYPE", "int8"),
        data_dir=Path(get("DATA_DIR", "data/tasks")),
    )
