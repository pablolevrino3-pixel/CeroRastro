"""Ejecución del desinstalador oficial del programa."""

import re
import subprocess
import time
from pathlib import Path

from core.commandline import resolve_executable, split_windows_command
from core.models import InstalledProgram

MSI_REPAIR_PATTERN = re.compile(
    r"(?i)(msiexec(?:\.exe)?\"?\s+)/i(?=\s*\{)"
)


def _convert_msi_repair(command: str) -> str:
    return MSI_REPAIR_PATTERN.sub(r"\1/X", command, count=1)


def build_uninstall_command(program: InstalledProgram) -> str | None:
    """Devuelve el comando exacto del desinstalador, o None si no hay."""
    raw = (program.uninstall_string or "").strip()
    if not raw:
        raw = (program.quiet_uninstall_string or "").strip()
    if not raw:
        return None
    return _convert_msi_repair(raw)


def resolve_uninstall_command(
    program: InstalledProgram,
) -> tuple[str, list[str]] | None:
    """Resuelve el ejecutable del desinstalador, o None si no se puede lanzar."""
    command = build_uninstall_command(program)
    if command is None:
        return None
    return resolve_executable(split_windows_command(command))


def _prepare_arguments(executable: str, arguments: list[str]) -> list[str]:
    """Evita que winget se quede esperando una confirmación invisible."""
    prepared = list(arguments)
    if Path(executable).name.casefold() == "winget.exe":
        for flag in (
            "--silent",
            "--accept-source-agreements",
            "--disable-interactivity",
        ):
            if flag not in prepared:
                prepared.append(flag)
    return prepared


def run_uninstaller(
    program: InstalledProgram,
    on_tick=None,
    timeout: float = 1800,
    settle: float = 0.0,
) -> int:
    """Lanza el desinstalador y espera a que termine. Devuelve el código de salida."""
    resolved = resolve_uninstall_command(program)
    if resolved is None:
        return -1
    executable, arguments = resolved
    arguments = _prepare_arguments(executable, arguments)

    working_directory = None
    install_location = (program.install_location or "").strip().strip('"')
    if install_location and Path(install_location).is_dir():
        working_directory = install_location

    process = subprocess.Popen(
        [executable, *arguments],
        shell=False,
        cwd=working_directory,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    started = time.monotonic()
    while process.poll() is None:
        if on_tick is not None:
            on_tick()
        if timeout and time.monotonic() - started > timeout:
            process.terminate()
            try:
                process.wait(5)
            except subprocess.TimeoutExpired:
                process.kill()
            return -2
        time.sleep(0.2)

    # Algunos desinstaladores lanzan el trabajo real en otro proceso y
    # devuelven el control antes de terminar.
    if settle > 0:
        time.sleep(settle)

    return process.returncode
