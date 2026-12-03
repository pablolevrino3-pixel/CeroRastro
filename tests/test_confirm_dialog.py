import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from ui.confirm_dialog import ConfirmDialog


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_delete_button_is_always_clickable():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    assert dialog.delete_button.isEnabled() is True


def test_confirm_with_wrong_name_warns_and_does_not_accept(monkeypatch):
    _app()
    warnings = []
    monkeypatch.setattr(
        QMessageBox, "warning", lambda *args, **kwargs: warnings.append(args[2])
    )
    dialog = ConfirmDialog("Opera Stable", 3)
    dialog.input.setText("Opera")

    dialog._confirm()

    assert dialog.result() == 0
    assert warnings


def test_confirm_with_exact_name_accepts():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)
    dialog.input.setText("opera stable")

    dialog._confirm()

    assert dialog.result() == ConfirmDialog.Accepted
