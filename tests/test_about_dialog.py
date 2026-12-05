import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel

from core.i18n import LANGUAGES, set_language
from core.version import APP_VERSION, GITHUB_URL, INSTAGRAM_URL
from ui.about_dialog import AboutDialog


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_about_dialog_contains_version_and_links():
    _app()
    set_language("es", persist=False)
    dialog = AboutDialog()
    text = "\n".join(label.text() for label in dialog.findChildren(QLabel))

    assert APP_VERSION in text
    assert GITHUB_URL in text
    assert INSTAGRAM_URL in text
    assert "GPL-3.0" in text


def test_about_dialog_works_in_every_language():
    _app()
    try:
        for code in LANGUAGES:
            set_language(code, persist=False)
            dialog = AboutDialog()
            assert dialog.windowTitle()
            dialog.close()
    finally:
        set_language("es", persist=False)
