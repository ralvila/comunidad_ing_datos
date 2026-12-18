"""Construye el notebook de teoría del Bloque 20 · Monitoreo y diagnóstico."""
from pathlib import Path

from codigo_bloques import PREP_B20
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_monitoreo" / "B20_teoria_monitoreo.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 20 · Monitoreo y diagnóstico de jobs y consultas

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Saber **dónde mirar** cuando algo falla o va lento: interfaz de Jobs, Query Profile, Spark UI y tablas del sistema.
2. Analizar el **historial de ejecuciones** con SQL (tasas de fallo, duraciones, tendencias, reintentos).
3. Leer el **estado** de un job y su **grafo de tareas**, y reparar ejecuciones.
4. Reconocer en la Spark UI o el Query Profile los síntomas de **sesgo** (*skew*), **shuffle** y **spill**.
5. Diagnosticar los fallos típicos: **arranque** del cómputo, **conflictos de librerías**, **falta de memoria**
   (OOM), permisos y cambios de esquema.
6. Configurar **notificaciones** y reglas de **salud** para enterarte antes que tus usuarios.

## 🧭 Relación con el examen

* Sección **6 · Troubleshooting, Monitoring and Optimization (10 %)**: historial de ejecuciones (6.1), estado del
  job y grafo de tareas (6.2), Spark UI: *skew*, *shuffle* y *spill* (6.3) y fallos de arranque, librerías y OOM
  (6.5). La optimización (6.4) está en el Bloque 21.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Dónde mirar?
3. El historial de ejecuciones con tablas del sistema
4. Estado del job, grafo de tareas y reintentos
5. Tendencias: ¿se está degradando un job?
6. Diagnóstico de errores típicos
7. Spark UI y Query Profile: *skew*, *shuffle* y *spill*
8. Notificaciones y reglas de salud
9. Buenas prácticas, malas prácticas y tips para el examen
10. Ejercicios con soluciones explicadas
11. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación crea un **mes de historial** (marzo de 2025) de cuatro jobs con la misma estructura que las tablas
del sistema de Databricks, para que practiques las consultas con datos controlados (con incidentes escondidos):

| Tabla del curso | Imita a | Contenido |
|---|---|---|
| `JOBS` | `system.lakeflow.jobs` | ID y nombre de cada job |
| `RUNS` | `system.lakeflow.job_run_timeline` | Una fila por ejecución: inicio, fin, disparador, estado, código de terminación |
| `TAREAS` | `system.lakeflow.job_task_run_timeline` | Una fila por intento de tarea, con el mensaje de error (columna añadida por el curso) |
| `VENTAS_SESGO` | — | 400 000 ventas donde un cliente tiene la mitad de las filas |

También define `plan(df)`, que devuelve como texto el plan físico de un DataFrame.
""")
nb.code('PREFIJO = "b20"')
nb.code(PREP_B20)

# 2
nb.md(f"""
## 2. ¿Dónde mirar?

| Herramienta | Qué ves | Cuándo |
|---|---|---|
| **Jobs & Pipelines → Runs** | Lista y matriz de ejecuciones con estado y duración | ¿Falló? ¿Desde cuándo? |
| **Detalle de una ejecución** | Grafo de tareas, línea de tiempo, salida y error de cada tarea, parámetros | ¿Qué tarea falló y por qué? |
| **Query History / Query Profile** | Cada consulta (SQL, notebooks y jobs serverless) con su plan y métricas | ¿Por qué tardó? |
| **Spark UI** (cómputo clásico) | Jobs, stages, tareas, *shuffle*, *spill*, executors | Diagnóstico fino de Spark |
| **Logs del driver y de los executors** | stdout, stderr, log4j | Errores y trazas completas |
| **Tablas del sistema** `system.*` | Historial de jobs, consultas, facturación, auditoría | Análisis con SQL de todo el workspace |
| **Notificaciones y reglas de salud** | Avisos por correo o webhook | Enterarte antes |

En el cómputo **serverless** no hay Spark UI: su lugar lo ocupa el **Query Profile**{sup(1)} (enlace *See
performance* en la salida de la celda o desde *Query History*). Muestra los operadores, filas, tiempo, memoria,
*spill* y bytes de *shuffle* de cada paso.

Tablas del sistema útiles para monitoreo{sup(2)}:

| Tabla | Contenido |
|---|---|
| `system.lakeflow.jobs`, `system.lakeflow.job_tasks` | Definición de jobs y tareas (historial de cambios) |
| `system.lakeflow.job_run_timeline`, `system.lakeflow.job_task_run_timeline` | Ejecuciones de jobs y de tareas |
| `system.lakeflow.pipelines`, `system.lakeflow.pipeline_update_timeline` | Pipelines declarativos y sus actualizaciones |
| `system.query.history` | Consultas de SQL warehouses y serverless |
| `system.billing.usage` | Consumo (DBU) por job, pipeline, warehouse... |
| `system.access.audit` | Auditoría (Bloque 24) |

Requieren que un administrador las habilite y te dé permiso; en Free Edition algunas pueden no estar disponibles.
""" + refs([(1, "Query profile", DBX + "sql/user/queries/query-profile"),
            (2, "Jobs system table reference", DBX + "admin/system-tables/jobs")]))
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql("""SELECT job_id, run_id, period_start_time, result_state
                     FROM system.lakeflow.job_run_timeline ORDER BY period_start_time DESC LIMIT 5""").show()
    except Exception as e:
        print("No tienes acceso a system.lakeflow en este workspace:", type(e).__name__)
else:
    print("En Databricks esta celda consulta system.lakeflow.job_run_timeline.")
''')

# 3
nb.md(f"""
## 3. El historial de ejecuciones con tablas del sistema

Cada fila de `job_run_timeline` es una ejecución (en las tablas reales, una ejecución larga se parte en filas por
hora; aquí, una por ejecución). Las columnas clave{sup(3)}:

| Columna | Significado |
|---|---|
| `period_start_time`, `period_end_time` | Inicio y fin |
| `trigger_type` | `CRON`, `FILE_ARRIVAL`, `TABLE`, `ONETIME` (manual o API), `RETRY`... |
| `result_state` | `SUCCEEDED`, `FAILED`, `CANCELLED`, `TIMED_OUT`, `SKIPPED`, `ERROR`, `BLOCKED` |
| `termination_code` | Motivo: `SUCCESS`, `RUN_EXECUTION_ERROR`, `CLUSTER_ERROR`, `LIBRARY_INSTALLATION_ERROR`, `DRIVER_ERROR`... |

Primera pregunta de cualquier revisión: **¿cuánto falla cada job?**
""" + refs([(3, "Monitor job costs and performance with system tables", DBX + "admin/system-tables/jobs-cost")]))
nb.code('''
spark.sql(f"""
SELECT j.name,
       COUNT(*)                                        AS ejecuciones,
       COUNT_IF(r.result_state <> 'SUCCEEDED')         AS no_exitosas,
       ROUND(100 * COUNT_IF(r.result_state <> 'SUCCEEDED') / COUNT(*), 1) AS pct_fallo,
       ROUND(AVG(timestampdiff(SECOND, period_start_time, period_end_time)) / 60, 1) AS min_promedio
FROM {RUNS} r JOIN {JOBS} j USING (job_id)
GROUP BY j.name
ORDER BY pct_fallo DESC
""").show()
''')
nb.md("¿Con qué estado y código termina cada job? El código de terminación orienta el diagnóstico:")
nb.code('''
spark.sql(f"""
SELECT j.name, result_state, termination_code, COUNT(*) AS n
FROM {RUNS} r JOIN {JOBS} j USING (job_id)
WHERE result_state <> 'SUCCEEDED'
GROUP BY ALL ORDER BY j.name, n DESC
""").show(truncate=False)
''')

# 4
nb.md(f"""
## 4. Estado del job, grafo de tareas y reintentos

En el detalle de una ejecución (Bloques 16 y 17) el **grafo** colorea cada tarea{sup(4)}: verde (éxito), rojo
(falló), gris (omitida: `Upstream failed` o condición falsa), naranja (en ejecución o reintentando). La vista de
**línea de tiempo** (Gantt) muestra cuánto duró cada tarea y cuáles corrieron en paralelo: la ruta más larga
marca la duración total.

En `job_task_run_timeline` cada **intento** de una tarea es una fila (`attempt_number`). Veamos los reintentos:
""" + refs([(4, "Monitoring and observability for Lakeflow Jobs", DBX + "jobs/monitor")]))
nb.code('''
spark.sql(f"""
SELECT j.name, task_key, attempt_number, result_state, COUNT(*) AS n
FROM {TAREAS} t JOIN {JOBS} j USING (job_id)
WHERE job_run_id IN (SELECT job_run_id FROM {TAREAS} WHERE attempt_number > 1)
GROUP BY ALL ORDER BY j.name, task_key, attempt_number, result_state
""").show()
''')
nb.md("""
Lectura: en `ventas_diario`, la tarea `plata` falló en su primer intento varias veces; algunas el **reintento** la
salvó (errores transitorios, como un OOM puntual) y otras no. En `clientes_cdc`, `merge` falló en los **tres**
intentos: un reintento no arregla un error **determinista** (un cambio de esquema). Regla práctica: reintentos para
errores transitorios; para los deterministas, corrige y usa **Repair run**.

Las ejecuciones que acabaron mal y la última tarea que falló en cada una:
""")
nb.code('''
spark.sql(f"""
SELECT r.run_id, j.name, r.result_state,
       MAX_BY(t.task_key, t.period_start_time)                       AS ultima_tarea,
       MAX_BY(substring(t.error_message, 1, 55), t.period_start_time) AS error
FROM {RUNS} r
JOIN {JOBS} j USING (job_id)
JOIN {TAREAS} t ON t.job_run_id = r.run_id
WHERE r.result_state <> 'SUCCEEDED'
GROUP BY ALL ORDER BY r.run_id
""").show(30, truncate=False)
''')

# 5
nb.md("""
## 5. Tendencias: ¿se está degradando un job?

Un job puede no fallar y aun así empeorar. Comparamos la duración diaria de `ventas_diario` con la media móvil de
los 7 días anteriores (funciones de ventana, Bloque 11):
""")
nb.code('''
duraciones = spark.sql(f"""
SELECT DATE(period_start_time) AS dia,
       ROUND(timestampdiff(SECOND, period_start_time, period_end_time) / 60, 1) AS minutos,
       result_state
FROM {RUNS} WHERE job_id = 101
""")
w = Window.orderBy("dia").rowsBetween(-7, -1)
(duraciones.withColumn("media_7d", F.round(F.avg("minutos").over(w), 1))
 .withColumn("alerta", F.col("minutos") > 1.5 * F.col("media_7d"))
 .orderBy("dia").filter("dia >= '2025-03-18'").show())
''')
nb.md("""
Desde el **22 de marzo** la duración se dispara y aparecen fallos: el volumen de datos creció y la tarea `plata`
empieza a quedarse sin memoria. Las causas típicas de degradación: más datos, archivos pequeños acumulados,
estadísticas desactualizadas, sesgo en una clave nueva o un cambio de código. La solución está en el Bloque 21.
""")

# 6
nb.md(f"""
## 6. Diagnóstico de errores típicos

| Síntoma (mensaje) | Categoría | Qué revisar / cómo se arregla |
|---|---|---|
| `java.lang.OutOfMemoryError`, `DRIVER_OUT_OF_MEMORY`, *Driver is up but is not responsive* | **OOM** | `collect()`/`toPandas()` de muchos datos al driver, *broadcast* de una tabla grande, particiones enormes por sesgo; más memoria o mejor código |
| *Executor lost*, *Container killed... exceeding memory limits* | **OOM** en executors | Sesgo, particiones grandes, UDF de Python con mucha memoria |
| `ModuleNotFoundError`, `ImportError`, *Library installation failed*, conflicto de versiones | **Librerías** | Fijar versiones (`pandas==2.2.2`), instalar en el **entorno** del job o con `%pip` al inicio, no mezclar versiones incompatibles, versión de entorno serverless |
| `CLUSTER_ERROR`, `CLOUD_PROVIDER_LAUNCH_FAILURE`, cuota de instancias, script de inicio fallido | **Arranque** del cómputo | Cuotas de la nube, tipo de instancia, *init scripts*, red; en serverless no aplica (Databricks lo gestiona) |
| `INSUFFICIENT_PERMISSIONS`, `PERMISSION_DENIED` | **Permisos** | Identidad del job (`run_as`) y privilegios de Unity Catalog (Bloque 23) |
| `UNRESOLVED_COLUMN`, `DELTA_..._SCHEMA_MISMATCH` | **Esquema** | Cambio en el origen: evolución de esquema, *rescued data* (Bloques 6 y 7) |

Pistas de los **códigos de terminación**{sup(5)}: `CLUSTER_ERROR` y `LIBRARY_INSTALLATION_ERROR` apuntan a la
infraestructura y el entorno, antes de ejecutar tu código; `RUN_EXECUTION_ERROR` es un fallo **de tu código o de
tus datos**; `TIMED_OUT` superó el `timeout_seconds`.

Clasificamos los mensajes de error del historial con expresiones regulares:
""" + refs([(5, "Troubleshoot and repair job failures", DBX + "jobs/repair-job-failures")]))
nb.code('''
categoria = (F.when(F.col("error_message").rlike("OutOfMemory|OUT_OF_MEMORY"), "oom")
              .when(F.col("error_message").rlike("ModuleNotFoundError|ImportError|Library installation"), "libreria")
              .when(F.col("error_message").rlike("CLUSTER_ERROR|LAUNCH_FAILURE"), "arranque")
              .when(F.col("error_message").rlike("PERMISSION"), "permisos")
              .when(F.col("error_message").rlike("UNRESOLVED_COLUMN|SCHEMA"), "esquema")
              .when(F.col("result_state") == "TIMED_OUT", "tiempo")
              .otherwise("otro"))
errores = spark.table(TAREAS).filter("result_state <> 'SUCCEEDED'").withColumn("categoria", categoria)
errores.groupBy("categoria").agg(F.count("*").alias("intentos_fallidos"),
                                 F.min("period_start_time").alias("primero"),
                                 F.max("period_start_time").alias("ultimo")).orderBy("primero").show(truncate=False)
''')
nb.md("""
Lectura del incidente de librerías: `inventario_horario` falló cada hora del 15 de marzo entre las 10:00 y las
17:00. Alguien quitó `openpyxl` del entorno; cuando se volvió a añadir, el job se recuperó. Moraleja: **versiones
fijadas** y entorno versionado con el código (en el bundle, Bloque 19).

Sobre **OOM en el driver**, el error clásico en notebooks:

```python
filas = spark.table("ventas").collect()     # ❌ trae TODO al driver
df_pd = spark.table("ventas").toPandas()    # ❌ igual
spark.table("ventas").limit(1000).toPandas()  # ✅ solo lo necesario
spark.table("ventas").groupBy("canal").count().toPandas()  # ✅ agrega en Spark primero
```
""")

# 7
nb.md(f"""
## 7. Spark UI y Query Profile: *skew*, *shuffle* y *spill*

Un trabajo de Spark se divide en **jobs → stages → tareas**. Las fronteras entre stages son los **shuffles**
(intercambio de datos entre máquinas por `groupBy`, `join`, `distinct`, `repartition`, `orderBy`){sup(6)}.

| Síntoma en la Spark UI / Query Profile | Problema | Bloque 21 |
|---|---|---|
| En un stage, la tarea más lenta tarda **mucho más** que la mediana (*Summary Metrics*: max ≫ 75 %) | **Skew** (una clave con muchos datos) | AQE skew join, *salting*, filtrar la clave |
| Mucho *Shuffle Read/Write* | **Shuffle** costoso | *Broadcast join*, filtrar antes, menos columnas |
| Columnas *Spill (Memory)* / *Spill (Disk)* > 0 | **Spill**: la partición no cabe en memoria y va a disco | Más particiones, menos sesgo, más memoria |
| Muchas tareas muy cortas o archivos diminutos | **Archivos pequeños** | `OPTIMIZE`, auto compaction |

En el **plan** se ven los shuffles como `Exchange`. Comparemos una agregación con un *broadcast join*:
""" + refs([(6, "Diagnose cost and performance issues using the Spark UI", DBX + "optimizations/spark-ui-guide/")]))
nb.code('''
agregado = spark.table(VENTAS_SESGO).groupBy("id_cliente").agg(F.sum("monto").alias("total"))
texto = plan(agregado)
print(texto)
print("¿Hay shuffle (Exchange)?", "Exchange" in texto)
''')
nb.code('''
clientes = spark.range(1, 1002).withColumnRenamed("id", "id_cliente")
unido = spark.table(VENTAS_SESGO).join(F.broadcast(clientes), "id_cliente")
texto = plan(unido)
print("¿Broadcast join?", "BroadcastHashJoin" in texto, "| ¿Exchange de la tabla grande?",
      "hashpartitioning(id_cliente" in texto)
''')
nb.md("""
Con el **broadcast**, la tabla pequeña se copia a todas las máquinas y la grande **no** se mueve. Ahora el
**sesgo**: repartimos las ventas en 8 particiones por cliente (lo que hace un shuffle) y medimos cuántas filas
caen en cada una:
""")
nb.code('''
def tamanos_particiones(df, *claves, n=8):
    return (df.repartition(n, *claves).groupBy(F.spark_partition_id().alias("particion")).count()
            .orderBy("particion"))

tam = tamanos_particiones(spark.table(VENTAS_SESGO), "id_cliente")
tam.show()
filas = [r["count"] for r in tam.collect()]
print("max / mediana =", round(max(filas) / sorted(filas)[len(filas) // 2], 2))
''')
nb.md("""
Una partición tiene muchas más filas que las demás: su tarea tardará más y puede hacer *spill* o quedarse sin
memoria. ¿Quién la llena?
""")
nb.code('''
(spark.table(VENTAS_SESGO).groupBy("id_cliente").count()
 .withColumn("pct", F.round(100 * F.col("count") / F.sum("count").over(Window.partitionBy()), 2))
 .orderBy(F.desc("count")).show(5))
''')
nb.md("""
El cliente 1 tiene el 50 % de las filas. Una técnica (Bloque 21) es la **sal** (*salting*): añadir a la clave un
número aleatorio o derivado solo para la clave caliente, repartir y después agregar en dos pasos. En Databricks,
**AQE** (*Adaptive Query Execution*) detecta y divide automáticamente las particiones sesgadas de los joins.
""")
nb.code('''
con_sal = spark.table(VENTAS_SESGO).withColumn(
    "sal", F.when(F.col("id_cliente") == 1, F.col("id_venta") % 8).otherwise(F.lit(0)))
filas = [r["count"] for r in tamanos_particiones(con_sal, "id_cliente", "sal").collect()]
print(filas)
print("max / mediana con sal =", round(max(filas) / sorted(filas)[len(filas) // 2], 2))
''')

# 8
nb.md(f"""
## 8. Notificaciones y reglas de salud

En la configuración del job (o en su YAML del bundle){sup(7)}:

```yaml
email_notifications:
  on_failure: [equipo-datos@empresa.example]
  on_duration_warning_threshold_exceeded: [equipo-datos@empresa.example]
webhook_notifications:
  on_failure: [{{id: <id-del-destino-slack>}}]
health:
  rules:
    - metric: RUN_DURATION_SECONDS
      op: GREATER_THAN
      value: 1800
timeout_seconds: 3600
```

* Eventos: `on_start`, `on_success`, `on_failure`, `on_duration_warning_threshold_exceeded`,
  `on_streaming_backlog_exceeded`.
* La **regla de salud** avisa (no detiene) si la ejecución supera la duración; `timeout_seconds` la **cancela**.
* Destinos: correo, Slack, Teams, PagerDuty o webhook (configurados por un administrador).
* Para tablas y consultas: **alertas de SQL** sobre una consulta (p. ej., "filas en cuarentena > 0").
""" + refs([(7, "Add notifications on a job", DBX + "jobs/notifications")]))

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Notificación de fallo y regla de duración en todos los jobs de producción.
* Reintentos solo para errores transitorios; `Repair run` tras corregir un error determinista.
* Versiones de librerías fijadas y entorno versionado con el código.
* Revisar periódicamente con SQL las tablas del sistema: tasa de fallo, duración y coste por job.

**❌ Malas prácticas**

* `collect()` o `toPandas()` de tablas grandes.
* Subir la memoria sin buscar el sesgo o el código que la consume.
* Reintentos infinitos que esconden un error de datos.
* Instalar librerías sin versión.

**🎯 Tips para el examen**

* Tarea lenta entre muchas rápidas en un stage → **skew**. Columnas *Spill* > 0 → **spill**. `Exchange` →
  **shuffle**.
* `OutOfMemoryError` en el driver → `collect`/`toPandas`/broadcast grande.
* `ModuleNotFoundError` o conflicto de versiones → **librerías** del entorno.
* `CLUSTER_ERROR` → el cómputo no arrancó (cuotas, instancia, init script).
* Serverless: **Query Profile** en lugar de Spark UI; historial en `system.lakeflow.*`.
* Health rule `RUN_DURATION_SECONDS` avisa; `timeout_seconds` cancela.
""")

# 10
nb.md("""
## 10. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · Disparadores

¿Cuántas ejecuciones hubo de cada tipo de disparador y cuántas no fueron exitosas?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`GROUP BY trigger_type` con `COUNT_IF`. `ONETIME` es una ejecución manual o por API (*Run now*).
</details>""")
nb.code('''
spark.sql(f"""SELECT trigger_type, COUNT(*) AS n, COUNT_IF(result_state <> 'SUCCEEDED') AS no_exitosas
              FROM {RUNS} GROUP BY trigger_type ORDER BY n DESC""").show()
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Percentil 95 de duración

Para cada job, calcula la duración mediana y el percentil 95 (en minutos) de las ejecuciones exitosas. ¿Para qué
sirve el p95?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`percentile_approx`. El p95 es un buen umbral para la regla de salud `RUN_DURATION_SECONDS`: avisa cuando una
ejecución tarda más que el 95 % de las normales.
</details>""")
nb.code('''
spark.sql(f"""
SELECT j.name,
       ROUND(percentile_approx(timestampdiff(SECOND, period_start_time, period_end_time) / 60, 0.5), 1)  AS mediana_min,
       ROUND(percentile_approx(timestampdiff(SECOND, period_start_time, period_end_time) / 60, 0.95), 1) AS p95_min
FROM {RUNS} JOIN {JOBS} j USING (job_id) WHERE result_state = 'SUCCEEDED' GROUP BY j.name ORDER BY j.name
""").show()
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Tareas lentas en un stage

En un stage de 200 tareas, la Spark UI muestra: mediana 4 s, percentil 75 6 s, máximo 9 min, y *Spill (Disk)* de
12 GB en esa tarea. ¿Qué pasa y qué harías? Compruébalo midiendo cuántas filas recibe la partición más cargada de
las ventas repartidas en 16 particiones.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Es **skew**: una partición recibe muchísimos más datos, no cabe en memoria (spill) y retrasa todo el stage. Se
buscan las claves calientes (`groupBy(clave).count()`), y se resuelve con AQE (activado por defecto en Databricks),
*salting* o tratando aparte la clave caliente.
</details>""")
nb.code('''
filas = [r["count"] for r in tamanos_particiones(spark.table(VENTAS_SESGO), "id_cliente", n=16).collect()]
print("máximo:", max(filas), "| mediana:", sorted(filas)[8])
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Rachas de fallos

Encuentra la racha más larga de ejecuciones **consecutivas** fallidas de cada job (con su inicio y fin). Es el
problema clásico de *gaps and islands*.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Numera las ejecuciones de cada job por fecha y, por separado, las fallidas. La diferencia entre ambos números es
constante dentro de una racha: agrupa por ella. Una racha larga indica un error determinista; las fallas sueltas,
errores transitorios.
</details>""")
nb.code('''
spark.sql(f"""
WITH n AS (
  SELECT job_id, period_start_time, result_state,
         ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY period_start_time) -
         ROW_NUMBER() OVER (PARTITION BY job_id, result_state = 'SUCCEEDED' ORDER BY period_start_time) AS grupo
  FROM {RUNS}
), rachas AS (
  SELECT job_id, grupo, COUNT(*) AS fallos, MIN(period_start_time) AS desde, MAX(period_start_time) AS hasta
  FROM n WHERE result_state <> 'SUCCEEDED' GROUP BY job_id, grupo
)
SELECT j.name, fallos, desde, hasta
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY fallos DESC, desde) AS orden FROM rachas)
JOIN {JOBS} j USING (job_id)
WHERE orden = 1 ORDER BY fallos DESC
""").show(truncate=False)
''')

nb.md("Limpieza:")
nb.code('''
for t in (JOBS, RUNS, TAREAS, VENTAS_SESGO):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas del bloque eliminadas")
''')

nb.md("""
## 11. Resumen

* Dónde mirar: Runs y detalle de ejecución, Query Profile (serverless), Spark UI (clásico), logs, `system.*`.
* `system.lakeflow.job_run_timeline` y `job_task_run_timeline`: estados, códigos de terminación e intentos.
* Errores: OOM (driver: `collect`/`toPandas`), librerías (versiones), arranque (`CLUSTER_ERROR`), permisos, esquema.
* Spark UI: *skew* (max ≫ mediana), *shuffle* (`Exchange`), *spill* (memoria → disco).
* Notificaciones, reglas de salud (`RUN_DURATION_SECONDS`) y `timeout_seconds`.

**Siguiente:** `B20_guia_teorica.pdf` → `B20_ejercicios.ipynb` → `B20_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
