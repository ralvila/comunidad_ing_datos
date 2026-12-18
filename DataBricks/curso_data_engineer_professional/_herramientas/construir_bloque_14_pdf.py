"""Construye la guía teórica en PDF del Bloque 14 (Lakeflow Jobs para producción)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_14 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(14) / "B14_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 14<br/>Lakeflow Jobs", "Orquestación de producción: control de flujo, cómputo y reparación",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B14_teoria_jobs_avanzado</b>, que ejecuta un job definido en JSON (API 2.2) con un "
            "motor local que respeta la semántica de Lakeflow Jobs. Cubre los objetivos 1.5, 1.9, 1.10 y 8.2."))

el.append(P("1. Un job es un JSON", "h1"))
el += tabla(["Forma", "Cómo"], [
    ["UI", "Jobs & Pipelines → Create job; View as code da JSON/YAML"],
    ["API REST 2.2", "jobs/create, jobs/reset (reemplaza todo), jobs/update (parcial), jobs/run-now"],
    ["CLI", "databricks jobs create --json @job.json · run-now · repair-run"],
    ["SDK / Terraform / bundles", "La misma definición"],
], anchos=[1.6, 5.0])
el.append(figura(fig["dag"], "Figura 1. El job del bloque.", 16))

el.append(SALTO())
el.append(P("2. Control de flujo", "h1"))
el += tabla(["run_if", "Corre si…", "Si no"], [
    ["ALL_SUCCESS (defecto)", "Todas terminaron bien", "Upstream failed"],
    ["AT_LEAST_ONE_SUCCESS", "Al menos una bien", "Upstream failed"],
    ["NONE_FAILED", "Ninguna falló", "Upstream failed"],
    ["ALL_DONE", "Todas terminaron", "—"],
    ["AT_LEAST_ONE_FAILED", "Al menos una falló", "Excluded"],
    ["ALL_FAILED", "Todas fallaron", "Excluded"],
], anchos=[2.2, 2.4, 2.0])
el += lista([
    "Excluded cuenta como éxito; si todas las dependencias están excluidas, la tarea también" +
    L("Run if", DBX + "jobs/run-if") + ".",
    "Estado del job según las hojas: alguna hoja falla → Failed; fallos intermedios con hojas bien → Succeeded with failures.",
    "If/else: condition_task con op, left, right; las dependientes usan outcome 'true' o 'false'.",
    "For each: inputs (lista JSON o referencia), concurrency, {{input}}; no se anida (usa Run job).",
])
el.append(codigo('''
{"task_key": "hay_datos", "depends_on": [{"task_key": "validar"}],
 "condition_task": {"op": "GREATER_THAN",
                    "left": "{{tasks.validar.values.filas}}", "right": "0"}}
'''))

el.append(P("3. Task values y referencias", "h1"))
el += lista([
    "dbutils.jobs.taskValues.set(key, value) / get(taskKey, key, default): JSON, hasta 48 KiB.",
    "{{job.parameters.p}}, {{tasks.t.values.k}}, {{input}}, {{job.id}}, {{job.run_id}}, {{job.start_time.iso_date}}" +
    L("Referencias", DBX + "jobs/dynamic-value-references") + ".",
    "Los parámetros del job llegan a todas las tareas y pisan base_parameters del mismo nombre.",
])

el.append(SALTO())
el.append(P("4. Reintentos, timeouts, salud y reparación", "h1"))
el += lista([
    "max_retries + min_retry_interval_millis para lo transitorio; retry_on_timeout; timeout_seconds.",
    "health.rules (RUN_DURATION_SECONDS, STREAMING_BACKLOG_*) y notificaciones on_failure, "
    "on_duration_warning_threshold_exceeded, on_streaming_backlog_exceeded.",
    "max_concurrent_runs y cola para evitar solapes.",
])
el.append(figura(fig["reparar"], "Figura 2. Repair run.", 16))
el.append(P("Repair run vuelve a ejecutar las tareas fallidas y sus dependientes dentro de la misma ejecución, conserva "
            "lo exitoso y admite parámetros nuevos" + L("Repair", DBX + "jobs/repair-job-failures") + "."))

el.append(P("5. Cómputo y disparadores", "h1"))
el += tabla(["Opción", "Cuándo"], [
    ["Serverless PERFORMANCE_OPTIMIZED (defecto)", "Arranque < 1 min: frecuentes, por evento, cortos"],
    ["Serverless STANDARD", "Lotes y backfills: arranque 4-6 min, menos DBU"],
    ["Job cluster", "Runtime o librerías concretas, GPUs, configuración propia"],
    ["All-purpose", "Solo desarrollo"],
    ["Memoria alta (serverless)", "El REPL necesita 32 GB en lugar de 16 GB"],
], anchos=[2.8, 3.8])
el.append(P("Disparadores: schedule (Quartz + zona horaria), file_arrival, table_update, continuous, manual/API" +
            L("Performance modes", DBX + "compute/serverless/performance-modes") + "."))
el.append(caja("examen", "run_if y Excluded = éxito · hojas deciden el estado · condition_task + outcome · for_each_task + "
                         "{{input}} · taskValues · reset vs update · repair conserva lo exitoso · performance_target."))
el.append(caja("bien", "Job en código y Git · If/else y For each nativos · reintentos para lo transitorio · serverless "
                       "estándar para lotes · repair en lugar de relanzar."))
el.append(caja("mal", "Reintentar errores de código · ALL_DONE en la publicación · producción en all-purpose · "
                      "orquestar con un notebook gigante."))
el += seccion_casos_pdf(14, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tarea hoja", "Leaf task", "Tarea sin dependientes; decide el estado del job"],
    ["Valor de tarea", "Task value", "Dato que una tarea publica para otras"],
    ["Reparar ejecución", "Repair run", "Repetir solo lo fallido y sus dependientes"],
    ["Excluida", "Excluded", "Tarea que no corre por la condición; cuenta como éxito"],
    ["Recarga histórica", "Backfill", "Ejecutar el job para fechas pasadas"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Jobs API 2.2</i>. " + LK("docs.databricks.com/api", "https://docs.databricks.com/api/workspace/jobs"),
    "Databricks. <i>Configure task dependencies</i>. " + LK("docs.databricks.com", DBX + "jobs/run-if"),
    "Databricks. <i>Dynamic value references</i>. " + LK("docs.databricks.com", DBX + "jobs/dynamic-value-references"),
    "Databricks. <i>Troubleshoot and repair job failures</i>. " + LK("docs.databricks.com", DBX + "jobs/repair-job-failures"),
    "Databricks. <i>Performance modes for serverless</i>. " +
    LK("docs.databricks.com", DBX + "compute/serverless/performance-modes"),
])

construir(DESTINO, el, "Bloque 14 - Lakeflow Jobs", "Bloque 14 · Lakeflow Jobs para producción")
