"""Elevación de privilegios para CeroRastro."""

import ctypes
import sys


def is_admin() -> bool:
    """Devuelve True si el proceso actual tiene privilegios de administrador."""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    """Relanza la aplicación con UAC. Devuelve True si el relanzamiento se lanzó."""
    if is_admin():
        return True

    if getattr(sys, "frozen", False):
        executable = sys.executable
        arguments = [sys.executable] + sys.argv[1:]
    else:
        executable = sys.executable
        arguments = [sys.executable, sys.argv[0]] + sys.argv[1:]

    params = " ".join(f'"{argument}"' for argument in arguments[1:])
    try:
        result = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", executable, params, None, 1
        )
        return result > 32
    except Exception:
        return False
