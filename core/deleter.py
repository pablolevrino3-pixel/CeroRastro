"""Borrado permanente de archivos, carpetas, registro, servicios y tareas."""

import ctypes
import os
import shutil
import subprocess
import winreg
from pathlib import Path

from core.models import DeleteResult, LeftoverItem
from core.safety import is_protected_registry, is_safe_path

MOVEFILE_DELAY_UNTIL_REBOOT = 0x4

HIVES = {
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
    "HKCU": winreg.HKEY_CURRENT_USER,
}


def _split_registry_path(path: str) -> tuple[int, str, int]:
    parts = [part for part in path.strip().split("\\") if part]
    if len(parts) < 2:
        raise ValueError(f"Ruta de registro no válida: {path}")

    hive_name = parts[0].upper()
    view = winreg.KEY_WOW64_64KEY
    if hive_name.endswith("64"):
        hive_name = hive_name[:-2]
    elif hive_name.endswith("32"):
        hive_name = hive_name[:-2]
        view = winreg.KEY_WOW64_32KEY

    if hive_name not in HIVES:
        raise ValueError(f"Colmena desconocida: {parts[0]}")

    return HIVES[hive_name], "\\".join(parts[1:]), view


def _delete_key_recursive(root: int, subkey: str, view: int) -> None:
    with winreg.OpenKey(
        root, subkey, 0, winreg.KEY_READ | winreg.KEY_WRITE | view
    ) as key:
        while True:
            try:
                child = winreg.EnumKey(key, 0)
            except OSError:
                break
            _delete_key_recursive(root, f"{subkey}\\{child}", view)

    try:
        winreg.DeleteKeyEx(root, subkey, view, 0)
    except AttributeError:
        winreg.DeleteKey(root, subkey)


def delete_registry_key(path: str) -> None:
    """Borra una clave y todos sus hijos. Lanza OSError si no puede."""
    root, subkey, view = _split_registry_path(path)
    _delete_key_recursive(root, subkey, view)


def _schedule_delete_on_reboot(path: str) -> bool:
    try:
        result = ctypes.windll.kernel32.MoveFileExW(
            str(path), None, MOVEFILE_DELAY_UNTIL_REBOOT
        )
        return bool(result)
    except Exception:
        return False


def _delete_service(name: str) -> None:
    completed = subprocess.run(
        ["sc.exe", "delete", name],
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if completed.returncode != 0:
        raise OSError(completed.stderr.strip() or completed.stdout.strip())


def _delete_task(name: str) -> None:
    completed = subprocess.run(
        ["schtasks.exe", "/delete", "/tn", name, "/f"],
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if completed.returncode != 0:
        raise OSError(completed.stderr.strip() or completed.stdout.strip())


def delete_items(items: list[LeftoverItem]) -> DeleteResult:
    """Borra de forma definitiva los elementos marcados."""
    result = DeleteResult()

    for item in items:
        if not item.checked:
            continue

        try:
            if item.kind == "registry":
                if is_protected_registry(item.path):
                    result.failed.append(f"{item.path}: clave protegida")
                    continue
                delete_registry_key(item.path)
            elif item.kind == "service":
                _delete_service(item.path)
            elif item.kind == "task":
                _delete_task(item.path)
            elif item.kind in ("file", "folder"):
                target = Path(item.path)
                if not is_safe_path(target):
                    result.failed.append(f"{item.path}: ruta protegida")
                    continue
                if item.kind == "file":
                    os.remove(target)
                else:
                    shutil.rmtree(target)
            else:
                result.failed.append(f"{item.path}: tipo desconocido ({item.kind})")
                continue

            result.deleted += 1
        except PermissionError:
            if _schedule_delete_on_reboot(item.path):
                result.pending_reboot.append(item.path)
            else:
                result.failed.append(f"{item.path}: bloqueado y sin permisos")
        except Exception as exc:  # noqa: BLE001 - se reporta al usuario
            result.failed.append(f"{item.path}: {exc}")

    return result
