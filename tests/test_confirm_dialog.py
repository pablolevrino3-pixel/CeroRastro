import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLineEdit

from ui.confirm_dialog import ConfirmDialog


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_delete_button_is_always_clickable():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    assert dialog.delete_button.isEnabled() is True


def test_dialog_has_no_name_input():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    assert dialog.findChildren(QLineEdit) == []


def test_confirm_accepts_directly():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.delete_button.click()

    assert dialog.result() == ConfirmDialog.Accepted


def test_cancel_rejects():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.reject()

    assert dialog.result() == ConfirmDialog.Rejected
