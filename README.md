# CeroRastro

**English** · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Uninstall without a trace.**

![CeroRastro](assets/screenshot-en.png)

CeroRastro is a deep uninstaller for Windows. A program's official uninstaller
usually leaves things behind: folders, registry keys, services, scheduled tasks,
firewall rules, and shortcuts. CeroRastro runs that uninstaller, finds what it
left behind, and shows you the full list before deleting anything. What you
confirm is gone for good.

No quarantine. No backup. No restore. No background processes.

## The idea

Delete for real, but never blindly.

Before every deletion you see exactly what will disappear, with checkboxes to
keep anything you want. The final confirmation is a simple yes or no. No
"optimized items" you didn't ask for, no silent cleanups.

## What it does

### Programs

- Lists every desktop program registered in Windows: 64-bit, 32-bit, and
  current user.
- The list refreshes itself every few seconds, no restart needed.
- Search by name or publisher.
- Uninstalls completely:
  1. Runs the official uninstaller.
  2. Finds leftover folders, registry keys, services, tasks, firewall rules, and
     shortcuts.
  3. Shows a preview with checkboxes.
  4. Asks for a simple confirmation.
  5. Permanently deletes what you selected.
- Includes **Leftovers from a program…** to clean up after something you already
  uninstalled, which is why it no longer appears in the list.
- Cleans dead entries from the user and system PATH: if an entry points to a
  folder that no longer exists, only that segment is removed and the rest is
  left untouched.

### Cleaning

14 categories, all optional, each showing how much space it takes before you
delete anything:

- User and Windows temp files.
- Browser caches (no passwords, history, or bookmarks).
- Discord, Slack, Teams, and Spotify caches (no messages or accounts).
- DirectX, NVIDIA, and AMD shader caches.
- Explorer thumbnails and icons.
- Internet cache.
- Crash dumps and error reports.
- Delivery Optimization and Windows Update caches.
- Windows logs (CBS and DISM).
- Recycle Bin.
- DNS cache.

It never touches documents, downloads, or user profiles.

### Safety

- A denylist of critical paths and registry keys, checked before every
  deletion.
- Deletion only happens inside allowed roots. In vendor folders with multiple
  versions, only the matching version is scanned and deleted; the rest stays.
- The only exception inside `Documents` is
  `Sports Interactive\Football Manager *`, and it always appears in the
  preview.
- From PATH, only the exact segment pointing to a missing folder is removed.
- Locked files are scheduled for deletion on the next reboot.
- Actions are logged to `%LOCALAPPDATA%\CeroRastro\logs\app.log`, with no
  copies of what was deleted.

### Privacy

- No telemetry, no accounts, no cloud. Everything happens on your machine.
- The app leaves no services, tasks, or processes behind when it closes.
- It keeps no copy of anything it deletes.

## What it doesn't do

- It doesn't clean the registry blindly: it only deletes identified leftover
  keys.
- It doesn't uninstall Microsoft Store apps (v1).
- It doesn't leave anything running in the background.
- It has no quarantine, backup, or restore. When it deletes, it deletes.

## Languages

Spanish, English, Portuguese (Brazil), French, German, Italian, Russian,
Simplified Chinese, and Japanese. The installer asks for a language, and the
app lets you change it later from the sidebar.

## Requirements

- Windows 10 or 11.
- Administrator rights to uninstall from `Program Files` and `HKLM`.

## Installation

- **Installer:** download `CeroRastro-Setup-x.y.z.exe` from the Releases page.
- **Portable:** `CeroRastro.exe`, no installation needed.
- The installer isn't signed yet, so SmartScreen may warn you. Check the
  SHA-256 published with each release if you want to verify the download.

## Building

### Portable build with PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Output: `dist\CeroRastro.exe`, a single file with UAC and no console.

### Native build with Nuitka

Nuitka compiles the code to C and links it into a native binary. The first
build downloads MinGW64 and takes a while.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Output: `dist_nuitka\main.dist\CeroRastro.exe`.

> Nuitka 4.x doesn't support `--mingw64` with Python 3.13 or newer. That's why
> this build uses 64-bit Python 3.11.

### Installer

Install Inno Setup 6 and run:

```powershell
ISCC.exe installer\CeroRastro.iss
```

Output: `dist_installer\CeroRastro-Setup-1.0.0.exe`.

The installer includes the app, the uninstaller, the optional desktop shortcut,
the Start menu entry, and the chosen language. If `dist_nuitka\main.dist`
exists, it packages the native build; otherwise, the PyInstaller `.exe`.
Uninstalling also removes the app's settings and logs.

## Tests

```powershell
py -3.13 -m pytest
```

More than 100 automated tests cover program detection, leftovers, deletion,
cleaning, safety, dialogs, and all 9 languages.

## If a deletion doesn't work

1. Close any previous CeroRastro instance before opening the new `.exe`.
2. Review the preview and uncheck anything you want to keep.
3. Confirm with **Delete permanently**.
4. If the program is no longer in the list, use **Leftovers from a program…**
   and type its name.
5. In the **Clean** tab, check the categories and click **Clean selected**, then
   confirm with **Yes, clean**.
6. Check `%LOCALAPPDATA%\CeroRastro\logs\app.log` to see whether the action ran.

## Structure

```text
core/       logic: registry, leftovers, deletion, cleaning, safety, and languages
ui/         PySide6 interface
tests/      pytest tests
tools/      icon generation
installer/  Inno Setup script and translations
```

## Contributing

If CeroRastro doesn't detect a program's leftovers, open an issue with the
program name and the paths or keys that were left behind. Add a test if you
can. Suggestions and pull requests are welcome in Spanish or English.

## Star the project

If CeroRastro saved you from leftover files, a star on GitHub helps more people find it. Thank you.

## License

GPL-3.0. You can use, study, modify, and redistribute CeroRastro as long as
modified versions remain free and their source stays available. The full text
is in [LICENSE](LICENSE).

## Author

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
