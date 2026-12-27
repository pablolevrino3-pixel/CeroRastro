# CeroRastro

Desinstalador profundo y limpiador para Windows. Muestra todos los programas
instalados, ejecuta su desinstalador oficial, detecta los restos y los borra de
forma **permanente**. No hay cuarentena, copia de seguridad ni restauración.

## Qué hace

- Lista los programas de escritorio registrados en Windows (64 bits, 32 bits y
  usuario actual).
- Actualiza la lista sola: si instalas o desinstalas algo mientras la app está
  abierta, aparece en pocos segundos sin reiniciar.
- Busca por nombre o editor.
- Desinstala por completo:
  1. Ejecuta el desinstalador oficial.
  2. Busca carpetas, claves del registro, servicios, tareas, reglas de firewall y
     accesos directos que hayan quedado.
  3. Muestra una vista previa con casillas.
  4. Pide una confirmación simple: **Borrar definitivamente** o **Cancelar** — y,
     para mayor seguridad, **escribir el nombre exacto del programa**.
  5. Borra lo seleccionado de forma definitiva.
- Detecta restos por nombre, por alias conocidos (Docker, TikTok) y por carpetas
  de fabricante con varias versiones (Sports Interactive / Football Manager).
  También encuentra datos de partidas en `Documents\Sports Interactive`.
- Limpia entradas muertas del PATH del usuario y del sistema: si una entrada
  apunta a una carpeta que ya no existe, la quita sin tocar el resto del valor.
- Incluye **Restos de un programa…** para limpiar lo que dejó un programa que ya
  desinstalaste y que por tanto ya no aparece en la lista.
- Limpia temporales, cachés de navegadores, miniaturas, volcados de fallos,
  papelera y caché DNS. Nunca toca documentos, descargas ni perfiles.
- Puede crear un **punto de restauración del sistema** antes de borrar (opcional,
  desactivado por defecto).
- Puede **exportar la lista de programas** a CSV desde la pestaña Programas.

## Qué no hace

- No limpia el registro a lo loco (solo borra claves de restos identificadas).
- No desinstala apps de Microsoft Store (v1; el módulo `core/store_apps.py`
  las enumera y desinstala con PowerShell, listo para integrar en v2).
- No deja servicios, tareas ni procesos en segundo plano.
- No guarda copia de lo borrado.

## Requisitos

- Windows 10 u 11.
- Permisos de administrador para desinstalar de `Program Files` y `HKLM`.
- Para compilar: Python 3.13 y las dependencias de `requirements.txt`.

## Ejecutar desde el código

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py
```

La app pedirá UAC al arrancar. Si se cancela, se abre en modo limitado (solo
lectura).

### Modo consola (CLI)

```powershell
# Versión
py -3.13 main.py --version

# Desinstalar un programa por nombre (sin interfaz, requiere administrador)
py -3.13 main.py --uninstall "Nombre del programa"
```

## Compilar el .exe

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

Resultado: `dist\CeroRastro.exe` (un único archivo, con UAC y sin consola).

## Seguridad

- Lista negra de rutas y claves críticas comprobada antes de cada borrado.
- Solo se borran rutas dentro de raíces permitidas y que coincidan con el
  programa seleccionado. Nunca se toca el raíz del disco, `C:\Windows`,
  `C:\Program Files`, `C:\Users`, perfiles, `Documents`, `Downloads`, etc.
- Defensa en profundidad contra enlaces simbólicos y uniones (reparse points):
  nunca se borra a través de un vínculo plantado.
- La carpeta de instalación solo se autoriza si está dentro de una raíz
  permitida o de un `extra_root` explícito (nunca la raíz en sí).
- Los paquetes portables de winget (`LocalAppData\Microsoft\WinGet\Packages`)
  solo se borran a nivel del paquete concreto, nunca su raíz.
- Del PATH solo se quita el segmento exacto que apunta a una carpeta
  desaparecida. Nunca se borra el valor completo.
- Archivos bloqueados se programan para borrarse al reiniciar.
- Tras el borrado, CeroRastro vuelve a escanear y avisa de los restos que aún
  quedan sin seleccionar.
- El registro de acciones está en `%LOCALAPPDATA%\CeroRastro\logs\app.log` y no
  contiene copias de lo eliminado.

## Pruebas

```powershell
py -3.13 -m pytest
```

## Estructura

```
core/    lógica: registro, restos, borrado, limpieza, seguridad, Store apps
ui/      interfaz PySide6
tests/   pruebas con pytest
tools/   generación del icono
```

## Cambios recientes (v1.1.0)

- Botón «Desinstalar por completo» deshabilitado cuando el programa no tiene
  desinstalador registrado.
- Confirmación de borrado escribiendo el nombre exacto del programa.
- Punto de restauración opcional antes de borrar.
- Re-escaneo después del borrado para mostrar los restos que aún quedan.
- Exportación de la lista de programas a CSV.
- Modo consola con `--version` y `--uninstall`.
- Bloqueo de borrado a través de enlaces simbólicos y uniones (reparse points).
- Campo `reason` en los restos detectado (se muestra como tooltip en la vista
  previa).
