"""Flujo completo: desinstalador oficial, vista previa y borrado definitivo."""

import subprocess
from pathlib import Path

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QMessageBox

from core.deleter import delete_items
from core.formatting import format_bytes
from core.leftovers import scan_leftovers
from core.logging import log_action
from core.models import InstalledProgram, LeftoverItem
from core.safety import is_protected_path, is_safe_path
from core.uninstaller import (
    build_uninstall_command,
    resolve_uninstall_command,
    run_uninstaller,
)
from ui.confirm_dialog import ConfirmDialog
from ui.preview_dialog import PreviewDialog
from ui.workers import ProgressRunner

_ACTIVE_FLOWS: list["UninstallFlow"] = []


class UninstallFlow(QObject):
    finished = Signal()

    def __init__(
        self,
        parent,
        program: InstalledProgram,
        on_finished=None,
        leftovers_only: bool = False,
    ) -> None:
        super().__init__(parent)
        self.parent_widget = parent
        self.program = program
        self.on_finished = on_finished
        self.leftovers_only = leftovers_only
        self.runner = ProgressRunner(parent)

    def start(self) -> None:
        if self.leftovers_only:
            self._scan_orphan_leftovers()
            return

        command = build_uninstall_command(self.program)
        if command is None or resolve_uninstall_command(self.program) is None:
            self._offer_manual_cleanup()
            return

        box = QMessageBox(self.parent_widget)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle("Desinstalar por completo")
        box.setText(
            f"Se ejecutará el desinstalador oficial de «{self.program.name}».\n\n"
            f"Comando: {command}\n\n"
            "Cuando termine, CeroRastro buscará los restos y te mostrará una vista "
            "previa antes de borrar nada de forma permanente."
        )
        accept = box.addButton("Sí, desinstalar", QMessageBox.AcceptRole)
        cancel = box.addButton("Cancelar", QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() is not accept:
            self._finish()
            return

        log_action(f"Inicio de desinstalación: {self.program.name}")
        self.runner.run(
            "Desinstalando",
            f"Ejecutando el desinstalador de «{self.program.name}»...",
            lambda: run_uninstaller(self.program, settle=1.5),
            self._after_uninstall,
        )

    def _scan_orphan_leftovers(self) -> None:
        """Busca restos de un programa que ya no aparece en el registro."""
        log_action(f"Búsqueda de restos de programa ya desinstalado: {self.program.name}")
        self.runner.run(
            "Buscando restos",
            f"Buscando carpetas, registro, servicios y tareas de "
            f"«{self.program.name}»...",
            lambda: scan_leftovers(
                self.program,
                include_install_location=False,
                include_uninstall_key=False,
            ),
            self._show_preview,
        )

    def _offer_manual_cleanup(self) -> None:
        box = QMessageBox(self.parent_widget)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Desinstalador no encontrado")
        box.setText(
            f"No se encontró el desinstalador oficial de «{self.program.name}».\n\n"
            "Puede que ya esté desinstalado o que su entrada en el registro esté "
            "rota. CeroRastro puede buscar la carpeta de instalación, la entrada "
            "de desinstalación y otros restos, mostrártelos y borrarlos de forma "
            "permanente."
        )
        accept = box.addButton("Sí, buscar y borrar restos", QMessageBox.AcceptRole)
        cancel = box.addButton("Cancelar", QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() is not accept:
            self._finish()
            return

        log_action(
            f"Desinstalador no encontrado; limpieza manual: {self.program.name}"
        )
        self.runner.run(
            "Buscando restos",
            "Buscando la carpeta de instalación, el registro y otros restos...",
            lambda: scan_leftovers(
                self.program,
                include_install_location=True,
                include_uninstall_key=True,
            ),
            self._show_preview,
        )

    def _after_uninstall(self, code: int) -> None:
        log_action(f"Desinstalador de {self.program.name} terminó con código {code}")
        if code == -1:
            self._offer_manual_cleanup()
            return

        include_install = True
        include_uninstall_key = code in (0, 3010)
        uninstall_failed = code not in (0, 3010)
        if uninstall_failed:
            box = QMessageBox(self.parent_widget)
            box.setIcon(QMessageBox.Warning)
            box.setWindowTitle("El desinstalador no terminó bien")
            box.setText(
                f"El desinstalador terminó con el código {code}. Puede que lo hayas "
                "cancelado o que el programa siga instalado.\n\n"
                "Puedes forzar el borrado completo (carpeta de instalación y "
                "registro incluidos) o buscar solo restos sueltos."
            )
            force = box.addButton("Forzar borrado completo", QMessageBox.AcceptRole)
            only_leftovers = box.addButton(
                "Buscar solo restos", QMessageBox.ActionRole
            )
            cancel = box.addButton("Cancelar", QMessageBox.RejectRole)
            box.setDefaultButton(cancel)
            box.exec()
            clicked = box.clickedButton()
            if clicked is cancel or clicked is None:
                self._finish()
                return
            include_install = clicked is force
            include_uninstall_key = clicked is force
            if clicked is only_leftovers:
                uninstall_failed = True

        self.runner.run(
            "Buscando restos",
            "Buscando carpetas, registro, servicios y tareas que hayan quedado...",
            lambda: scan_leftovers(
                self.program,
                include_install_location=include_install,
                include_uninstall_key=include_uninstall_key,
            ),
            lambda items: self._show_preview(
                items, uninstall_failed=uninstall_failed
            ),
        )

    def _show_preview(
        self, items: list[LeftoverItem], uninstall_failed: bool = False
    ) -> None:
        log_action(f"Restos encontrados para {self.program.name}: {len(items)}")
        if not items:
            message = (
                "No se han encontrado restos de este programa. La desinstalación "
                "ha quedado limpia."
            )
            if uninstall_failed:
                message = (
                    "No se han encontrado restos sueltos, pero el desinstalador no "
                    "terminó bien. El programa podría seguir instalado; puedes "
                    "volver a intentarlo con «Forzar borrado completo»."
                )
            QMessageBox.information(
                self.parent_widget,
                "Sin restos",
                message,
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

        create_restore = self._ask_create_restore_point()

        log_action(
            f"Borrado solicitado de {self.program.name}: {len(selected)} elementos"
        )
        extra_roots = _extra_roots_for(selected)

        def do_delete() -> tuple:
            if create_restore:
                self._create_restore_point(self.program.name)
            result = delete_items(selected, extra_roots=extra_roots)
            remaining = scan_leftovers(
                self.program,
                include_install_location=False,
                include_uninstall_key=False,
            )
            return result, remaining

        self.runner.run(
            "Borrando restos",
            "Borrando los restos seleccionados de forma permanente...",
            do_delete,
            self._after_delete,
        )

    def _after_delete(self, outcome) -> None:
        result, remaining = outcome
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

        if remaining:
            lines.append("")
            lines.append(
                f"Tras el borrado aún quedan {len(remaining)} resto(s) no seleccionado(s):"
            )
            lines.extend(
                f"· {item.path}" for item in remaining[:10]
            )
            if len(remaining) > 10:
                lines.append(f"… y {len(remaining) - 10} más (ver Registro).")

        QMessageBox.information(
            self.parent_widget,
            "Desinstalación completada",
            "\n".join(lines),
        )
        self._finish()

    # --- Punto de restauración ----------------------------------------------

    def _ask_create_restore_point(self) -> bool:
        box = QMessageBox(self.parent_widget)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle("Punto de restauración")
        box.setText(
            "¿Quieres crear un punto de restauración del sistema antes de borrar?\n\n"
            "Te permite deshacer los cambios si algo sale mal. "
            "Requiere privilegios de administrador."
        )
        yes = box.addButton("Sí, crear punto", QMessageBox.YesRole)
        no = box.addButton("No, continuar", QMessageBox.NoRole)
        box.setDefaultButton(no)
        box.exec()
        return box.clickedButton() is yes

    def _create_restore_point(self, program_name: str) -> None:
        script = (
            f"Checkpoint-Computer -Description 'CeroRastro antes de borrar "
            f"{program_name}' -RestorePointType MODIFY_SETTINGS"
        )
        completed = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
            ],
            capture_output=True,
            text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if completed.returncode != 0:
            log_action(
                f"No se pudo crear punto de restauración para {program_name}: "
                f"{completed.stderr.strip() or completed.stdout.strip()}"
            )

    def _finish(self) -> None:
        self.finished.emit()
        if self.on_finished is not None:
            self.on_finished()
        if self in _ACTIVE_FLOWS:
            _ACTIVE_FLOWS.remove(self)


def _extra_roots_for(items: list[LeftoverItem]) -> tuple[Path, ...]:
    """Autoriza solo los padres de carpetas que aún no son seguras.

    Nunca se autoriza una raíz de disco ni el perfil completo. Las carpetas que
    ya están dentro de una raíz permitida no necesitan permisos extra.
    """
    roots: list[Path] = []
    for item in items:
        if item.kind != "folder":
            continue
        folder = Path(item.path)
        if is_safe_path(folder):
            continue
        parent = folder.parent
        if parent == Path(parent.anchor) or is_protected_path(parent):
            continue
        roots.append(parent)
    return tuple(dict.fromkeys(roots))


def start_uninstall(parent, program: InstalledProgram, on_finished=None) -> UninstallFlow:
    flow = UninstallFlow(parent, program, on_finished)
    _ACTIVE_FLOWS.append(flow)
    flow.start()
    return flow


def start_leftover_cleanup(
    parent, program_name: str, on_finished=None
) -> UninstallFlow:
    """Limpia los restos de un programa que ya no está en la lista."""
    program = InstalledProgram(name=program_name.strip())
    flow = UninstallFlow(
        parent, program, on_finished, leftovers_only=True
    )
    _ACTIVE_FLOWS.append(flow)
    flow.start()
    return flow
