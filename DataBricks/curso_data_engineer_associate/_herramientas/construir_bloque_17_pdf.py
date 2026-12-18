"""Construye la guía teórica en PDF del Bloque 17 (Lakeflow Jobs II)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_17 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_jobs_control_flujo" / "B17_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 17<br/>Lakeflow Jobs II", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B17_teoria_jobs_control_flujo</b>. Objetivos del examen 4.1 y 4.2, y parte de "
            "6.1 y 6.2 (historial y reparación)."))
el.append(figura(fig["flujo"], "Figura 1. El job del bloque: if/else, For each, reintentos y run_if.", 16))

el.append(P("1. Parámetros y referencias dinámicas", "h1"))
el += tabla(["Referencia", "Valor"], [
    ["{{job.run_id}}, {{job.id}}", "Identificadores"],
    ["{{job.start_time.iso_date}}", "Fecha de inicio (también iso_datetime, year, is_weekday...)"],
    ["{{job.parameters.x}}", "Parámetro x del job"],
    ["{{tasks.t.values.v}}", "Valor de tarea v publicado por t"],
    ["{{tasks.t.result_state}}", "success, failed, excluded..."],
    ["{{input}}", "Elemento actual de un For each"],
], anchos=[2.4, 3.6])
el.append(P("Parámetros del job: todas las tareas; base_parameters: una tarea. Ambos se leen con "
            "dbutils.widgets.get" + L("Dynamic value references", DBX + "jobs/dynamic-value-references") + "."))

el.append(SALTO())
el.append(P("2. Valores de tarea, If/else y For each", "h1"))
el.append(codigo('''
dbutils.jobs.taskValues.set(key="filas", value=1733)
dbutils.jobs.taskValues.get(taskKey="revisar", key="filas", default=0, debugValue=0)

{"task_key": "hay_datos", "condition_task": {"op": "GREATER_THAN",
   "left": "{{tasks.revisar.values.filas}}", "right": "0"}}
{"task_key": "plata", "depends_on": [{"task_key": "hay_datos", "outcome": "true"}]}

{"task_key": "oro_por_canal", "for_each_task": {
   "inputs": "{{tasks.revisar.values.canales}}", "concurrency": 3,
   "task": {"task_key": "oro_iter", "notebook_task": {"notebook_path": "oro_canal",
            "base_parameters": {"canal": "{{input}}"}}}}}
'''))
el += lista([
    "Valores de tarea: metadatos pequeños; los datos van en tablas" + L("Task values", DBX + "jobs/task-values") + ".",
    "If/else: EQUAL_TO, NOT_EQUAL, GREATER_THAN(_OR_EQUAL), LESS_THAN(_OR_EQUAL); la rama no tomada queda "
    "<b>excluida</b>" + L("If/else", DBX + "jobs/if-else") + ".",
    "For each: éxito solo si todas las iteraciones lo tienen; concurrency limita el paralelismo" +
    L("For each", DBX + "jobs/for-each") + ".",
])

el.append(SALTO())
el.append(P("3. run_if", "h1"))
el += tabla(["run_if", "Se ejecuta si..."], [
    ["ALL_SUCCESS (defecto)", "Todas las dependencias tuvieron éxito"],
    ["AT_LEAST_ONE_SUCCESS", "Al menos una tuvo éxito"],
    ["NONE_FAILED", "Ninguna falló y al menos una tuvo éxito (une ramas de un if/else)"],
    ["ALL_DONE", "Todas terminaron (limpieza)"],
    ["AT_LEAST_ONE_FAILED", "Al menos una falló (avisos)"],
    ["ALL_FAILED", "Todas fallaron"],
], anchos=[2.2, 3.8])
el.append(P("Run if dependencies" + L("run_if", DBX + "jobs/run-if") + ". Ojo: una tarea <b>omitida</b> no cuenta "
            "como fallida; un aviso debe depender de todas las tareas que pueden fallar."))

el.append(P("4. Reintentos, timeouts y notificaciones", "h1"))
el += tabla(["Opción", "JSON"], [
    ["Reintentos", "max_retries, min_retry_interval_millis, retry_on_timeout"],
    ["Timeout", "timeout_seconds (tarea o job)"],
    ["Alerta de duración", "health.rules: RUN_DURATION_SECONDS GREATER_THAN n"],
    ["Notificaciones", "email_notifications / webhook_notifications: on_start, on_success, on_failure, "
                       "on_duration_warning_threshold_exceeded"],
    ["Cola", "queue.enabled: espera en vez de omitir si se alcanza max_concurrent_runs"],
], anchos=[1.7, 4.3])
el.append(caja("alerta", "Los reintentos solo sirven para fallos transitorios: un error de código o de datos se "
                         "repite igual en cada intento."))

el.append(SALTO())
el.append(P("5. Reparar una ejecución", "h1"))
el.append(figura(fig["reparar"], "Figura 2. Repair run.", 15))
el.append(P("<b>Repair run</b> vuelve a ejecutar las tareas fallidas y sus dependientes, conserva el resto y permite "
            "cambiar parámetros; queda en el historial de la misma ejecución" +
            L("Repair", DBX + "jobs/repair-job-failures") + "."))

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Parámetros con {{job.start_time.iso_date}} · valores de tarea para decisiones · if/else para "
                       "saltarse trabajo · reintentos para lo transitorio · reparar en vez de relanzar · tareas "
                       "idempotentes."))
el.append(caja("mal", "Datos grandes como valores de tarea · muchos reintentos para tapar errores · relanzar todo · "
                      "notificar on_success a todo el equipo."))
el.append(caja("examen", "taskValues.set/get · condition_task + outcome · for_each_task con {{input}} · run_if · "
                         "Repair run = fallidas y dependientes."))

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Valor de tarea", "Task value", "Dato pequeño que una tarea publica"],
    ["Referencia dinámica", "Dynamic value reference", "{{...}} que se sustituye al ejecutar"],
    ["Condición", "If/else condition task", "Ramifica según una comparación"],
    ["Bucle", "For each task", "Repite una tarea por elemento"],
    ["Reintento", "Retry", "Nuevo intento tras un fallo"],
    ["Reparar", "Repair run", "Repetir solo lo fallido"],
], anchos=[1.9, 2.2, 1.9])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Control the flow of tasks within Lakeflow Jobs</i>. " + LK("docs.databricks.com", DBX + "jobs/control-flow"),
    "Databricks. <i>Use task values to pass information between tasks</i>. " + LK("docs.databricks.com", DBX + "jobs/task-values"),
    "Databricks. <i>Troubleshoot and repair job failures</i>. " + LK("docs.databricks.com", DBX + "jobs/repair-job-failures"),
    "Databricks. <i>Add notifications on a job</i>. " + LK("docs.databricks.com", DBX + "jobs/notifications"),
])

construir(DESTINO, el, "Bloque 17 - Lakeflow Jobs II", "Bloque 17 · Lakeflow Jobs II")
