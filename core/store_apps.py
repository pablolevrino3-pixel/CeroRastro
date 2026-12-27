"""Apps de Microsoft Store (Appx): enumeración y desinstalación.

Se deja como preparación para la v2 (el diseño las deja fuera de la v1).
No está integrado en la tabla de programas todavía: úsalo directamente o
conéctalo a la UI cuando quieras cubrir las apps de Store.
"""

import json
import subprocess
from pathlib import Path

from core.models import InstalledPackage, InstalledProgram


class InstalledPackage(InstalledProgram):
    """Programa de Store: añade PackageFamilyName para Remove-AppxPackage."""

    package_family_name: str = ""


def _run_powershell(script: str) -> list[dict]:
    try:
        completed = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=90,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.SubprocessError):
        return []

    output = (completed.stdout or "").strip()
    if not output:
        return []
    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        return [data]
    return data if isinstance(data, list) else []


def list_store_apps() -> list[InstalledPackage]:
    """Lista las apps de Microsoft Store instaladas para el usuario actual."""
    script = (
        "Get-AppxPackage | "
        "Select-Object Name,PackageFamilyName,Version,InstallLocation | "
        "ConvertTo-Json -Compress"
    )
    apps: list[InstalledPackage] = []
    for pkg in _run_powershell(script):
        name = str(pkg.get("Name") or "").strip()
        if not name:
            continue
        apps.append(
            InstalledPackage(
                name=name,
                package_family_name=str(pkg.get("PackageFamilyName") or "").strip(),
                version=str(pkg.get("Version") or ""),
                install_location=str(pkg.get("InstallLocation") or ""),
                publisher=str(pkg.get("Publisher") or ""),
                hive="Store",
                key_name=name,
            )
        )
    return apps


def uninstall_store_app(package_family_name: str) -> int:
    """Desinstala una app de Store con Remove-AppxPackage. Devuelve el código de salida."""
    escaped = package_family_name.replace("'", "''")
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            f"Remove-AppxPackage -PackageFamilyName '{escaped}' -ErrorAction Stop",
        ],
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return completed.returncode
