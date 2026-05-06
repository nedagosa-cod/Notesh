# Notesh

Notesh es una app de notas flotante para Windows hecha con Tkinter. Está pensada para capturar tareas rápidas sin estorbar el flujo de trabajo: ventana siempre visible, pestañas por color, checkboxes interactivos, búsqueda global y guardado automático.

También incluye:

- Formato básico (negrita, color de texto, tamaño de fuente).
- Bloques de código con resaltado sintáctico (Pygments + `TsxLexer`).
- Integración opcional con IA de Groq en pestañas de chat.
- Icono de bandeja del sistema con controles de visibilidad y opacidad.

---

## Características principales

- Ventana sin bordes (`overrideredirect`) y siempre encima (`-topmost`).
- Múltiples notas en pestañas dinámicas (cada pestaña tiene color).
- Buscador global en todas las notas con navegación directa al resultado.
- Checklists con estado visual (tachado y atenuado al completar).
- Tema oscuro/claro.
- Atajo global `Ctrl + Space` para mostrar/ocultar la app.
- Autoguardado cada 10 segundos.
- Persistencia de:
  - contenido y formato,
  - estado de checkboxes,
  - tamaño de fuente,
  - tema,
  - geometría de ventana,
  - pestaña activa.

---

## Requisitos

- Windows 10/11
- macOS (compatibilidad con degradación de funciones Windows-only)
- Python 3.10+ (recomendado 3.11+)
- `pip`

Dependencias del proyecto:

- `groq`
- `keyboard`
- `pygments`
- `pystray`
- `Pillow`
- `pyinstaller` (solo para generar `.exe`)

> `tkinter` y `ctypes` son parte de la librería estándar de Python en Windows.

---

## Instalación

1. Clona el repositorio.
2. (Opcional) Crea y activa un entorno virtual.
3. Instala dependencias:

```bash
pip install groq keyboard pygments pystray pillow pyinstaller
```

### Instalación en macOS

1. Verifica que tu Python tenga Tkinter disponible.
2. Crea (opcional) y activa un entorno virtual.
3. Instala dependencias:

```bash
pip install groq keyboard pygments pystray pillow
```

4. Ejecuta la app:

```bash
python notesh.py
```

5. (Opcional, recomendado) Si quieres hotkeys globales, habilita permisos de accesibilidad:
   - `System Settings` -> `Privacy & Security` -> `Accessibility`
   - agrega y habilita tu Terminal o intérprete de Python.

---

## Ejecución en desarrollo

```bash
python notesh.py
```

---

## Uso rápido

- **Nueva nota**: botón `+` junto a las pestañas.
- **Eliminar nota**: clic derecho sobre la pestaña > "Eliminar nota".
- **Checkbox**: botón `☐` inserta un checkbox en la línea actual.
- **Negrita**: botón `B` (selección o modo de escritura en negrita).
- **Tamaño de fuente**: menú `8px / 10px / 12px / 14px`.
- **Cursor**: botón `↖` alterna puntero normal / edición.
- **Tema**: botón `☼` alterna oscuro/claro.
- **Atajos Ctrl/ratón**: botón `🧲` activa/desactiva lógica de atajos.
- **Bloque de código**: botón `</>`.
- **Color de texto**: botón `🎨`.
- **Chat IA**: botón `🤖` (pedirá API key de Groq si no existe).
- **Mostrar/Ocultar app**: `Ctrl + Space` (global).

---

## Integración con Groq (opcional)

Al abrir una pestaña de IA por primera vez, la app solicita la API key de Groq y la guarda en el estado local de la aplicación.

- Modelo usado actualmente: `llama-3.3-70b-versatile`.
- Si no usas IA, el resto de la app funciona sin esta característica.

---

## Persistencia de datos

El estado se guarda en:

`%APPDATA%/Notesh/notesh_save.json`

Esta ruta la maneja `PersistenceService` en `notesh_arch/persistence_service.py`.

---

## Empaquetado a ejecutable (PyInstaller)

El proyecto incluye `notesh.spec`.

Para generar ejecutable:

```bash
pyinstaller notesh.spec
```

Salida esperada:

- `dist/Notesh.exe`

> Nota: actualmente `build/` y `dist/` están ignorados por `.gitignore` y no deben versionarse.

---

## Estructura del proyecto

```text
.
├── notesh.py
├── notesh.spec
├── generate_icon.py
├── notesh_arch/
│   ├── __init__.py
│   ├── theme_config.py
│   ├── highlight_service.py
│   └── persistence_service.py
└── .gitignore
```

### Responsabilidades por módulo

- `notesh.py`: UI principal, eventos, interacción de usuario y orquestación.
- `notesh_arch/theme_config.py`: paletas de tema y colores por defecto.
- `notesh_arch/highlight_service.py`: resaltado de bloques de código.
- `notesh_arch/persistence_service.py`: guardado/carga del estado.
- `generate_icon.py`: script auxiliar para generar `notesh.ico`.

---

## Atajos y comportamiento especial

- `Ctrl + Space`: mostrar/ocultar Notesh globalmente.
- Monitor de entrada (Ctrl y botones laterales del ratón) para flujos rápidos de checklist.
- Scroll suave al completar tareas (checkbox).

### Notas de compatibilidad por sistema operativo

- **Windows**: experiencia completa (incluye funciones Win32).
- **macOS**: funciona la UI principal (notas, pestañas, búsqueda, guardado, formato, IA), pero las funciones específicas de Win32 se desactivan automáticamente.

---

## Solución de problemas

- **El hotkey global no responde**
  - Ejecuta la app con permisos adecuados en Windows.
  - Verifica que otra app no esté consumiendo `Ctrl + Space`.

- **No funciona el chat IA**
  - Revisa que la API key de Groq sea válida.
  - Confirma conectividad a Internet.

- **No se reflejan cambios visuales esperados**
  - Reinicia la app para forzar recarga completa del estado.

---

## Estado del proyecto

Notesh soporta ejecución en Windows y macOS.  
En macOS, la app aplica degradación elegante para evitar fallos en APIs exclusivas de Windows.
