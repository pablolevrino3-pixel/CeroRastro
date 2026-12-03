"""Lectura de programas instalados desde el registro de Windows."""

import winreg

from core.models import InstalledProgram

UNINSTALL_PATH = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"

VIEWS = (
    (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY, "HKLM64", 0),
    (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY, "HKLM32", 1),
    (winreg.HKEY_CURRENT_USER, 0, "HKCU", 2),
)

SKIP_RELEASE_TYPES = {"update", "hotfix", "security update", "service pack"}


def parse_install_date(raw: str) -> str:
    raw = (raw or "").strip()
    if len(raw) == 8 and raw.isdigit():
        return f"{raw[6:8]}/{raw[4:6]}/{raw[0:4]}"
    return raw


def format_size(kb: int) -> str:
    if not kb or kb <= 0:
        return "—"
    if kb >= 1024 * 1024:
        return f"{kb / (1024 * 1024):.1f}".replace(".", ",") + " GB"
    if kb >= 1024:
        return f"{kb / 1024:.1f}".replace(".", ",") + " MB"
    return f"{kb} KB"


def _as_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _clean(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def entry_to_program(values: dict, hive: str, key_name: str) -> InstalledProgram | None:
    name = _clean(values.get("DisplayName"))
    if not name:
        return None

    if str(values.get("SystemComponent", "0")).strip() == "1":
        return None

    if str(values.get("NoRemove", "0")).strip() == "1":
        return None

    if _clean(values.get("ParentKeyName")):
        return None

    release_type = _clean(values.get("ReleaseType")).casefold()
    if release_type in SKIP_RELEASE_TYPES:
        return None

    install_location = _clean(values.get("InstallLocation")).strip('"')
    uninstall_string = _clean(values.get("UninstallString"))
    quiet_uninstall_string = _clean(values.get("QuietUninstallString"))

    return InstalledProgram(
        name=name,
        version=_clean(values.get("DisplayVersion")),
        publisher=_clean(values.get("Publisher")),
        install_location=install_location,
        uninstall_string=uninstall_string,
        quiet_uninstall_string=quiet_uninstall_string,
        estimated_size_kb=_as_int(values.get("EstimatedSize")),
        install_date=parse_install_date(_clean(values.get("InstallDate"))),
        icon=_clean(values.get("DisplayIcon")),
        hive=hive,
        key_name=key_name,
    )


def _read_values(key) -> dict:
    values = {}
    index = 0
    while True:
        try:
            name, value, _ = winreg.EnumValue(key, index)
        except OSError:
            break
        values[name] = value
        index += 1
    return values


def programs_signature(programs: list[InstalledProgram]) -> tuple:
    """Huella de la lista para detectar instalaciones o desinstalaciones."""
    return tuple(
        sorted(
            (
                program.name,
                program.version,
                program.publisher,
                program.install_location,
                program.uninstall_string,
            )
            for program in programs
        )
    )


def _dedup_key(program: InstalledProgram) -> tuple:
    return (
        program.name.casefold(),
        program.version.casefold(),
        program.publisher.casefold(),
    )


def list_installed_programs() -> list[InstalledProgram]:
    programs: dict[tuple, InstalledProgram] = {}

    for root, view, hive, priority in VIEWS:
        try:
            with winreg.OpenKey(root, UNINSTALL_PATH, 0, winreg.KEY_READ | view) as uninstall:
                index = 0
                while True:
                    try:
                        key_name = winreg.EnumKey(uninstall, index)
                    except OSError:
                        break
                    index += 1

                    try:
                        with winreg.OpenKey(uninstall, key_name, 0, winreg.KEY_READ | view) as entry:
                            program = entry_to_program(_read_values(entry), hive, key_name)
                    except OSError:
                        continue

                    if program is None:
                        continue

                    key = _dedup_key(program)
                    existing = programs.get(key)
                    if existing is None:
                        programs[key] = program
                        continue

                    existing_priority = next(
                        (item[3] for item in VIEWS if item[2] == existing.hive), 9
                    )
                    if priority < existing_priority or (
                        not existing.can_uninstall and program.can_uninstall
                    ):
                        programs[key] = program
        except OSError:
            continue

    return sorted(programs.values(), key=lambda program: program.name.casefold())
