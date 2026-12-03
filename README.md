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
  4. Pide una confirmación simple: **Borrar definitivamente** o **Cancelar**.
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
- Solo se borran rutas dentro de raíces permitidas. Las carpetas de fabricante se
  exploran y solo se borra la versión que coincide; nunca se arrastra el resto.
- La confirmación final es un simple sí/no; la vista previa permite desmarcar lo
  que quieras conservar.
- La única excepción dentro de `Documents` es
  `Sports Interactive\Football Manager *`, y siempre aparece en la vista previa.
- Del PATH solo se quita el segmento exacto que apunta a una carpeta
  desaparecida. Nunca se borra el valor completo ni entradas del sistema.
- Archivos bloqueados se programan para borrarse al reiniciar.
- El registro de acciones está en `%LOCALAPPDATA%\CeroRastro\logs\app.log` y no
  contiene copias de lo eliminado.

## Si un borrado no responde

1. Cierra cualquier instancia anterior de CeroRastro antes de abrir el `.exe`
   nuevo.
2. Revisa la vista previa y desmarca lo que quieras conservar.
3. Confirma con **Borrar definitivamente**.
4. Si el programa ya no está en la lista, usa **Restos de un programa…** y escribe
   su nombre.
5. En la pestaña **Limpiar**, marca las categorías y pulsa **Limpiar
   seleccionado**; después confirma con **Sí**.
6. Revisa `%LOCALAPPDATA%\CeroRastro\logs\app.log` para ver si la acción llegó a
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
