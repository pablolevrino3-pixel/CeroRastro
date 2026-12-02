"""Pestaña de registro de acciones."""

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.logging import read_log


class LogTab(QWidget):
    def __init__(self) -> None:
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        title = QLabel("Registro")
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            "Solo se guarda un historial de acciones para auditoría. "
            "No se guarda copia de nada de lo borrado."
        )
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles, 1)

        refresh = QPushButton("Actualizar")
        refresh.clicked.connect(self.refresh)
        header.addWidget(refresh, 0)
        layout.addLayout(header)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text, 1)

        self.refresh()

    def refresh(self) -> None:
        content = read_log()
        self.text.setPlainText(content or "Todavía no hay acciones registradas.")
