"""Confirmación escrita antes del borrado definitivo."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QLineEdit,
    QMessageBox,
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

        self.input = QLineEdit()
        self.input.setPlaceholderText(program_name)
        self.input.textChanged.connect(self._validate)

        self.hint = QLabel("Escribe el nombre exacto para activar el borrado.")
        self.hint.setObjectName("PageSubtitle")
        self.hint.setWordWrap(True)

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
        buttons.accepted.connect(self._confirm)

        layout.addWidget(title)
        layout.addWidget(warning)
        layout.addWidget(self.input)
        layout.addWidget(self.hint)
        layout.addWidget(buttons)

        self.input.setFocus()

    def _matches(self) -> bool:
        typed = self.input.text().strip().casefold()
        return typed == self.program_name.strip().casefold()

    def _validate(self) -> None:
        if self._matches():
            self.hint.setText("Nombre correcto. Ya puedes borrar de forma permanente.")
            self.hint.setStyleSheet("color: #7dd3a7;")
        else:
            self.hint.setText("El nombre no coincide todavía. Debe ser exactamente igual.")
            self.hint.setStyleSheet("color: #f0a4a4;")

    def _confirm(self) -> None:
        if not self._matches():
            QMessageBox.warning(
                self,
                "Nombre incorrecto",
                f"Para borrar debes escribir exactamente:\n\n{self.program_name}",
            )
            self.input.setFocus()
            self.input.selectAll()
            return
        self.accept()
