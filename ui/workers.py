"""Trabajo en segundo plano con diálogo de progreso."""

from PySide6.QtCore import QObject, QThread, Qt, Signal
from PySide6.QtWidgets import QMessageBox, QProgressDialog

from core.i18n import tr
from core.logging import log_action


class Worker(QThread):
    done = Signal(object)

    def __init__(self, function, parent=None) -> None:
        super().__init__(parent)
        self._function = function

    def run(self) -> None:
        try:
            result = self._function()
        except Exception as exc:  # noqa: BLE001 - se muestra al usuario
            result = exc
        self.done.emit(result)


class ProgressRunner(QObject):
    """Ejecuta funciones lentas sin congelar la ventana."""

    def __init__(self, parent_widget) -> None:
        super().__init__(parent_widget)
        self.parent_widget = parent_widget
        self._workers: list[Worker] = []

    def busy(self) -> bool:
        return bool(self._workers)

    def run(self, title, label, function, callback, error_callback=None) -> None:
        dialog = QProgressDialog(label, "", 0, 0, self.parent_widget)
        dialog.setWindowTitle(title)
        dialog.setCancelButton(None)
        dialog.setWindowModality(Qt.WindowModal)
        dialog.setWindowFlag(Qt.WindowCloseButtonHint, False)
        dialog.setMinimumDuration(0)
        dialog.setAutoClose(False)
        dialog.setAutoReset(False)
        dialog.show()

        worker = Worker(function, self)

        def on_done(result) -> None:
            dialog.close()
            if worker in self._workers:
                self._workers.remove(worker)
            if isinstance(result, Exception):
                log_action(tr("logmsg.error", title=title, error=result))
                if error_callback is not None:
                    error_callback(result)
                else:
                    QMessageBox.critical(
                        self.parent_widget,
                        title,
                        tr("worker.error", error=result),
                    )
                return
            callback(result)

        worker.done.connect(on_done)
        worker.finished.connect(worker.deleteLater)
        self._workers.append(worker)
        worker.start()
