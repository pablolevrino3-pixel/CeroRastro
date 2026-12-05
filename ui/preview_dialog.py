"""Diálogo de vista previa de restos antes del borrado definitivo."""

from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from core.formatting import format_bytes
from core.i18n import tr
from core.models import InstalledProgram, LeftoverItem

KIND_ORDER = ("folder", "file", "registry", "path", "service", "task", "firewall")
KIND_KEYS = {
    "folder": "preview.group.folder",
    "file": "preview.group.file",
    "registry": "preview.group.registry",
    "path": "preview.group.path",
    "service": "preview.group.service",
    "task": "preview.group.task",
    "firewall": "preview.group.firewall",
}


class PreviewDialog(QDialog):
    def __init__(
        self, program: InstalledProgram, items: list[LeftoverItem], parent=None
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("preview.title"))
        self.resize(860, 560)
        self.program = program
        self.items = items
        self._updating = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        title = QLabel(tr("preview.heading", name=program.name))
        title.setObjectName("PageTitle")
        subtitle = QLabel(tr("preview.subtitle"))
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(
            (tr("preview.col.item"), tr("preview.col.detail"), tr("preview.col.size"))
        )
        self.tree.setColumnWidth(0, 470)
        self.tree.setColumnWidth(1, 220)
        self.tree.setAlternatingRowColors(True)
        self.tree.itemChanged.connect(self._on_item_changed)
        layout.addWidget(self.tree, 1)

        self.total_label = QLabel("")
        self.total_label.setObjectName("PageSubtitle")

        select_all = QPushButton(tr("preview.select_all"))
        select_none = QPushButton(tr("preview.select_none"))
        select_all.clicked.connect(lambda: self._set_all(Qt.Checked))
        select_none.clicked.connect(lambda: self._set_all(Qt.Unchecked))

        buttons = QDialogButtonBox()
        cancel = buttons.addButton(tr("common.cancel"), QDialogButtonBox.RejectRole)
        delete = buttons.addButton(
            tr("preview.delete"), QDialogButtonBox.AcceptRole
        )
        delete.setObjectName("Danger")
        delete.setDefault(True)
        cancel.setAutoDefault(False)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)

        bottom = QHBoxLayout()
        bottom.addWidget(self.total_label, 1)
        bottom.addWidget(select_all)
        bottom.addWidget(select_none)
        layout.addLayout(bottom)

        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(buttons)
        layout.addLayout(button_row)

        self._populate()
        self._update_total()

    def _populate(self) -> None:
        self._updating = True
        groups: dict[str, QTreeWidgetItem] = {}

        for kind in KIND_ORDER:
            kind_items = [item for item in self.items if item.kind == kind]
            if not kind_items:
                continue
            group = QTreeWidgetItem(
                [
                    tr(KIND_KEYS.get(kind, kind)),
                    tr("preview.group_count", count=len(kind_items)),
                    "",
                ]
            )
            group.setFlags(
                group.flags()
                | Qt.ItemIsUserCheckable
                | Qt.ItemIsAutoTristate
            )
            group.setCheckState(0, Qt.Checked)
            self.tree.addTopLevelItem(group)
            groups[kind] = group

            for item in kind_items:
                child = QTreeWidgetItem(
                    [item.path, item.detail, format_bytes(item.size_bytes)]
                )
                child.setFlags(child.flags() | Qt.ItemIsUserCheckable)
                child.setCheckState(0, Qt.Checked if item.checked else Qt.Unchecked)
                child.setData(0, Qt.UserRole, self.items.index(item))
                group.addChild(child)

            group.setExpanded(True)

        self.tree.resizeColumnToContents(1)
        self._updating = False

    def _set_all(self, state) -> None:
        self._updating = True
        for index in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(index)
            group.setCheckState(0, state)
            for child_index in range(group.childCount()):
                group.child(child_index).setCheckState(0, state)
        self._updating = False
        self._update_total()

    def _on_item_changed(self, item, column) -> None:
        if self._updating:
            return
        if item.parent() is not None:
            self._update_total()
            return

        self._updating = True
        state = item.checkState(0)
        if state != Qt.PartiallyChecked:
            for index in range(item.childCount()):
                item.child(index).setCheckState(0, state)
        self._updating = False
        self._update_total()

    def _checked_items(self) -> list[LeftoverItem]:
        checked: list[LeftoverItem] = []
        for index in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(index)
            for child_index in range(group.childCount()):
                child = group.child(child_index)
                if child.checkState(0) == Qt.Checked:
                    position = child.data(0, Qt.UserRole)
                    checked.append(replace(self.items[position], checked=True))
        return checked

    def _update_total(self) -> None:
        selected = self._checked_items()
        size = sum(item.size_bytes for item in selected)
        self.total_label.setText(
            tr(
                "preview.total",
                selected=len(selected),
                total=len(self.items),
                size=format_bytes(size),
            )
        )

    def selected_items(self) -> list[LeftoverItem]:
        return self._checked_items()
