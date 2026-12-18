"""Construye el notebook de teoría del Bloque 14 · Lakeflow Jobs para producción."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B14
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 14
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Definir un job desde la **UI**, el **JSON de la API 2.2**, la **CLI** y el SDK.",
    "Usar **If/else**, **For each**, **Run if** y **task values** con referencias dinámicas.",
    "Elegir el **cómputo** de cada tarea: serverless (estándar u optimizado), job clusters, memoria alta.",
    "Configurar **reintentos**, *timeouts*, reglas de salud y notificaciones.",
    "**Reparar** una ejecución fallida y entender el estado final de un job.",
], [
    "Preparación del entorno",
    "Un job es un JSON",
    "Primera ejecución",
    "Control de flujo: If/else y Run if",
    "Task values y referencias dinámicas",
    "For each",
    "Reintentos, timeouts y salud",
    "Reparar una ejecución",
    "Cómputo y disparadores",
    "Crear el job de verdad (Databricks)",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b14", PREP_B14, """
`JOB` es la definición de un job de producción tal como la recibe la **API REST 2.2** (`jobs/create`): parámetros,
entorno serverless, regla de salud, notificaciones, horario y seis tareas (ingestar → validar → If/else → For each por
ciudad o aviso → auditoría).

Para ejecutarlo en cualquier entorno, `Motor(JOB)` lo recorre con la **semántica de Lakeflow Jobs** (dependencias,
`run_if`, condiciones, For each, task values, reintentos, estado final por tareas hoja, reparación). Cada
`notebook_path` apunta a una función de `NOTEBOOKS` que hace el trabajo con Spark. `MOTOR_FALLOS` inyecta fallos.
""")

# 2
nb.md(f"""
## 2. Un job es un JSON

La interfaz, la CLI, el SDK, Terraform y los bundles terminan en la **misma definición**: la de la API de Jobs
2.2{sup(1)}.

| Forma | Ejemplo |
|---|---|
| UI | *Jobs & Pipelines* → *Create job*; al final, *View as code* da el JSON o el YAML |
| API REST | `POST /api/2.2/jobs/create` con el JSON; `jobs/reset` lo reemplaza, `jobs/update` lo cambia parcialmente |
| CLI | `databricks jobs create --json @job.json`, `databricks jobs run-now <id>`, `databricks jobs list` |
| SDK de Python | `WorkspaceClient().jobs.create(...)` |
| Bundles (Bloque 21) | `resources.jobs.<nombre>` en `databricks.yml` |

> 🎯 La **2.2** pagina las tareas y las ejecuciones grandes (`next_page_token`) y es la versión que usan la CLI y los
> bundles. `jobs/reset` sobrescribe **toda** la definición; `jobs/update` solo cambia los campos que envíes.
""" + refs([(1, "Jobs API 2.2", "https://docs.databricks.com/api/workspace/jobs")]))
nb.code('''
print(json.dumps(JOB, indent=2, ensure_ascii=False)[:2500], "...")
print("\\nOrden de ejecución:", [t["task_key"] for t in orden_topologico(JOB)])
print("Tareas hoja:", tareas_hoja(JOB))
''')

# 3
nb.md("## 3. Primera ejecución")
nb.code('''
m = Motor(JOB)
print("Estado final:", m.ejecutar())
spark.table(T["ventas_ciudad"]).orderBy("ciudad").show()
print("Task values:", m.valores)
''')
nb.md("""
* `ingestar` recibe `fecha` desde `{{job.parameters.fecha}}`; `validar` publica el task value `filas`.
* `hay_datos` es una **tarea de condición**: no ejecuta código, compara `{{tasks.validar.values.filas}} > 0`.
* `avisar_sin_datos` depende de la rama `false`: queda **EXCLUDED**. `auditar` tiene `run_if = ALL_DONE`.
""")

# 4
nb.md(f"""
## 4. Control de flujo: If/else y Run if

`run_if` decide si una tarea corre según el estado de sus dependencias{sup(2)}:

| `run_if` | Corre si… | Si no |
|---|---|---|
| `ALL_SUCCESS` (por defecto) | todas las dependencias terminaron bien | *Upstream failed* |
| `AT_LEAST_ONE_SUCCESS` | al menos una terminó bien | *Upstream failed* |
| `NONE_FAILED` | ninguna falló (y al menos una corrió) | *Upstream failed* |
| `ALL_DONE` | todas terminaron, como sea | — |
| `AT_LEAST_ONE_FAILED` | al menos una falló | *Excluded* |
| `ALL_FAILED` | todas fallaron | *Excluded* |

* Una dependencia **Excluded** cuenta como **éxito**; *Upstream failed* cuenta como fallo.
* Si **todas** las dependencias están excluidas, la tarea queda excluida, sea cual sea su `run_if`.
* El estado del job lo deciden las **tareas hoja**: si alguna hoja falla, el job falla; si fallaron tareas
  intermedias pero las hojas terminaron bien, el job queda en **Succeeded with failures**.

Un día sin ventas toma la otra rama:
""" + refs([(2, "Configure task dependencies (Run if)", DBX + "jobs/run-if")]))
nb.code('''
m = Motor(JOB)
print("Estado final:", m.ejecutar({"fecha": "2026-06-07"}))
''')
casos(nb, N, "control_flujo")

# 5
nb.md(f"""
## 5. Task values y referencias dinámicas

* En el notebook: `dbutils.jobs.taskValues.set(key="filas", value=n)` y
  `dbutils.jobs.taskValues.get(taskKey="validar", key="filas", default=0)`. Valores **JSON**, hasta 48 KiB.
* En la definición: referencias `{{{{...}}}}` que se resuelven al ejecutar{sup(3)}:

| Referencia | Valor |
|---|---|
| `{{{{job.parameters.fecha}}}}` | Parámetro del job |
| `{{{{tasks.validar.values.filas}}}}` | Task value de otra tarea |
| `{{{{input}}}}` | Elemento actual de un For each |
| `{{{{job.id}}}}`, `{{{{job.run_id}}}}`, `{{{{task.name}}}}` | Identificadores |
| `{{{{job.start_time.iso_date}}}}`, `{{{{job.trigger.time.iso_date}}}}` | Fechas de la ejecución o del disparador |

* Los **parámetros del job** se pasan a todas las tareas y pisan los `base_parameters` con el mismo nombre.
* Para un *backfill* se lanza `run-now` con `job_parameters` distintos (por ejemplo, otra fecha).
""" + refs([(3, "Dynamic value references", DBX + "jobs/dynamic-value-references")]))
nb.code('''
m = Motor(JOB)
print(m._resolver("Procesando {{job.parameters.fecha}} en el job {{job.id}}", {"fecha": "2026-06-03"}))
m.ejecutar({"fecha": "2026-06-03"})
print("Filas que vio la condición:", m.valores["validar"]["filas"])
''')

# 6
nb.md("""
## 6. For each

`for_each_task` ejecuta la **misma tarea** una vez por elemento de `inputs` (una lista JSON literal o una referencia
a un parámetro o task value), con hasta `concurrency` iteraciones a la vez:

* Cada iteración recibe su elemento en `{{input}}` (si es un objeto, `{{input.campo}}`).
* Si una iteración falla (tras sus reintentos), la tarea For each falla.
* Hay un máximo de iteraciones y de concurrencia; no se anidan directamente (la tarea interna puede ser un
  *Run job* que llame a otro job con su propio For each).
""")
nb.code('''
MOTOR_FALLOS["ciudades_que_fallan"] = {"Cali"}
m = Motor(JOB)
print("Estado final:", m.ejecutar())
''')
nb.md("""
`por_ciudad` falló, pero `auditar` (hoja, `ALL_DONE`) terminó bien: **Succeeded with failures**. Si no quieres que
esto pase desapercibido, configura la notificación de fallo también para ese estado o haz que la tarea hoja dependa
con `ALL_SUCCESS` de lo importante.
""")

# 7
nb.md(f"""
## 7. Reintentos, timeouts y salud

| Campo | Para qué |
|---|---|
| `max_retries`, `min_retry_interval_millis` | Reintentar fallos **transitorios** (red, cuotas) |
| `retry_on_timeout` | Si también se reintenta al superar el timeout |
| `timeout_seconds` (tarea y job) | Cortar ejecuciones colgadas |
| `health.rules` (`RUN_DURATION_SECONDS`, `STREAMING_BACKLOG_*`) | Avisar si se supera un umbral, sin cortar |
| `email_notifications` / `webhook_notifications` | `on_start`, `on_success`, `on_failure`, `on_duration_warning_threshold_exceeded`, `on_streaming_backlog_exceeded` |
| `max_concurrent_runs`, `queue` | Evitar ejecuciones solapadas o encolarlas |

En serverless, si no defines reintentos, Databricks reintenta automáticamente fallos de infraestructura{sup(4)}.
""" + refs([(4, "Configure and edit tasks", DBX + "jobs/configure-task")]))
nb.code('''
MOTOR_FALLOS.clear()
MOTOR_FALLOS["intentos"] = {"ingestar": 2}        # falla dos veces y la tercera funciona
m = Motor(JOB)
print("Estado final:", m.ejecutar(), "| intentos de ingestar:", m.intentos["ingestar"])
''')
nb.code('''
MOTOR_FALLOS["intentos"] = {"ingestar": 5}        # falla más veces que los reintentos configurados (2)
m = Motor(JOB)
print("Estado final:", m.ejecutar())
''')
nb.md("""
Con `ingestar` fallido, todo lo que depende de él queda en **Upstream failed**. `auditar` corre por su `ALL_DONE` y,
como es la **única tarea hoja**, el job termina en **Succeeded with failures** aunque no se procesó nada. Es una
trampa típica: una tarea final con `ALL_DONE` puede ocultar un fallo grave. Por eso conviene notificar también ese
estado, o que la última tarea importante sea una hoja con `ALL_SUCCESS`.
""")

# 8
nb.md(f"""
## 8. Reparar una ejecución

**Repair run** vuelve a ejecutar solo las tareas fallidas (y las que dependen de ellas) **dentro de la misma
ejecución**: conserva los resultados y task values de lo que ya terminó bien, y admite **parámetros nuevos** para esa
reparación{sup(5)}.

```bash
databricks jobs repair-run <run_id> --rerun-all-failed-tasks
databricks jobs repair-run <run_id> --rerun-tasks por_ciudad --job-parameters '{{"fecha": "2026-06-02"}}'
```
""" + refs([(5, "Troubleshoot and repair job failures", DBX + "jobs/repair-job-failures")]))
nb.code('''
MOTOR_FALLOS.clear()
MOTOR_FALLOS["ciudades_que_fallan"] = {"Cali"}
m = Motor(JOB)
print("Estado:", m.ejecutar())
intentos_ingestar = m.intentos["ingestar"]

MOTOR_FALLOS["ciudades_que_fallan"] = set()      # se corrige el error
print("Estado tras reparar:", m.reparar())
print("¿Se volvió a ejecutar ingestar?", m.intentos["ingestar"] != intentos_ingestar)
''')
casos(nb, N, "reintentos")

# 9
nb.md(f"""
## 9. Cómputo y disparadores

| Opción | Cuándo |
|---|---|
| **Serverless, `PERFORMANCE_OPTIMIZED`** (por defecto) | Arranque en menos de un minuto: jobs frecuentes, por evento, cortos |
| **Serverless, `STANDARD`** | Lotes programados y *backfills*: arranca en 4-6 minutos, usa menos DBU |
| **Job cluster** clásico | Runtime o librerías concretas, GPUs, configuración de Spark propia; se crea y destruye con la ejecución |
| Cluster *all-purpose* | Desarrollo interactivo, **no** producción |
| **Memoria alta** (serverless) | El REPL del notebook necesita más memoria (32 GB en lugar de 16 GB); tarifa mayor |

* `performance_target` se define en el job y aplica a todas sus tareas serverless; *Run now* y *Repair* pueden
  cambiarlo para una ejecución{sup(6)}.
* Las dependencias de serverless se declaran en `environments` (versión del entorno y librerías: wheels en volúmenes,
  `requirements.txt`); cada tarea usa un `environment_key`.
* Varias tareas pueden compartir un `job_cluster_key` para no pagar varios arranques.

**Disparadores**: horario (`schedule` con cron Quartz y zona horaria), **llegada de archivos** (`file_arrival` sobre
un volumen o ubicación externa), **actualización de tablas** (`table_update`), **continuo** (`continuous`) y manual o
por API.
""" + refs([(6, "Performance modes for serverless jobs", DBX + "compute/serverless/performance-modes")]))
casos(nb, N, "computo")

# 10
nb.md("""
## 10. Crear el job de verdad (Databricks)

En Databricks puedes crear este mismo JSON con la API REST (cambia `CREAR_JOB_REAL` a `True`). Los `notebook_path`
de ejemplo no existen en tu workspace, así que el job se crea en pausa y sirve para verlo en la interfaz
(*View as code*) y practicar `run-now`/`repair` tras apuntar las tareas a notebooks propios.
""")
nb.code('''
CREAR_JOB_REAL = False
if EN_DATABRICKS and CREAR_JOB_REAL:
    job_id = crear_job_en_databricks(JOB)
    print("Job creado o actualizado:", job_id)
else:
    print("Sin crear el job real (CREAR_JOB_REAL = False o estás en local).")
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* La definición del job en código (JSON o bundle) y en Git.
* If/else y For each en lugar de lógica de orquestación dentro de un notebook.
* Reintentos para lo transitorio, timeouts para lo que se cuelga, reglas de salud para lo lento.
* Serverless estándar para lotes, optimizado para lo que tiene prisa; job clusters en lugar de all-purpose.

**❌ Malas prácticas**

* Reintentar errores de código.
* Volver a lanzar todo el job cuando falló una tarea (usa *repair*).
* Tareas de publicación con `ALL_DONE`.
* Producción en clusters all-purpose.

**🎯 Tips para el examen**

* `run_if`: ALL_SUCCESS, AT_LEAST_ONE_SUCCESS, NONE_FAILED, ALL_DONE, AT_LEAST_ONE_FAILED, ALL_FAILED.
* Excluded cuenta como éxito; el estado del job lo deciden las hojas (Succeeded with failures).
* `condition_task` + `depends_on: [{task_key, outcome: "true"}]`; `for_each_task` con `inputs`, `concurrency`, `{{input}}`.
* `dbutils.jobs.taskValues.set/get`; `{{tasks.<t>.values.<k>}}`; `{{job.parameters.<p>}}`.
* `jobs/reset` reemplaza todo, `jobs/update` cambia parte; `repair-run` conserva lo exitoso.
* `performance_target`: STANDARD o PERFORMANCE_OPTIMIZED (por defecto).
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Qué tareas dependen de cuáles?", """
Imprime, para cada tarea, sus dependencias (con el `outcome` si lo tiene) y su `run_if`.
""", """
Basta recorrer `JOB["tasks"]`. Así se revisa un job antes de desplegarlo.
""", '''
for t in JOB["tasks"]:
    deps = [d["task_key"] + (f"[{d['outcome']}]" if "outcome" in d else "") for d in t.get("depends_on", [])]
    print(f"{t['task_key']:18s} ← {deps or '-'} | run_if={t.get('run_if', 'ALL_SUCCESS')}")
''')
resuelto(nb, "🟡", 2, "Una tarea de alerta solo si algo falla", """
Copia el job y añade una tarea hoja `alerta` que dependa de `ingestar` y `por_ciudad` y corra **solo** si alguna
falló. Ejecútalo sin fallos y con Cali fallando.
""", """
`AT_LEAST_ONE_FAILED`: sin fallos queda *Excluded* (que cuenta como éxito para el estado final).
""", '''
job2 = copy.deepcopy(JOB)
job2["tasks"].append({"task_key": "alerta", "depends_on": [{"task_key": "ingestar"}, {"task_key": "por_ciudad"}],
                      "run_if": "AT_LEAST_ONE_FAILED", "notebook_task": {"notebook_path": "../src/avisar"}})
MOTOR_FALLOS.clear()
print("Sin fallos:", Motor(job2).ejecutar())
MOTOR_FALLOS["ciudades_que_fallan"] = {"Cali"}
print("Con Cali fallando:", Motor(job2).ejecutar())
MOTOR_FALLOS.clear()
''')
resuelto(nb, "🔴", 3, "Detectar un ciclo", """
Crea una copia del job en la que `ingestar` dependa de `auditar` y comprueba que no se puede ordenar.
""", """
Un job es un grafo acíclico (DAG): la API rechaza ciclos al crear el job.
""", '''
job3 = copy.deepcopy(JOB)
job3["tasks"][0]["depends_on"] = [{"task_key": "auditar"}]
try:
    orden_topologico(job3)
except ValueError as e:
    print("❌", e)
''')
resuelto(nb, "🟣", 4, "Backfill de una semana", """
Ejecuta el job para las fechas del 1 al 7 de junio de 2026 y cuenta cuántas ejecuciones tomaron cada rama de
`hay_datos`.
""", """
Un *backfill* es lanzar el job con `job_parameters` distintos. En Databricks: *Run now with different parameters*
o `run-now --job-parameters`. La interfaz de *backfill* de Jobs lo hace para un rango de fechas.
""", '''
ramas = {True: 0, False: 0}
for d in range(1, 8):
    m = Motor(JOB)
    m.ejecutar({"fecha": f"2026-06-{d:02d}"})
    ramas[m.resultado_condicion["hay_datos"]] += 1
print("Ramas tomadas:", ramas)
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "UI, API 2.2, CLI, SDK y bundles comparten la misma definición JSON del job.",
    "`run_if`, If/else (`condition_task`) y For each controlan el flujo; Excluded cuenta como éxito.",
    "Task values y referencias `{{...}}` pasan datos entre tareas y parámetros.",
    "Reintentos para lo transitorio, timeouts y reglas de salud; *repair* conserva lo exitoso.",
    "Serverless STANDARD u optimizado, job clusters para casos especiales; nunca all-purpose en producción.",
])
nb.guardar(notebook_teoria(N))
