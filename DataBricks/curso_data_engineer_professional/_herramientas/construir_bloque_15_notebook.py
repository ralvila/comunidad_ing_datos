"""Construye el notebook de teoría del Bloque 15 · Monitoreo de jobs y pipelines y alertas."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B15
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 15
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Saber **dónde mirar** la salud de jobs y pipelines: interfaz, API REST, CLI, SDK y tablas de sistema.",
    "Recorrer el historial de ejecuciones con la **Jobs API** (paginación, `runs/get`, `runs/get-output`).",
    "Leer los eventos de un pipeline con la **Pipelines API**.",
    "Diseñar **alertas de Databricks SQL**: valor, condición, estados, resultado vacío y notificaciones.",
    "Elegir entre **anomaly detection** y **data profiling** para vigilar la calidad de las tablas.",
], [
    "Preparación del entorno",
    "Dónde mirar",
    "Jobs API: el historial de ejecuciones",
    "Investigar una ejecución fallida",
    "Pipelines API: eventos de un pipeline",
    "Alertas de Databricks SQL",
    "Notificaciones y destinos",
    "Monitoreo de calidad: anomaly detection y data profiling",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b15", PREP_B15, """
La preparación genera un mes de ejecuciones de dos jobs **con la misma forma que devuelve la Jobs API 2.2**
(`ventas_diarias`, diario, con dos fallos y un día lento; `ingesta_6h`, cada 6 horas, con algunos *timeouts*) y los
eventos de un pipeline. `api_get(ruta, **params)` responde como la API REST, paginación incluida. En Databricks,
`USAR_API_REAL = True` hace que consulte tu workspace.

`Alerta(...)` evalúa una consulta como una alerta de Databricks SQL y `perfilar(...)` calcula métricas de perfil y
deriva como *data profiling*, sobre la tabla `pedidos` (10 días, con un día con correos nulos y otro con montos
disparados).
""")

# 2
nb.md(f"""
## 2. Dónde mirar

| Herramienta | Para qué |
|---|---|
| **Página del job** (Jobs & Pipelines) | Lista de ejecuciones, **vista de matriz** (estado de cada tarea en cada ejecución), duración, *timeline* de tareas, *streaming backlog* |
| **Página del pipeline** | Grafo, estado de cada flujo, métricas de calidad, event log |
| **API REST** (Jobs 2.2, Pipelines 2.0) | Automatizar: scripts de guardia, integraciones, informes |
| **CLI** | `databricks jobs list-runs`, `get-run`, `get-run-output`, `databricks pipelines list-updates`, `list-pipeline-events` |
| **SDK de Python** | `WorkspaceClient().jobs.list_runs(...)` (pagina solo), `pipelines.list_pipeline_events(...)` |
| **Tablas de sistema** (Bloque 16) | `system.lakeflow.job_run_timeline`, `job_task_run_timeline`, `pipeline_update_timeline`: toda la cuenta en SQL |
| **Alertas SQL** | Avisar cuando una consulta cumple una condición |

> 🎯 Para **un** job, la interfaz. Para **muchos** jobs o para automatizar, tablas de sistema o API/SDK{sup(1)}.
""" + refs([(1, "Monitoring and observability for Lakeflow Jobs", DBX + "jobs/monitor")]))
casos(nb, N, "herramienta")

# 3
nb.md(f"""
## 3. Jobs API: el historial de ejecuciones

`GET /api/2.2/jobs/runs/list` devuelve las ejecuciones **más recientes primero**, en **páginas** de hasta 25:
`has_more` y `next_page_token` dicen si hay más{sup(2)}. Parámetros útiles: `job_id`, `limit`, `page_token`,
`start_time_from`/`start_time_to` (ms), `completed_only`, `expand_tasks`.
""" + refs([(2, "Jobs API: List job runs", "https://docs.databricks.com/api/workspace/jobs/listruns")]))
nb.code('''
primera = api_get("/api/2.2/jobs/runs/list", job_id=102, limit=25)
print("Ejecuciones en la primera página:", len(primera["runs"]), "| ¿hay más?", primera["has_more"])
print(json.dumps({k: v for k, v in primera["runs"][0].items()}, indent=2)[:700])
''')
nb.md("Recorremos **todas** las páginas y convertimos el historial en un DataFrame:")
nb.code('''
def todas_las_ejecuciones(**params):
    ejecuciones, token = [], None
    while True:
        r = api_get("/api/2.2/jobs/runs/list", limit=25, page_token=token, **params)
        ejecuciones += r.get("runs", [])
        if not r.get("has_more"):
            return ejecuciones
        token = r["next_page_token"]

filas = [(r["job_id"], r["run_name"], r["run_id"], r["state"]["result_state"], r["trigger"],
          datetime.fromtimestamp(r["start_time"] / 1000, tz=timezone.utc), r["run_duration"] / 1000)
         for r in todas_las_ejecuciones()]
runs = spark.createDataFrame(filas, "job_id INT, job STRING, run_id BIGINT, resultado STRING, disparador STRING, "
                                    "inicio TIMESTAMP, duracion_s DOUBLE")
print("Ejecuciones:", runs.count())
(runs.groupBy("job").agg(F.count("*").alias("ejecuciones"),
                         F.round(F.avg((F.col("resultado") == "SUCCESS").cast("int")) * 100, 1).alias("exito_pct"),
                         F.percentile_approx("duracion_s", 0.5).alias("p50_s"),
                         F.percentile_approx("duracion_s", 0.95).alias("p95_s"))
 .orderBy("job").show())
''')
nb.md("""
En Databricks, el SDK pagina solo y devuelve objetos tipados:

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
for run in w.jobs.list_runs(job_id=123, expand_tasks=True, completed_only=True):
    print(run.run_id, run.state.result_state, run.run_duration)
```
""")
nb.code('''
# Solo en Databricks: las últimas 5 ejecuciones de jobs de tu workspace (solo lectura)
if EN_DATABRICKS:
    from databricks.sdk import WorkspaceClient
    for i, run in enumerate(WorkspaceClient().jobs.list_runs(limit=5)):
        print(run.run_id, run.run_name, run.state.result_state if run.state else None)
        if i == 4:
            break
else:
    print("En local usamos el historial del curso.")
''')

# 4
nb.md(f"""
## 4. Investigar una ejecución fallida

1. `runs/get?run_id=...` → estado de cada **tarea** y su `run_id` propio.
2. `runs/get-output?run_id=<run_id de la tarea>` → `error`, `error_trace`, salida del notebook
   (`dbutils.notebook.exit`). En un job con varias tareas hay que pedir la salida **de cada tarea**{sup(3)}.
3. Con la causa, se corrige y se **repara** la ejecución (Bloque 14).
""" + refs([(3, "Jobs API: Get the output for a single run", "https://docs.databricks.com/api/workspace/jobs/getrunoutput")]))
nb.code('''
fallida = runs.filter("job = 'ventas_diarias' AND resultado = 'FAILED'").orderBy("inicio").first()
detalle = api_get("/api/2.2/jobs/runs/get", run_id=fallida.run_id)
for t in detalle["tasks"]:
    print(f"{t['task_key']:12s} {t['state']['result_state']:16s} intentos={t['attempt_number'] + 1} run_id={t['run_id']}")
try:
    api_get("/api/2.2/jobs/runs/get-output", run_id=fallida.run_id)
except ValueError as e:
    print("\\n❌", e)
tarea = next(t for t in detalle["tasks"] if t["state"]["result_state"] == "FAILED")
print("\\nError de", tarea["task_key"], "→", api_get("/api/2.2/jobs/runs/get-output", run_id=tarea["run_id"])["error"])
''')
nb.md("""
La causa es una columna renombrada (`monto_total`), no un fallo transitorio: los reintentos no habrían servido. Con
la CLI sería `databricks jobs get-run <run_id>` y `databricks jobs get-run-output <task_run_id>`.
""")

# 5
nb.md("""
## 5. Pipelines API: eventos de un pipeline

| Endpoint | Para qué |
|---|---|
| `GET /api/2.0/pipelines/{id}` | Estado y última actualización |
| `GET /api/2.0/pipelines/{id}/updates` | Historial de actualizaciones |
| `GET /api/2.0/pipelines/{id}/events` | Event log (filtro `level='ERROR'`, paginado) |
| `POST /api/2.0/pipelines/{id}/updates` | Lanzar una actualización (`full_refresh`, `refresh_selection`) |

El event log completo (con métricas de calidad) se consulta mejor en SQL con `event_log()` (Bloque 11).
""")
nb.code('''
eventos = spark.createDataFrame(api_get("/api/2.0/pipelines/abc-123/events")["events"])
eventos.filter("level IN ('WARN', 'ERROR')").select("timestamp", "level", "message").show(truncate=False)
''')

# 6
nb.md(f"""
## 6. Alertas de Databricks SQL

Una alerta ejecuta **su propia consulta** en un SQL warehouse con un horario (cron Quartz), calcula un **valor** (la
primera fila de una columna o una agregación como suma o media), lo compara con un **umbral** y pasa a uno de tres
estados{sup(4)}:

| Estado | Significa |
|---|---|
| `OK` | La condición no se cumple |
| `TRIGGERED` | La condición se cumple: se notifica |
| `ERROR` | La consulta falló |

* **Resultado vacío**: se elige qué estado devolver si la consulta no trae filas.
* Se notifica **al cambiar** a TRIGGERED; opcionalmente se **renotifica** con una frecuencia y se avisa **al volver a
  OK**. Plantillas de mensaje personalizables.
* Destinos: usuarios o **destinos de notificación** del workspace (correo, Slack, Teams, PagerDuty, webhook).
* Una **tarea SQL alert** dentro de un job permite ramificar el job según la alerta.

Alerta: «la duración del job diario supera los 1 500 s», evaluada día a día:
""" + refs([(4, "Databricks SQL alerts", DBX + "sql/user/alerts/")]))
nb.code('''
runs.createOrReplaceTempView("ejecuciones_b15")
alerta = Alerta("job_diario_lento",
                "SELECT duracion_s FROM ejecuciones_b15 WHERE job = 'ventas_diarias' AND to_date(inicio) = '{dia}'",
                columna="duracion_s", operador=">", umbral=1500, notificar_al_volver=True)
for d in range(17, 23):
    print(f"2026-06-{d:02d}", alerta.evaluar(dia=f"2026-06-{d:02d}"))
print("Notificaciones:", [(p["dia"], e) for p, e, _ in alerta.notificaciones])
''')
nb.md("""
Solo hubo **dos** notificaciones: al dispararse (día 20) y al volver a OK (día 21). Ahora una alerta sobre la **tasa de
fallos** con una agregación, y el caso de resultado vacío:
""")
nb.code('''
tasa = Alerta("tasa_fallos_6h",
              "SELECT CAST(resultado <> 'SUCCESS' AS INT) AS fallo FROM ejecuciones_b15 "
              "WHERE job = 'ingesta_6h' AND to_date(inicio) = '{dia}'",
              columna="fallo", agregacion="avg", operador=">", umbral=0.2)
print("Día con un timeout:", tasa.evaluar(dia="2026-06-02"))
print("Día normal:", tasa.evaluar(dia="2026-06-03"))
print("Día sin ejecuciones (vacío → OK):", tasa.evaluar(dia="2026-08-01"))
tasa.estado_vacio = "TRIGGERED"
print("Día sin ejecuciones (vacío → TRIGGERED):", tasa.evaluar(dia="2026-08-01"))
''')
casos(nb, N, "alertas")

# 7
nb.md("""
## 7. Notificaciones y destinos

| Dónde | Qué avisa |
|---|---|
| Job: `email_notifications` / `webhook_notifications` | Inicio, éxito, fallo, umbral de duración, *backlog* de streaming |
| Job: `health.rules` | `RUN_DURATION_SECONDS` y métricas de *backlog* (`STREAMING_BACKLOG_BYTES`, `_RECORDS`, `_SECONDS`, `_FILES`) |
| Pipeline: notificaciones | Fallo de la actualización o de un flujo |
| Alertas SQL | Cualquier condición sobre una consulta (calidad, costo, salud del warehouse, seguridad) |

Los **destinos de notificación** los crea un administrador del workspace y se reutilizan en jobs, pipelines y alertas,
sin poner URLs de webhook ni tokens en cada definición.
""")

# 8
nb.md(f"""
## 8. Monitoreo de calidad: anomaly detection y data profiling

**Data quality monitoring** de Unity Catalog tiene dos piezas{sup(5)}:

| | Anomaly detection | Data profiling (antes Lakehouse Monitoring) |
|---|---|---|
| Alcance | Esquema o catálogo (todas sus tablas) | Una tabla |
| Qué vigila | **Frescura** (¿llegó el commit esperado?) y **completitud** (¿filas en 24 h dentro del rango previsto?) | Nulos, ceros, distribuciones, **deriva** entre ventanas, cortes por segmento, modelos |
| Configuración | Un clic; aprende el patrón de cada tabla | Perfil `Snapshot`, `TimeSeries` (columna de tiempo y granularidad) o `Inference` |
| Resultado | Estado de cada tabla y tabla de sistema de resultados | Tablas de **métricas de perfil** y de **deriva** y un tablero; alertas SQL encima |

Ambos corren en serverless y se facturan como `DATA_QUALITY_MONITORING`.

Perfilamos `pedidos` por día como un perfil TimeSeries:
""" + refs([(5, "Data quality monitoring", DBX + "data-quality-monitoring")]))
nb.code('''
perfilar(T["pedidos"], "fecha", ["email", "monto"])
spark.table(T["perfil_metricas"]).filter("columna = 'email'").orderBy("ventana").show()
(spark.table(T["perfil_deriva"]).filter("abs(delta_frac_nulos) > 0.05 OR abs(delta_media) > 100")
 .select("columna", "ventana", F.round("delta_frac_nulos", 3).alias("d_nulos"), F.round("delta_media", 1).alias("d_media"))
 .orderBy("columna", "ventana").show())
''')
nb.md("""
La tabla de deriva marca el 7 de junio (un tercio de los correos llega nulo; el 8 se recupera) y el 4 de junio (la
media de `monto` salta de unos 45 a más de 900; el 5 vuelve). En Databricks pondrías una alerta SQL sobre la tabla de deriva real para recibir el aviso.
""")
casos(nb, N, "calidad")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Vista de matriz para un job; tablas de sistema o API/SDK para muchos.
* Recorrer todas las páginas de la API (o usar el SDK).
* `runs/get-output` por tarea para leer el error real antes de reintentar.
* Alertas con estado para resultado vacío elegido a conciencia y aviso al volver a OK.
* Anomaly detection por esquema para frescura y completitud; data profiling para tablas críticas.

**❌ Malas prácticas**

* Revisar a mano la interfaz cada mañana.
* Leer solo la primera página de `runs/list`.
* Renotificar cada evaluación hasta saturar al equipo.
* Usar el monitoreo como sustituto de expectations o restricciones.

**🎯 Tips para el examen**

* `runs/list` pagina (`has_more`, `next_page_token`); `runs/get` da tareas; `runs/get-output` da el error (por tarea).
* CLI: `databricks jobs list-runs / get-run / get-run-output`; SDK: `w.jobs.list_runs()`.
* Alertas: valor (primera fila o agregación), operador, umbral; estados OK, TRIGGERED, ERROR; resultado vacío.
* Health rules: `RUN_DURATION_SECONDS` y `STREAMING_BACKLOG_*`.
* Anomaly detection: frescura y completitud por esquema. Data profiling: Snapshot, TimeSeries, Inference; métricas y deriva.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Ejecuciones por resultado", """
Cuenta las ejecuciones de cada job por resultado.
""", """
`groupBy` + `pivot` sobre el DataFrame construido desde la API.
""", '''
runs.groupBy("job").pivot("resultado").count().na.fill(0).orderBy("job").show()
''')
resuelto(nb, "🟡", 2, "Solo las ejecuciones manuales", """
¿Cuántas ejecuciones de `ingesta_6h` fueron disparadas a mano (`ONE_TIME`) y cuál fue su duración media?
""", """
El campo `trigger` distingue `PERIODIC` (horario), `ONE_TIME` (manual o API), `RETRY`, `FILE_ARRIVAL`, etc.
""", '''
(runs.filter("job = 'ingesta_6h' AND disparador = 'ONE_TIME'")
 .agg(F.count("*").alias("manuales"), F.round(F.avg("duracion_s"), 1).alias("media_s")).show())
''')
resuelto(nb, "🔴", 3, "Racha de fallos", """
Encuentra la racha más larga de ejecuciones **seguidas** fallidas del job diario.
""", """
Truco de *gaps and islands*: la diferencia entre el número de fila global y el número de fila dentro del grupo
(fallo/éxito) es constante dentro de cada racha.
""", '''
from pyspark.sql.window import Window
d = runs.filter("job = 'ventas_diarias'").withColumn("fallo", F.col("resultado") != "SUCCESS")
w_todo = Window.orderBy("inicio")
w_grupo = Window.partitionBy("fallo").orderBy("inicio")
islas = d.withColumn("isla", F.row_number().over(w_todo) - F.row_number().over(w_grupo))
islas.filter("fallo").groupBy("isla").agg(F.count("*").alias("seguidas"), F.min("inicio").alias("desde")) \\
     .orderBy(F.desc("seguidas")).show(1)
''')
resuelto(nb, "🟣", 4, "Alerta con renotificación", """
Repite la alerta de duración con un umbral de 650 s y renotificación activada, del día 1 al 30, y compara cuántas
notificaciones recibe el equipo con y sin renotificación.
""", """
Con renotificación, cada evaluación disparada notifica; sin ella, solo los cambios de estado. Por eso la frecuencia
de renotificación se usa con moderación.
""", '''
sql = "SELECT duracion_s FROM ejecuciones_b15 WHERE job = 'ventas_diarias' AND to_date(inicio) = '{dia}'"
for renotificar in (False, True):
    a = Alerta("lento", sql, columna="duracion_s", operador=">", umbral=650, renotificar=renotificar)
    for d in range(1, 31):
        a.evaluar(dia=f"2026-06-{d:02d}")
    print(f"renotificar={renotificar}: {len(a.notificaciones)} notificaciones")
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Un job: interfaz y vista de matriz. Muchos: tablas de sistema o API/SDK/CLI.",
    "`runs/list` pagina; `runs/get` da las tareas; `runs/get-output` (por tarea) da el error.",
    "Pipelines API para actualizaciones y eventos; el detalle de calidad, en `event_log()`.",
    "Alertas SQL: valor, operador, umbral, estados OK/TRIGGERED/ERROR, resultado vacío y notificaciones.",
    "Anomaly detection (frescura, completitud por esquema) y data profiling (perfil y deriva por tabla).",
])
nb.guardar(notebook_teoria(N))
