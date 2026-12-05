import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QPushButton

from core.models import InstalledProgram, LeftoverItem
from ui.preview_dialog import PreviewDialog


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def _button(dialog: PreviewDialog, text: str) -> QPushButton:
    return next(
        button
        for button in dialog.findChildren(QPushButton)
        if button.text() == text
    )


def _items() -> list[LeftoverItem]:
    return [
        LeftoverItem("folder", r"C:\Temp\Discord", 10, "Resto"),
        LeftoverItem("registry", r"HKCU\Software\Discord", 0, "Registro"),
    ]


def test_delete_button_accepts_the_dialog():
    _app()
    dialog = PreviewDialog(InstalledProgram(name="Discord"), _items())

    _button(dialog, "Borrar definitivamente").click()

    assert dialog.result() == PreviewDialog.Accepted


def test_cancel_button_rejects_the_dialog():
    _app()
    dialog = PreviewDialog(InstalledProgram(name="Discord"), _items())

    _button(dialog, "Cancelar").click()

    assert dialog.result() == PreviewDialog.Rejected


def test_selected_items_are_checked_by_default():
    _app()
    dialog = PreviewDialog(InstalledProgram(name="Discord"), _items())

    assert len(dialog.selected_items()) == 2


def test_unchecked_items_are_not_returned():
    _app()
    items = _items()
    items[0].checked = False
    dialog = PreviewDialog(InstalledProgram(name="Discord"), items)

    assert [item.path for item in dialog.selected_items()] == [items[1].path]


def test_buttons_fit_inside_the_dialog():
    _app()
    dialog = PreviewDialog(InstalledProgram(name="Discord"), _items())
    dialog.show()
    QApplication.processEvents()

    assert dialog.width() <= 900
    for button in dialog.findChildren(QPushButton):
        position = button.mapTo(dialog, button.rect().topLeft())
        assert position.x() + button.width() <= dialog.width()
        assert position.y() + button.height() <= dialog.height()
