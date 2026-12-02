"""Punto de entrada de CeroRastro."""

import os
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from core.elevation import is_admin, relaunch_as_admin
from ui.main_window import MainWindow
from ui.theme import APP_QSS


def main() -> int:
    elevated = is_admin()

    if not elevated and os.environ.get("CERORASTRO_NO_ELEVATE") != "1":
        if relaunch_as_admin():
            return 0

    app = QApplication(sys.argv)
    app.setApplicationName("CeroRastro")
    app.setQuitOnLastWindowClosed(True)
    app.setStyleSheet(APP_QSS)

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
