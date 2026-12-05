"""Flujo completo: desinstalador oficial, vista previa y borrado definitivo."""

from pathlib import Path

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QMessageBox

from core.deleter import delete_items
from core.formatting import format_bytes
from core.i18n import tr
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
        box.setWindowTitle(tr("uninstall.confirm_title"))
        box.setText(
            tr(
                "uninstall.confirm_text",
                name=self.program.name,
                command=command,
            )
        )
        accept = box.addButton(
            tr("uninstall.confirm_yes"), QMessageBox.AcceptRole
        )
        cancel = box.addButton(tr("common.cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() is not accept:
            self._finish()
            return

        log_action(
            tr("logmsg.uninstall_start", name=self.program.name)
        )
        self.runner.run(
            tr("uninstall.running_title"),
            tr("uninstall.running_text", name=self.program.name),
            lambda: run_uninstaller(self.program, settle=1.5),
            self._after_uninstall,
        )

    def _scan_orphan_leftovers(self) -> None:
        """Busca restos de un programa que ya no aparece en el registro."""
        log_action(
            tr("logmsg.leftovers_search", name=self.program.name)
        )
        self.runner.run(
            tr("uninstall.orphan_title"),
            tr("uninstall.orphan_text", name=self.program.name),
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
        box.setWindowTitle(tr("uninstall.manual_title"))
        box.setText(
            tr("uninstall.manual_text", name=self.program.name)
        )
        accept = box.addButton(
            tr("uninstall.manual_yes"), QMessageBox.AcceptRole
        )
        cancel = box.addButton(tr("common.cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() is not accept:
            self._finish()
            return

        log_action(
            tr("logmsg.manual_cleanup", name=self.program.name)
        )
        self.runner.run(
            tr("uninstall.orphan_title"),
            tr("uninstall.manual_scan"),
            lambda: scan_leftovers(
                self.program,
                include_install_location=True,
                include_uninstall_key=True,
            ),
            self._show_preview,
        )

    def _after_uninstall(self, code: int) -> None:
        log_action(
            tr("logmsg.uninstall_done", name=self.program.name, code=code)
        )
        if code == -1:
            self._offer_manual_cleanup()
            return

        include_install = True
        include_uninstall_key = code in (0, 3010)
        uninstall_failed = code not in (0, 3010)
        if uninstall_failed:
            box = QMessageBox(self.parent_widget)
            box.setIcon(QMessageBox.Warning)
            box.setWindowTitle(tr("uninstall.failed_title"))
            box.setText(tr("uninstall.failed_text", code=code))
            force = box.addButton(
                tr("uninstall.force"), QMessageBox.AcceptRole
            )
            only_leftovers = box.addButton(
                tr("uninstall.only_leftovers"), QMessageBox.ActionRole
            )
            cancel = box.addButton(tr("common.cancel"), QMessageBox.RejectRole)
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
            tr("uninstall.scan_title"),
            tr("uninstall.scan_text"),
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
        log_action(
            tr(
                "logmsg.leftovers_found",
                name=self.program.name,
                count=len(items),
            )
        )
        if not items:
            message = tr("uninstall.none_text")
            if uninstall_failed:
                message = tr("uninstall.none_failed_text")
            QMessageBox.information(
                self.parent_widget,
                tr("uninstall.none_title"),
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
                tr("uninstall.nothing_title"),
                tr("uninstall.nothing_text"),
            )
            self._finish()
            return

        confirm = ConfirmDialog(self.program.name, len(selected), self.parent_widget)
        if confirm.exec() != ConfirmDialog.Accepted:
            self._finish()
            return

        log_action(
            tr(
                "logmsg.delete_requested",
                name=self.program.name,
                count=len(selected),
            )
        )
        extra_roots = _extra_roots_for(selected)
        self.runner.run(
            tr("uninstall.delete_title"),
            tr("uninstall.delete_text"),
            lambda: delete_items(selected, extra_roots=extra_roots),
            self._after_delete,
        )

    def _after_delete(self, result) -> None:
        log_action(
            tr(
                "logmsg.delete_done",
                name=self.program.name,
                deleted=result.deleted,
                failed=len(result.failed),
                reboot=len(result.pending_reboot),
            )
        )

        lines = [tr("uninstall.done_deleted", count=result.deleted)]
        if result.failed:
            lines.append(
                tr("uninstall.done_failed", count=len(result.failed))
            )
            lines.extend(f"· {failure}" for failure in result.failed[:8])
            if len(result.failed) > 8:
                lines.append(
                    tr("uninstall.done_more", count=len(result.failed) - 8)
                )
        if result.pending_reboot:
            lines.append(
                tr(
                    "uninstall.done_reboot",
                    count=len(result.pending_reboot),
                )
            )
        if not result.failed and not result.pending_reboot:
            lines.append(tr("uninstall.done_clean"))

        QMessageBox.information(
            self.parent_widget,
            tr("uninstall.done_title"),
            "\n".join(lines),
        )
        self._finish()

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
