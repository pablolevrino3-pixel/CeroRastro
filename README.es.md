# CeroRastro

[English](README.md) · **Español** · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**Desinstala sin dejar rastro.**

![CeroRastro](assets/screenshot-es.png)

CeroRastro es un desinstalador profundo para Windows. El desinstalador oficial
de un programa suele irse sin recoger todo: quedan carpetas, claves del
registro, servicios, tareas programadas, reglas de firewall y accesos directos.
CeroRastro ejecuta ese desinstalador, busca lo que ha dejado y te enseña la
lista completa antes de borrar nada. Lo que confirmas desaparece para siempre.

Sin cuarentena. Sin copia de seguridad. Sin restaurar. Sin procesos en segundo
plano.

## La idea

Borrar de verdad, pero nunca a ciegas.

Antes de cada borrado ves exactamente qué va a desaparecer, con casillas para
desmarcar lo que quieras conservar. La confirmación final es un simple sí o no.
Nada de «elementos optimizados» que no pediste ni de limpiezas silenciosas.

## Qué hace

### Programas

- Lista todos los programas de escritorio registrados en Windows: 64 bits,
  32 bits y usuario actual.
- La lista se actualiza sola cada pocos segundos, sin reiniciar la app.
- Busca por nombre o editor.
- Desinstala por completo:
  1. Ejecuta el desinstalador oficial.
  2. Busca carpetas, claves del registro, servicios, tareas, reglas de firewall
     y accesos directos que hayan quedado.
  3. Muestra una vista previa con casillas.
  4. Pide una confirmación simple.
  5. Borra lo seleccionado de forma permanente.
- Incluye **Restos de un programa…** para limpiar lo que dejó un programa que ya
  desinstalaste y que por eso ya no aparece en la lista.
- Limpia entradas muertas del PATH del usuario y del sistema: si una entrada
  apunta a una carpeta que ya no existe, quita solo ese segmento y deja el resto
  intacto.

### Limpieza

14 categorías, todas opcionales y con el espacio que ocupan visible antes de
borrar:

- Temporales del usuario y de Windows.
- Caché de navegadores (sin contraseñas, historial ni marcadores).
- Cachés de Discord, Slack, Teams y Spotify (sin mensajes ni cuentas).
- Caché de gráficos de DirectX, NVIDIA y AMD.
- Miniaturas e iconos del Explorador.
- Caché de Internet.
- Volcados de fallos e informes de errores.
- Caché de Optimización de entrega y de Windows Update.
- Registros de Windows (CBS y DISM).
- Papelera de reciclaje.
- Caché DNS.

Nunca toca documentos, descargas ni perfiles de usuario.

### Seguridad

- Lista negra de rutas y claves críticas, comprobada antes de cada borrado.
- Solo se borra dentro de raíces permitidas. En carpetas de fabricante con
  varias versiones se explora y se borra únicamente la versión que coincide; el
  resto se queda.
- La única excepción dentro de `Documents` es
  `Sports Interactive\Football Manager *`, y siempre aparece en la vista previa.
- Del PATH solo se quita el segmento exacto que apunta a una carpeta
  desaparecida.
- Los archivos bloqueados se programan para borrarse al reiniciar.
- Registro de acciones en `%LOCALAPPDATA%\CeroRastro\logs\app.log`, sin copias
  de lo eliminado.

### Privacidad

- Sin telemetría, sin cuentas y sin nube. Todo ocurre en tu equipo.
- La app no deja servicios, tareas ni procesos al cerrarse.
- No guarda copia de nada de lo que borra.

## Qué no hace

- No limpia el registro a lo loco: solo borra claves de restos identificadas.
- No desinstala apps de Microsoft Store (v1).
- No deja nada corriendo en segundo plano.
- No tiene cuarentena, copia de seguridad ni restauración. Cuando borra, borra.

## Idiomas

Español, inglés, portugués (Brasil), francés, alemán, italiano, ruso, chino
simplificado y japonés. El instalador pregunta el idioma y la app permite
cambiarlo después desde la barra lateral.

## Requisitos

- Windows 10 u 11.
- Permisos de administrador para desinstalar de `Program Files` y `HKLM`.

## Instalación

- **Instalador:** descarga `CeroRastro-Setup-x.y.z.exe` desde la página de
  Releases.
- **Portable:** `CeroRastro.exe`, sin instalación.
- El instalador todavía no está firmado, así que SmartScreen puede avisar.
  Comprueba el SHA-256 publicado en cada release si quieres verificar la
  descarga.

## Compilar

### Versión portable con PyInstaller

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

Resultado: `dist\CeroRastro.exe`, un único archivo con UAC y sin consola.

### Versión nativa con Nuitka

Nuitka compila el código a C y lo enlaza a un binario nativo. La primera vez
descarga MinGW64 y tarda bastante.

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

Resultado: `dist_nuitka\main.dist\CeroRastro.exe`.

> Nuitka 4.x no admite `--mingw64` con Python 3.13 o superior. Por eso esta
> compilación usa Python 3.11 de 64 bits.

### Instalador

Instala Inno Setup 6 y ejecuta:

```powershell
ISCC.exe installer\CeroRastro.iss
```

Resultado: `dist_installer\CeroRastro-Setup-1.0.0.exe`.

El instalador incluye la app, el desinstalador, el acceso directo opcional, el
menú Inicio y el idioma elegido. Si existe `dist_nuitka\main.dist`, empaqueta la
versión nativa; si no, el `.exe` de PyInstaller. Al desinstalar borra también la
configuración y el registro de la app.

## Pruebas

```powershell
py -3.13 -m pytest
```

Más de 100 pruebas automatizadas cubren la detección de programas, los restos,
el borrado, la limpieza, la seguridad, los diálogos y los 9 idiomas.

## Si un borrado no responde

1. Cierra cualquier instancia anterior de CeroRastro antes de abrir el `.exe`
   nuevo.
2. Revisa la vista previa y desmarca lo que quieras conservar.
3. Confirma con **Borrar definitivamente**.
4. Si el programa ya no está en la lista, usa **Restos de un programa…** y
   escribe su nombre.
5. En la pestaña **Limpiar**, marca las categorías y pulsa **Limpiar
   seleccionado**; después confirma con **Sí, limpiar**.
6. Revisa `%LOCALAPPDATA%\CeroRastro\logs\app.log` para ver si la acción llegó a
   ejecutarse.

## Estructura

```text
core/       lógica: registro, restos, borrado, limpieza, seguridad e idiomas
ui/         interfaz PySide6
tests/      pruebas con pytest
tools/      generación del icono
installer/  script de Inno Setup y traducciones
```

## Contribuir

Si CeroRastro no detecta los restos de un programa, abre un issue con el nombre
del programa y las rutas o claves que quedaron. Si puedes, añade una prueba. Las
propuestas y los pull requests son bienvenidos, en español o en inglés.

## Dale una estrella

Si CeroRastro te ahorró tener que limpiar restos a mano, una estrella en GitHub ayuda a que más gente lo encuentre. Gracias.

## Licencia

GPL-3.0. Puedes usar, estudiar, modificar y redistribuir CeroRastro, siempre que
las versiones modificadas sigan siendo libres y con el código disponible. El
texto completo está en [LICENSE](LICENSE).

## Autor

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
