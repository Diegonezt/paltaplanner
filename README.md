# PaltaPlanner 0.3.0

PaltaPlanner es una aplicación de escritorio nativa para organizar días, semanas y meses. Está desarrollada con Python, PySide6 y SQLite; no necesita navegador, servidor ni conexión a internet.

## Funciones incluidas

- Resumen del día con tareas, porcentaje completado, metas, finanzas y nivel.
- Calendario diario.
- Secciones separadas para Estudios, Contenido, Trabajo y Proyecto personal.
- Metas semanales, mensuales y anuales.
- Porcentaje automático de cada meta según sus tareas asociadas.
- Registro de ingresos y gastos por mes.
- Sistema de XP por tarea.
- Barra de nivel con dificultad progresiva.
- Base de datos local SQLite.
- Interfaz oscura inspirada en la identidad de PaltaByte.

## Ejecutar en Ubuntu

```bash
chmod +x run.sh
./run.sh
```

También se puede ejecutar manualmente:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Ejecutar en Windows

Haz doble clic en `run.bat`, o usa PowerShell/CMD:

```bat
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Ejecutar en macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Crear una aplicación instalable

Los ejecutables deben construirse dentro de cada sistema operativo. Un ejecutable creado en Ubuntu no se convierte automáticamente en una aplicación de Windows o macOS.

Ubuntu/Linux:

```bash
./build_scripts/build_linux.sh
```

Windows:

```bat
build_scripts\build_windows.bat
```

macOS:

```bash
./build_scripts/build_macos.sh
```

PyInstaller dejará el resultado dentro de `dist/`.

## Logo

La aplicación intenta cargar primero:

```text
assets/paltabyte.png
```

Puedes reemplazar ese archivo por tu logo original manteniendo exactamente el mismo nombre. Si no existe, la aplicación usa `assets/paltaplanner.svg` como respaldo.

## Datos

La base de datos se crea automáticamente:

- Linux: `~/.local/share/paltaplanner/paltaplanner.db`
- Windows: `%LOCALAPPDATA%\PaltaPlanner\paltaplanner.db`
- macOS: `~/Library/Application Support/PaltaPlanner/paltaplanner.db`

Para hacer una copia de seguridad basta con cerrar la aplicación y copiar ese archivo.

## Pruebas

```bash
pip install pytest
pytest -q
```

La explicación detallada está en [`CODIGO_EXPLICADO.md`](CODIGO_EXPLICADO.md).
