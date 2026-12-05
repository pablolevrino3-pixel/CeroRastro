# CeroRastro

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · **Deutsch** · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Deinstallieren, ohne Spuren zu hinterlassen.**

![CeroRastro](assets/screenshot-de.png)

CeroRastro ist ein Tiefen-Uninstaller für Windows. Der offizielle Deinstaller
eines Programms lässt oft Dinge zurück: Ordner, Registrierungsschlüssel,
Dienste, geplante Aufgaben, Firewall-Regeln und Verknüpfungen. CeroRastro führt
diesen Deinstaller aus, findet, was er zurückgelassen hat, und zeigt dir die
vollständige Liste, bevor irgendetwas gelöscht wird. Was du bestätigst, ist
endgültig weg.

Keine Quarantäne. Keine Sicherung. Keine Wiederherstellung. Keine
Hintergrundprozesse.

## Die Idee

Wirklich löschen, aber nie blind.

Vor jedem Löschen siehst du genau, was verschwinden wird, mit Kontrollkästchen,
um zu behalten, was du willst. Die endgültige Bestätigung ist ein einfaches Ja
oder Nein. Keine „optimierten Elemente“, die du nicht angefordert hast, keine
stillen Bereinigungen.

## Was es macht

### Programme

- Listet alle in Windows registrierten Desktop-Programme auf: 64-Bit, 32-Bit und
  aktueller Benutzer.
- Die Liste aktualisiert sich alle paar Sekunden von selbst, ohne Neustart der
  App.
- Suche nach Name oder Herausgeber.
- Deinstalliert vollständig:
  1. Führt den offiziellen Deinstaller aus.
  2. Sucht zurückgebliebene Ordner, Registrierungsschlüssel, Dienste, Aufgaben,
     Firewall-Regeln und Verknüpfungen.
  3. Zeigt eine Vorschau mit Kontrollkästchen.
  4. Fragt eine einfache Bestätigung ab.
  5. Löscht die Auswahl endgültig.
- Enthält **Reste eines Programms…**, um aufzuräumen, was ein bereits
  deinstalliertes Programm hinterlassen hat und deshalb nicht mehr in der Liste
  steht.
- Bereinigt tote Einträge im PATH des Benutzers und des Systems: Wenn ein
  Eintrag auf einen nicht mehr vorhandenen Ordner zeigt, wird nur dieses
  Segment entfernt und der Rest bleibt unangetastet.

### Bereinigung

14 Kategorien, alle optional und jeweils mit dem belegten Speicherplatz vor dem
Löschen:

- Temporäre Dateien des Benutzers und von Windows.
- Browser-Caches (keine Passwörter, Verläufe oder Lesezeichen).
- Caches von Discord, Slack, Teams und Spotify (keine Nachrichten oder Konten).
- Shader-Caches von DirectX, NVIDIA und AMD.
- Miniaturansichten und Symbole des Explorers.
- Internet-Cache.
- Absturzabbilder und Fehlerberichte.
- Caches der Übermittlungsoptimierung und von Windows Update.
- Windows-Protokolle (CBS und DISM).
- Papierkorb.
- DNS-Cache.

Berührt niemals Dokumente, Downloads oder Benutzerprofile.

### Sicherheit

- Sperrliste kritischer Pfade und Registrierungsschlüssel, die vor jedem Löschen
  geprüft wird.
- Gelöscht wird nur innerhalb erlaubter Wurzeln. In Herstellerordnern mit
  mehreren Versionen wird nur die passende Version durchsucht und gelöscht; der
  Rest bleibt.
- Die einzige Ausnahme in `Documents` ist
  `Sports Interactive\Football Manager *`, und sie erscheint immer in der
  Vorschau.
- Aus dem PATH wird nur das exakte Segment entfernt, das auf einen fehlenden
  Ordner zeigt.
- Gesperrte Dateien werden zum Löschen beim nächsten Neustart eingeplant.
- Aktionen werden in `%LOCALAPPDATA%\CeroRastro\logs\app.log` protokolliert,
  ohne Kopien des Gelöschten.

### Datenschutz

- Keine Telemetrie, keine Konten, keine Cloud. Alles passiert auf deinem
  Rechner.
- Die App hinterlässt beim Schließen keine Dienste, Aufgaben oder Prozesse.
- Sie behält keine Kopie von dem, was sie löscht.

## Was es nicht macht

- Es bereinigt die Registrierung nicht blind: Es löscht nur identifizierte
  Rest-Schlüssel.
- Es deinstalliert keine Microsoft-Store-Apps (v1).
- Es lässt nichts im Hintergrund laufen.
- Es gibt keine Quarantäne, Sicherung oder Wiederherstellung. Wenn es löscht,
  löscht es.

## Sprachen

Spanisch, Englisch, Portugiesisch (Brasilien), Französisch, Deutsch,
Italienisch, Russisch, vereinfachtes Chinesisch und Japanisch. Der Installer
fragt nach der Sprache, und die App lässt sie später in der Seitenleiste ändern.

## Voraussetzungen

- Windows 10 oder 11.
- Administratorrechte, um aus `Program Files` und `HKLM` zu deinstallieren.

## Installation

- **Installer:** Lade `CeroRastro-Setup-x.y.z.exe` von der Releases-Seite
  herunter.
- **Portable:** `CeroRastro.exe`, ohne Installation.
- Der Installer ist noch nicht signiert, daher kann SmartScreen warnen. Prüfe
  den mit jeder Release veröffentlichten SHA-256, wenn du den Download
  verifizieren willst.

## Selbst kompilieren

### Portable Version mit PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Ergebnis: `dist\CeroRastro.exe`, eine einzelne Datei mit UAC und ohne Konsole.

### Native Version mit Nuitka

Nuitka kompiliert den Code nach C und bindet ihn in eine native Binärdatei ein.
Der erste Build lädt MinGW64 herunter und dauert eine Weile.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Ergebnis: `dist_nuitka\main.dist\CeroRastro.exe`.

> Nuitka 4.x unterstützt `--mingw64` nicht mit Python 3.13 oder neuer. Deshalb
> verwendet dieser Build 64-Bit-Python 3.11.

### Installer

Installiere Inno Setup 6 und führe aus:

```powershell
ISCC.exe installer\CeroRastro.iss
```

Ergebnis: `dist_installer\CeroRastro-Setup-1.0.0.exe`.

Der Installer enthält die App, den Deinstaller, die optionale
Desktop-Verknüpfung, den Startmenü-Eintrag und die gewählte Sprache. Wenn
`dist_nuitka\main.dist` existiert, wird die native Version eingepackt; sonst die
PyInstaller-`.exe`. Beim Deinstallieren werden auch Einstellungen und Protokolle
der App entfernt.

## Tests

```powershell
py -3.13 -m pytest
```

Mehr als 100 automatisierte Tests decken Programmerkennung, Reste, Löschen,
Bereinigung, Sicherheit, Dialoge und alle 9 Sprachen ab.

## Wenn ein Löschen nicht funktioniert

1. Schließe jede frühere CeroRastro-Instanz, bevor du die neue `.exe` öffnest.
2. Prüfe die Vorschau und entferne das Häkchen bei allem, was du behalten
   willst.
3. Bestätige mit **Endgültig löschen**.
4. Wenn das Programm nicht mehr in der Liste steht, nutze **Reste eines
   Programms…** und gib seinen Namen ein.
5. Aktiviere im Tab **Bereinigen** die Kategorien und klicke auf **Auswahl
   bereinigen**, dann bestätige mit **Ja, bereinigen**.
6. Prüfe `%LOCALAPPDATA%\CeroRastro\logs\app.log`, um zu sehen, ob die Aktion
   ausgeführt wurde.

## Struktur

```text
core/       Logik: Registrierung, Reste, Löschen, Bereinigung, Sicherheit und Sprachen
ui/         PySide6-Oberfläche
tests/      Tests mit pytest
tools/      Symbolgenerierung
installer/  Inno-Setup-Skript und Übersetzungen
```

## Mitwirken

Wenn CeroRastro die Reste eines Programms nicht erkennt, öffne ein Issue mit dem
Programmnamen und den zurückgebliebenen Pfaden oder Schlüsseln. Füge wenn
möglich einen Test hinzu. Vorschläge und Pull Requests sind willkommen, auf
Spanisch oder Englisch.

## Gib dem Projekt einen Stern

Wenn CeroRastro dir manuelles Aufräumen von Resten erspart hat, hilft ein Stern auf GitHub mehr Menschen, es zu finden. Danke.

## Lizenz

GPL-3.0. Du darfst CeroRastro verwenden, studieren, verändern und
weiterverbreiten, solange veränderte Versionen frei bleiben und ihr Quellcode
verfügbar ist. Der vollständige Text steht in [LICENSE](LICENSE).

## Autor

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
