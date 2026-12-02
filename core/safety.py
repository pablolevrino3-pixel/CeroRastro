"""Reglas de seguridad: qué se puede borrar y qué nunca debe tocarse."""

import os
import re
from pathlib import Path

# --- Rutas del sistema -------------------------------------------------------

# Carpetas cuyo contenido entero está prohibido.
PROTECTED_TREES = (
    r"C:\Windows",
    r"C:\ProgramData\Microsoft",
    r"C:\ProgramData\Package Cache",
    r"C:\$Recycle.Bin",
    r"C:\System Volume Information",
)

PROTECTED_USER_SUBPATHS = (
    "Documents",
    "Downloads",
    "Pictures",
    "Videos",
    "Music",
    "OneDrive",
)

PROTECTED_APPDATA_SUBPATHS = (
    "Microsoft",
    "Packages",
)


def _resolved(path: Path) -> Path:
    expanded = os.path.expandvars(str(path))
    return Path(expanded).resolve(strict=False)


def _is_under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _local_appdata() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", ""))


def _roaming_appdata() -> Path:
    return Path(os.environ.get("APPDATA", ""))


def _user_profile() -> Path:
    return Path(os.environ.get("USERPROFILE", ""))


def _start_menu_roots() -> tuple[Path, Path]:
    return (
        _roaming_appdata() / "Microsoft" / "Windows" / "Start Menu" / "Programs",
        Path(r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs"),
    )


def _allowed_roots() -> tuple[Path, ...]:
    profile = _user_profile()
    return (
        Path(r"C:\Program Files"),
        Path(r"C:\Program Files (x86)"),
        Path(r"C:\ProgramData"),
        _local_appdata(),
        _roaming_appdata(),
        profile / "AppData" / "LocalLow",
        profile / "Desktop",
        *_start_menu_roots(),
        Path(r"C:\Users\Public\Desktop"),
    )


def _protected_trees() -> tuple[Path, ...]:
    profile = _user_profile()
    trees = [Path(path) for path in PROTECTED_TREES]
    trees.extend(profile / subpath for subpath in PROTECTED_USER_SUBPATHS)
    trees.extend(_local_appdata() / subpath for subpath in PROTECTED_APPDATA_SUBPATHS)
    trees.extend(_roaming_appdata() / subpath for subpath in PROTECTED_APPDATA_SUBPATHS)
    return tuple(tree for tree in trees if str(tree) not in ("", "."))


def _protected_exact() -> tuple[Path, ...]:
    """Raíces que no se pueden borrar, aunque su contenido sí."""
    profile = _user_profile()
    return tuple(
        path
        for path in (
            Path("C:/"),
            Path(r"C:\Program Files"),
            Path(r"C:\Program Files (x86)"),
            Path(r"C:\ProgramData"),
            Path(r"C:\Users"),
            _local_appdata(),
            _roaming_appdata(),
            profile,
            profile / "AppData",
            profile / "AppData" / "LocalLow",
        )
        if str(path) not in ("", ".")
    )


def is_safe_path(path: Path) -> bool:
    """True solo si la ruta es borrable sin dañar Windows ni datos del usuario."""
    if not str(path).strip():
        return False

    resolved = _resolved(Path(path))
    if not resolved.is_absolute():
        return False

    if resolved == Path(resolved.anchor):
        return False

    for root in _protected_exact():
        if resolved == _resolved(root):
            return False

    start_menu = tuple(_resolved(root) for root in _start_menu_roots())
    for root in _protected_trees():
        resolved_root = _resolved(root)
        if _is_under(resolved, resolved_root):
            # El menú de inicio vive dentro de AppData\Microsoft y sí se puede tocar.
            if any(_is_under(resolved, menu) for menu in start_menu):
                break
            return False

    for root in _allowed_roots():
        resolved_root = _resolved(root)
        if resolved_root != resolved and _is_under(resolved, resolved_root):
            return True

    return False


# --- Registro de Windows -----------------------------------------------------

PROTECTED_REGISTRY = (
    r"HKLM\SYSTEM",
    r"HKLM\SECURITY",
    r"HKLM\SAM",
    r"HKLM\SOFTWARE\MICROSOFT",
    r"HKLM\SOFTWARE\CLASSES",
    r"HKLM\SOFTWARE\POLICIES",
    r"HKCU\SOFTWARE\MICROSOFT\WINDOWS",
    r"HKCU\SOFTWARE\MICROSOFT\WINDOWS NT",
    r"HKCU\SOFTWARE\POLICIES",
    r"HKCU\ENVIRONMENT",
)

UNINSTALL_KEY_PATTERN = re.compile(
    r"^HK(?:LM|CU)\\(?:SOFTWARE\\)?(?:WOW6432NODE\\)?MICROSOFT\\WINDOWS"
    r"\\CURRENTVERSION\\UNINSTALL\\[^\\]+$"
)


def _normalize_registry(path: str) -> str:
    normalized = (path or "").strip().replace("/", "\\").upper()
    for suffix in ("64", "32"):
        if normalized.startswith("HKLM" + suffix + "\\"):
            normalized = "HKLM" + normalized[len("HKLM" + suffix):]
            break
    return normalized


def is_protected_registry(path: str) -> bool:
    """True si la clave es crítica y no debe borrarse nunca."""
    normalized = _normalize_registry(path)
    if not normalized:
        return True

    if UNINSTALL_KEY_PATTERN.match(normalized):
        return False

    for prefix in PROTECTED_REGISTRY:
        if normalized == prefix or normalized.startswith(prefix + "\\"):
            return True

    return False


# --- Nombres -----------------------------------------------------------------

_NOISE_PATTERN = re.compile(r"\([^)]*\)|\[[^\]]*\]")
_VERSION_PATTERN = re.compile(r"\bv?\d+(?:\.\d+)+\b", re.IGNORECASE)
_PUNCTUATION_PATTERN = re.compile(r"[^\w\s]+", re.UNICODE)


def normalize_name(name: str) -> str:
    """Normaliza un nombre para compararlo de forma conservadora."""
    text = (name or "").casefold()
    text = _NOISE_PATTERN.sub(" ", text)
    text = _VERSION_PATTERN.sub(" ", text)
    text = _PUNCTUATION_PATTERN.sub(" ", text)
    return " ".join(text.split())
