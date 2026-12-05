# Compila CeroRastro a binario nativo con Nuitka.
# Requiere Python 3.11 de 64 bits: py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
# La primera vez Nuitka descarga MinGW64 automáticamente.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Generando icono..."
py -3.11 tools\make_icon.py

Write-Host "Compilando con Nuitka (puede tardar varios minutos)..."
py -3.11 -m nuitka `
    --standalone `
    --enable-plugin=pyside6 `
    --mingw64 `
    --assume-yes-for-downloads `
    --windows-console-mode=disable `
    --windows-uac-admin `
    --windows-icon-from-ico=assets\icon.ico `
    --include-data-dir=assets=assets `
    --output-dir=dist_nuitka `
    --output-filename=CeroRastro.exe `
    --company-name=CeroRastro `
    --product-name=CeroRastro `
    --file-version=1.0.0.0 `
    --product-version=1.0.0.0 `
    --remove-output `
    main.py

Write-Host ""
Write-Host "Listo: $PSScriptRoot\dist_nuitka\main.dist\CeroRastro.exe"
