# Avisos de terceros

CeroRastro se distribuye bajo la GNU General Public License v3.0. El texto
completo está en [LICENSE](LICENSE).

## Componentes en tiempo de ejecución

### Python

Copyright (C) Python Software Foundation.

CeroRastro usa Python 3.13 para la versión portable y Python 3.11 para la
versión nativa. Python se distribuye bajo la Python Software Foundation License
2.0: <https://docs.python.org/3/license.html>.

### Qt y PySide6

Copyright (C) The Qt Company Ltd.

PySide6 y Qt se usan bajo la opción GPL-3.0 de su licencia dual. También están
disponibles bajo LGPL-3.0 y licencia comercial:

- <https://www.qt.io/licensing>
- <https://doc.qt.io/qtforpython-6/licenses.html>

## Herramientas de compilación

Estas herramientas no forman parte del código fuente de CeroRastro, pero se usan
para generar los binarios distribuidos.

### PyInstaller

GPL-2.0-or-later con una excepción especial para el bootloader:
<https://pyinstaller.org/en/stable/license.html>.

### Nuitka

Apache License 2.0: <https://nuitka.net/doc/license.html>.

### Inno Setup

Copyright (C) Jordan Russell y Martijn Laan. Inno Setup se usa para generar el
instalador y el desinstalador de Windows:
<https://jrsoftware.org/isinfo.php>.

### Pillow

Se usa solo para generar el icono durante la compilación. Licencia HPND:
<https://python-pillow.org/license/>.

## Traducciones del instalador

El archivo `installer/languages/ChineseSimplified.isl` es una traducción de Inno
Setup para chino simplificado y se usa únicamente al compilar el instalador.
