"""Pestaña de registro de acciones."""

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.i18n import tr
from core.logging import read_log


class LogTab(QWidget):
    def __init__(self) -> None:
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        title = QLabel(tr("log.title"))
        title.setObjectName("PageTitle")
        subtitle = QLabel(tr("log.subtitle"))
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles, 1)

        refresh = QPushButton(tr("common.refresh"))
        refresh.clicked.connect(self.refresh)
        header.addWidget(refresh, 0)
        layout.addLayout(header)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text, 1)

        self.refresh()

    def refresh(self) -> None:
        content = read_log()
        self.text.setPlainText(content or tr("log.empty"))
