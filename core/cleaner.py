"""Limpieza de temporales, cachés y otros residuos seguros."""

import os
import shutil
import stat
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from core.i18n import tr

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


def _own_runtime_roots() -> tuple[Path, ...]:
    """Carpetas que usa CeroRastro mientras está abierto (PyInstaller)."""
    meipass = getattr(sys, "_MEIPASS", "")
    if not meipass:
        return ()
    try:
        return (Path(meipass).resolve(),)
    except OSError:
        return ()


def _is_own_runtime(path: Path) -> bool:
    try:
        candidate = path.resolve()
    except OSError:
        return False
    for root in _own_runtime_roots():
        if candidate == root or root in candidate.parents:
            return True
    return False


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
            dirs[:] = [
                name
                for name in dirs
                if not _is_reparse(Path(root) / name)
                and not _is_own_runtime(Path(root) / name)
            ]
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


def _chromium_cache_paths(user_data: Path) -> list[Path]:
    paths: list[Path] = []
    for name in ("ShaderCache", "GrShaderCache", "GraphiteDawnCache", "DawnCache"):
        candidate = user_data / name
        if candidate.is_dir():
            paths.append(candidate)

    try:
        profiles = [path for path in user_data.iterdir() if path.is_dir()]
    except OSError:
        return paths

    for profile in profiles:
        for name in (
            "Cache",
            "Code Cache",
            "GPUCache",
            "ShaderCache",
            "GrShaderCache",
            "GraphiteDawnCache",
            "DawnCache",
        ):
            candidate = profile / name
            if candidate.is_dir():
                paths.append(candidate)

    return paths


def _browser_cache_paths() -> list[Path]:
    local = _local_appdata()
    roaming = _roaming_appdata()
    candidates: list[Path] = []

    for user_data in (
        local / "Google" / "Chrome" / "User Data",
        local / "Microsoft" / "Edge" / "User Data",
        local / "BraveSoftware" / "Brave-Browser" / "User Data",
        local / "Vivaldi" / "User Data",
    ):
        candidates.extend(_chromium_cache_paths(user_data))

    for profile_root in (
        roaming / "Opera Software" / "Opera Stable",
        local / "Opera Software" / "Opera Stable",
    ):
        for name in ("Cache", "Code Cache", "GPUCache", "ShaderCache"):
            candidate = profile_root / name
            if candidate.is_dir():
                candidates.append(candidate)

    firefox_root = local / "Mozilla" / "Firefox" / "Profiles"
    if firefox_root.is_dir():
        try:
            for profile in firefox_root.iterdir():
                if not profile.is_dir():
                    continue
                for name in ("cache2", "startupCache", "shader-cache"):
                    candidate = profile / name
                    if candidate.is_dir():
                        candidates.append(candidate)
        except OSError:
            pass

    return candidates


def _app_cache_paths() -> list[Path]:
    roaming = _roaming_appdata()
    local = _local_appdata()
    candidates = [
        roaming / "discord" / "Cache",
        roaming / "discord" / "Code Cache",
        roaming / "discord" / "GPUCache",
        roaming / "Slack" / "Cache",
        roaming / "Slack" / "Code Cache",
        roaming / "Slack" / "GPUCache",
        local / "Microsoft" / "Teams" / "Cache",
        local / "Microsoft" / "Teams" / "Code Cache",
        local / "Microsoft" / "Teams" / "GPUCache",
        local / "Spotify" / "Data",
    ]
    return [path for path in candidates if path.is_dir()]


def _graphics_cache_paths() -> list[Path]:
    local = _local_appdata()
    candidates = [
        local / "D3DSCache",
        local / "NVIDIA" / "DXCache",
        local / "NVIDIA" / "GLCache",
        local / "AMD" / "DxCache",
        local / "AMD" / "GLCache",
    ]
    return [path for path in candidates if path.is_dir()]


def _windows_update_paths() -> list[Path]:
    system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    candidate = system_root / "SoftwareDistribution" / "Download"
    return [candidate] if candidate.is_dir() else []


def _windows_log_paths() -> list[Path]:
    system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    candidates = [system_root / "Logs" / "CBS", system_root / "Logs" / "DISM"]
    return [path for path in candidates if path.is_dir()]


def _wer_paths() -> list[Path]:
    wer = Path(r"C:\ProgramData") / "Microsoft" / "Windows" / "WER"
    candidates = [wer / "ReportQueue", wer / "ReportArchive", wer / "Temp"]
    return [path for path in candidates if path.is_dir()]


def _inetcache_paths() -> list[Path]:
    candidate = _local_appdata() / "Microsoft" / "Windows" / "INetCache"
    return [candidate] if candidate.is_dir() else []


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

    categories = [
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
            "app_caches",
            "Cachés de aplicaciones",
            "Caché de Discord, Slack, Teams y Spotify. No toca mensajes ni cuentas.",
            _existing(_app_cache_paths()),
        ),
        CleanCategory(
            "graphics_cache",
            "Caché de gráficos",
            "Caché de DirectX, NVIDIA y AMD. Se regenera sola.",
            _existing(_graphics_cache_paths()),
        ),
        CleanCategory(
            "thumbnails",
            "Miniaturas e iconos",
            "Caché de miniaturas del Explorador de Windows.",
            [str(path) for path in _thumbnail_paths()],
        ),
        CleanCategory(
            "inetcache",
            "Caché de Internet",
            "Caché temporal de Internet Explorer y componentes web.",
            _existing(_inetcache_paths()),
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
            "wer",
            "Informes de errores",
            "Informes y volcados de errores de Windows.",
            _existing(_wer_paths()),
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
            "windows_update",
            "Caché de Windows Update",
            "Archivos de actualizaciones ya descargadas.",
            _existing(_windows_update_paths()),
        ),
        CleanCategory(
            "windows_logs",
            "Registros de Windows",
            "Registros de mantenimiento CBS y DISM.",
            _existing(_windows_log_paths()),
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

    for category in categories:
        category.name = tr(f"clean.{category.key}.name")
        category.description = tr(f"clean.{category.key}.desc")
    return categories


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
            result.failed.append(tr("clean.recyclebin_failed"))
        else:
            result.deleted += 1
        return

    if category.special == "dns":
        code = _run(["ipconfig.exe", "/flushdns"])
        if code != 0:
            result.failed.append(tr("clean.dns_failed"))
        else:
            result.deleted += 1
        return


def _clean_path(path: Path, result: CleanResult) -> None:
    if _is_own_runtime(path):
        # Es la carpeta con la que se está ejecutando CeroRastro; se conserva.
        return

    if _has_reparse_ancestor(path):
        result.failed.append(tr("clean.reparse_failed", path=path))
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
        if _is_own_runtime(child):
            continue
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
