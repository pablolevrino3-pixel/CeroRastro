"""Pestaña del limpiador de temporales y cachés."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.cleaner import build_categories, clean, measure
from core.formatting import format_bytes
from core.i18n import tr
from core.logging import log_action
from ui.workers import ProgressRunner


class CleanerTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.categories = build_categories()
        self.runner = ProgressRunner(self)
        self._items: dict[str, QTreeWidgetItem] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(12)

        title = QLabel(tr("clean.title"))
        title.setObjectName("PageTitle")
        subtitle = QLabel(tr("clean.subtitle"))
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(
            (tr("clean.col.category"), tr("clean.col.what"), tr("clean.col.size"))
        )
        self.tree.setColumnWidth(0, 250)
        self.tree.setColumnWidth(1, 460)
        self.tree.setAlternatingRowColors(True)
        layout.addWidget(self.tree, 1)

        bottom = QHBoxLayout()
        self.total_label = QLabel(tr("clean.hint"))
        self.total_label.setObjectName("PageSubtitle")
        self.analyze_button = QPushButton(tr("clean.analyze"))
        self.analyze_button.clicked.connect(self.analyze)
        self.clean_button = QPushButton(tr("clean.clean"))
        self.clean_button.setObjectName("Primary")
        self.clean_button.clicked.connect(self.clean_selected)
        bottom.addWidget(self.total_label, 1)
        bottom.addWidget(self.analyze_button)
        bottom.addWidget(self.clean_button)
        layout.addLayout(bottom)

        self._populate()

    def _populate(self) -> None:
        self.tree.clear()
        self._items.clear()
        for category in self.categories:
            item = QTreeWidgetItem(
                [category.name, category.description, "—" if category.special else "…"]
            )
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(0, Qt.Checked if category.selected else Qt.Unchecked)
            item.setData(0, Qt.UserRole, category.key)
            self.tree.addTopLevelItem(item)
            self._items[category.key] = item

    def _selected_categories(self):
        selected = []
        for category in self.categories:
            item = self._items.get(category.key)
            if item is not None and item.checkState(0) == Qt.Checked:
                selected.append(category)
        return selected

    def analyze(self) -> None:
        categories = list(self.categories)
        self.runner.run(
            tr("clean.analyzing_title"),
            tr("clean.analyzing_text"),
            lambda: [measure(category) for category in categories],
            self._after_analyze,
        )

    def _after_analyze(self, sizes: list[int]) -> None:
        total = 0
        for category, size in zip(self.categories, sizes):
            item = self._items.get(category.key)
            if item is None:
                continue
            if category.special:
                item.setText(2, "—")
            else:
                item.setText(2, format_bytes(size))
                total += size
        self.total_label.setText(
            tr("clean.recoverable", size=format_bytes(total))
        )

    def clean_selected(self) -> None:
        selected = self._selected_categories()
        if not selected:
            QMessageBox.information(
                self,
                tr("clean.nothing_title"),
                tr("clean.nothing_text"),
            )
            return

        if not self._confirm_clean(len(selected)):
            return

        categories = list(selected)
        log_action(
            tr(
                "logmsg.clean_requested",
                names=", ".join(category.name for category in categories),
            )
        )
        self.runner.run(
            tr("clean.cleaning_title"),
            tr("clean.cleaning_text"),
            lambda: [clean(category) for category in categories],
            self._after_clean,
        )

    def _confirm_clean(self, count: int) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(tr("clean.confirm_title"))
        box.setText(tr("clean.confirm_text", count=count))
        accept = box.addButton(tr("clean.confirm_yes"), QMessageBox.AcceptRole)
        cancel = box.addButton(tr("common.cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is accept

    def _after_clean(self, results) -> None:
        freed = sum(result.freed_bytes for result in results)
        deleted = sum(result.deleted for result in results)
        failed = [failure for result in results for failure in result.failed]

        log_action(
            tr(
                "logmsg.clean_done",
                deleted=deleted,
                size=format_bytes(freed),
            )
        )

        lines = [
            tr("clean.done_deleted", count=deleted),
            tr("clean.done_freed", size=format_bytes(freed)),
        ]
        if deleted == 0 and not failed:
            lines.append(tr("clean.done_empty"))
        if failed:
            log_action(
                tr("logmsg.clean_incomplete", failures=" | ".join(failed[:10]))
            )
            lines.append(tr("clean.done_failed", count=len(failed)))
            lines.extend(f"· {failure}" for failure in failed[:8])
            if len(failed) > 8:
                lines.append(
                    tr("clean.done_more", count=len(failed) - 8)
                )
            lines.append(tr("clean.done_busy"))

        QMessageBox.information(
            self, tr("clean.done_title"), "\n".join(lines)
        )
        self.analyze()
