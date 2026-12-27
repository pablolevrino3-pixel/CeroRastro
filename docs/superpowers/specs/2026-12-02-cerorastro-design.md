# CeroRastro — Diseño

Fecha: 2026-12-02
Estado: pendiente de aprobación

## 1. Intención

Crear una aplicación de escritorio para Windows, con interfaz en español, que:

- Muestre **todos los programas instalados** en el equipo.
- Permita **desinstalarlos por completo**, sin dejar archivos, carpetas, claves de registro, servicios, tareas ni accesos directos.
- Incluya un **limpiador** de temporales y cachés al estilo CCleaner.
- **No se ejecute en segundo plano**: se abre, trabaja y al cerrar la ventana el proceso muere. Sin servicio, sin bandeja del sistema y sin arranque automático.

El borrado es **definitivo**: no hay cuarentena, copia de seguridad ni restauración de lo eliminado.

## 2. Objetivos

1. Listar programas de escritorio instalados leyendo el registro de Windows (HKLM 64 bits, HKLM 32 bits y HKCU).
2. Mostrar nombre, editor, versión, tamaño estimado, fecha de instalación y ubicación.
3. Buscar y filtrar la lista.
4. Desinstalar en profundidad:
   - Ejecutar el desinstalador oficial del programa.
   - Detectar y mostrar los restos que queden.
   - Borrarlos de forma permanente tras una vista previa y confirmación.
5. Limpiar temporales, cachés de navegadores, papelera, miniaturas, volcados y caché de DNS, mostrando el tamaño de cada categoría.
6. Funcionar como un único `.exe` con permisos de administrador (UAC).
7. No dejar procesos vivos al cerrar.

## 3. No objetivos (v1)

- Limpiador de registro. Es peligroso y aporta poco; no se incluye.
- Desinstalar apps de Microsoft Store (`Appx`). Se valorará en una v2.
- Copias de seguridad, cuarentena o restauración de archivos borrados.
- Programas portables que no estén registrados en Windows.
- Gestión de drivers o componentes del sistema.
- Actualizaciones automáticas o telemetría.

## 4. Anti-objetivos

- Nunca tocar rutas críticas: `C:\`, `C:\Windows`, `C:\Program Files`, `C:\Program Files (x86)`, `C:\Users`, `C:\Users\pablo`, `C:\ProgramData`, `C:\ProgramData\Microsoft`, `C:\ProgramData\Package Cache`.
- Nunca borrar colmenas críticas del registro (`HKLM\SYSTEM`, `HKLM\SECURITY`, `HKLM\SAM`, `HKLM\SOFTWARE\Microsoft`, `HKCU\Software\Microsoft\Windows`).
- Nunca borrar sin vista previa y confirmación escrita.
- Nunca quedarse residente en memoria.

## 5. Enfoques considerados

| Enfoque | Ventajas | Inconvenientes |
|---|---|---|
| **Python + PySide6** (elegido) | Interfaz moderna, tablas, árboles, barras de progreso, fácil de ampliar; empaquetado a `.exe` | `.exe` de ~100 MB |
| Python + CustomTkinter | Más ligero (~30 MB), rápido de empaquetar | UI más limitada para tablas y árboles |
| PowerShell + WinForms | Sin dependencias, muy pequeño | UI anticuada, código difícil de mantener |

Se elige **PySide6** por aspecto profesional y por soportar bien la vista previa de restos con casillas.

## 6. Cómo funciona

### 6.1 Lista de programas

Se leen las tres ubicaciones del registro:

- `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall`
- `HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall`
- `HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall`

De cada entrada se obtiene: `DisplayName`, `DisplayVersion`, `Publisher`, `InstallLocation`, `UninstallString`, `QuietUninstallString`, `EstimatedSize`, `InstallDate`, `DisplayIcon`.

Se descartan entradas sin nombre visible y las actualizaciones del sistema que no son desinstalables.

### 6.2 Desinstalación profunda

1. El usuario selecciona un programa y pulsa **Desinstalar por completo**.
2. La app captura una "foto" previa:
   - Carpeta de instalación.
   - Carpetas candidatas en `AppData\Local`, `AppData\Roaming`, `AppData\LocalLow`, `ProgramData`.
   - Claves de registro candidatas bajo `HKCU\Software` y `HKLM\Software` (incluida la vista 32 bits).
   - Servicios, tareas programadas y accesos directos relacionados.
3. Se ejecuta el desinstalador oficial (interactivo si es necesario) y se espera a que termine.
4. Se vuelve a escanear el sistema para localizar los restos reales.
5. Se muestra una **vista previa** con árbol de elementos y casillas:
   - Carpetas y archivos (con tamaño).
   - Claves de registro.
   - Servicios y tareas.
   - Accesos directos.
6. El usuario revisa, desmarca lo que quiera conservar y pulsa **Borrar definitivamente**.
7. Se pide escribir el nombre exacto del programa para confirmar.
8. Se borra todo lo seleccionado de forma permanente y se muestra un resumen.

### 6.3 Limpiador

Categorías con casilla y tamaño calculado antes de borrar:

- Temporales del usuario (`%TEMP%`).
- Temporales de Windows (`C:\Windows\Temp`).
- Cachés de navegadores (Chrome, Edge, Brave, Opera, Firefox): solo caché, no contraseñas ni historial.
- Papelera de reciclaje.
- Miniaturas y caché de iconos.
- Volcados de fallos e informes de errores.
- Caché de Optimización de entrega.
- Caché DNS (vaciar).

Nunca se tocan documentos, descargas, escritorio ni perfiles de usuario.

### 6.4 Sin segundo plano

- Un único proceso con ventana.
- Sin servicio de Windows.
- Sin icono en la bandeja.
- Sin entrada de arranque.
- Al cerrar la ventana: `QApplication.quit()` y salida limpia del proceso.
- Sin hilos que sobrevivan al cierre.

## 7. Seguridad del borrado

- **Lista negra** de rutas y claves críticas comprobada antes de cada borrado.
- Solo se borran rutas dentro de raíces permitidas y que coincidan con el programa seleccionado.
- La coincidencia por nombre/editor es conservadora: los candidatos dudosos aparecen desmarcados.
- Confirmación escribiendo el nombre exacto del programa.
- Borrado de archivos con `shutil.rmtree` / `os.remove`; rutas largas con prefijo `\\?\`.
- Registro con `reg delete /f`; servicios con `sc delete`; tareas con `schtasks /delete /f`.
- Archivos bloqueados: se programan para borrarse en el siguiente reinicio con `MoveFileEx(..., MOVEFILE_DELAY_UNTIL_REBOOT)`.
- Registro de acciones en `%LOCALAPPDATA%\CeroRastro\logs\`, solo para auditoría; no se guarda copia de lo borrado.
- Punto de restauración opcional (desactivado por defecto, porque el usuario pidió borrado sin vuelta atrás).

## 8. Arquitectura

```
CeroRastro/
├─ main.py                 # arranque, elevación UAC, QApplication
├─ requirements.txt        # PySide6, pyinstaller
├─ build.ps1               # empaquetado a .exe
├─ assets/
│  └─ icon.ico
├─ ui/
│  ├─ main_window.py       # ventana principal con pestañas
│  ├─ programs_tab.py      # tabla de programas
│  ├─ cleaner_tab.py       # limpiador
│  ├─ preview_dialog.py    # vista previa de restos
│  └─ confirm_dialog.py    # confirmación escribiendo el nombre
├─ core/
│  ├─ elevation.py         # relanzar como administrador
│  ├─ registry_programs.py # enumerar programas
│  ├─ uninstaller.py       # ejecutar desinstalador oficial
│  ├─ leftovers.py         # detectar restos
│  ├─ deleter.py           # borrado permanente
│  ├─ cleaner.py           # limpieza de temporales/cachés
│  ├─ safety.py            # listas negras y validaciones
│  └─ logging.py           # registro de acciones
└─ docs/
   └─ superpowers/specs/2026-12-02-cerorastro-design.md
```

## 9. Interfaz

- Barra lateral: **Programas**, **Limpiar**, **Registro**.
- Programas: buscador, tabla ordenable y botón **Desinstalar por completo**.
- Durante la desinstalación: diálogo de progreso con el estado del desinstalador oficial.
- Restos: árbol con casillas, tamaño total seleccionado y botón **Borrar definitivamente**.
- Limpiar: lista de categorías con tamaño, casillas y botón **Analizar / Limpiar**.
- Barra inferior: "Administrador" y aviso de que no queda nada en segundo plano.

## 10. Empaquetado

- PyInstaller en modo `--onefile --windowed --uac-admin`.
- Icono propio.
- Resultado: `dist/CeroRastro.exe`.
- Sin instalador; se ejecuta directamente.

## 11. Riesgos y límites

- **SSD**: el borrado lógico no garantiza borrado físico por wear leveling. Para el usuario significa que el archivo desaparece del sistema, pero un análisis forense podría recuperar bloques.
- **Desinstaladores interactivos**: algunos programas abren su propio asistente; la app espera a que termine.
- **Coincidencias difusas**: nombres genéricos (p. ej. "Update") pueden generar candidatos falsos; por eso se muestran desmarcados y con vista previa.
- **Programas de Microsoft Store**: fuera de v1.
- **Administrador**: sin UAC no se pueden borrar `Program Files` ni `HKLM`.

## 12. Criterios de aceptación

1. La app abre con UAC y muestra todos los programas de escritorio instalados.
2. La búsqueda filtra por nombre y editor.
3. Desinstalar un programa ejecuta su desinstalador y luego muestra los restos detectados.
4. Se pueden desmarcar restos antes de borrar.
5. El borrado definitivo elimina archivos, carpetas, registro, servicios, tareas y accesos directos seleccionados.
6. El limpiador calcula tamaños y borra solo lo seleccionado.
7. Al cerrar la ventana no queda ningún proceso de CeroRastro.
8. Ninguna ruta o clave crítica se toca en ninguna prueba.
