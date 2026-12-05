"""Confirmación sencilla antes del borrado definitivo."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)

from core.i18n import tr


class ConfirmDialog(QDialog):
    def __init__(self, program_name: str, item_count: int, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("confirm.title"))
        self.setMinimumWidth(520)
        self.program_name = program_name

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)

        title = QLabel(tr("confirm.heading"))
        title.setObjectName("PageTitle")
        warning = QLabel(
            tr("confirm.text", count=item_count, name=program_name)
        )
        warning.setWordWrap(True)

        buttons = QDialogButtonBox()
        cancel = buttons.addButton(tr("common.cancel"), QDialogButtonBox.RejectRole)
        self.delete_button = buttons.addButton(
            tr("preview.delete"), QDialogButtonBox.AcceptRole
        )
        self.delete_button.setObjectName("Danger")
        self.delete_button.setDefault(True)
        self.delete_button.setAutoDefault(True)
        cancel.setAutoDefault(False)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)

        layout.addWidget(title)
        layout.addWidget(warning)
        layout.addWidget(buttons)

        self.delete_button.setFocus()
