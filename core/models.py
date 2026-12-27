"""Modelos de datos de CeroRastro."""

from dataclasses import dataclass, field


@dataclass
class InstalledProgram:
    name: str
    version: str = ""
    publisher: str = ""
    install_location: str = ""
    uninstall_string: str = ""
    quiet_uninstall_string: str = ""
    estimated_size_kb: int = 0
    install_date: str = ""
    icon: str = ""
    hive: str = ""
    key_name: str = ""

    @property
    def can_uninstall(self) -> bool:
        return bool(self.uninstall_string.strip() or self.quiet_uninstall_string.strip())


@dataclass
class LeftoverItem:
    kind: str
    path: str
    size_bytes: int = 0
    detail: str = ""
    checked: bool = True
    scope: str = ""
    reason: str = ""


@dataclass
class InstalledPackage(InstalledProgram):
    """Programa de Microsoft Store: añade PackageFamilyName para Remove-AppxPackage."""

    package_family_name: str = ""


@dataclass
class DeleteResult:
    deleted: int = 0
    failed: list[str] = field(default_factory=list)
    pending_reboot: list[str] = field(default_factory=list)
