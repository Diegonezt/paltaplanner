# PaltaPlanner: explicación completa del código

## 1. Tecnología elegida

PaltaPlanner usa tres piezas principales:

1. **Python** contiene la lógica de la aplicación.
2. **PySide6** crea ventanas, botones, tablas, formularios, calendario y estilos nativos de escritorio.
3. **SQLite** guarda tareas, metas, movimientos financieros y experiencia en un solo archivo local.

No hay React, HTML, navegador ni servidor. La aplicación abre una ventana real del sistema operativo.

---

## 2. Estructura del proyecto

```text
paltaplanner/
├── app.py
├── build.py
├── requirements.txt
├── requirements-build.txt
├── run.sh
├── run.bat
├── assets/
│   ├── paltabyte.png
│   └── paltaplanner.svg
├── build_scripts/
│   ├── build_linux.sh
│   ├── build_windows.bat
│   └── build_macos.sh
├── paltaplanner/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── services/
│   │   ├── formatting.py
│   │   └── gamification.py
│   └── ui/
│       ├── constants.py
│       ├── dialogs.py
│       ├── main_window.py
│       ├── styles.py
│       ├── widgets.py
│       └── pages/
│           ├── dashboard.py
│           ├── tasks.py
│           ├── goals.py
│           └── finance.py
└── tests/
    └── test_core.py
```

La separación evita colocar miles de líneas en un único archivo. Cada módulo tiene una responsabilidad.

---

## 3. `app.py`: punto de entrada

Este es el primer archivo que se ejecuta.

```python
app = QApplication(sys.argv)
```

`QApplication` inicia el motor de interfaz de Qt. Solo debe existir una instancia.

```python
app.setApplicationName(APP_NAME)
app.setStyleSheet(APP_STYLESHEET)
```

Se configura el nombre y se aplica la hoja de estilos global.

```python
database = Database()
window = MainWindow(database)
window.show()
return app.exec()
```

El orden es:

1. Abrir o crear la base de datos.
2. Crear la ventana principal.
3. Mostrarla.
4. Entrar al ciclo de eventos de Qt.

El ciclo de eventos espera clics, escritura, cambios de fecha y otras interacciones.

---

## 4. `config.py`: nombre, rutas y logo

Aquí están los datos generales:

```python
APP_NAME = "PaltaPlanner"
APP_ID = "cl.paltaplanner.desktop"
APP_VERSION = "0.3.0"
```

La función `_default_data_dir()` elige una carpeta distinta según el sistema operativo. Esto es importante porque la carpeta del programa puede ser de solo lectura, mientras que la carpeta de datos del usuario sí permite guardar la base.

```python
def logo_path() -> Path:
    png = ASSETS_DIR / "paltabyte.png"
    return png if png.exists() else ASSETS_DIR / "paltaplanner.svg"
```

La aplicación busca tu PNG. Si falta, usa el SVG de respaldo. Para poner el logo original solo debes reemplazar `assets/paltabyte.png`.

---

## 5. `database.py`: almacenamiento permanente

La clase `Database` concentra toda la comunicación con SQLite.

### Conexiones seguras

```python
@contextmanager
def connection(self):
```

Cada operación abre una conexión, ejecuta su trabajo y la cierra. Si todo sale bien se hace `commit`; si ocurre un error se ejecuta `rollback`.

```python
connection.row_factory = sqlite3.Row
```

Esto permite leer columnas por nombre, por ejemplo `row["title"]`, en lugar de depender de posiciones numéricas.

```python
connection.execute("PRAGMA foreign_keys = ON")
```

Activa relaciones entre tablas. Una tarea puede apuntar a una meta mediante `goal_id`.

### Tablas

#### `profile`

Guarda el XP total:

```sql
CREATE TABLE profile (
    id INTEGER PRIMARY KEY,
    total_xp INTEGER NOT NULL DEFAULT 0
)
```

Solo se usa la fila con `id = 1`.

#### `goals`

Guarda metas de Semana, Mes o Año, junto con fechas y categoría.

#### `tasks`

Guarda:

- título y descripción;
- sección;
- fecha y hora;
- XP;
- estado completado;
- meta relacionada;
- fecha de creación y finalización.

```sql
FOREIGN KEY(goal_id) REFERENCES goals(id) ON DELETE SET NULL
```

Si se elimina una meta, sus tareas no desaparecen. Solo quedan sin meta asignada.

#### `transactions`

Guarda ingresos y gastos. El monto siempre se almacena positivo; el campo `kind` indica si suma o resta.

### Completar una tarea

```python
def set_task_completed(self, task_id, completed):
```

Al completar:

1. Cambia `completed` a 1.
2. Guarda `completed_at`.
3. Suma los puntos al perfil.

Al desmarcar:

1. Cambia `completed` a 0.
2. Borra `completed_at`.
3. Resta los mismos puntos.

Esto evita ganar XP repetidamente marcando y desmarcando sin control.

### Progreso de metas

`list_goals()` une metas y tareas mediante SQL:

```sql
LEFT JOIN tasks t ON t.goal_id = g.id
```

El porcentaje se calcula así:

```sql
100 × tareas completadas / tareas totales
```

Una meta sin tareas muestra 0%. Por eso no es necesario guardar manualmente el porcentaje: siempre se deriva del estado real.

### Resumen financiero

```python
income = SUM(ingresos)
expenses = SUM(gastos)
balance = income - expenses
```

El filtro mensual usa el prefijo `AAAA-MM` de la fecha.

---

## 6. `gamification.py`: niveles y barra de XP

La función:

```python
def xp_needed_for_level(level):
    return 100 + (level - 1) * 50
```

crea una dificultad creciente:

- Nivel 1 → 2: 100 XP.
- Nivel 2 → 3: 150 XP.
- Nivel 3 → 4: 200 XP.
- Nivel 4 → 5: 250 XP.

`calculate_level(total_xp)` descuenta los requisitos anteriores hasta encontrar el nivel actual. Devuelve:

- nivel;
- XP total;
- XP dentro del nivel;
- XP requerido;
- porcentaje de la barra.

La interfaz no conoce la fórmula. Solo recibe el resultado, lo que permite cambiar el sistema de niveles sin modificar las pantallas.

---

## 7. `formatting.py`: formato de dinero

La función `money()` convierte un número a un formato legible:

```text
1250000 → $1.250.000,00
```

También admite números negativos para mostrar los gastos con signo menos.

---

## 8. `styles.py`: apariencia

`APP_STYLESHEET` usa QSS, el sistema de estilos de Qt. Se parece a CSS, pero se aplica a componentes de escritorio.

Ejemplo:

```css
QPushButton#primaryButton {
    background: #49d77e;
    color: #05100a;
}
```

El símbolo `#primaryButton` funciona porque en Python se asigna:

```python
button.setObjectName("primaryButton")
```

Así se pueden tener botones normales, principales, peligrosos y de navegación.

---

## 9. `widgets.py`: componentes reutilizables

### `MetricCard`

Muestra una métrica del panel principal o finanzas:

- título;
- valor grande;
- explicación pequeña.

En vez de repetir el mismo diseño, se crea una clase y se reutiliza.

### `LevelCard`

Contiene:

- nivel actual;
- XP total;
- barra de progreso;
- XP actual y requerido.

`set_state()` actualiza todos los textos y la barra de una sola vez.

---

## 10. `dialogs.py`: formularios emergentes

### `TaskDialog`

Permite crear o editar una tarea. Recibe opcionalmente una tarea existente:

```python
task: dict | None = None
```

Si hay datos, rellena los controles. Si no, crea un formulario vacío.

`values()` devuelve un diccionario con los nombres exactos que necesita `Database.add_task()` o `Database.update_task()`.

La meta se guarda con `goal_id`. El texto visible puede cambiar, pero la relación usa el identificador numérico.

### `GoalDialog`

Valida que:

- exista un título;
- la fecha final no sea anterior a la inicial.

### `TransactionDialog`

Valida que el monto sea mayor que cero y que exista una categoría.

---

## 11. `main_window.py`: navegación

La ventana se divide en dos partes:

```text
[ barra lateral ] [ página actual ]
```

`QStackedWidget` contiene todas las páginas, pero muestra solo una.

```python
self.stack.setCurrentIndex(index)
```

Cada botón de la barra lateral corresponde a un índice:

0. Resumen.
1. Planificador.
2. Estudios.
3. Contenido.
4. Trabajo.
5. Proyectos.
6. Metas.
7. Finanzas.

Cuando una página emite `data_changed`, la ventana ejecuta `refresh_all()`. De este modo, completar una tarea actualiza inmediatamente:

- el dashboard;
- el XP;
- la meta relacionada;
- todas las listas de tareas.

---

## 12. `dashboard.py`: resumen general

El dashboard consulta:

- `today_summary()`;
- `list_goals()`;
- `finance_summary()`;
- `total_xp()`;
- `upcoming_tasks()`.

No guarda información propia. Cada vez que se refresca vuelve a leer la base, por lo que siempre representa el estado actual.

---

## 13. `tasks.py`: calendario y áreas

### `TaskTableController`

Contiene la lógica común de las tablas:

- configurar columnas;
- rellenar filas;
- encontrar la tarea seleccionada;
- marcar completada;
- editar;
- eliminar.

### `PlannerPage`

Incluye `QCalendarWidget`. El selector superior permite cambiar entre **Día**, **Semana** y **Mes**. La fecha marcada en el calendario funciona como referencia y `refresh()` calcula el rango correspondiente antes de consultar SQLite.

También puede filtrar por área.

### `TaskAreaPage`

La misma clase se reutiliza cuatro veces, cambiando la categoría:

```python
TaskAreaPage(db, "Estudios", "...")
TaskAreaPage(db, "Contenido", "...")
TaskAreaPage(db, "Trabajo", "...")
TaskAreaPage(db, "Proyecto personal", "...")
```

Esto evita copiar cuatro páginas casi idénticas.

---

## 14. `goals.py`: metas automáticas

La tabla muestra:

- nombre;
- periodo;
- área;
- fechas;
- tareas completadas/totales;
- barra de progreso.

Editar una meta no cambia sus tareas. Eliminarla conserva las tareas, porque la base usa `ON DELETE SET NULL`.

---

## 15. `finance.py`: ingresos y gastos

El selector superior determina el mes. Al cambiarlo:

1. se consulta el resumen;
2. se actualizan las tres tarjetas;
3. se carga la tabla del mes.

Los gastos se muestran como negativos visualmente, aunque en SQLite el monto se conserva positivo.

---

## 16. Señales de Qt

Las señales permiten comunicar componentes sin acoplarlos demasiado.

```python
data_changed = Signal()
```

Después de guardar algo:

```python
self.data_changed.emit()
```

La ventana principal escucha la señal:

```python
page.data_changed.connect(self.refresh_all)
```

Es el equivalente a anunciar: “los datos cambiaron; actualicen sus pantallas”.

---

## 17. Scripts de ejecución

### `run.sh`

En Linux/macOS:

1. entra a la carpeta del proyecto;
2. crea `.venv` si falta;
3. activa el entorno;
4. instala dependencias;
5. ejecuta `app.py`.

### `run.bat`

Hace lo mismo en Windows con la sintaxis de CMD.

---

## 18. Construcción con PyInstaller

`build.py` incluye el código y la carpeta `assets` en el paquete final.

```python
--windowed
```

impide que aparezca una terminal negra junto a la ventana.

```python
--add-data=assets...
```

incluye el logo dentro del ejecutable.

Cada sistema debe construir su propio paquete porque Windows, Linux y macOS usan formatos y bibliotecas distintas.

---

## 19. Pruebas

`tests/test_core.py` comprueba dos reglas importantes:

1. La progresión de niveles.
2. El flujo tarea → XP → porcentaje de meta.

Las pruebas usan una base temporal, por lo que no modifican tus datos reales.

---

## 20. Cómo agregar una nueva función

La regla recomendada es:

- datos nuevos: modificar `database.py`;
- reglas nuevas: agregar un archivo en `services/`;
- formulario nuevo: modificar `dialogs.py`;
- pantalla nueva: crear un archivo en `ui/pages/`;
- navegación nueva: registrar la página en `main_window.py`;
- apariencia: modificar `styles.py`.

Ejemplo: para añadir hábitos recurrentes se podría crear una tabla `habits`, una página `habits.py` y una función que genere registros diarios sin alterar el resto del sistema.
