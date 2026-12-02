"""Flujo completo: desinstalador oficial, vista previa y borrado definitivo."""

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QMessageBox

from core.deleter import delete_items
from core.formatting import format_bytes
from core.leftovers import scan_leftovers
from core.logging import log_action
from core.models import InstalledProgram, LeftoverItem
from core.uninstaller import run_uninstaller
from ui.confirm_dialog import ConfirmDialog
from ui.preview_dialog import PreviewDialog
from ui.workers import ProgressRunner

_ACTIVE_FLOWS: list["UninstallFlow"] = []


class UninstallFlow(QObject):
    finished = Signal()

    def __init__(self, parent, program: InstalledProgram, on_finished=None) -> None:
        super().__init__(parent)
        self.parent_widget = parent
        self.program = program
        self.on_finished = on_finished
        self.runner = ProgressRunner(parent)

    def start(self) -> None:
        answer = QMessageBox.question(
            self.parent_widget,
            "Desinstalar por completo",
            f"Se ejecutará el desinstalador oficial de «{self.program.name}».\n\n"
            "Cuando termine, CeroRastro buscará los restos y te mostrará una vista "
            "previa antes de borrar nada de forma permanente.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            self._finish()
            return

        log_action(f"Inicio de desinstalación: {self.program.name}")
        self.runner.run(
            "Desinstalando",
            f"Ejecutando el desinstalador de «{self.program.name}»...",
            lambda: run_uninstaller(self.program),
            self._after_uninstall,
        )

    def _after_uninstall(self, code: int) -> None:
        log_action(f"Desinstalador de {self.program.name} terminó con código {code}")
        if code not in (0, 3010):
            QMessageBox.warning(
                self.parent_widget,
                "Desinstalador finalizado",
                f"El desinstalador terminó con el código {code}. Puede que lo hayas "
                "cancelado o que haya necesitado intervención.\n\n"
                "Continuaré buscando restos por si quedó algo.",
            )

        self.runner.run(
            "Buscando restos",
            "Buscando carpetas, registro, servicios y tareas que hayan quedado...",
            lambda: scan_leftovers(self.program),
            self._show_preview,
        )

    def _show_preview(self, items: list[LeftoverItem]) -> None:
        log_action(f"Restos encontrados para {self.program.name}: {len(items)}")
        if not items:
            QMessageBox.information(
                self.parent_widget,
                "Sin restos",
                "No se han encontrado restos de este programa. La desinstalación "
                "ha quedado limpia.",
            )
            self._finish()
            return

        preview = PreviewDialog(self.program, items, self.parent_widget)
        if preview.exec() != PreviewDialog.Accepted:
            self._finish()
            return

        selected = preview.selected_items()
        if not selected:
            QMessageBox.information(
                self.parent_widget,
                "Nada seleccionado",
                "No has seleccionado ningún resto, así que no se borrará nada.",
            )
            self._finish()
            return

        confirm = ConfirmDialog(self.program.name, len(selected), self.parent_widget)
        if confirm.exec() != ConfirmDialog.Accepted:
            self._finish()
            return

        self.runner.run(
            "Borrando restos",
            "Borrando los restos seleccionados de forma permanente...",
            lambda: delete_items(selected),
            self._after_delete,
        )

    def _after_delete(self, result) -> None:
        log_action(
            f"Borrado de {self.program.name}: {result.deleted} eliminados, "
            f"{len(result.failed)} fallidos, {len(result.pending_reboot)} para reinicio"
        )

        lines = [f"Elementos borrados: {result.deleted}"]
        if result.failed:
            lines.append(f"No se pudieron borrar: {len(result.failed)}")
            lines.extend(f"· {failure}" for failure in result.failed[:8])
            if len(result.failed) > 8:
                lines.append(f"… y {len(result.failed) - 8} más (ver Registro).")
        if result.pending_reboot:
            lines.append(
                f"Se borrarán al reiniciar: {len(result.pending_reboot)} "
                "(archivos bloqueados)."
            )
        if not result.failed and not result.pending_reboot:
            lines.append("\nNo queda ni un solo rastro seleccionado.")

        QMessageBox.information(
            self.parent_widget,
            "Desinstalación completada",
            "\n".join(lines),
        )
        self._finish()

    def _finish(self) -> None:
        self.finished.emit()
        if self.on_finished is not None:
            self.on_finished()
        if self in _ACTIVE_FLOWS:
            _ACTIVE_FLOWS.remove(self)


def start_uninstall(parent, program: InstalledProgram, on_finished=None) -> UninstallFlow:
    flow = UninstallFlow(parent, program, on_finished)
    _ACTIVE_FLOWS.append(flow)
    flow.start()
    return flow
