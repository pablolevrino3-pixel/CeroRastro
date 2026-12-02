"""Modelos de datos de CeroRastro."""

from dataclasses import dataclass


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
