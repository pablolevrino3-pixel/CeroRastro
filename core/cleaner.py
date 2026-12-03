"""Limpieza de temporales, cachés y otros residuos seguros."""

import os
import shutil
import stat
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

FILE_ATTRIBUTE_REPARSE_POINT = 0x400


@dataclass
class CleanCategory:
    key: str
    name: str
    description: str
    paths: list[str] = field(default_factory=list)
    special: str = ""
    selected: bool = True
    size_bytes: int = 0


@dataclass
class CleanResult:
    freed_bytes: int = 0
    deleted: int = 0
    failed: list[str] = field(default_factory=list)


def _local_appdata() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", ""))


def _roaming_appdata() -> Path:
    return Path(os.environ.get("APPDATA", ""))


def _is_reparse(path: Path) -> bool:
    """True para enlaces simbólicos y uniones: nunca se siguen."""
    try:
        attributes = os.lstat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT)


def _has_reparse_ancestor(path: Path) -> bool:
    """True si alguna carpeta padre es una unión o enlace simbólico."""
    current = path
    while True:
        if _is_reparse(current):
            return True
        parent = current.parent
        if parent == current:
            return False
        current = parent


def _on_rm_error(function, path, exc) -> None:
    try:
        os.chmod(path, stat.S_IWRITE)
        function(path)
    except OSError:
        raise exc


def _path_size(path: Path) -> int:
    if _has_reparse_ancestor(path):
        return 0
    try:
        if path.is_file():
            return path.stat().st_size
    except OSError:
        return 0

    total = 0
    try:
        for root, dirs, files in os.walk(path):
            dirs[:] = [name for name in dirs if not _is_reparse(Path(root) / name)]
            for name in files:
                try:
                    total += (Path(root) / name).stat().st_size
                except OSError:
                    continue
    except OSError:
        return total
    return total


def measure(category: CleanCategory) -> int:
    """Calcula el tamaño que se liberaría, sin borrar nada."""
    total = 0
    for raw in category.paths:
        path = Path(os.path.expandvars(raw))
        if _exists(path):
            total += _path_size(path)
    category.size_bytes = total
    return total


def _exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        return False


def _existing(paths: list[Path]) -> list[str]:
    return [str(path) for path in paths if _exists(path)]


def _browser_cache_paths() -> list[Path]:
    local = _local_appdata()
    roaming = _roaming_appdata()
    candidates = [
        local / "Google" / "Chrome" / "User Data" / "Default" / "Cache",
        local / "Google" / "Chrome" / "User Data" / "Default" / "Code Cache",
        local / "Google" / "Chrome" / "User Data" / "Default" / "GPUCache",
        local / "Microsoft" / "Edge" / "User Data" / "Default" / "Cache",
        local / "Microsoft" / "Edge" / "User Data" / "Default" / "Code Cache",
        local / "Microsoft" / "Edge" / "User Data" / "Default" / "GPUCache",
        local
        / "BraveSoftware"
        / "Brave-Browser"
        / "User Data"
        / "Default"
        / "Cache",
        local
        / "BraveSoftware"
        / "Brave-Browser"
        / "User Data"
        / "Default"
        / "Code Cache",
        roaming / "Opera Software" / "Opera Stable" / "Cache",
        local / "Opera Software" / "Opera Stable" / "Cache",
    ]

    firefox_root = local / "Mozilla" / "Firefox" / "Profiles"
    if firefox_root.is_dir():
        try:
            for profile in firefox_root.iterdir():
                if profile.is_dir():
                    candidates.append(profile / "cache2")
        except OSError:
            pass

    return candidates


def _thumbnail_paths() -> list[Path]:
    explorer = _local_appdata() / "Microsoft" / "Windows" / "Explorer"
    if not explorer.is_dir():
        return []
    try:
        return [
            path
            for path in explorer.iterdir()
            if path.is_file()
            and path.name.casefold().startswith(("thumbcache_", "iconcache_"))
        ]
    except OSError:
        return []


def build_categories() -> list[CleanCategory]:
    """Categorías fijas y seguras: nunca documentos ni perfiles de usuario."""
    local = _local_appdata()
    system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))

    return [
        CleanCategory(
            "user_temp",
            "Temporales del usuario",
            "Archivos temporales de tus programas (%TEMP%).",
            _existing([local / "Temp"]),
        ),
        CleanCategory(
            "windows_temp",
            "Temporales de Windows",
            "Carpeta temporal del sistema.",
            _existing([system_root / "Temp"]),
        ),
        CleanCategory(
            "browser_cache",
            "Caché de navegadores",
            "Solo caché: no toca contraseñas, historial ni marcadores.",
            _existing(_browser_cache_paths()),
        ),
        CleanCategory(
            "thumbnails",
            "Miniaturas e iconos",
            "Caché de miniaturas del Explorador de Windows.",
            [str(path) for path in _thumbnail_paths()],
        ),
        CleanCategory(
            "crash_dumps",
            "Volcados de fallos",
            "Informes de errores y volcados de programas.",
            _existing(
                [
                    local / "CrashDumps",
                    system_root / "Minidump",
                    system_root / "LiveKernelReports",
                ]
            ),
        ),
        CleanCategory(
            "delivery_optimization",
            "Caché de actualizaciones",
            "Archivos temporales de Optimización de entrega.",
            _existing(
                [
                    system_root
                    / "ServiceProfiles"
                    / "NetworkService"
                    / "AppData"
                    / "Local"
                    / "Microsoft"
                    / "Windows"
                    / "DeliveryOptimization"
                    / "Cache"
                ]
            ),
        ),
        CleanCategory(
            "recyclebin",
            "Papelera de reciclaje",
            "Vacía la papelera de todos los usuarios.",
            [],
            special="recyclebin",
        ),
        CleanCategory(
            "dns",
            "Caché DNS",
            "Vacía la caché de nombres de dominio.",
            [],
            special="dns",
        ),
    ]


def _run(command: list[str]) -> int:
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return completed.returncode


def _clean_special(category: CleanCategory, result: CleanResult) -> None:
    if category.special == "recyclebin":
        code = _run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "Clear-RecycleBin -Force -ErrorAction SilentlyContinue",
            ]
        )
        if code != 0:
            result.failed.append("No se pudo vaciar la papelera")
        else:
            result.deleted += 1
        return

    if category.special == "dns":
        code = _run(["ipconfig.exe", "/flushdns"])
        if code != 0:
            result.failed.append("No se pudo vaciar la caché DNS")
        else:
            result.deleted += 1
        return


def _clean_path(path: Path, result: CleanResult) -> None:
    if _has_reparse_ancestor(path):
        result.failed.append(f"{path}: es un enlace o está dentro de uno, no se sigue")
        return

    try:
        is_file = path.is_file()
        is_dir = path.is_dir()
    except OSError as exc:
        result.failed.append(f"{path}: {exc}")
        return

    if is_file:
        try:
            size = path.stat().st_size
            os.remove(path)
            result.freed_bytes += size
            result.deleted += 1
        except OSError as exc:
            result.failed.append(f"{path}: {exc}")
        return

    if not is_dir:
        return

    try:
        children = list(path.iterdir())
    except OSError as exc:
        result.failed.append(f"{path}: {exc}")
        return

    for child in children:
        try:
            if _is_reparse(child):
                # Se elimina el enlace, nunca su destino.
                if child.is_dir():
                    os.rmdir(child)
                else:
                    os.remove(child)
                result.deleted += 1
                continue

            size = _path_size(child)
            if child.is_dir():
                shutil.rmtree(child, onexc=_on_rm_error)
            else:
                os.remove(child)
            result.freed_bytes += size
            result.deleted += 1
        except OSError as exc:
            result.failed.append(f"{child}: {exc}")


def clean(category: CleanCategory) -> CleanResult:
    """Borra el contenido de la categoría. La carpeta raíz se conserva."""
    result = CleanResult()

    if category.special:
        _clean_special(category, result)
        category.size_bytes = 0
        return result

    for raw in category.paths:
        _clean_path(Path(os.path.expandvars(raw)), result)

    category.size_bytes = 0
    return result
