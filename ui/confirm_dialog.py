"""Confirmación antes del borrado definitivo: hay que escribir el nombre."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QLineEdit,
    QPushButton,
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
            "Escribe el nombre exacto del programa para confirmar:"
        )
        warning.setWordWrap(True)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(f"Escribe «{program_name}»")
        self.name_input.textChanged.connect(self._validate_name)

        self.delete_button = QPushButton("Borrar definitivamente")
        self.delete_button.setObjectName("Danger")
        self.delete_button.setDefault(True)
        self.delete_button.setAutoDefault(True)
        self.delete_button.setEnabled(False)

        buttons = QDialogButtonBox()
        cancel = buttons.addButton("Cancelar", QDialogButtonBox.RejectRole)
        buttons.addButton(self.delete_button, QDialogButtonBox.AcceptRole)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)

        layout.addWidget(title)
        layout.addWidget(warning)
        layout.addWidget(self.name_input)
        layout.addWidget(buttons)

        self.name_input.setFocus()

    def _validate_name(self) -> None:
        self.delete_button.setEnabled(
            self.name_input.text().strip().casefold()
            == self.program_name.strip().casefold()
        )
