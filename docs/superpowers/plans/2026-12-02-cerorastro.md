# CeroRastro Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows desktop app that lists installed programs, uninstalls them completely (official uninstaller + permanent leftover removal), and cleans temp/cache files, with no background process.

**Architecture:** Python 3.13 + PySide6 single-window app. Core modules handle registry enumeration, leftover detection, permanent deletion and cleaning; the UI orchestrates them. No service, tray, or startup entry. Runs elevated via UAC.

**Tech Stack:** Python 3.13, PySide6, winreg, ctypes, subprocess, pytest, PyInstaller.

**Spec:** `docs/superpowers/specs/2026-12-02-cerorastro-design.md`

## Global Constraints

- Windows 10/11 only. Admin privileges required for HKLM and Program Files.
- No background service, tray icon, startup entry, or surviving process after close.
- Permanent deletion only: no quarantine, backup, or restore.
- Never touch protected paths or registry hives listed in the spec.
- UI language: Spanish.
- Single `.exe` build with `--onefile --windowed --uac-admin`.
- Python 3.13 (`py -3.13`), not the default 3.7.

## Review Focus

- Program without `UninstallString`: must appear in the list but the uninstall action must be disabled, never crash.
- Generic names like "Update" or "Setup": leftover matching must be conservative and leave doubtful items unchecked.
- Locked files during deletion: must be scheduled for reboot and reported, not silently ignored.
- Uninstaller path with spaces or quotes: must run the exact command without breaking.
- Registry access denied without admin: must show a clear error and require elevation, not crash.

---

### Task 1: Scaffold, dependencies, elevation and app shell

**Files:**
- Create: `requirements.txt`, `main.py`, `core/__init__.py`, `ui/__init__.py`, `core/elevation.py`, `ui/theme.py`
- Test: `tests/test_elevation.py`

**Interfaces:**
- Produces: `is_admin() -> bool`, `relaunch_as_admin() -> bool`, `APP_NAME = "CeroRastro"`.

- [ ] Write `tests/test_elevation.py` asserting `is_admin()` returns a bool and `relaunch_as_admin()` returns a bool.
- [ ] Run pytest, expect import failure.
- [ ] Implement elevation with `ctypes.windll.shell32.IsUserAnAdmin` and `ShellExecuteW(..., "runas", ...)`.
- [ ] Create `main.py` that relaunches elevated if needed, then starts `QApplication` with `MainWindow`.
- [ ] Create dark QSS theme in `ui/theme.py`.
- [ ] Install dependencies: `py -3.13 -m pip install PySide6 pytest pyinstaller pillow`.
- [ ] Run `py -3.13 main.py` and confirm the window opens and closes cleanly.
- [ ] `git init` and commit.

### Task 2: Installed program enumeration

**Files:**
- Create: `core/models.py`, `core/registry_programs.py`
- Test: `tests/test_registry_programs.py`

**Interfaces:**
- Produces: `InstalledProgram` dataclass with `name, version, publisher, install_location, uninstall_string, quiet_uninstall_string, estimated_size_kb, install_date, icon, hive, key_name`.
- Produces: `list_installed_programs() -> list[InstalledProgram]`, `parse_install_date(raw: str) -> str`, `format_size(kb: int) -> str`.

- [ ] Write tests for `parse_install_date("20260131") == "31/01/2026"`, empty input, and `format_size(2048) == "2,0 MB"`.
- [ ] Run tests, expect failure.
- [ ] Implement the dataclass and parsing helpers.
- [ ] Implement `list_installed_programs()` reading HKLM64, HKLM32 and HKCU, filtering `SystemComponent`, `ParentKeyName`, updates and empty names, and deduplicating.
- [ ] Test with a fake entry dict parser: `entry_to_program(values, hive, key_name)`.
- [ ] Run `list_installed_programs()` manually and confirm it returns programs.
- [ ] Commit.

### Task 3: Safety rules and permanent deleter

**Files:**
- Create: `core/safety.py`, `core/deleter.py`
- Test: `tests/test_safety.py`, `tests/test_deleter.py`

**Interfaces:**
- Produces: `is_safe_path(path: Path) -> bool`, `is_protected_registry(path: str) -> bool`, `normalize_name(name: str) -> str`.
- Produces: `LeftoverItem` dataclass with `kind, path, size_bytes, detail, checked`.
- Produces: `DeleteResult` with `deleted, failed, pending_reboot`; `delete_items(items) -> DeleteResult`.

- [ ] Write safety tests: `C:\Windows\System32` rejected, `C:\Program Files` rejected, `%LOCALAPPDATA%\Foo` accepted, `HKLM\SYSTEM` rejected, `HKCU\Software\Foo` accepted.
- [ ] Write deleter test: create a temp folder with a file, delete it, assert gone; attempt a protected path, assert failure and file remains.
- [ ] Run tests, expect failure.
- [ ] Implement normalization, blacklist, allowed roots and `is_safe_path`.
- [ ] Implement file/folder deletion, recursive registry deletion, service/task deletion and `MoveFileEx` fallback.
- [ ] Run tests, expect pass.
- [ ] Commit.

### Task 4: Leftover scanner

**Files:**
- Create: `core/leftovers.py`
- Test: `tests/test_leftovers.py`

**Interfaces:**
- Consumes: `InstalledProgram`, `LeftoverItem`, `normalize_name`.
- Produces: `scan_leftovers(program: InstalledProgram) -> list[LeftoverItem]`.

- [ ] Write tests with a temp fake AppData root: a folder matching the program name is detected; a generic folder "Update" is not; the install location is included; duplicate paths are removed.
- [ ] Run tests, expect failure.
- [ ] Implement folder scan in AppData Local/Roaming/LocalLow/ProgramData, registry scan in HKCU/HKLM Software (64/32), services via `Get-CimInstance Win32_Service`, tasks via `Get-ScheduledTask`, and Start Menu/Desktop shortcuts.
- [ ] Compute sizes with `os.walk`, tolerant of access errors.
- [ ] Run tests, expect pass.
- [ ] Commit.

### Task 5: Official uninstaller runner

**Files:**
- Create: `core/uninstaller.py`
- Test: `tests/test_uninstaller.py`

**Interfaces:**
- Consumes: `InstalledProgram`.
- Produces: `build_uninstall_command(program) -> str | None`, `run_uninstaller(program, on_tick=None) -> int`.

- [ ] Write tests: quoted path with spaces is preserved; missing uninstall string returns `None`; MSI `/I{GUID}` is converted to `/X{GUID}`.
- [ ] Run tests, expect failure.
- [ ] Implement command building and `subprocess.Popen` with `cwd=install_location` when it exists.
- [ ] `run_uninstaller` polls with `on_tick` so the UI can process events.
- [ ] Run tests, expect pass.
- [ ] Commit.

### Task 6: Cleaner core

**Files:**
- Create: `core/cleaner.py`
- Test: `tests/test_cleaner.py`

**Interfaces:**
- Produces: `CleanCategory` dataclass with `key, name, description, paths, size_bytes, selected, special`.
- Produces: `build_categories() -> list[CleanCategory]`, `measure(category) -> int`, `clean(category) -> CleanResult`.

- [ ] Write tests: temp folder size measured; cleaning removes files but keeps the root; locked file is reported as failed; recycle bin and DNS categories are marked `special`.
- [ ] Run tests, expect failure.
- [ ] Implement user temp, Windows temp, Chrome/Edge/Brave/Opera/Firefox caches, recycle bin, thumbnails, crash dumps and DNS.
- [ ] Run tests, expect pass.
- [ ] Commit.

### Task 7: Main window and programs tab

**Files:**
- Create: `ui/main_window.py`, `ui/programs_tab.py`, `ui/log_tab.py`
- Test: manual smoke test.

**Interfaces:**
- Consumes: `list_installed_programs`, `format_size`.
- Produces: `MainWindow` with sidebar and stacked pages; `ProgramsTab.refresh()`.

- [ ] Build the sidebar (Programas, Limpiar, Registro) and stacked pages.
- [ ] Build the programs table with columns and search filter.
- [ ] Disable the uninstall button for entries without uninstall string.
- [ ] Run the app, confirm the list loads and search works.
- [ ] Commit.

### Task 8: Uninstall flow UI

**Files:**
- Create: `ui/uninstall_flow.py`, `ui/preview_dialog.py`, `ui/confirm_dialog.py`
- Modify: `ui/programs_tab.py`

**Interfaces:**
- Consumes: `run_uninstaller`, `scan_leftovers`, `delete_items`.
- Produces: `start_uninstall(parent, program, on_done)`.

- [ ] Show a progress dialog while the official uninstaller runs.
- [ ] Scan leftovers and show a checkbox tree with sizes and select-all.
- [ ] Require typing the exact program name in the confirmation dialog.
- [ ] Delete selected items and show a result summary.
- [ ] Refresh the programs list after completion.
- [ ] Manual test with a harmless app if available; otherwise verify cancel paths.
- [ ] Commit.

### Task 9: Cleaner UI and log

**Files:**
- Create: `ui/cleaner_tab.py`
- Modify: `ui/main_window.py`, `core/logging.py`

**Interfaces:**
- Consumes: `build_categories`, `measure`, `clean`, `log_action`.

- [ ] Build the cleaner tree with checkboxes and sizes.
- [ ] Analyze on open and on button click.
- [ ] Clean selected categories with confirmation and show freed space.
- [ ] Write actions to `%LOCALAPPDATA%\CeroRastro\logs\app.log` and show them in the Registro tab.
- [ ] Manual smoke test.
- [ ] Commit.

### Task 10: Packaging and final verification

**Files:**
- Create: `build.ps1`, `README.md`, `assets/icon.ico`
- Test: run `dist/CeroRastro.exe`.

- [ ] Generate a simple icon with Pillow.
- [ ] Build with PyInstaller `--onefile --windowed --uac-admin --icon assets/icon.ico --name CeroRastro main.py`.
- [ ] Run the exe, confirm UAC prompt, program list, cleaner, and clean exit.
- [ ] Confirm no process remains: `Get-Process CeroRastro`.
- [ ] Commit and report the output path.

## Self-Review

- Spec coverage: all sections map to tasks 2-10.
- No registry cleaner, no Store apps, no backup: respected.
- Types and names consistent across tasks.
- Review Focus items each have a test in tasks 2, 4, 3, 5 and 3.
