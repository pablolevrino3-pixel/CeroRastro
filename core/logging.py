"""Registro local de acciones de CeroRastro (solo auditoría)."""

import os
from datetime import datetime
from pathlib import Path


def log_directory() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", "")) / "CeroRastro" / "logs"


def log_path() -> Path:
    return log_directory() / "app.log"


def log_action(message: str) -> None:
    try:
        directory = log_directory()
        directory.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        with log_path().open("a", encoding="utf-8") as handle:
            handle.write(f"[{stamp}] {message}\n")
    except OSError:
        pass


def read_log(limit: int = 1000) -> str:
    try:
        lines = log_path().read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(lines[-limit:])
