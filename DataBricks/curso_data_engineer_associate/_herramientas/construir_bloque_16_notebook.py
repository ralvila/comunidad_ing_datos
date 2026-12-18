"""Construye el notebook de teoría del Bloque 16 · Lakeflow Jobs I."""
from pathlib import Path

from codigo_bloques import PREP_JOBS
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_lakeflow_jobs" / "B16_teoria_lakeflow_jobs.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 16 · Lakeflow Jobs I: tareas, dependencias, programación y disparadores

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 2 y 13)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué es un **Lakeflow Job**: tareas, dependencias (DAG), ejecuciones y cómputo.
2. Conocer los **tipos de tarea** y cuándo usar cada uno.
3. Definir un job como **JSON** (API y bundles) y crearlo desde la interfaz.
4. Programarlo por **tiempo** (cron de Quartz) o por **datos** (llegada de archivos, actualización de tablas) y
   saber cuándo conviene cada uno.
5. Leer el resultado de una ejecución y calcular qué tareas corren en paralelo y cuánto dura el job.

## 🧭 Relación con el examen

* Sección **4 · Lakeflow Jobs (16 %)**: tipos de tarea y DAG (4.2), programación y disparadores (4.3), ejecución
  por tiempo o por datos (4.4). El control de flujo y los reintentos (4.1) están en el Bloque 17.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

> ℹ️ Antes se llamaban **Databricks Workflows** (y antes, simplemente *Jobs*).

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es un Lakeflow Job?
3. Tipos de tarea
4. Un job como JSON
5. El grafo de tareas (DAG)
6. Crear y ejecutar el job
7. Cómputo para jobs
8. Programación por tiempo: cron de Quartz
9. Disparadores por datos y continuos
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación define:

* `CODIGO_TAREAS`: el código de cada tarea del flujo (bronce, plata, oro y validación). En Databricks se sube como
  notebooks; en local se ejecuta aquí mismo.
* `orden_topologico(spec)`, `simular(spec, duraciones, fallos)` (con `ver_simulacion()` para verlo como tabla) y `ejecutar_local(spec, parametros)`: para estudiar
  un job sin ejecutarlo o ejecutándolo en local.
* `crear_job(spec)`, `ejecutar_job(job_id, parametros)` y `borrar_job()`: crean y ejecutan un job **real** en
  Databricks con la API de Jobs (lo mismo que harías en la interfaz).
""")
nb.code('PREFIJO = "b16"')
nb.code(PREP_JOBS)

# 2
nb.md(f"""
## 2. ¿Qué es un Lakeflow Job?

Un **job** es la forma de ejecutar código en producción en Databricks: agrupa **tareas**, las ordena con
**dependencias**, decide **cuándo** se ejecutan y con qué **cómputo**, y guarda el historial{sup(1)}.

| Concepto | Qué es |
|---|---|
| **Job** | La definición: tareas, dependencias, parámetros, disparador, notificaciones, permisos |
| **Tarea** (*task*) | Una unidad de trabajo: un notebook, un script, una consulta SQL, un pipeline... |
| **Dependencia** | "Esta tarea empieza cuando acaben aquellas": forma un **DAG** (grafo dirigido sin ciclos) |
| **Ejecución** (*run*) | Una ejecución concreta del job, con una **ejecución de tarea** por cada tarea |
| **Disparador** (*trigger*) | Qué inicia una ejecución: horario, llegada de archivos, cambio de tablas, continuo o manual |

Un job puede tener hasta **1.000 tareas**. En la interfaz: barra lateral → **Jobs & Pipelines**.
""" + refs([(1, "Lakeflow Jobs", DBX + "jobs/")]))

# 3
nb.md(f"""
## 3. Tipos de tarea

| Tipo | Ejecuta | Úsalo para |
|---|---|---|
| **Notebook** | Un notebook (del workspace o de Git) | Lo más común: transformaciones en Python o SQL |
| **Python script** | Un archivo `.py` | Código como módulo, sin celdas |
| **Python wheel** | Un paquete `.whl` | Código empaquetado y versionado |
| **SQL** | Una consulta, un archivo `.sql`, un dashboard o una alerta en un **SQL warehouse** | Transformaciones y refrescos en SQL |
| **Pipeline** | Una actualización de un **pipeline declarativo** (Bloque 14) | Orquestar pipelines con otras tareas |
| **dbt** | Un proyecto dbt | Equipos que ya usan dbt |
| **Run Job** | **Otro job** | Reutilizar jobs y modularizar |
| **If/else condition** | Una comparación | Ramificar el flujo (Bloque 17) |
| **For each** | Otra tarea una vez por elemento de una lista | Repetir con distintos valores (Bloque 17) |
| JAR, Spark Submit | Código Java/Scala | Casos especiales (no en serverless) |

También hay tareas para refrescar **dashboards** y modelos de **Power BI**{sup(2)}.
""" + refs([(2, "Task types", DBX + "jobs/configure-task")]))

# 4
nb.md(f"""
## 4. Un job como JSON

Todo lo que configuras en la interfaz es, por dentro, un **JSON** de la API de Jobs (versión 2.2){sup(3)}. Lo
verás también en los **bundles** (Bloque 19, en YAML) y en el botón **View as code** de la interfaz. Este es nuestro
job:
""" + refs([(3, "Jobs API: create", "https://docs.databricks.com/api/workspace/jobs/create")]))
nb.code('''
SPEC = {
    "name": NOMBRE_JOB,
    "tasks": [
        {"task_key": "bronce_pedidos", "notebook_task": {"notebook_path": "bronce_pedidos"}},
        {"task_key": "clientes_plata", "notebook_task": {"notebook_path": "clientes_plata"}},
        {"task_key": "pedidos_plata", "notebook_task": {"notebook_path": "pedidos_plata"},
         "depends_on": [{"task_key": "bronce_pedidos"}]},
        {"task_key": "oro_ventas", "notebook_task": {"notebook_path": "oro_ventas"},
         "depends_on": [{"task_key": "pedidos_plata"}, {"task_key": "clientes_plata"}]},
        {"task_key": "validar", "notebook_task": {"notebook_path": "validar"},
         "depends_on": [{"task_key": "oro_ventas"}]},
    ],
    "parameters": [{"name": k, "default": v} for k, v in PARAMETROS.items()],
    "schedule": {"quartz_cron_expression": "0 30 6 * * ?", "timezone_id": "America/Bogota",
                 "pause_status": "PAUSED"},
    "max_concurrent_runs": 1,
    "tags": {"curso": "data-engineer-associate"},
}
print(json.dumps(SPEC, indent=2)[:900], "...")
''')
nb.md("""
* `task_key`: nombre único de la tarea dentro del job. `depends_on`: las tareas de las que depende.
* `parameters`: **parámetros del job**; llegan a cada notebook como *widgets* (`dbutils.widgets.get("prefijo")`).
* `schedule`: programación con cron de Quartz; la dejamos **en pausa** para que no se ejecute sola.
* `max_concurrent_runs`: cuántas ejecuciones del mismo job pueden convivir (1 evita que dos ejecuciones escriban
  a la vez en las mismas tablas).
* No hay sección de cómputo: en Free Edition las tareas usan **cómputo serverless** automáticamente.
""")

# 5
nb.md("""
## 5. El grafo de tareas (DAG)

Las dependencias forman un grafo. Las tareas sin dependencias pendientes se ejecutan **en paralelo**. Calculamos los
"niveles" del grafo: todas las tareas de un nivel pueden correr a la vez.
""")
nb.code('''
for i, nivel in enumerate(orden_topologico(SPEC), 1):
    print(f"Nivel {i}: {nivel}")
''')
nb.md("""
`bronce_pedidos` y `clientes_plata` no dependen de nada: empiezan a la vez. `oro_ventas` espera a **las dos** ramas.

Con una duración estimada por tarea (en minutos) podemos simular cuándo empieza y acaba cada una. La duración del job
es la del **camino crítico**: la cadena de dependencias más larga.
""")
nb.code('''
DURACIONES = {"bronce_pedidos": 4, "clientes_plata": 2, "pedidos_plata": 6, "oro_ventas": 3, "validar": 1}
display(ver_simulacion(simular(SPEC, DURACIONES)))
print("Duración total:", max(r["fin"] for r in simular(SPEC, DURACIONES)), "min")
''')
nb.md("""
Camino crítico: `bronce_pedidos` (4) → `pedidos_plata` (6) → `oro_ventas` (3) → `validar` (1) = 14 minutos. Acelerar
`clientes_plata` no cambia nada; acelerar `pedidos_plata` sí.

Si una tarea **falla**, por defecto las que dependen de ella **no se ejecutan** (estado *upstream failed*):
""")
nb.code('''
display(ver_simulacion(simular(SPEC, DURACIONES, fallos={"pedidos_plata": 1})))
''')

# 6
nb.md(f"""
## 6. Crear y ejecutar el job

### 6.1 Con la interfaz

1. **Jobs & Pipelines → Create → Job**. Ponle nombre.
2. Primera tarea: nombre (`bronce_pedidos`), **tipo** *Notebook*, **ruta** del notebook y cómputo (*Serverless*).
3. **+ Add task** para cada tarea; en **Depends on** elige sus dependencias. El grafo se dibuja solo.
4. En el panel derecho: **Job parameters**, **Schedules & Triggers**, **Job notifications**, **Permissions**.
5. **Run now** lanza una ejecución. En **Runs** verás el historial y el grafo de cada ejecución{sup(4)}.

### 6.2 Desde este notebook

En Databricks, `crear_job(SPEC)` sube el código de cada tarea como notebook y llama a la API
(`POST /api/2.2/jobs/create`); `ejecutar_job` llama a `run-now` y espera. En local, `ejecutar_local` ejecuta el mismo
código de las tareas en orden.
""" + refs([(4, "Create and run jobs", DBX + "jobs/configure-job")]))
nb.code('''
if EN_DATABRICKS:
    JOB_ID = crear_job(SPEC)
    print("Job creado:", JOB_ID)
    estados = ejecutar_job(JOB_ID)
else:
    estados = ejecutar_local(SPEC, PARAMETROS)
print(estados)
display(spark.table(tabla(f"{PREFIJO}_oro_ventas")).orderBy("segmento", "canal"))
''')
nb.md("""
Ahora forzamos un fallo en `validar` con el parámetro `forzar_fallo = si`. Los parámetros del job se pueden cambiar
**en cada ejecución** (*Run now with different parameters*) sin tocar la definición.
""")
nb.code('''
parametros = {**PARAMETROS, "forzar_fallo": "si"}
print(ejecutar_job(JOB_ID, {"forzar_fallo": "si"}) if EN_DATABRICKS else ejecutar_local(SPEC, parametros))
''')
nb.md("""
En la interfaz, la ejecución fallida aparece en rojo y puedes abrir la tarea para ver su salida y el error. Desde ahí
se puede **reparar** la ejecución (*Repair run*): volver a ejecutar solo las tareas fallidas y las que dependen de
ellas (Bloque 17).
""")

# 7
nb.md(f"""
## 7. Cómputo para jobs

| Opción | Cómo funciona | Cuándo |
|---|---|---|
| **Serverless** | Databricks pone y escala el cómputo; arranque en segundos | Opción recomendada (y la única en Free Edition) |
| **Job cluster** | Clúster clásico que se crea para la ejecución y se destruye al acabar | Necesitas configurar el clúster (librerías, JAR, GPU) |
| **All-purpose cluster** | Un clúster interactivo existente | Solo para pruebas: más caro y compartido |
| **SQL warehouse** | Para tareas SQL | Consultas, dashboards, alertas |

* Varias tareas pueden **compartir** un job cluster (`job_cluster_key`) para no pagar varios arranques.
* En serverless, las dependencias de Python se declaran en el **entorno** de la tarea (`environments`).
* Los jobs serverless pueden usar el modo **estándar** (más barato, arranque algo más lento) o **optimizado para
  rendimiento**{sup(5)}.
* En Free Edition hay límites: por ejemplo, un máximo de **5 tareas en ejecución a la vez** por cuenta.
""" + refs([(5, "Serverless compute for jobs", DBX + "jobs/run-serverless-jobs")]))

# 8
nb.md(f"""
## 8. Programación por tiempo: cron de Quartz

Un **schedule** ejecuta el job a horas fijas. Se escribe con la sintaxis **cron de Quartz**, que tiene **segundos**
y un `?` obligatorio en el día del mes o de la semana{sup(6)}:

```
segundos  minutos  horas  día-del-mes  mes  día-de-la-semana  [año]
   0        30       6         ?         *       MON-FRI
```

| Expresión | Significado |
|---|---|
| `0 30 6 * * ?` | Todos los días a las 6:30 |
| `0 0 6 ? * MON-FRI` | De lunes a viernes a las 6:00 |
| `0 0 */4 * * ?` | Cada 4 horas (0:00, 4:00, 8:00...) |
| `0 15 2 1 * ?` | El día 1 de cada mes a las 2:15 |
| `0 0 22 ? * SUN` | Los domingos a las 22:00 |

* Siempre con **zona horaria** (`timezone_id`, por ejemplo `America/Bogota`).
* En la interfaz hay un modo simple (*every day at...*) y otro avanzado (cron). También hay programación
  **periódica** (*every N hours*).
* `pause_status: PAUSED` desactiva la programación sin borrarla.
* Si una ejecución sigue en curso cuando toca la siguiente y `max_concurrent_runs = 1`, la nueva se **omite** (o se
  encola si activas la cola).
""" + refs([(6, "Schedules and triggers", DBX + "jobs/triggers")]))
nb.code('''
for cron in ["0 30 6 * * ?", "0 0 6 ? * MON-FRI", "0 0 */4 * * ?"]:
    campos = dict(zip(["segundos", "minutos", "horas", "día_mes", "mes", "día_semana"], cron.split()))
    print(cron.ljust(20), campos)
''')

# 9
nb.md(f"""
## 9. Disparadores por datos y continuos

Programar por tiempo es simple, pero ejecuta el job **aunque no haya datos nuevos** (y si los datos llegan tarde, el
job ya pasó). Los disparadores **por datos** lo ejecutan **cuando llegan los datos**{sup(7)}:

| Disparador | Se ejecuta cuando | JSON (`trigger`) |
|---|---|---|
| **Llegada de archivos** (*file arrival*) | Llegan archivos nuevos a un **volumen** o ubicación externa de Unity Catalog | `{{"file_arrival": {{"url": "/Volumes/..."}}}}` |
| **Actualización de tablas** (*table update*) | Se actualizan **una o todas** las tablas vigiladas (hasta 25) | `{{"table_update": {{"table_names": [...], "condition": "ANY_UPDATED"}}}}` |
| **Continuo** | Siempre: cuando acaba una ejecución empieza otra | `"continuous": {{"pause_status": "UNPAUSED"}}` |
| **Manual / API** | Alguien pulsa *Run now* o llama a `run-now` | (sin disparador) |

Opciones útiles de los disparadores por datos: **tiempo mínimo entre disparos** (`min_time_between_triggers_seconds`)
y **espera tras el último cambio** (`wait_after_last_change_seconds`), para agrupar varios archivos en una sola
ejecución.

¿Tiempo o datos?

* **Por tiempo**: informes con hora fija ("a las 7:00 el dashboard debe estar listo"), fuentes sin eventos.
* **Por datos**: llegada irregular de archivos, encadenar procesos de equipos distintos (el job de ventas se
  ejecuta cuando el equipo de clientes actualiza su tabla), menor latencia sin ejecuciones vacías.
* **Continuo**: latencia mínima con un proceso siempre activo (por ejemplo, un stream con `availableNow` en bucle).
""" + refs([(7, "Trigger jobs when new files arrive", DBX + "jobs/file-arrival-triggers")]))
nb.code('''
TRIGGER_ARCHIVOS = {"pause_status": "PAUSED",
                    "file_arrival": {"url": RUTA_LANDING + "/pedidos/", "min_time_between_triggers_seconds": 60,
                                     "wait_after_last_change_seconds": 60}}
TRIGGER_TABLAS = {"pause_status": "PAUSED",
                  "table_update": {"table_names": [f"{CATALOGO}.{ESQUEMA}.{PREFIJO}_pedidos_bronce"],
                                   "condition": "ANY_UPDATED", "wait_after_last_change_seconds": 120}}
spec_datos = {k: v for k, v in SPEC.items() if k != "schedule"} | {"trigger": TRIGGER_ARCHIVOS}
print(json.dumps(spec_datos["trigger"], indent=2))
''')
nb.md("> Un job tiene **un** disparador: o `schedule`, o `trigger` (archivos, tablas o periódico), o `continuous`.")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Una tarea por paso lógico (bronce, plata, oro, validar); paralelizar lo independiente.
* Cómputo serverless o job clusters para producción; nunca all-purpose.
* Parámetros del job en lugar de valores fijos en el código; `max_concurrent_runs = 1` si escribe en las mismas
  tablas.
* Disparadores por datos cuando los datos llegan de forma irregular.
* Definir los jobs como código (JSON o bundles) y versionarlos.

### ❌ Malas prácticas

* Un único notebook gigante que lo hace todo (no se puede reintentar ni paralelizar por partes).
* Programar cada 5 minutos "por si llegan datos" en vez de usar un disparador por llegada de archivos.
* Cron sin zona horaria o con el día de la semana y del mes a la vez (Quartz exige `?` en uno).

### 💡 Tips para el examen

* Tarea **Pipeline** = ejecutar un pipeline declarativo; **Run Job** = ejecutar otro job; **SQL** = en un warehouse.
* Cron de Quartz: 6 o 7 campos, empieza por **segundos**, `?` en día del mes o de la semana.
* File arrival = volumen o ubicación externa de UC; table update = tablas de UC (hasta 25), "any" o "all".
* Job cluster: se crea y destruye con la ejecución (más barato que all-purpose).
* Duración del job = camino crítico del DAG.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Añadir una tarea en paralelo

Añade a `SPEC` una tarea `informe` que dependa de `oro_ventas` y use el notebook `validar`. ¿En qué nivel queda?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Queda en el mismo nivel que `validar`: las dos solo dependen de `oro_ventas`, así que se ejecutan a la vez.
</details>""")
nb.code('''
spec2 = json.loads(json.dumps(SPEC))
spec2["tasks"].append({"task_key": "informe", "notebook_task": {"notebook_path": "validar"},
                       "depends_on": [{"task_key": "oro_ventas"}]})
print(orden_topologico(spec2))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Cron

Escribe la expresión Quartz para "lunes, miércoles y viernes a las 23:45" y un `schedule` en la zona de Madrid.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Segundos 0, minutos 45, hora 23, día del mes `?` (porque fijamos el día de la semana), cualquier mes `*`, días
`MON,WED,FRI`.
</details>""")
nb.code('''
schedule = {"quartz_cron_expression": "0 45 23 ? * MON,WED,FRI", "timezone_id": "Europe/Madrid",
            "pause_status": "UNPAUSED"}
print(schedule)
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · ¿Qué tarea acelerar?

Con `DURACIONES`, calcula cuánto bajaría la duración total si `clientes_plata` tardara 0 minutos y si
`pedidos_plata` tardara la mitad.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`clientes_plata` no está en el camino crítico: no mejora nada. `pedidos_plata` sí: baja 3 minutos. Optimiza siempre
el camino crítico.
</details>""")
nb.code('''
total = lambda d: max(r["fin"] for r in simular(SPEC, d))
print("Base:", total(DURACIONES))
print("clientes_plata = 0:", total({**DURACIONES, "clientes_plata": 0}))
print("pedidos_plata / 2:", total({**DURACIONES, "pedidos_plata": 3}))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Detectar un grafo inválido

Un compañero añadió una dependencia de `bronce_pedidos` hacia `validar` "para que valide antes". ¿Qué pasa?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Se crea un **ciclo** (bronce → plata → oro → validar → bronce): ya no es un DAG y el job no se puede guardar. Ni
la interfaz ni la API permiten ciclos.
</details>""")
nb.code('''
spec3 = json.loads(json.dumps(SPEC))
spec3["tasks"][0]["depends_on"] = [{"task_key": "validar"}]
try:
    orden_topologico(spec3)
except ValueError as e:
    print("❌", e)
''')

nb.md("Limpieza: borramos el job (en Databricks) y las tablas del bloque.")
nb.code('''
borrar_job()
for n in ["pedidos_bronce", "clientes_plata", "pedidos_plata", "oro_ventas"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_' + n)}")
print("🧹 Job y tablas del Bloque 16 eliminados")
''')

nb.md("""
## 12. Resumen

* Job = tareas + dependencias (DAG) + parámetros + disparador + cómputo; cada ejecución guarda su historial.
* Tipos de tarea: notebook, script, wheel, SQL, pipeline, dbt, run job, if/else, for each.
* Todo job es un JSON (API 2.2, bundles, *View as code*).
* Cómputo: serverless (recomendado), job cluster; nunca all-purpose en producción.
* Por tiempo: cron de Quartz con zona horaria. Por datos: llegada de archivos, actualización de tablas. Continuo.

**Siguiente:** `B16_guia_teorica.pdf` → `B16_ejercicios.ipynb` → `B16_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
