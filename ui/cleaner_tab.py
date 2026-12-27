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

        title = QLabel("Limpiar el equipo")
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            "Temporales, cachés y papelera. Nunca se tocan documentos, descargas "
            "ni perfiles de usuario."
        )
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Categoría", "Qué se borra", "Tamaño"])
        self.tree.setColumnWidth(0, 250)
        self.tree.setColumnWidth(1, 460)
        self.tree.setAlternatingRowColors(True)
        layout.addWidget(self.tree, 1)

        bottom = QHBoxLayout()
        self.total_label = QLabel("Pulsa «Analizar» para calcular el espacio.")
        self.total_label.setObjectName("PageSubtitle")
        self.analyze_button = QPushButton("Analizar")
        self.analyze_button.clicked.connect(self.analyze)
        self.clean_button = QPushButton("Limpiar seleccionado")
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
            "Analizando",
            "Calculando el espacio que se puede liberar…",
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
        self.total_label.setText(f"Espacio recuperable: {format_bytes(total)}")

    def clean_selected(self) -> None:
        selected = self._selected_categories()
        if not selected:
            QMessageBox.information(
                self, "Nada seleccionado", "Marca al menos una categoría para limpiar."
            )
            return

        if not self._confirm_clean(len(selected)):
            return

        categories = list(selected)
        log_action(
            "Limpieza solicitada: " + ", ".join(category.name for category in categories)
        )
        self.runner.run(
            "Limpiando",
            "Borrando los archivos seleccionados…",
            lambda: [clean(category) for category in categories],
            self._after_clean,
        )

    def _confirm_clean(self, count: int) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Limpiar el equipo")
        box.setText(
            f"Se van a limpiar {count} categoría(s) de forma permanente.\n\n"
            "No se tocarán documentos, descargas, escritorio ni contraseñas."
        )
        accept = box.addButton("Sí, limpiar", QMessageBox.AcceptRole)
        cancel = box.addButton("Cancelar", QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is accept

    def _after_clean(self, results) -> None:
        freed = sum(result.freed_bytes for result in results)
        deleted = sum(result.deleted for result in results)
        failed = [failure for result in results for failure in result.failed]

        log_action(f"Limpieza: {deleted} elementos, {format_bytes(freed)} liberados")

        lines = [f"Elementos eliminados: {deleted}", f"Espacio liberado: {format_bytes(freed)}"]
        if deleted == 0 and not failed:
            lines.append(
                "\nNo había archivos que borrar en las categorías seleccionadas."
            )
        if failed:
            log_action("Limpieza incompleta: " + " | ".join(failed[:10]))
            lines.append(f"\nNo se pudieron borrar {len(failed)} elemento(s):")
            lines.extend(f"· {failure}" for failure in failed[:8])
            if len(failed) > 8:
                lines.append(f"… y {len(failed) - 8} más (ver Registro).")
            lines.append(
                "\nSi algún archivo sigue en uso, cierra el programa correspondiente "
                "y vuelve a intentarlo."
            )

        QMessageBox.information(self, "Limpieza completada", "\n".join(lines))
        self.analyze()
