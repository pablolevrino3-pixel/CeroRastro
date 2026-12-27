"""Ventana principal de CeroRastro."""

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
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
        brand_sub = QLabel("Desinstala sin dejar rastro")
        brand_sub.setObjectName("BrandSub")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_sub)

        self.programs_tab = ProgramsTab()
        self.cleaner_tab = CleanerTab()
        self.log_tab = LogTab()

        self.nav_buttons: list[QPushButton] = []
        for index, label in enumerate(("Programas", "Limpiar", "Registro")):
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda _=False, i=index: self.switch_page(i))
            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

        sidebar_layout.addStretch(1)
        status = QLabel("SIN SEGUNDO PLANO\nEl proceso muere al cerrar")
        status.setObjectName("StatusBar")
        sidebar_layout.addWidget(status)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.programs_tab)
        self.stack.addWidget(self.cleaner_tab)
        self.stack.addWidget(self.log_tab)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)

        self.nav_buttons[0].setChecked(True)

    def switch_page(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for position, button in enumerate(self.nav_buttons):
            button.setChecked(position == index)
        if index == 0:
            self.programs_tab.refresh(silent=True)
        elif index == 2:
            self.log_tab.refresh()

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
                "Operación en curso",
                "Espera a que termine la operación antes de cerrar CeroRastro.",
            )
            event.ignore()
            return
        event.accept()
