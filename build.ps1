$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Generando icono..."
py -3.13 tools\make_icon.py

Write-Host "Empaquetando CeroRastro..."
py -3.13 -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --uac-admin `
    --name CeroRastro `
    --icon assets\icon.ico `
    --add-data "assets;assets" `
    main.py

Write-Host ""
Write-Host "Listo: $PSScriptRoot\dist\CeroRastro.exe"
