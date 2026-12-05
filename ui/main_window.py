"""Ventana principal de CeroRastro."""

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANGUAGES, current_language, set_language, tr
from ui.about_dialog import AboutDialog
from ui.cleaner_tab import CleanerTab
from ui.log_tab import LogTab
from ui.programs_tab import ProgramsTab


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("CeroRastro")
        self.resize(1180, 760)
        self.setMinimumSize(980, 620)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(214)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        brand = QLabel("CeroRastro")
        brand.setObjectName("Brand")
        brand_sub = QLabel(tr("app.tagline"))
        brand_sub.setObjectName("BrandSub")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_sub)

        self.programs_tab = ProgramsTab()
        self.cleaner_tab = CleanerTab()
        self.log_tab = LogTab()

        self.nav_buttons: list[QPushButton] = []
        for index, key in enumerate(
            ("nav.programs", "nav.clean", "nav.log")
        ):
            button = QPushButton(tr(key))
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda _=False, i=index: self.switch_page(i))
            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

        sidebar_layout.addStretch(1)

        language_box = QVBoxLayout()
        language_box.setContentsMargins(16, 0, 16, 10)
        language_box.setSpacing(4)
        language_label = QLabel(tr("language.label"))
        language_label.setObjectName("LanguageLabel")
        self.language_combo = QComboBox()
        for code, name in LANGUAGES.items():
            self.language_combo.addItem(name, code)
        position = self.language_combo.findData(current_language())
        if position >= 0:
            self.language_combo.setCurrentIndex(position)
        self.language_combo.currentIndexChanged.connect(
            self._on_language_changed
        )
        language_box.addWidget(language_label)
        language_box.addWidget(self.language_combo)
        sidebar_layout.addLayout(language_box)

        status = QLabel(tr("status.background"))
        status.setObjectName("StatusBar")
        sidebar_layout.addWidget(status)

        about_button = QPushButton(tr("about.open"))
        about_button.setObjectName("AboutButton")
        about_button.setCursor(Qt.PointingHandCursor)
        about_button.clicked.connect(self._open_about)
        sidebar_layout.addWidget(about_button)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.programs_tab)
        self.stack.addWidget(self.cleaner_tab)
        self.stack.addWidget(self.log_tab)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)

        self.nav_buttons[0].setChecked(True)

    def _open_about(self) -> None:
        AboutDialog(self).exec()

    def switch_page(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for position, button in enumerate(self.nav_buttons):
            button.setChecked(position == index)
        if index == 0:
            self.programs_tab.refresh(silent=True)
        elif index == 2:
            self.log_tab.refresh()

    def _on_language_changed(self, index: int) -> None:
        code = self.language_combo.itemData(index)
        if not code or code == current_language():
            return
        set_language(code)
        QMessageBox.information(
            self,
            tr("language.restart_title"),
            tr("language.restart"),
        )

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.WindowActivate:
            self.programs_tab.refresh(silent=True)

    def closeEvent(self, event) -> None:
        flow = self.programs_tab._flow
        busy = self.cleaner_tab.runner.busy() or (
            flow is not None and flow.runner.busy()
        )
        if busy:
            QMessageBox.information(
                self,
                tr("busy.title"),
                tr("busy.text"),
            )
            event.ignore()
            return
        event.accept()
