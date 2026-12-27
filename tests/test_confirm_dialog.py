import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLineEdit

from ui.confirm_dialog import ConfirmDialog


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_dialog_has_name_input():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    assert len(dialog.findChildren(QLineEdit)) == 1


def test_delete_button_starts_disabled():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    assert dialog.delete_button.isEnabled() is False


def test_delete_button_enabled_when_name_matches():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.name_input.setText("Opera Stable")

    assert dialog.delete_button.isEnabled() is True


def test_delete_button_stays_disabled_for_wrong_name():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.name_input.setText("Otro programa")

    assert dialog.delete_button.isEnabled() is False


def test_name_match_is_case_insensitive():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.name_input.setText("opera stable")

    assert dialog.delete_button.isEnabled() is True


def test_confirm_accepts_when_name_matches():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.name_input.setText("Opera Stable")
    dialog.delete_button.click()

    assert dialog.result() == ConfirmDialog.Accepted


def test_cancel_rejects():
    _app()
    dialog = ConfirmDialog("Opera Stable", 3)

    dialog.reject()

    assert dialog.result() == ConfirmDialog.Rejected
