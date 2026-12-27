"""Reglas de seguridad: qué se puede borrar y qué nunca debe tocarse."""

import os
import re
import winreg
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

# Subcarpetas compartidas o del sistema dentro de Program Files.
PROTECTED_PROGRAM_FILES_SUBPATHS = (
    "Common Files",
    "Internet Explorer",
    "Microsoft",
    "ModifiableWindowsApps",
    "Windows Defender",
    "Windows Defender Advanced Threat Protection",
    "Windows NT",
    "WindowsApps",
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


def _winget_packages_root() -> Path:
    return _local_appdata() / "Microsoft" / "WinGet" / "Packages"


def _is_winget_package(path: Path) -> bool:
    """True solo para una carpeta de paquete dentro de WinGet\\Packages."""
    root = _resolved(_winget_packages_root())
    resolved = _resolved(path)
    if resolved == root or not _is_under(resolved, root):
        return False
    return len(resolved.relative_to(root).parts) == 1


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
        profile / "Documents",
        profile / "Desktop",
        *_start_menu_roots(),
        Path(r"C:\Users\Public\Desktop"),
    )


def _protected_trees() -> tuple[Path, ...]:
    profile = _user_profile()
    trees = [Path(path) for path in PROTECTED_TREES]
    for programs in (Path(r"C:\Program Files"), Path(r"C:\Program Files (x86)")):
        trees.extend(
            programs / subpath for subpath in PROTECTED_PROGRAM_FILES_SUBPATHS
        )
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


FILE_ATTRIBUTE_REPARSE_POINT = 0x400


def _is_reparse(path: Path) -> bool:
    """True para enlaces simbólicos y uniones (junctions): nunca se siguen."""
    try:
        attributes = os.lstat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT)


def _contains_reparse(path: Path) -> bool:
    """True si la ruta o alguno de sus componentes es un enlace o unión.

    Se usa como defensa en profundidad: aunque ``resolve()`` siga el enlace
    y la destino caiga en una raíz protegida, bloqueamos de plano cualquier
    ruta que contenga un reparse point para no arriesgarse a borrar a través
    de un vínculo plantado.
    """
    current = path
    while True:
        if _is_reparse(current):
            return True
        parent = current.parent
        if parent == current:
            return False
        current = parent


def _is_game_save_path(path: Path) -> bool:
    """Permite borrar solo los datos de una versión concreta de Football Manager.

    La carpeta de Documentos sigue protegida en general; esta excepción es
    estrecha y solo alcanza a «Sports Interactive\\Football Manager ...».
    """
    documents = _resolved(_user_profile() / "Documents")
    try:
        relative = _resolved(path).relative_to(documents)
    except ValueError:
        return False
    parts = relative.parts
    return (
        len(parts) == 2
        and parts[0].casefold() == "sports interactive"
        and parts[1].casefold().startswith("football manager")
    )


def _only_shortcuts(path: Path) -> bool:
    """True si la carpeta no contiene nada que no sean accesos directos."""
    try:
        for entry in path.rglob("*"):
            if entry.is_file() and entry.suffix.casefold() not in (".lnk", ".url"):
                return False
    except OSError:
        return False
    return True


def is_protected_path(path: Path) -> bool:
    """True si la ruta es crítica, aunque esté dentro de una raíz permitida."""
    if not str(path).strip():
        return True

    resolved = _resolved(Path(path))
    if not resolved.is_absolute():
        return True

    if resolved == Path(resolved.anchor):
        return True

    for root in _protected_exact():
        if resolved == _resolved(root):
            return True

    # Los paquetes portables de winget viven bajo AppData\Microsoft, que está
    # protegido. Se permite borrar la carpeta concreta del paquete, nunca su raíz.
    if _is_winget_package(resolved):
        return False

    if _is_game_save_path(resolved):
        return False

    start_menu = tuple(_resolved(root) for root in _start_menu_roots())
    for root in _protected_trees():
        resolved_root = _resolved(root)
        if _is_under(resolved, resolved_root):
            # El menú de inicio vive dentro de AppData\Microsoft y sí se puede tocar.
            if any(_is_under(resolved, menu) for menu in start_menu):
                break
            return True

    return False


def is_safe_path(path: Path, extra_roots: tuple[Path, ...] = ()) -> bool:
    """True solo si la ruta es borrable sin dañar Windows ni datos del usuario.

    `extra_roots` autoriza una carpeta concreta fuera de las raíces habituales
    (por ejemplo, la instalación de un juego en C:\\Games). Nunca autoriza la
    raíz en sí, solo sus descendientes.
    """
    if not str(path).strip():
        return False

    resolved = _resolved(Path(path))
    if not resolved.is_absolute():
        return False

    if resolved == Path(resolved.anchor):
        return False

    if is_protected_path(resolved):
        return False

    start_menu = tuple(_resolved(root) for root in _start_menu_roots())
    profile = _user_profile()
    desktop_roots = (
        _resolved(profile / "Desktop"),
        _resolved(Path(r"C:\Users\Public\Desktop")),
    )

    # La configuración de Docker vive directamente en el perfil. Se permite
    # borrar esa carpeta concreta, nunca el perfil ni otras carpetas ocultas.
    docker_config = _resolved(profile / ".docker")
    if resolved == docker_config or _is_under(resolved, docker_config):
        return True

    # En el escritorio solo se pueden borrar accesos directos.
    for root in desktop_roots:
        if _is_under(resolved, root):
            return resolved.suffix.casefold() in (".lnk", ".url")

    # En el menú de inicio, accesos directos o carpetas que solo los contengan.
    for root in start_menu:
        if _is_under(resolved, root):
            if resolved.suffix.casefold() in (".lnk", ".url"):
                return True
            return resolved.is_dir() and _only_shortcuts(resolved)

    for root in (*_allowed_roots(), *extra_roots):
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

REGISTRY_ALLOWED_PREFIXES = (
    r"HKLM\SOFTWARE",
    r"HKCU\SOFTWARE",
)

REGISTRY_BLOCKED = (
    r"HKLM\SOFTWARE\CLASSES",
    r"HKLM\SOFTWARE\MICROSOFT",
    r"HKLM\SOFTWARE\POLICIES",
    r"HKLM\SOFTWARE\WOW6432NODE",
    r"HKCU\SOFTWARE\CLASSES",
    r"HKCU\SOFTWARE\MICROSOFT",
    r"HKCU\SOFTWARE\POLICIES",
    r"HKCU\SOFTWARE\WOW6432NODE",
)

# Valores del PATH que CeroRastro puede editar para quitar una entrada muerta.
# No se borra la clave ni el valor completo: solo el segmento que sobra.
PATH_SCOPES = {
    r"HKCU\Environment\Path": (
        winreg.HKEY_CURRENT_USER,
        "Environment",
        "PATH del usuario",
    ),
    r"HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment\Path": (
        winreg.HKEY_LOCAL_MACHINE,
        r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
        "PATH del sistema",
    ),
}


def is_protected_path_entry(entry: str) -> bool:
    """True si una entrada del PATH es esencial y no debe quitarse nunca."""
    raw = (entry or "").strip().strip('"').strip()
    if not raw:
        return True

    expanded = os.path.expandvars(raw)
    # Variables sin resolver: mejor no tocar nada.
    if "%" in expanded:
        return True

    path = Path(expanded)
    if not path.is_absolute():
        return True

    resolved = _resolved(path)
    if resolved == Path(resolved.anchor):
        return True

    # Todo lo que cuelga de Windows es intocable, no solo C:\Windows.
    if _is_under(resolved, _resolved(Path(r"C:\Windows"))):
        return True

    for root in _protected_exact():
        if resolved == _resolved(root):
            return True

    return False


PROTECTED_SERVICES = {
    "appinfo",
    "appmgmt",
    "audiosrv",
    "bits",
    "browser",
    "cryptsvc",
    "dcomlaunch",
    "dhcp",
    "dnscache",
    "eventlog",
    "lanmanserver",
    "lanmanworkstation",
    "msiserver",
    "nsi",
    "plugplay",
    "power",
    "profsvc",
    "rpcss",
    "schedule",
    "seclogon",
    "sppsvc",
    "sysmain",
    "termservice",
    "themes",
    "trustedinstaller",
    "user manager",
    "windefend",
    "winmgmt",
    "wscsvc",
    "wuauserv",
}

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

    # Nunca se borra la raíz SOFTWARE completa.
    if normalized in (r"HKLM\SOFTWARE", r"HKCU\SOFTWARE"):
        return True

    # Solo se permite tocar software instalado, nunca otras colmenas.
    if not any(
        normalized == prefix or normalized.startswith(prefix + "\\")
        for prefix in REGISTRY_ALLOWED_PREFIXES
    ):
        return True

    for prefix in (*PROTECTED_REGISTRY, *REGISTRY_BLOCKED):
        if normalized == prefix or normalized.startswith(prefix + "\\"):
            return True

    return False


def is_protected_service(name: str) -> bool:
    """True si el servicio es esencial para Windows."""
    return (name or "").strip().casefold() in PROTECTED_SERVICES


def is_protected_task(path: str) -> bool:
    """True si la tarea pertenece a Windows o a sus componentes."""
    normalized = "\\" + (path or "").strip().replace("/", "\\").strip("\\")
    lowered = normalized.casefold()
    return lowered == "\\" or lowered.startswith("\\microsoft\\")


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
