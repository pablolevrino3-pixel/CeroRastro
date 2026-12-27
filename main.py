"""Punto de entrada de CeroRastro."""

import argparse
import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from core.deleter import delete_items
from core.elevation import is_admin, relaunch_as_admin
from core.leftovers import scan_leftovers
from core.logging import log_action
from core.models import InstalledProgram
from core.registry_programs import list_installed_programs
from core.uninstaller import (
    build_uninstall_command,
    resolve_uninstall_command,
    run_uninstaller,
)
from ui.main_window import MainWindow
from ui.theme import APP_QSS


__version__ = "1.1.0"


def resource_path(relative: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)


def _find_program(program_name: str) -> InstalledProgram | None:
    query = program_name.strip().casefold()
    for program in list_installed_programs():
        if program.name.casefold() == query or query in program.name.casefold():
            return program
    return None


def run_cli_uninstall(program_name: str) -> int:
    """Desinstala un programa por nombre sin interfaz gráfica."""
    program = _find_program(program_name)
    if program is None:
        print(f"No se encontró el programa: {program_name}")
        return 1

    print(f"Desinstalando: {program.name}")
    log_action(f"CLI desinstalación: {program.name}")

    command = build_uninstall_command(program)
    if command is None or resolve_uninstall_command(program) is None:
        print("Sin desinstalador oficial; buscando restos…")
        items = scan_leftovers(
            program,
            include_install_location=True,
            include_uninstall_key=True,
        )
    else:
        print(f"Ejecutando desinstalador: {command}")
        code = run_uninstaller(program)
        print(f"Desinstalador terminó con código {code}")
        include_install = True
        include_uninstall_key = code in (0, 3010)
        items = scan_leftovers(
            program,
            include_install_location=include_install,
            include_uninstall_key=include_uninstall_key,
        )

    if not items:
        print("No se encontraron restos.")
        return 0

    print(f"Restos encontrados: {len(items)}")
    for item in items:
        print(f"  [{item.kind}] {item.path}")

    result = delete_items(items)
    print(
        f"Borrados: {result.deleted}, "
        f"fallidos: {len(result.failed)}, "
        f"pendientes de reinicio: {len(result.pending_reboot)}"
    )
    for failure in result.failed:
        print(f"  FALLO: {failure}")

    return 0 if not result.failed else 2


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="CeroRastro", description="Desinstalador profundo y limpiador para Windows"
    )
    parser.add_argument(
        "--version", action="store_true", help="Mostrar la versión y salir"
    )
    parser.add_argument(
        "--uninstall",
        metavar="NOMBRE",
        help="Desinstala un programa por nombre en modo consola",
    )
    args = parser.parse_args()

    if args.version:
        print(f"CeroRastro {__version__}")
        return 0

    if args.uninstall:
        if not is_admin() and os.environ.get("CERORASTRO_NO_ELEVATE") != "1":
            if relaunch_as_admin():
                return 0
        return run_cli_uninstall(args.uninstall)

    elevated = is_admin()

    if not elevated and os.environ.get("CERORASTRO_NO_ELEVATE") != "1":
        if relaunch_as_admin():
            return 0

    app = QApplication(sys.argv)
    app.setApplicationName("CeroRastro")
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(True)
    app.setStyleSheet(APP_QSS)

    icon_path = resource_path(os.path.join("assets", "icon.ico"))
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    if not elevated:
        QMessageBox.warning(
            window,
            "Sin privilegios de administrador",
            "CeroRastro se ha abierto sin permisos de administrador.\n"
            "Podrás ver la lista de programas, pero no desinstalar ni borrar "
            "restos de Program Files o del registro de sistema.",
        )

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())