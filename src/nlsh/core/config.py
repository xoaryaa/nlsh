from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir


@dataclass(frozen=True)
class Settings:
    sandbox_root: Path
    audit_log_path: Path


def get_settings() -> Settings:
    # Allow override for tests / power users
    env_root = os.environ.get("NLSH_ROOT")
    if env_root:
        sandbox_root = Path(env_root).expanduser().resolve()
    else:
        # Default sandbox under user data directory
        data_dir = Path(user_data_dir(appname="nlsh", appauthor="nlsh")).expanduser().resolve()
        sandbox_root = (data_dir / "sandbox").resolve()

    sandbox_root.mkdir(parents=True, exist_ok=True)
    audit_log_path = sandbox_root / "audit.jsonl"
    return Settings(sandbox_root=sandbox_root, audit_log_path=audit_log_path)
