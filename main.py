"""Punto de entrada de CeroRastro."""

import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from core.elevation import is_admin, relaunch_as_admin
from core.i18n import detect_language, set_language, tr
from core.version import APP_NAME, APP_VERSION
from ui.main_window import MainWindow
from ui.theme import APP_QSS


def resource_path(relative: str) -> str:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, relative)
    candidates = [
        os.path.dirname(os.path.abspath(__file__)),
        os.path.dirname(os.path.abspath(sys.executable)),
    ]
    for candidate in candidates:
        path = os.path.join(candidate, relative)
        if os.path.exists(path):
            return path
    return os.path.join(candidates[0], relative)


def main() -> int:
    set_language(detect_language(), persist=False)
    elevated = is_admin()

    if not elevated and os.environ.get("CERORASTRO_NO_ELEVATE") != "1":
        if relaunch_as_admin():
            return 0

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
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
            tr("admin.title"),
            tr("admin.text"),
        )

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
