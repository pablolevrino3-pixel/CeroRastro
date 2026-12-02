"""Ventana principal de CeroRastro."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("CeroRastro")
        self.resize(1120, 720)
        self.setMinimumSize(940, 600)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        brand = QLabel("CeroRastro")
        brand.setObjectName("Brand")
        brand_sub = QLabel("Desinstala sin dejar rastro")
        brand_sub.setObjectName("BrandSub")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_sub)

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
        self.stack.addWidget(self._placeholder("Programas", "Aquí aparecerá la lista de programas instalados."))
        self.stack.addWidget(self._placeholder("Limpiar", "Aquí aparecerá el limpiador de temporales y cachés."))
        self.stack.addWidget(self._placeholder("Registro", "Aquí se mostrará el registro de acciones."))

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)

        self.nav_buttons[0].setChecked(True)

    def _placeholder(self, title: str, subtitle: str) -> QWidget:
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(32, 28, 32, 28)
        page_layout.setSpacing(8)
        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("PageSubtitle")
        page_layout.addWidget(title_label)
        page_layout.addWidget(subtitle_label)
        page_layout.addStretch(1)
        return page

    def switch_page(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for position, button in enumerate(self.nav_buttons):
            button.setChecked(position == index)
