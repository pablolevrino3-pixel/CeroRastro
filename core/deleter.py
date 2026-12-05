"""Borrado permanente de archivos, carpetas, registro, servicios y tareas."""

import ctypes
import os
import shutil
import stat
import subprocess
import winreg
from pathlib import Path

from core.models import DeleteResult, LeftoverItem
from core.safety import (
    PATH_SCOPES,
    is_protected_path_entry,
    is_protected_registry,
    is_protected_service,
    is_protected_task,
    is_safe_path,
)

MOVEFILE_DELAY_UNTIL_REBOOT = 0x4
FILE_ATTRIBUTE_REPARSE_POINT = 0x400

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
    if is_protected_registry(path):
        raise PermissionError(f"Clave protegida: {path}")
    root, subkey, view = _split_registry_path(path)
    _delete_key_recursive(root, subkey, view)


def _is_reparse(path: Path) -> bool:
    """True para enlaces simbólicos y uniones: nunca se siguen."""
    try:
        attributes = os.lstat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT)


def _schedule_delete_on_reboot(path: str) -> bool:
    try:
        result = ctypes.windll.kernel32.MoveFileExW(
            str(path), None, MOVEFILE_DELAY_UNTIL_REBOOT
        )
        return bool(result)
    except Exception:
        return False


def _schedule_paths_for_reboot(target: Path) -> list[str]:
    """Programa archivos y carpetas para borrarse al reiniciar."""
    scheduled: list[str] = []
    try:
        is_dir = target.is_dir()
    except OSError:
        is_dir = False

    if not is_dir or _is_reparse(target):
        if _schedule_delete_on_reboot(str(target)):
            scheduled.append(str(target))
        return scheduled

    try:
        for root, dirs, files in os.walk(target):
            dirs[:] = [
                name
                for name in dirs
                if not _is_reparse(Path(root) / name)
            ]
            for name in files:
                path = Path(root) / name
                if _schedule_delete_on_reboot(str(path)):
                    scheduled.append(str(path))
        for root, dirs, _files in os.walk(target, topdown=False):
            for name in dirs:
                path = Path(root) / name
                if _is_reparse(path):
                    continue
                if _schedule_delete_on_reboot(str(path)):
                    scheduled.append(str(path))
    except OSError:
        pass

    if _schedule_delete_on_reboot(str(target)):
        scheduled.append(str(target))
    return scheduled


def _on_rm_error(function, path, exc) -> None:
    try:
        os.chmod(path, stat.S_IWRITE)
        function(path)
    except OSError:
        raise exc


def _remove_file(path: Path) -> None:
    try:
        os.remove(path)
    except PermissionError:
        os.chmod(path, stat.S_IWRITE)
        os.remove(path)


def _delete_tree(path: Path) -> None:
    shutil.rmtree(path, onexc=_on_rm_error)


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


def _delete_firewall_rule(name: str) -> None:
    escaped = name.replace("'", "''")
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            f"Remove-NetFirewallRule -Name '{escaped}' -ErrorAction Stop",
        ],
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if completed.returncode != 0:
        raise OSError(completed.stderr.strip() or completed.stdout.strip())


def _normalize_path_entry(entry: str) -> str:
    text = os.path.expandvars((entry or "").strip().strip('"').strip())
    if not text:
        return ""
    try:
        return str(Path(text).resolve(strict=False)).rstrip("\\").casefold()
    except (OSError, ValueError):
        return text.rstrip("\\").casefold()


def _broadcast_environment_change() -> None:
    """Avisa a los procesos nuevos de que el PATH cambió."""
    try:
        ctypes.windll.user32.SendMessageTimeoutW(
            0xFFFF, 0x001A, 0, "Environment", 0x0002, 5000, None
        )
    except Exception:
        pass


def _delete_path_entry(scope: str, entry: str) -> None:
    """Quita una sola entrada del PATH, sin tocar el resto del valor."""
    if scope not in PATH_SCOPES:
        raise PermissionError(f"PATH no autorizado: {scope}")
    if is_protected_path_entry(entry):
        raise PermissionError(f"Entrada de PATH protegida: {entry}")

    hive, subkey, _label = PATH_SCOPES[scope]
    target = _normalize_path_entry(entry)
    with winreg.OpenKey(
        hive, subkey, 0, winreg.KEY_READ | winreg.KEY_WRITE
    ) as key:
        raw, kind = winreg.QueryValueEx(key, "Path")
        parts = str(raw).split(";")
        kept: list[str] = []
        removed = False
        for part in parts:
            if not removed and _normalize_path_entry(part) == target:
                removed = True
                continue
            kept.append(part)
        if not removed:
            raise OSError(f"La entrada ya no está en {scope}: {entry}")
        winreg.SetValueEx(key, "Path", 0, kind, ";".join(kept))

    _broadcast_environment_change()


def delete_items(
    items: list[LeftoverItem], extra_roots: tuple[Path, ...] = ()
) -> DeleteResult:
    """Borra de forma definitiva los elementos marcados.

    `extra_roots` autoriza carpetas concretas fuera de las raíces habituales,
    como la instalación de un juego en C:\\Games. Nunca autoriza la raíz.
    """
    result = DeleteResult()

    for item in items:
        if not item.checked:
            continue

        target: Path | None = None
        try:
            if item.kind == "path":
                _delete_path_entry(item.scope, item.path)
            elif item.kind == "registry":
                if is_protected_registry(item.path):
                    result.failed.append(f"{item.path}: clave protegida")
                    continue
                delete_registry_key(item.path)
            elif item.kind == "service":
                if is_protected_service(item.path):
                    result.failed.append(f"{item.path}: servicio protegido")
                    continue
                _delete_service(item.path)
            elif item.kind == "task":
                if is_protected_task(item.path):
                    result.failed.append(f"{item.path}: tarea protegida")
                    continue
                _delete_task(item.path)
            elif item.kind == "firewall":
                _delete_firewall_rule(item.path)
            elif item.kind in ("file", "folder"):
                target = Path(item.path)
                if not is_safe_path(target, extra_roots=extra_roots):
                    result.failed.append(f"{item.path}: ruta protegida")
                    continue
                if _is_reparse(target):
                    # Se elimina el enlace, nunca aquello a lo que apunta.
                    if target.is_dir():
                        os.rmdir(target)
                    else:
                        os.remove(target)
                elif item.kind == "file":
                    _remove_file(target)
                else:
                    _delete_tree(target)
            else:
                result.failed.append(f"{item.path}: tipo desconocido ({item.kind})")
                continue

            result.deleted += 1
        except OSError as exc:
            winerror = getattr(exc, "winerror", None)
            locked = isinstance(exc, PermissionError) or winerror in (5, 32, 33)
            if target is not None and locked:
                scheduled = _schedule_paths_for_reboot(target)
                if scheduled:
                    result.pending_reboot.extend(scheduled)
                    continue
            result.failed.append(f"{item.path}: {exc}")
        except Exception as exc:  # noqa: BLE001 - se reporta al usuario
            result.failed.append(f"{item.path}: {exc}")

    return result
