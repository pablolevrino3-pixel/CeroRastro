"""Detección de restos que deja un programa tras desinstalarse."""

import json
import os
import subprocess
import winreg
from pathlib import Path

from core.commandline import resolve_executable, split_windows_command
from core.models import InstalledProgram, LeftoverItem
from core.safety import (
    is_protected_path,
    is_protected_service,
    is_protected_task,
    is_safe_path,
    normalize_name,
)

GENERIC_NAMES = {
    "app",
    "apps",
    "bin",
    "cache",
    "common",
    "config",
    "data",
    "install",
    "installer",
    "lib",
    "logs",
    "microsoft",
    "package",
    "packages",
    "plugins",
    "program",
    "programs",
    "resources",
    "setup",
    "shared",
    "system",
    "temp",
    "tmp",
    "tools",
    "uninstall",
    "update",
    "updates",
    "windows",
    "x64",
    "x86",
}

SKIP_FOLDER_NAMES = {
    "microsoft",
    "packages",
    "temp",
    "windows",
    "windowsapps",
}

REGISTRY_SKIP = {
    "classes",
    "clients",
    "microsoft",
    "policies",
    "registeredapplications",
    "wow6432node",
}


def _folder_size(path: Path) -> int:
    total = 0
    try:
        for root, _dirs, files in os.walk(path):
            for name in files:
                try:
                    total += (Path(root) / name).stat().st_size
                except OSError:
                    continue
    except OSError:
        return total
    return total


def _matches_name(candidate: str, program_name: str) -> bool:
    cand = normalize_name(candidate)
    prog = normalize_name(program_name)
    if not cand or not prog:
        return False
    if cand in GENERIC_NAMES or prog in GENERIC_NAMES:
        return False
    if len(cand) < 4:
        return False
    if cand == prog:
        return True
    # Solo se acepta que la carpeta alargue el nombre de un programa con varias
    # palabras. Así «Foo App» encuentra «Foo App Data», pero «Opera» no arrastra
    # la raíz del proveedor «Opera Software».
    if len(prog.split()) >= 2 and len(cand) >= 5 and cand.startswith(prog + " "):
        return True
    return False


def _shared_roots() -> set[str]:
    """Carpetas compartidas donde una subcarpeta debe coincidir con el programa."""
    roots = [
        Path(r"C:\Program Files"),
        Path(r"C:\Program Files (x86)"),
        Path(r"C:\ProgramData"),
        Path(os.environ.get("LOCALAPPDATA", "")),
        Path(os.environ.get("APPDATA", "")),
        Path(os.environ.get("USERPROFILE", "")) / "AppData" / "LocalLow",
    ]
    return {
        str(root.resolve(strict=False)).casefold()
        for root in roots
        if str(root).strip() not in ("", ".")
    }


def _is_shared_root(path: Path) -> bool:
    return str(path.resolve(strict=False)).casefold() in _shared_roots()


def _default_search_roots() -> list[Path]:
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    roaming = Path(os.environ.get("APPDATA", ""))
    profile = Path(os.environ.get("USERPROFILE", ""))
    return [
        local,
        roaming,
        profile / "AppData" / "LocalLow",
        Path(r"C:\ProgramData"),
    ]


def _add(items: list[LeftoverItem], seen: set[str], item: LeftoverItem) -> None:
    key = item.path.casefold()
    if key in seen:
        return
    seen.add(key)
    items.append(item)


def _infer_install_location(program: InstalledProgram) -> Path | None:
    """Deduce la carpeta desde el desinstalador cuando el registro no la trae."""
    command = (program.uninstall_string or "").strip()
    if not command:
        return None

    resolved = resolve_executable(split_windows_command(command))
    if resolved is None:
        return None

    executable = Path(resolved[0])
    parent = executable.parent
    if not executable.is_file():
        return None
    if parent == Path(parent.anchor) or is_protected_path(parent):
        return None
    return parent


def _scan_folders(
    program: InstalledProgram,
    search_roots: list[Path],
    items: list[LeftoverItem],
    seen: set[str],
    include_install_location: bool = True,
    extra_roots: tuple[Path, ...] = (),
) -> None:
    install_location = (program.install_location or "").strip().strip('"')
    install_path = Path(install_location) if install_location else None
    if install_path is None or not install_path.is_dir():
        install_path = _infer_install_location(program)

    if include_install_location and install_path is not None and install_path.is_dir():
        parent = install_path.parent
        extra = (parent,) if parent != Path(install_path.anchor) else ()
        if is_safe_path(install_path, extra_roots=extra) and not (
            _is_shared_root(parent)
            and not _matches_name(install_path.name, program.name)
        ):
            _add(
                items,
                seen,
                LeftoverItem(
                    "folder",
                    str(install_path),
                    _folder_size(install_path),
                    "Carpeta de instalación",
                ),
            )

    for root in search_roots:
        if not root or not root.is_dir():
            continue
        try:
            children = list(root.iterdir())
        except OSError:
            continue
        for child in children:
            if not child.is_dir():
                continue
            if (
                not include_install_location
                and install_path is not None
                and child == install_path
            ):
                # Un desinstalador fallido no debe dejar marcada la instalación.
                continue
            if child.name.casefold() in SKIP_FOLDER_NAMES:
                continue
            if not _matches_name(child.name, program.name):
                continue
            if not is_safe_path(child, extra_roots=extra_roots):
                continue
            _add(
                items,
                seen,
                LeftoverItem(
                    "folder",
                    str(child),
                    _folder_size(child),
                    f"Resto en {root.name}",
                ),
            )


def _registry_children(root, path: str, view: int) -> list[str]:
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_READ | view) as key:
            names = []
            index = 0
            while True:
                try:
                    names.append(winreg.EnumKey(key, index))
                except OSError:
                    break
                index += 1
            return names
    except OSError:
        return []


def _uninstall_key_path(program: InstalledProgram) -> str | None:
    hive = (program.hive or "").strip()
    key_name = (program.key_name or "").strip()
    if not hive or not key_name:
        return None
    return (
        f"{hive}\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{key_name}"
    )


def _registry_key_exists(path: str) -> bool:
    parts = [part for part in path.strip().split("\\") if part]
    if len(parts) < 2:
        return False

    hive_name = parts[0].upper()
    view = winreg.KEY_WOW64_64KEY
    if hive_name.endswith("64"):
        hive_name = hive_name[:-2]
    elif hive_name.endswith("32"):
        hive_name = hive_name[:-2]
        view = winreg.KEY_WOW64_32KEY

    hive = {
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
        "HKCU": winreg.HKEY_CURRENT_USER,
    }.get(hive_name)
    if hive is None:
        return False

    try:
        with winreg.OpenKey(
            hive, "\\".join(parts[1:]), 0, winreg.KEY_READ | view
        ):
            return True
    except OSError:
        return False


def _scan_registry(
    program: InstalledProgram, items: list[LeftoverItem], seen: set[str]
) -> None:
    locations = (
        (winreg.HKEY_CURRENT_USER, "Software", winreg.KEY_WOW64_64KEY, "HKCU"),
        (winreg.HKEY_LOCAL_MACHINE, "Software", winreg.KEY_WOW64_64KEY, "HKLM64"),
        (winreg.HKEY_LOCAL_MACHINE, "Software", winreg.KEY_WOW64_32KEY, "HKLM32"),
    )

    for root, path, view, label in locations:
        for child in _registry_children(root, path, view):
            if child.casefold() in REGISTRY_SKIP:
                continue
            if not _matches_name(child, program.name):
                continue
            _add(
                items,
                seen,
                LeftoverItem(
                    "registry",
                    f"{label}\\{path}\\{child}",
                    0,
                    "Clave del registro",
                ),
            )


def _shortcut_roots() -> list[Path]:
    roaming = Path(os.environ.get("APPDATA", ""))
    profile = Path(os.environ.get("USERPROFILE", ""))
    return [
        roaming / "Microsoft" / "Windows" / "Start Menu" / "Programs",
        Path(r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs"),
        profile / "Desktop",
        Path(r"C:\Users\Public\Desktop"),
    ]


def _scan_shortcuts(
    program: InstalledProgram, items: list[LeftoverItem], seen: set[str]
) -> None:
    for root in _shortcut_roots():
        if not root.is_dir():
            continue
        try:
            shortcuts = list(root.rglob("*.lnk"))
        except OSError:
            continue
        for shortcut in shortcuts:
            if not _matches_name(shortcut.stem, program.name):
                continue
            if not is_safe_path(shortcut):
                continue
            _add(
                items,
                seen,
                LeftoverItem("file", str(shortcut), 0, "Acceso directo"),
            )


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


def _service_executable(path_name: str) -> Path | None:
    args = split_windows_command(path_name)
    if not args:
        return None
    raw = os.path.expandvars(args[0].strip().strip('"'))
    if not raw.casefold().endswith(".exe"):
        return None
    return Path(raw)


def _scan_services(
    program: InstalledProgram, items: list[LeftoverItem], seen: set[str]
) -> None:
    script = (
        "Get-CimInstance Win32_Service | "
        "Select-Object Name,DisplayName,PathName | ConvertTo-Json -Compress"
    )
    install = (program.install_location or "").strip().strip('"')
    install_path = Path(install) if install else None
    if install_path is not None and not install_path.is_dir():
        install_path = _infer_install_location(program)

    for service in _run_powershell(script):
        name = str(service.get("Name", "")).strip()
        display = str(service.get("DisplayName", "")).strip()
        path_name = str(service.get("PathName", "")).strip()
        if not name or is_protected_service(name):
            continue

        matches = _matches_name(name, program.name) or _matches_name(
            display, program.name
        )
        path_match_allowed = False
        if install_path is not None and not _is_shared_root(install_path):
            # Si la carpeta cuelga directamente de Program Files, solo se usa la
            # ruta cuando su nombre coincide con el programa. Así una entrada
            # maliciosa no arrastra los servicios de todo un proveedor.
            path_match_allowed = not _is_shared_root(
                install_path.parent
            ) or _matches_name(install_path.name, program.name)
        if not matches and path_match_allowed:
            executable = _service_executable(path_name)
            if executable is not None:
                try:
                    matches = executable.resolve(strict=False).is_relative_to(
                        install_path.resolve(strict=False)
                    )
                except (OSError, ValueError):
                    matches = False

        if matches:
            _add(
                items,
                seen,
                LeftoverItem(
                    "service",
                    name,
                    0,
                    f"Servicio: {display or name}",
                ),
            )


def _scan_tasks(
    program: InstalledProgram, items: list[LeftoverItem], seen: set[str]
) -> None:
    script = (
        "Get-ScheduledTask | "
        "Select-Object TaskName,TaskPath | ConvertTo-Json -Compress"
    )

    for task in _run_powershell(script):
        name = str(task.get("TaskName", "")).strip()
        path = str(task.get("TaskPath", "\\")).strip() or "\\"
        if not name or not _matches_name(name, program.name):
            continue
        full = path.rstrip("\\") + "\\" + name
        if is_protected_task(full):
            continue
        _add(
            items,
            seen,
            LeftoverItem("task", full, 0, "Tarea programada"),
        )


def scan_leftovers(
    program: InstalledProgram,
    search_roots: list[Path] | None = None,
    include_system: bool = True,
    include_install_location: bool = True,
    include_uninstall_key: bool = False,
) -> list[LeftoverItem]:
    """Busca restos del programa. Solo lectura: no borra nada."""
    if not normalize_name(program.name):
        return []

    items: list[LeftoverItem] = []
    seen: set[str] = set()

    roots = (
        list(search_roots)
        if search_roots is not None
        else _default_search_roots()
    )
    extra_roots: tuple[Path, ...] = ()

    install_location = (program.install_location or "").strip().strip('"')
    install_path = Path(install_location) if install_location else None
    if (
        include_install_location
        and search_roots is None
        and install_path is not None
        and install_path.is_dir()
    ):
        parent = install_path.parent
        if parent != Path(parent.anchor):
            extra_roots = (parent,)
            if not _is_shared_root(parent) and parent not in roots:
                roots.append(parent)

    if include_uninstall_key:
        key_path = _uninstall_key_path(program)
        if key_path and _registry_key_exists(key_path):
            _add(
                items,
                seen,
                LeftoverItem(
                    "registry",
                    key_path,
                    0,
                    "Entrada de desinstalación",
                ),
            )

    _scan_folders(
        program,
        roots,
        items,
        seen,
        include_install_location=include_install_location,
        extra_roots=extra_roots,
    )

    if include_system:
        _scan_registry(program, items, seen)
        _scan_shortcuts(program, items, seen)
        _scan_services(program, items, seen)
        _scan_tasks(program, items, seen)

    return items
