"""Diálogo «Acerca de CeroRastro»."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFrame,
    QLabel,
    QVBoxLayout,
)

from core.i18n import tr
from core.version import APP_NAME, APP_VERSION, GITHUB_URL, INSTAGRAM_URL


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("about.title"))
        self.setFixedWidth(440)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 20)
        layout.setSpacing(10)

        title = QLabel(APP_NAME)
        title.setObjectName("AboutTitle")
        layout.addWidget(title)

        version = QLabel(tr("about.version", version=APP_VERSION))
        version.setObjectName("AboutMuted")
        layout.addWidget(version)

        description = QLabel(tr("about.description"))
        description.setWordWrap(True)
        description.setObjectName("AboutText")
        layout.addWidget(description)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setObjectName("AboutLine")
        layout.addWidget(line)

        author = QLabel(f'{tr("about.author")} <b>Pablo Levr</b>')
        author.setObjectName("AboutText")
        layout.addWidget(author)

        instagram = QLabel(
            f'{tr("about.instagram")}: '
            f'<a style="color:#00c2a8" href="{INSTAGRAM_URL}">@pablo.levr</a>'
        )
        instagram.setOpenExternalLinks(True)
        instagram.setObjectName("AboutText")
        layout.addWidget(instagram)

        github = QLabel(
            f'{tr("about.github")}: '
            f'<a style="color:#00c2a8" href="{GITHUB_URL}">'
            f"pablolevrino3-pixel/CeroRastro</a>"
        )
        github.setOpenExternalLinks(True)
        github.setObjectName("AboutText")
        layout.addWidget(github)

        license_label = QLabel(tr("about.license"))
        license_label.setObjectName("AboutMuted")
        layout.addWidget(license_label)

        layout.addStretch(1)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText(tr("about.close"))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
