"""Idiomas de la interfaz y preferencia del usuario."""

import ctypes
import json
import os
import winreg
from pathlib import Path

from core import (
    locales_de,
    locales_fr,
    locales_it,
    locales_ja,
    locales_pt,
    locales_ru,
    locales_zh,
)

DEFAULT_LANGUAGE = "es"

LANGUAGES = {
    "es": "Español",
    "en": "English",
    "pt": "Português (Brasil)",
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
    "ru": "Русский",
    "zh": "中文（简体）",
    "ja": "日本語",
}

# Nombres internos que usa Inno Setup en el instalador.
INNO_NAMES = {
    "spanish": "es",
    "english": "en",
    "brazilianportuguese": "pt",
    "portuguese": "pt",
    "french": "fr",
    "german": "de",
    "italian": "it",
    "russian": "ru",
    "chinesesimp": "zh",
    "chinesesimplified": "zh",
    "japanese": "ja",
}

_current = DEFAULT_LANGUAGE

TRANSLATIONS: dict[str, dict[str, str]] = {}

TRANSLATIONS["es"] = {
    "common.cancel": "Cancelar",
    "common.refresh": "Actualizar",
    "app.tagline": "Desinstala sin dejar rastro",
    "about.open": "Acerca de",
    "about.title": "Acerca de CeroRastro",
    "about.version": "Versión {version}",
    "about.description": "Desinstalador profundo para Windows. Borra lo que otros dejan.",
    "about.author": "Hecho por",
    "about.instagram": "Instagram",
    "about.github": "GitHub",
    "about.license": "Licencia GPL-3.0",
    "about.close": "Cerrar",
    "nav.programs": "Programas",
    "nav.clean": "Limpiar",
    "nav.log": "Registro",
    "status.background": "SIN SEGUNDO PLANO\nEl proceso muere al cerrar",
    "busy.title": "Operación en curso",
    "busy.text": "Espera a que termine la operación antes de cerrar CeroRastro.",
    "language.label": "Idioma",
    "language.restart_title": "Idioma cambiado",
    "language.restart": "El idioma se aplicará al reiniciar CeroRastro.",
    "programs.title": "Programas instalados",
    "programs.subtitle": "Todo lo que Windows tiene registrado en este equipo. Desinstala por completo, sin dejar restos.",
    "programs.search": "Buscar por nombre o editor…",
    "programs.col.name": "Programa",
    "programs.col.publisher": "Editor",
    "programs.col.version": "Versión",
    "programs.col.size": "Tamaño",
    "programs.col.installed": "Instalado",
    "programs.col.location": "Ubicación",
    "programs.count.loading": "Cargando…",
    "programs.count.filtered": "{visible} de {total} programa(s)",
    "programs.count.total": "{total} programa(s)",
    "programs.leftovers": "Restos de un programa…",
    "programs.leftovers_tip": "Busca y borra lo que dejó un programa que ya desinstalaste.",
    "programs.uninstall": "Desinstalar por completo",
    "programs.leftovers_title": "Restos de un programa",
    "programs.leftovers_prompt": "Nombre del programa que ya desinstalaste:",
    "clean.title": "Limpiar el equipo",
    "clean.subtitle": "Temporales, cachés y papelera. Nunca se tocan documentos, descargas ni perfiles de usuario.",
    "clean.col.category": "Categoría",
    "clean.col.what": "Qué se borra",
    "clean.col.size": "Tamaño",
    "clean.hint": "Pulsa «Analizar» para calcular el espacio.",
    "clean.analyze": "Analizar",
    "clean.clean": "Limpiar seleccionado",
    "clean.analyzing_title": "Analizando",
    "clean.analyzing_text": "Calculando el espacio que se puede liberar…",
    "clean.recoverable": "Espacio recuperable: {size}",
    "clean.nothing_title": "Nada seleccionado",
    "clean.nothing_text": "Marca al menos una categoría para limpiar.",
    "clean.confirm_title": "Limpiar el equipo",
    "clean.confirm_text": "Se van a limpiar {count} categoría(s) de forma permanente.\n\nNo se tocarán documentos, descargas, escritorio ni contraseñas.",
    "clean.confirm_yes": "Sí, limpiar",
    "clean.cleaning_title": "Limpiando",
    "clean.cleaning_text": "Borrando los archivos seleccionados…",
    "clean.done_title": "Limpieza completada",
    "clean.done_deleted": "Elementos eliminados: {count}",
    "clean.done_freed": "Espacio liberado: {size}",
    "clean.done_empty": "\nNo había archivos que borrar en las categorías seleccionadas.",
    "clean.done_failed": "\nNo se pudieron borrar {count} elemento(s):",
    "clean.done_more": "… y {count} más (ver Registro).",
    "clean.done_busy": "\nSi algún archivo sigue en uso, cierra el programa correspondiente y vuelve a intentarlo.",
    "clean.user_temp.name": "Temporales del usuario",
    "clean.user_temp.desc": "Archivos temporales de tus programas (%TEMP%).",
    "clean.windows_temp.name": "Temporales de Windows",
    "clean.windows_temp.desc": "Carpeta temporal del sistema.",
    "clean.browser_cache.name": "Caché de navegadores",
    "clean.browser_cache.desc": "Solo caché: no toca contraseñas, historial ni marcadores.",
    "clean.app_caches.name": "Cachés de aplicaciones",
    "clean.app_caches.desc": "Caché de Discord, Slack, Teams y Spotify. No toca mensajes ni cuentas.",
    "clean.graphics_cache.name": "Caché de gráficos",
    "clean.graphics_cache.desc": "Caché de DirectX, NVIDIA y AMD. Se regenera sola.",
    "clean.thumbnails.name": "Miniaturas e iconos",
    "clean.thumbnails.desc": "Caché de miniaturas del Explorador de Windows.",
    "clean.inetcache.name": "Caché de Internet",
    "clean.inetcache.desc": "Caché temporal de Internet Explorer y componentes web.",
    "clean.crash_dumps.name": "Volcados de fallos",
    "clean.crash_dumps.desc": "Informes de errores y volcados de programas.",
    "clean.wer.name": "Informes de errores",
    "clean.wer.desc": "Informes y volcados de errores de Windows.",
    "clean.delivery_optimization.name": "Caché de actualizaciones",
    "clean.delivery_optimization.desc": "Archivos temporales de Optimización de entrega.",
    "clean.windows_update.name": "Caché de Windows Update",
    "clean.windows_update.desc": "Archivos de actualizaciones ya descargadas.",
    "clean.windows_logs.name": "Registros de Windows",
    "clean.windows_logs.desc": "Registros de mantenimiento CBS y DISM.",
    "clean.recyclebin.name": "Papelera de reciclaje",
    "clean.recyclebin.desc": "Vacía la papelera de todos los usuarios.",
    "clean.dns.name": "Caché DNS",
    "clean.dns.desc": "Vacía la caché de nombres de dominio.",
    "clean.recyclebin_failed": "No se pudo vaciar la papelera",
    "clean.dns_failed": "No se pudo vaciar la caché DNS",
    "clean.reparse_failed": "{path}: es un enlace o está dentro de uno, no se sigue",
    "log.title": "Registro",
    "log.subtitle": "Solo se guarda un historial de acciones para auditoría. No se guarda copia de nada de lo borrado.",
    "log.empty": "Todavía no hay acciones registradas.",
    "preview.title": "Restos encontrados",
    "preview.heading": "Restos de «{name}»",
    "preview.subtitle": "Revisa lo que se va a borrar. Desmarca lo que quieras conservar. El borrado es definitivo: no hay cuarentena ni vuelta atrás.",
    "preview.col.item": "Elemento",
    "preview.col.detail": "Detalle",
    "preview.col.size": "Tamaño",
    "preview.group.folder": "Carpetas",
    "preview.group.file": "Archivos y accesos directos",
    "preview.group.registry": "Claves del registro",
    "preview.group.path": "Entradas del PATH",
    "preview.group.service": "Servicios",
    "preview.group.task": "Tareas programadas",
    "preview.group.firewall": "Reglas de firewall",
    "preview.group_count": "{count} elemento(s)",
    "preview.select_all": "Seleccionar todo",
    "preview.select_none": "Quitar todo",
    "preview.total": "Seleccionados: {selected} de {total} · {size}",
    "preview.delete": "Borrar definitivamente",
    "confirm.title": "Confirmar borrado definitivo",
    "confirm.heading": "Esta acción no se puede deshacer",
    "confirm.text": "Se van a borrar {count} elemento(s) de «{name}» de forma permanente. No habrá cuarentena, copia de seguridad ni restauración.\n\n¿Quieres continuar?",
    "uninstall.confirm_title": "Desinstalar por completo",
    "uninstall.confirm_text": "Se ejecutará el desinstalador oficial de «{name}».\n\nComando: {command}\n\nCuando termine, CeroRastro buscará los restos y te mostrará una vista previa antes de borrar nada de forma permanente.",
    "uninstall.confirm_yes": "Sí, desinstalar",
    "uninstall.running_title": "Desinstalando",
    "uninstall.running_text": "Ejecutando el desinstalador de «{name}»...",
    "uninstall.orphan_title": "Buscando restos",
    "uninstall.orphan_text": "Buscando carpetas, registro, servicios y tareas de «{name}»...",
    "uninstall.manual_title": "Desinstalador no encontrado",
    "uninstall.manual_text": "No se encontró el desinstalador oficial de «{name}».\n\nPuede que ya esté desinstalado o que su entrada en el registro esté rota. CeroRastro puede buscar la carpeta de instalación, la entrada de desinstalación y otros restos, mostrártelos y borrarlos de forma permanente.",
    "uninstall.manual_yes": "Sí, buscar y borrar restos",
    "uninstall.manual_scan": "Buscando la carpeta de instalación, el registro y otros restos...",
    "uninstall.failed_title": "El desinstalador no terminó bien",
    "uninstall.failed_text": "El desinstalador terminó con el código {code}. Puede que lo hayas cancelado o que el programa siga instalado.\n\nPuedes forzar el borrado completo (carpeta de instalación y registro incluidos) o buscar solo restos sueltos.",
    "uninstall.force": "Forzar borrado completo",
    "uninstall.only_leftovers": "Buscar solo restos",
    "uninstall.scan_title": "Buscando restos",
    "uninstall.scan_text": "Buscando carpetas, registro, servicios y tareas que hayan quedado...",
    "uninstall.none_title": "Sin restos",
    "uninstall.none_text": "No se han encontrado restos de este programa. La desinstalación ha quedado limpia.",
    "uninstall.none_failed_text": "No se han encontrado restos sueltos, pero el desinstalador no terminó bien. El programa podría seguir instalado; puedes volver a intentarlo con «Forzar borrado completo».",
    "uninstall.nothing_title": "Nada seleccionado",
    "uninstall.nothing_text": "No has seleccionado ningún resto, así que no se borrará nada.",
    "uninstall.delete_title": "Borrando restos",
    "uninstall.delete_text": "Borrando los restos seleccionados de forma permanente...",
    "uninstall.done_title": "Desinstalación completada",
    "uninstall.done_deleted": "Elementos borrados: {count}",
    "uninstall.done_failed": "No se pudieron borrar: {count}",
    "uninstall.done_more": "… y {count} más (ver Registro).",
    "uninstall.done_reboot": "Se borrarán al reiniciar: {count} (archivos bloqueados).",
    "uninstall.done_clean": "\nNo queda ni un solo rastro seleccionado.",
    "worker.error": "No se pudo completar la operación:\n\n{error}",
    "admin.title": "Sin privilegios de administrador",
    "admin.text": "CeroRastro se ha abierto sin permisos de administrador.\nPodrás ver la lista de programas, pero no desinstalar ni borrar restos de Program Files o del registro de sistema.",
    "detail.game_data": "Partidas y datos del juego",
    "detail.rest_in": "Resto en {root}",
    "detail.vendor_folder": "Carpeta del fabricante",
    "detail.install_folder": "Carpeta de instalación",
    "detail.start_menu_folder": "Carpeta del menú Inicio",
    "detail.shortcut": "Acceso directo",
    "detail.registry_key": "Clave del registro",
    "detail.vendor_key": "Clave del fabricante",
    "detail.uninstall_key": "Entrada de desinstalación",
    "detail.service": "Servicio: {display}",
    "detail.task": "Tarea programada",
    "detail.firewall": "Regla de firewall: {display}",
    "detail.dead_path": "Entrada muerta en el {label}",
    "path.user": "PATH del usuario",
    "path.system": "PATH del sistema",
    "logmsg.uninstall_start": "Inicio de desinstalación: {name}",
    "logmsg.uninstall_done": "Desinstalador de {name} terminó con código {code}",
    "logmsg.leftovers_search": "Búsqueda de restos de programa ya desinstalado: {name}",
    "logmsg.leftovers_found": "Restos encontrados para {name}: {count}",
    "logmsg.delete_requested": "Borrado solicitado de {name}: {count} elementos",
    "logmsg.delete_done": "Borrado de {name}: {deleted} eliminados, {failed} fallidos, {reboot} para reinicio",
    "logmsg.manual_cleanup": "Desinstalador no encontrado; limpieza manual: {name}",
    "logmsg.clean_requested": "Limpieza solicitada: {names}",
    "logmsg.clean_done": "Limpieza: {deleted} elementos, {size} liberados",
    "logmsg.clean_incomplete": "Limpieza incompleta: {failures}",
    "logmsg.error": "ERROR en {title}: {error}",
}

TRANSLATIONS["en"] = {
    "common.cancel": "Cancel",
    "common.refresh": "Refresh",
    "app.tagline": "Uninstall without a trace",
    "about.open": "About",
    "about.title": "About CeroRastro",
    "about.version": "Version {version}",
    "about.description": "Deep uninstaller for Windows. Deletes what others leave behind.",
    "about.author": "Made by",
    "about.instagram": "Instagram",
    "about.github": "GitHub",
    "about.license": "GPL-3.0 license",
    "about.close": "Close",
    "nav.programs": "Programs",
    "nav.clean": "Clean",
    "nav.log": "Log",
    "status.background": "NO BACKGROUND PROCESS\nIt dies when you close",
    "busy.title": "Operation in progress",
    "busy.text": "Wait for the operation to finish before closing CeroRastro.",
    "language.label": "Language",
    "language.restart_title": "Language changed",
    "language.restart": "The language will be applied when you restart CeroRastro.",
    "programs.title": "Installed programs",
    "programs.subtitle": "Everything Windows has registered on this PC. Uninstall completely, leaving no leftovers.",
    "programs.search": "Search by name or publisher…",
    "programs.col.name": "Program",
    "programs.col.publisher": "Publisher",
    "programs.col.version": "Version",
    "programs.col.size": "Size",
    "programs.col.installed": "Installed",
    "programs.col.location": "Location",
    "programs.count.loading": "Loading…",
    "programs.count.filtered": "{visible} of {total} program(s)",
    "programs.count.total": "{total} program(s)",
    "programs.leftovers": "Leftovers from a program…",
    "programs.leftovers_tip": "Find and delete what a program you already uninstalled left behind.",
    "programs.uninstall": "Uninstall completely",
    "programs.leftovers_title": "Program leftovers",
    "programs.leftovers_prompt": "Name of the program you already uninstalled:",
    "clean.title": "Clean this PC",
    "clean.subtitle": "Temporary files, caches and the recycle bin. Documents, downloads and user profiles are never touched.",
    "clean.col.category": "Category",
    "clean.col.what": "What gets deleted",
    "clean.col.size": "Size",
    "clean.hint": "Click “Analyze” to calculate the space.",
    "clean.analyze": "Analyze",
    "clean.clean": "Clean selected",
    "clean.analyzing_title": "Analyzing",
    "clean.analyzing_text": "Calculating the space that can be freed…",
    "clean.recoverable": "Recoverable space: {size}",
    "clean.nothing_title": "Nothing selected",
    "clean.nothing_text": "Select at least one category to clean.",
    "clean.confirm_title": "Clean this PC",
    "clean.confirm_text": "You are about to clean {count} category(ies) permanently.\n\nDocuments, downloads, desktop and passwords will not be touched.",
    "clean.confirm_yes": "Yes, clean",
    "clean.cleaning_title": "Cleaning",
    "clean.cleaning_text": "Deleting the selected files…",
    "clean.done_title": "Cleaning completed",
    "clean.done_deleted": "Items deleted: {count}",
    "clean.done_freed": "Space freed: {size}",
    "clean.done_empty": "\nThere were no files to delete in the selected categories.",
    "clean.done_failed": "\nCould not delete {count} item(s):",
    "clean.done_more": "… and {count} more (see Log).",
    "clean.done_busy": "\nIf a file is still in use, close the corresponding program and try again.",
    "clean.user_temp.name": "User temporary files",
    "clean.user_temp.desc": "Temporary files from your programs (%TEMP%).",
    "clean.windows_temp.name": "Windows temporary files",
    "clean.windows_temp.desc": "The system temporary folder.",
    "clean.browser_cache.name": "Browser cache",
    "clean.browser_cache.desc": "Cache only: passwords, history and bookmarks are untouched.",
    "clean.app_caches.name": "Application caches",
    "clean.app_caches.desc": "Cache from Discord, Slack, Teams and Spotify. Messages and accounts are untouched.",
    "clean.graphics_cache.name": "Graphics cache",
    "clean.graphics_cache.desc": "DirectX, NVIDIA and AMD cache. It regenerates itself.",
    "clean.thumbnails.name": "Thumbnails and icons",
    "clean.thumbnails.desc": "Windows Explorer thumbnail cache.",
    "clean.inetcache.name": "Internet cache",
    "clean.inetcache.desc": "Temporary cache from Internet Explorer and web components.",
    "clean.crash_dumps.name": "Crash dumps",
    "clean.crash_dumps.desc": "Error reports and program crash dumps.",
    "clean.wer.name": "Error reports",
    "clean.wer.desc": "Windows error reports and dumps.",
    "clean.delivery_optimization.name": "Update cache",
    "clean.delivery_optimization.desc": "Temporary Delivery Optimization files.",
    "clean.windows_update.name": "Windows Update cache",
    "clean.windows_update.desc": "Files from updates that were already downloaded.",
    "clean.windows_logs.name": "Windows logs",
    "clean.windows_logs.desc": "CBS and DISM maintenance logs.",
    "clean.recyclebin.name": "Recycle Bin",
    "clean.recyclebin.desc": "Empties the Recycle Bin for all users.",
    "clean.dns.name": "DNS cache",
    "clean.dns.desc": "Flushes the domain name cache.",
    "clean.recyclebin_failed": "Could not empty the Recycle Bin",
    "clean.dns_failed": "Could not flush the DNS cache",
    "clean.reparse_failed": "{path}: it is a link or is inside one, it is not followed",
    "log.title": "Log",
    "log.subtitle": "Only an action history is kept for auditing. No copy of anything deleted is stored.",
    "log.empty": "No actions logged yet.",
    "preview.title": "Leftovers found",
    "preview.heading": "Leftovers from “{name}”",
    "preview.subtitle": "Review what will be deleted. Uncheck anything you want to keep. Deletion is permanent: there is no quarantine or undo.",
    "preview.col.item": "Item",
    "preview.col.detail": "Detail",
    "preview.col.size": "Size",
    "preview.group.folder": "Folders",
    "preview.group.file": "Files and shortcuts",
    "preview.group.registry": "Registry keys",
    "preview.group.path": "PATH entries",
    "preview.group.service": "Services",
    "preview.group.task": "Scheduled tasks",
    "preview.group.firewall": "Firewall rules",
    "preview.group_count": "{count} item(s)",
    "preview.select_all": "Select all",
    "preview.select_none": "Clear all",
    "preview.total": "Selected: {selected} of {total} · {size}",
    "preview.delete": "Delete permanently",
    "confirm.title": "Confirm permanent deletion",
    "confirm.heading": "This action cannot be undone",
    "confirm.text": "You are about to permanently delete {count} item(s) from “{name}”. There will be no quarantine, backup or restore.\n\nDo you want to continue?",
    "uninstall.confirm_title": "Uninstall completely",
    "uninstall.confirm_text": "The official uninstaller for “{name}” will run.\n\nCommand: {command}\n\nWhen it finishes, CeroRastro will look for leftovers and show you a preview before anything is permanently deleted.",
    "uninstall.confirm_yes": "Yes, uninstall",
    "uninstall.running_title": "Uninstalling",
    "uninstall.running_text": "Running the uninstaller for “{name}”...",
    "uninstall.orphan_title": "Looking for leftovers",
    "uninstall.orphan_text": "Looking for folders, registry, services and tasks from “{name}”...",
    "uninstall.manual_title": "Uninstaller not found",
    "uninstall.manual_text": "The official uninstaller for “{name}” was not found.\n\nIt may already be uninstalled or its registry entry may be broken. CeroRastro can look for the install folder, the uninstall entry and other leftovers, show them to you and delete them permanently.",
    "uninstall.manual_yes": "Yes, find and delete leftovers",
    "uninstall.manual_scan": "Looking for the install folder, registry and other leftovers...",
    "uninstall.failed_title": "The uninstaller did not finish properly",
    "uninstall.failed_text": "The uninstaller exited with code {code}. You may have cancelled it or the program may still be installed.\n\nYou can force a complete deletion (including the install folder and registry) or look for loose leftovers only.",
    "uninstall.force": "Force complete deletion",
    "uninstall.only_leftovers": "Look for leftovers only",
    "uninstall.scan_title": "Looking for leftovers",
    "uninstall.scan_text": "Looking for folders, registry, services and tasks that were left behind...",
    "uninstall.none_title": "No leftovers",
    "uninstall.none_text": "No leftovers were found for this program. The uninstall is clean.",
    "uninstall.none_failed_text": "No loose leftovers were found, but the uninstaller did not finish properly. The program may still be installed; you can try again with “Force complete deletion”.",
    "uninstall.nothing_title": "Nothing selected",
    "uninstall.nothing_text": "You have not selected any leftovers, so nothing will be deleted.",
    "uninstall.delete_title": "Deleting leftovers",
    "uninstall.delete_text": "Permanently deleting the selected leftovers...",
    "uninstall.done_title": "Uninstall completed",
    "uninstall.done_deleted": "Items deleted: {count}",
    "uninstall.done_failed": "Could not delete: {count}",
    "uninstall.done_more": "… and {count} more (see Log).",
    "uninstall.done_reboot": "Will be deleted on restart: {count} (locked files).",
    "uninstall.done_clean": "\nNot a single selected trace remains.",
    "worker.error": "The operation could not be completed:\n\n{error}",
    "admin.title": "No administrator privileges",
    "admin.text": "CeroRastro was opened without administrator permissions.\nYou can view the program list, but you cannot uninstall or delete leftovers from Program Files or the system registry.",
    "detail.game_data": "Game saves and data",
    "detail.rest_in": "Leftover in {root}",
    "detail.vendor_folder": "Publisher folder",
    "detail.install_folder": "Install folder",
    "detail.start_menu_folder": "Start menu folder",
    "detail.shortcut": "Shortcut",
    "detail.registry_key": "Registry key",
    "detail.vendor_key": "Publisher key",
    "detail.uninstall_key": "Uninstall entry",
    "detail.service": "Service: {display}",
    "detail.task": "Scheduled task",
    "detail.firewall": "Firewall rule: {display}",
    "detail.dead_path": "Dead entry in the {label}",
    "path.user": "user PATH",
    "path.system": "system PATH",
    "logmsg.uninstall_start": "Uninstall started: {name}",
    "logmsg.uninstall_done": "Uninstaller for {name} exited with code {code}",
    "logmsg.leftovers_search": "Searching leftovers of an already uninstalled program: {name}",
    "logmsg.leftovers_found": "Leftovers found for {name}: {count}",
    "logmsg.delete_requested": "Deletion requested for {name}: {count} items",
    "logmsg.delete_done": "Deletion of {name}: {deleted} deleted, {failed} failed, {reboot} pending reboot",
    "logmsg.manual_cleanup": "Uninstaller not found; manual cleanup: {name}",
    "logmsg.clean_requested": "Cleanup requested: {names}",
    "logmsg.clean_done": "Cleanup: {deleted} items, {size} freed",
    "logmsg.clean_incomplete": "Cleanup incomplete: {failures}",
    "logmsg.error": "ERROR in {title}: {error}",
}

TRANSLATIONS["pt"] = locales_pt.STRINGS
TRANSLATIONS["fr"] = locales_fr.STRINGS
TRANSLATIONS["de"] = locales_de.STRINGS
TRANSLATIONS["it"] = locales_it.STRINGS
TRANSLATIONS["ru"] = locales_ru.STRINGS
TRANSLATIONS["zh"] = locales_zh.STRINGS
TRANSLATIONS["ja"] = locales_ja.STRINGS


def config_path() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "CeroRastro" / "config.json"


def _read_config() -> dict:
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write_config(data: dict) -> None:
    try:
        path = config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        pass


def _normalize_code(value: str) -> str:
    code = (value or "").strip().casefold()
    return INNO_NAMES.get(code, code)


def _registry_language() -> str:
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, r"Software\CeroRastro") as key:
                value, _kind = winreg.QueryValueEx(key, "Language")
        except OSError:
            continue
        return _normalize_code(str(value))
    return ""


def _system_language() -> str:
    try:
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    except Exception:
        return DEFAULT_LANGUAGE
    primary = langid & 0x3FF
    return {
        0x09: "en",
        0x0A: "es",
        0x16: "pt",
        0x0C: "fr",
        0x07: "de",
        0x10: "it",
        0x19: "ru",
        0x04: "zh",
        0x11: "ja",
    }.get(primary, DEFAULT_LANGUAGE)


def detect_language() -> str:
    """Elige el idioma guardado, el del instalador o el de Windows."""
    configured = _normalize_code(str(_read_config().get("language", "")))
    if configured in LANGUAGES:
        return configured
    installed = _registry_language()
    if installed in LANGUAGES:
        return installed
    return _system_language()


def current_language() -> str:
    return _current


def set_language(code: str, persist: bool = True) -> str:
    global _current
    normalized = _normalize_code(code)
    if normalized not in LANGUAGES:
        normalized = DEFAULT_LANGUAGE
    _current = normalized
    if persist:
        data = _read_config()
        data["language"] = normalized
        _write_config(data)
    return _current


def tr(key: str, **kwargs) -> str:
    """Texto traducido. Si falta la clave, cae al español y luego a la clave."""
    text = TRANSLATIONS.get(_current, {}).get(key)
    if text is None:
        text = TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text
    return text


def language_name(code: str) -> str:
    return LANGUAGES.get(code, code)
