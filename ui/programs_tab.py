"""Pestaña con todos los programas instalados."""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.i18n import tr
from core.registry_programs import (
    format_size,
    list_installed_programs,
    programs_signature,
)
from ui.uninstall_flow import start_leftover_cleanup, start_uninstall


class ProgramsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.programs = []
        self._flow = None
        self._signature = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        title = QLabel(tr("programs.title"))
        title.setObjectName("PageTitle")
        subtitle = QLabel(tr("programs.subtitle"))
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles, 1)

        self.refresh_button = QPushButton(tr("common.refresh"))
        self.refresh_button.clicked.connect(self.refresh)
        header.addWidget(self.refresh_button, 0, Qt.AlignTop)
        layout.addLayout(header)

        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("programs.search"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.populate)
        layout.addWidget(self.search)

        columns = (
            tr("programs.col.name"),
            tr("programs.col.publisher"),
            tr("programs.col.version"),
            tr("programs.col.size"),
            tr("programs.col.installed"),
            tr("programs.col.location"),
        )
        self.table = QTableWidget(0, len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._on_double_click)

        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.Stretch)
        for column in range(1, 5):
            header_view.setSectionResizeMode(column, QHeaderView.ResizeToContents)
        header_view.setSectionResizeMode(5, QHeaderView.Stretch)
        self.table.itemSelectionChanged.connect(self._update_button)
        layout.addWidget(self.table, 1)

        bottom = QHBoxLayout()
        self.count_label = QLabel(tr("programs.count.loading"))
        self.count_label.setObjectName("PageSubtitle")
        self.leftovers_button = QPushButton(tr("programs.leftovers"))
        self.leftovers_button.setToolTip(tr("programs.leftovers_tip"))
        self.leftovers_button.clicked.connect(self._on_leftovers)
        self.uninstall_button = QPushButton(tr("programs.uninstall"))
        self.uninstall_button.setObjectName("Primary")
        self.uninstall_button.setEnabled(False)
        self.uninstall_button.clicked.connect(self._on_uninstall)
        bottom.addWidget(self.count_label, 1)
        bottom.addWidget(self.leftovers_button)
        bottom.addWidget(self.uninstall_button)
        layout.addLayout(bottom)

        self.refresh()

        self._timer = QTimer(self)
        self._timer.setInterval(4000)
        self._timer.timeout.connect(lambda: self.refresh(silent=True))
        self._timer.start()

    # --- Datos ---------------------------------------------------------------

    def refresh(self, silent: bool = False) -> None:
        if silent and QApplication.activeModalWidget() is not None:
            return
        if not silent:
            QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            programs = list_installed_programs()
        finally:
            if not silent:
                QApplication.restoreOverrideCursor()

        signature = programs_signature(programs)
        if silent and signature == self._signature:
            return

        self.programs = programs
        self._signature = signature
        self.populate()

    def populate(self) -> None:
        selected = self.selected_program()
        selected_key = (
            (selected.name, selected.uninstall_string) if selected else None
        )

        query = self.search.text().strip().casefold()
        visible = [
            program
            for program in self.programs
            if not query
            or query in program.name.casefold()
            or query in program.publisher.casefold()
        ]

        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for row, program in enumerate(visible):
            self.table.insertRow(row)
            values = (
                program.name,
                program.publisher or "—",
                program.version or "—",
                format_size(program.estimated_size_kb),
                program.install_date or "—",
                program.install_location or "—",
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 0:
                    item.setData(Qt.UserRole, program)
                    item.setToolTip(program.name)
                self.table.setItem(row, column, item)
        self.table.setSortingEnabled(True)

        if selected_key is not None:
            for row in range(self.table.rowCount()):
                item = self.table.item(row, 0)
                if item is None:
                    continue
                program = item.data(Qt.UserRole)
                if (program.name, program.uninstall_string) == selected_key:
                    self.table.selectRow(row)
                    break

        total = len(self.programs)
        if query:
            self.count_label.setText(
                tr("programs.count.filtered", visible=len(visible), total=total)
            )
        else:
            self.count_label.setText(tr("programs.count.total", total=total))
        self._update_button()

    def selected_program(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.UserRole) if item is not None else None

    # --- Acciones ------------------------------------------------------------

    def _update_button(self) -> None:
        program = self.selected_program()
        self.uninstall_button.setEnabled(bool(program))

    def _on_double_click(self, _index) -> None:
        if self.uninstall_button.isEnabled():
            self._on_uninstall()

    def _on_uninstall(self) -> None:
        program = self.selected_program()
        if program is None:
            return

        self._flow = start_uninstall(self, program, self.refresh)

    def _on_leftovers(self) -> None:
        name, accepted = QInputDialog.getText(
            self,
            tr("programs.leftovers_title"),
            tr("programs.leftovers_prompt"),
        )
        name = name.strip()
        if not accepted or not name:
            return
        self._flow = start_leftover_cleanup(self, name, self.refresh)
