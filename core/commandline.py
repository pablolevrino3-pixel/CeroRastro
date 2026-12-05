"""Interpretación segura de líneas de comando de Windows."""

import ctypes
import os
import shutil
from pathlib import Path

# Intérpretes que permiten ejecutar comandos arbitrarios: no se aceptan como
# desinstalador, aunque la entrada del registro los proponga.
SHELL_INTERPRETERS = {
    "cmd.exe",
    "cscript.exe",
    "mshta.exe",
    "powershell.exe",
    "pwsh.exe",
    "wscript.exe",
}


def split_windows_command(command: str) -> list[str]:
    """Divide una línea de comando igual que Windows (respeta comillas)."""
    text = (command or "").strip()
    if not text:
        return []

    try:
        shell32 = ctypes.windll.shell32
        kernel32 = ctypes.windll.kernel32
        shell32.CommandLineToArgvW.argtypes = [
            ctypes.c_wchar_p,
            ctypes.POINTER(ctypes.c_int),
        ]
        shell32.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
        argc = ctypes.c_int()
        argv = shell32.CommandLineToArgvW(text, ctypes.byref(argc))
        if not argv:
            return []
        try:
            return [argv[index] for index in range(argc.value)]
        finally:
            kernel32.LocalFree(ctypes.cast(argv, ctypes.c_void_p))
    except (AttributeError, OSError, ValueError):
        return []


def _exists(value: str) -> bool:
    expanded = os.path.expandvars(value.strip().strip('"'))
    if not expanded:
        return False
    if shutil.which(expanded):
        return True
    try:
        return Path(expanded).is_file()
    except OSError:
        return False


def resolve_executable(args: list[str]) -> tuple[str, list[str]] | None:
    """Devuelve (ejecutable absoluto, argumentos) o None si no es ejecutable.

    Reconstruye rutas sin comillas que contienen espacios y rechaza
    intérpretes de comandos para que una entrada del registro no pueda
    ejecutar código arbitrario con permisos de administrador.
    """
    if not args:
        return None

    executable = os.path.expandvars(args[0].strip().strip('"'))
    rest = list(args[1:])

    if not _exists(executable):
        for index in range(1, len(args)):
            candidate = os.path.expandvars(
                " ".join(args[: index + 1]).strip().strip('"')
            )
            if candidate.casefold().endswith(".exe") and _exists(candidate):
                executable = candidate
                rest = list(args[index + 1 :])
                break
        else:
            return None

    found = shutil.which(executable)
    if found:
        executable = found

    if Path(executable).name.casefold() in SHELL_INTERPRETERS:
        return None

    if Path(executable).suffix.casefold() not in (".exe", ".com"):
        return None

    try:
        if not Path(executable).is_file():
            return None
    except OSError:
        return None

    return executable, rest
