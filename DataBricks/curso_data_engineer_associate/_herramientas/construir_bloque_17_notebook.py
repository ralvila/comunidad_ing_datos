"""Construye el notebook de teoría del Bloque 17 · Lakeflow Jobs II."""
from pathlib import Path

from codigo_bloques import PREP_JOBS, SPEC_B17
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_jobs_control_flujo" / "B17_teoria_jobs_control_flujo.ipynb"


nb = Notebook()
nb.md(f"""
# Bloque 17 · Lakeflow Jobs II: parámetros, control de flujo, reintentos y reparación

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio-avanzado (requiere el Bloque 16)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Usar **parámetros** del job y de la tarea, y **referencias dinámicas** (`{{{{job.run_id}}}}`,
   `{{{{tasks.x.values.y}}}}`...).
2. Pasar datos entre tareas con **valores de tarea** (*task values*).
3. Ramificar con **If/else** y repetir con **For each**.
4. Controlar qué se ejecuta tras un fallo con **run_if**.
5. Configurar **reintentos**, **timeouts**, alertas de duración y **notificaciones**.
6. **Reparar** una ejecución fallida sin repetir lo que ya funcionó.

## 🧭 Relación con el examen

* Sección **4 · Lakeflow Jobs (16 %)**: control de flujo, reintentos y lógica condicional (4.1); tipos de tarea (4.2).
* Sección **6 · Troubleshooting (10 %)**: historial de ejecuciones y reparación (6.1, 6.2; más en el Bloque 20).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Parámetros y referencias dinámicas
3. Valores de tarea
4. If/else y For each
5. run_if: qué hacer tras un fallo
6. El job completo
7. Reintentos, timeouts y notificaciones
8. Reparar una ejecución
9. Buenas prácticas, malas prácticas y tips para el examen
10. Ejercicios con soluciones explicadas
11. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
Reutilizamos la preparación del Bloque 16 (código de tareas, simulador, `ejecutar_local`, `crear_job`,
`ejecutar_job`) con cuatro tareas nuevas: `revisar_volumen` (publica valores de tarea), `oro_canal` (recibe un
canal), `avisar_sin_datos` e `inestable` (falla la primera vez para practicar reintentos). En Databricks también
está `reparar_job()`; en local, `ejecutar_local(spec, parametros, previos=...)` hace la reparación.
""")
nb.code('PREFIJO = "b17"')
nb.code(PREP_JOBS)

# 2
nb.md(f"""
## 2. Parámetros y referencias dinámicas

| Tipo | Dónde se define | Cómo se lee en el notebook |
|---|---|---|
| **Parámetro del job** | `parameters` del job; se puede cambiar en cada ejecución | `dbutils.widgets.get("nombre")` en **todas** las tareas |
| **Parámetro de la tarea** | `base_parameters` de una tarea de notebook | `dbutils.widgets.get("nombre")` solo en esa tarea |

Los valores pueden contener **referencias dinámicas**, que Databricks sustituye al ejecutar{sup(1)}:

| Referencia | Valor |
|---|---|
| `{{{{job.id}}}}`, `{{{{job.name}}}}`, `{{{{job.run_id}}}}` | Identificadores del job y de la ejecución |
| `{{{{job.start_time.iso_date}}}}` | Fecha de inicio (`2025-01-14`); también `iso_datetime`, `year`, `is_weekday`... |
| `{{{{job.parameters.desde}}}}` | El parámetro `desde` del job |
| `{{{{job.trigger.type}}}}` | Qué inició la ejecución (`periodic`, `file_arrival`, `table`...) |
| `{{{{task.name}}}}`, `{{{{task.run_id}}}}` | La tarea actual |
| `{{{{tasks.revisar_volumen.values.filas}}}}` | Un **valor de tarea** publicado por otra tarea |
| `{{{{tasks.validar.result_state}}}}` | Estado de otra tarea (`success`, `failed`, `excluded`...) |
| `{{{{input}}}}` | El elemento actual dentro de un **For each** |

Ejemplo típico: un job diario con el parámetro `fecha = {{{{job.start_time.iso_date}}}}` procesa siempre "el día de
hoy" sin cambiar el código, y se puede relanzar con otra fecha para reprocesar.

> Las referencias antiguas (`{{{{job_id}}}}`, `{{{{run_id}}}}`, `{{{{start_date}}}}`) están obsoletas.
""" + refs([(1, "Dynamic value references", DBX + "jobs/dynamic-value-references")]))

# 3
nb.md(f"""
## 3. Valores de tarea

Una tarea puede **publicar** valores pequeños (números, textos, listas, JSON) y las siguientes los **leen**{sup(2)}:

```python
# En la tarea revisar_volumen
dbutils.jobs.taskValues.set(key="filas", value=1733)
dbutils.jobs.taskValues.set(key="canales", value=["app", "tienda", "web"])

# En una tarea posterior
filas = dbutils.jobs.taskValues.get(taskKey="revisar_volumen", key="filas", default=0, debugValue=0)
```

* `debugValue` es lo que devuelve `get` cuando ejecutas el notebook **fuera** de un job (al desarrollarlo).
* También se leen sin código con `{{{{tasks.revisar_volumen.values.filas}}}}` en parámetros, condiciones y bucles.
* Son para **metadatos** (conteos, rutas, decisiones), no para pasar datos: los datos van en tablas.

Este es el código de la tarea `revisar_volumen`:
""" + refs([(2, "Use task values to pass information between tasks", DBX + "jobs/task-values")]))
nb.code('print(CODIGO_TAREAS["revisar_volumen"])')

# 4
nb.md(f"""
## 4. If/else y For each

**If/else condition** compara dos valores (`EQUAL_TO`, `NOT_EQUAL`, `GREATER_THAN`, `GREATER_THAN_OR_EQUAL`,
`LESS_THAN`, `LESS_THAN_OR_EQUAL`) y su resultado es `true` o `false`. Las tareas siguientes dependen de una
**rama** con `outcome`{sup(3)}:

```json
{{"task_key": "hay_datos",
 "condition_task": {{"op": "GREATER_THAN", "left": "{{{{tasks.revisar_volumen.values.filas}}}}", "right": "0"}}}}
{{"task_key": "pedidos_plata", "depends_on": [{{"task_key": "hay_datos", "outcome": "true"}}]}}
{{"task_key": "sin_datos",     "depends_on": [{{"task_key": "hay_datos", "outcome": "false"}}]}}
```

La rama que no se cumple queda **excluida** (*excluded*), igual que todo lo que depende solo de ella.

**For each** ejecuta una tarea anidada **una vez por elemento** de una lista (fija o de un valor de tarea), con un
máximo de iteraciones en paralelo (`concurrency`){sup(4)}. Dentro, `{{{{input}}}}` es el elemento actual:

```json
{{"task_key": "oro_por_canal",
 "for_each_task": {{"inputs": "{{{{tasks.revisar_volumen.values.canales}}}}", "concurrency": 3,
                   "task": {{"task_key": "oro_por_canal_iteracion",
                            "notebook_task": {{"notebook_path": "oro_canal",
                                              "base_parameters": {{"canal": "{{{{input}}}}"}}}}}}}}}}
```

La tarea For each tiene éxito solo si **todas** las iteraciones lo tienen; cada iteración se puede reintentar.
""" + refs([(3, "Add branching logic with If/else", DBX + "jobs/if-else"),
            (4, "Use a For each task to run another task in a loop", DBX + "jobs/for-each")]))

# 5
nb.md(f"""
## 5. run_if: qué hacer tras un fallo

Por defecto una tarea se ejecuta solo si **todas** sus dependencias tuvieron éxito. Con `run_if` cambias esa
regla{sup(5)}:

| `run_if` | Se ejecuta si... | Uso típico |
|---|---|---|
| `ALL_SUCCESS` (defecto) | Todas las dependencias tuvieron éxito | El flujo normal |
| `AT_LEAST_ONE_SUCCESS` | Al menos una tuvo éxito | Continuar con lo que sí salió |
| `NONE_FAILED` | Ninguna falló (alguna pudo quedar excluida) y al menos una tuvo éxito | Unir ramas de un if/else |
| `ALL_DONE` | Todas terminaron, con el resultado que sea | Limpieza final |
| `AT_LEAST_ONE_FAILED` | Al menos una falló | Avisos, registro de incidentes |
| `ALL_FAILED` | Todas fallaron | Plan B |
""" + refs([(5, "Configure task dependencies", DBX + "jobs/run-if")]))
nb.code('''
deps = ["EXITOSA", "FALLIDA"]
for regla in ["ALL_SUCCESS", "AT_LEAST_ONE_SUCCESS", "NONE_FAILED", "ALL_DONE", "AT_LEAST_ONE_FAILED", "ALL_FAILED"]:
    print(regla.ljust(22), "con dependencias", deps, "->", "se ejecuta" if _cumple(regla, deps) else "no se ejecuta")
''')

# 6
nb.md("""
## 6. El job completo

Juntamos todo: el job revisa cuántos pedidos hay desde la fecha `desde`; si hay, construye plata y un oro **por
canal** (For each sobre la lista de canales que publicó `revisar_volumen`); si no, solo avisa. Al final valida y,
si algo falla, avisa.
""")
nb.code(SPEC_B17)
nb.md("Borramos la marca de la tarea `inestable` (para que falle en su primer intento) y ejecutamos:")
nb.code('''
from pathlib import Path
Path(PARAMETROS["ruta_salidas"], PREFIJO + "_marca_reintento").unlink(missing_ok=True)
if EN_DATABRICKS:
    JOB_ID = crear_job(SPEC)
    estados = ejecutar_job(JOB_ID)
else:
    estados = ejecutar_local(SPEC, PARAMETROS)
display(spark.createDataFrame(sorted(estados.items()), "tarea STRING, estado STRING"))
''')
nb.md("""
* `hay_datos` fue `true`: se ejecutó la rama de plata y `sin_datos` quedó **omitida** (excluida).
* `oro_por_canal` hizo una iteración por canal y creó una tabla por canal.
* `inestable` falló en el primer intento y funcionó en el **reintento**: la tarea termina con éxito.
* `avisar_fallo` quedó omitida porque `validar` no falló.
""")
nb.code('''
for canal in ["app", "tienda", "web"]:
    t = tabla(f"{PREFIJO}_oro_canal_{canal}")
    print(canal.ljust(7), spark.table(t).count(), "días |", spark.table(t).agg(F.round(F.sum("ventas"), 2)).first()[0])
''')
nb.md("Ahora la misma definición con `desde = 2025-02-01` (no hay pedidos): se toma la otra rama.")
nb.code('''
otra = {"desde": "2025-02-01"}
estados = ejecutar_job(JOB_ID, otra) if EN_DATABRICKS else ejecutar_local(SPEC, {**PARAMETROS, **otra})
display(spark.createDataFrame(sorted(estados.items()), "tarea STRING, estado STRING"))
''')

# 7
nb.md(f"""
## 7. Reintentos, timeouts y notificaciones

| Opción (por tarea) | JSON | Para qué |
|---|---|---|
| Reintentos | `max_retries`, `min_retry_interval_millis`, `retry_on_timeout` | Fallos **transitorios** (red, concurrencia) |
| Timeout | `timeout_seconds` | Cortar una tarea que se cuelga |
| Alerta de duración | `health.rules: [{{"metric": "RUN_DURATION_SECONDS", "op": "GREATER_THAN", "value": 900}}]` | Avisar si tarda más de lo normal |

Y a nivel de job también hay `timeout_seconds`, `health` y **notificaciones**{sup(6)}:

```json
"email_notifications": {{"on_failure": ["equipo-datos@empresa.example"],
                        "on_duration_warning_threshold_exceeded": ["equipo-datos@empresa.example"]}},
"webhook_notifications": {{"on_failure": [{{"id": "<destino de notificación: Slack, Teams, PagerDuty...>"}}]}},
"notification_settings": {{"no_alert_for_skipped_runs": true, "no_alert_for_canceled_runs": true}}
```

Eventos: `on_start`, `on_success`, `on_failure`, `on_duration_warning_threshold_exceeded` y
`on_streaming_backlog_exceeded`. Los destinos de webhook (Slack, Teams, PagerDuty, URL) los crea un administrador.

> ⚠️ Los reintentos **no arreglan** errores del código o de los datos: solo repiten el mismo fallo. Úsalos para
> fallos transitorios y deja que lo demás falle rápido y avise.

**Cola** (*queue*): si `max_concurrent_runs` está al máximo, con `"queue": {{"enabled": true}}` las ejecuciones nuevas
esperan en lugar de omitirse.
""" + refs([(6, "Add notifications on a job", DBX + "jobs/notifications")]))

# 8
nb.md(f"""
## 8. Reparar una ejecución

Cuando una ejecución falla, **no hace falta repetirla entera**: *Repair run* vuelve a ejecutar solo las tareas
**fallidas** (y las que dependen de ellas), y conserva el resultado de las que funcionaron{sup(7)}. Se puede cambiar
el valor de los parámetros en la reparación. Cada reparación queda en el historial de la misma ejecución.

Forzamos un fallo en `validar`:
""" + refs([(7, "Repair task runs", DBX + "jobs/repair-job-failures")]))
nb.code('''
fallo = {"forzar_fallo": "si"}
estados = ejecutar_job(JOB_ID, fallo) if EN_DATABRICKS else ejecutar_local(SPEC, {**PARAMETROS, **fallo})
print({k: v for k, v in estados.items() if k in ("validar", "avisar_fallo", "bronce_pedidos")})
''')
nb.md("""
`validar` falló y `avisar_fallo` (con `AT_LEAST_ONE_FAILED`) se ejecutó. Ahora "corregimos" el problema
(`forzar_fallo = no`) y **reparamos**: solo se repiten `validar` y lo que depende de ella; `bronce_pedidos` y el resto
no se vuelven a ejecutar.
""")
nb.code('''
if EN_DATABRICKS:
    estados = reparar_job({"forzar_fallo": "no"})
else:
    estados = ejecutar_local(SPEC, PARAMETROS, previos=ejecutar_local.ultima)
print({k: v for k, v in estados.items() if k in ("validar", "avisar_fallo", "bronce_pedidos")})
''')
nb.md("""
En la interfaz: abre la ejecución fallida → **Repair run** → revisa las tareas seleccionadas (y los parámetros) →
**Repair run**. La ejecución muestra el historial de reparaciones arriba del grafo.
""")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Parámetros del job con referencias dinámicas (`{{job.start_time.iso_date}}`) para que el job sea reejecutable.
* Valores de tarea para decisiones y metadatos; tablas para los datos.
* If/else para saltarse trabajo innecesario; For each para repetir con distintos valores.
* Reintentos solo para fallos transitorios; timeouts y alertas de duración en tareas críticas.
* Reparar en lugar de relanzar todo; tareas idempotentes para que repetir sea seguro.

### ❌ Malas prácticas

* Pasar datos grandes como valores de tarea.
* Muchos reintentos para tapar un error de código.
* Relanzar el job entero (con su coste) cuando solo falló la última tarea.
* Notificar `on_success` a todo el equipo (ruido): mejor `on_failure` y alertas de duración.

### 💡 Tips para el examen

* `dbutils.jobs.taskValues.set(key, value)` / `get(taskKey, key, default, debugValue)`.
* If/else: `condition_task` con `op`, `left`, `right`; las dependientes usan `outcome: "true"|"false"`.
* For each: `inputs` (lista o valor de tarea), `concurrency`, tarea anidada con `{{input}}`.
* `run_if`: ALL_SUCCESS, AT_LEAST_ONE_SUCCESS, NONE_FAILED, ALL_DONE, AT_LEAST_ONE_FAILED, ALL_FAILED.
* Repair run = solo tareas fallidas y sus dependientes, con parámetros nuevos si hace falta.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Limpieza que siempre se ejecuta

¿Qué `run_if` pondrías a una tarea de limpieza que depende de `validar` y debe ejecutarse siempre? Compruébalo con
`_cumple` para una dependencia fallida y una exitosa.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`ALL_DONE`: se ejecuta cuando todas las dependencias terminan, con éxito o no.
</details>""")
nb.code('''
print(_cumple("ALL_DONE", ["FALLIDA"]), _cumple("ALL_DONE", ["EXITOSA"]))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Unir las dos ramas

Queremos una tarea `registrar` que se ejecute después de `pedidos_plata` **o** de `sin_datos` (la rama que se haya
tomado). ¿Qué `run_if` necesita?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con `ALL_SUCCESS` nunca se ejecutaría, porque una de las dos ramas siempre queda **excluida**. `NONE_FAILED`
admite dependencias excluidas mientras ninguna haya fallado y al menos una haya tenido éxito.
</details>""")
nb.code('''
ramas = ["EXITOSA", "OMITIDA"]
print("ALL_SUCCESS:", _cumple("ALL_SUCCESS", ramas), "| NONE_FAILED:", _cumple("NONE_FAILED", ramas))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Lista fija en For each

Cambia el For each para que recorra una lista fija `["app", "web"]` en lugar del valor de tarea y ejecuta el job.
¿Cuántas iteraciones hay?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`inputs` acepta un array JSON escrito como texto. La tabla de `tienda` no se vuelve a crear.
</details>""")
nb.code('''
spec_fija = json.loads(json.dumps(SPEC))
for t in spec_fija["tasks"]:
    if t["task_key"] == "oro_por_canal":
        t["for_each_task"]["inputs"] = json.dumps(["app", "web"])
print(json.dumps([t for t in spec_fija["tasks"] if t["task_key"] == "oro_por_canal"][0]["for_each_task"], indent=1))
if not EN_DATABRICKS:
    print(ejecutar_local(spec_fija, PARAMETROS)["oro_por_canal"])
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Simular reintentos con espera

Con `simular`, calcula cuánto tarda `inestable` (2 minutos por intento) si falla dos veces, con
`min_retry_interval_millis = 10000`, y qué pasaría con `max_retries = 1`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con 2 reintentos: 3 intentos × 2 min + 2 esperas de 10 s ≈ 6,33 min y éxito. Con 1 reintento: 2 intentos y la
tarea **falla** (y todo lo que depende de ella queda omitido, salvo tareas con otro `run_if`).
</details>""")
nb.code('''
mini = {"name": "mini", "tasks": [{"task_key": "inestable", "max_retries": 2, "min_retry_interval_millis": 10000}]}
print(simular(mini, {"inestable": 2}, {"inestable": 2}))
mini["tasks"][0]["max_retries"] = 1
print(simular(mini, {"inestable": 2}, {"inestable": 2}))
''')

nb.md("Limpieza: borramos el job, las tablas y la marca de reintento.")
nb.code('''
borrar_job()
for n in ["pedidos_bronce", "clientes_plata", "pedidos_plata", "oro_ventas", "oro_canal_app", "oro_canal_tienda",
          "oro_canal_web"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_' + n)}")
Path(PARAMETROS["ruta_salidas"], PREFIJO + "_marca_reintento").unlink(missing_ok=True)
print("🧹 Job y tablas del Bloque 17 eliminados")
''')

nb.md("""
## 11. Resumen

* Parámetros del job (todas las tareas) y de la tarea; referencias dinámicas `{{job.*}}`, `{{tasks.*}}`, `{{input}}`.
* Valores de tarea para pasar metadatos entre tareas.
* If/else (`condition_task` + `outcome`) y For each (`inputs`, `concurrency`, `{{input}}`).
* `run_if` decide qué se ejecuta tras un fallo; reintentos, timeouts, alertas de duración y notificaciones.
* Repair run: repite solo lo fallido y sus dependientes.

**Siguiente:** `B17_guia_teorica.pdf` → `B17_ejercicios.ipynb` → `B17_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
