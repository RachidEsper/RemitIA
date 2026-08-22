from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _boolean(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    db_path: Path
    upload_dir: Path
    qvac_base_url: str
    qvac_provider: str
    demo_mode: bool
    strict_local_ai: bool
    qvac_timeout_seconds: float

    @classmethod
    def from_env(cls) -> "Settings":
        repo_root = Path(__file__).resolve().parents[3]
        return cls(
            repo_root=repo_root,
            db_path=Path(os.getenv("REMITIA_DB_PATH", str(repo_root / "runtime/remitia.db"))),
            upload_dir=Path(os.getenv("REMITIA_UPLOAD_DIR", str(repo_root / "runtime/uploads"))),
            qvac_base_url=os.getenv("QVAC_BASE_URL", "http://127.0.0.1:8787").rstrip("/"),
            qvac_provider=os.getenv("REMITIA_QVAC_PROVIDER", "fake").strip().lower(),
            demo_mode=_boolean("REMITIA_DEMO_MODE", True),
            strict_local_ai=_boolean("REMITIA_STRICT_LOCAL_AI", False),
            qvac_timeout_seconds=float(os.getenv("REMITIA_QVAC_TIMEOUT_SECONDS", "60")),
        )

