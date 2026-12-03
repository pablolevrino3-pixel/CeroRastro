"""Confirmación sencilla antes del borrado definitivo."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)


class ConfirmDialog(QDialog):
    def __init__(self, program_name: str, item_count: int, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Confirmar borrado definitivo")
        self.setMinimumWidth(520)
        self.program_name = program_name

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)

        title = QLabel("Esta acción no se puede deshacer")
        title.setObjectName("PageTitle")
        warning = QLabel(
            f"Se van a borrar {item_count} elemento(s) de «{program_name}» de forma "
            "permanente. No habrá cuarentena, copia de seguridad ni restauración.\n\n"
            "¿Quieres continuar?"
        )
        warning.setWordWrap(True)

        buttons = QDialogButtonBox()
        cancel = buttons.addButton("Cancelar", QDialogButtonBox.RejectRole)
        self.delete_button = buttons.addButton(
            "Borrar definitivamente", QDialogButtonBox.AcceptRole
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
