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
  2. Busca carpetas, claves del registro, servicios, tareas y accesos directos
     que hayan quedado.
  3. Muestra una vista previa con casillas.
  4. Pide escribir el nombre exacto del programa.
  5. Borra lo seleccionado de forma definitiva.
- Limpia temporales, cachés de navegadores, miniaturas, volcados de fallos,
  papelera y caché DNS. Nunca toca documentos, descargas ni perfiles.

## Qué no hace

- No limpia el registro a lo loco (solo borra claves de restos identificadas).
- No desinstala apps de Microsoft Store (v1).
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

## Compilar el .exe

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

Resultado: `dist\CeroRastro.exe` (un único archivo, con UAC y sin consola).

## Seguridad

- Lista negra de rutas y claves críticas comprobada antes de cada borrado.
- Solo se borran rutas dentro de raíces permitidas.
- La coincidencia de restos es conservadora; los candidatos dudosos aparecen
  desmarcados.
- La confirmación final siempre responde: si el nombre no coincide, avisa y no
  borra nada.
- Archivos bloqueados se programan para borrarse al reiniciar.
- El registro de acciones está en `%LOCALAPPDATA%\CeroRastro\logs\app.log` y no
  contiene copias de lo eliminado.

## Si un borrado no responde

1. Cierra cualquier instancia anterior de CeroRastro antes de abrir el `.exe`
   nuevo.
2. En la confirmación final, escribe el nombre **exacto** que aparece en el
   programa. Si no coincide, la app muestra un aviso; no se borra nada.
3. En la pestaña **Limpiar**, marca las categorías y pulsa **Limpiar
   seleccionado**; después confirma con **Sí**.
4. Revisa `%LOCALAPPDATA%\CeroRastro\logs\app.log` para ver si la acción llegó a
   ejecutarse.

## Pruebas

```powershell
py -3.13 -m pytest
```

## Estructura

```
core/    lógica: registro, restos, borrado, limpieza, seguridad
ui/      interfaz PySide6
tests/   pruebas con pytest
tools/   generación del icono
```
