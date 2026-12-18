"""Construye la guía teórica en PDF del Bloque 20 (monitoreo y diagnóstico)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_20 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_monitoreo" / "B20_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 20<br/>Monitoreo y diagnóstico", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B20_teoria_monitoreo</b>, que analiza un mes de historial de jobs con la "
            "estructura de las tablas del sistema y mide el sesgo de una tabla. Objetivos del examen 6.1, 6.2, 6.3 "
            "y 6.5."))

el.append(P("1. ¿Dónde mirar?", "h1"))
el += tabla(["Herramienta", "Para qué"], [
    ["Jobs &amp; Pipelines → Runs", "Lista y matriz de ejecuciones: estado, duración, desde cuándo falla"],
    ["Detalle de ejecución", "Grafo de tareas, línea de tiempo, salida y error, parámetros, Repair run"],
    ["Query Profile", "Plan y métricas de cada consulta (serverless y SQL warehouses)"],
    ["Spark UI (clásico)", "Jobs, stages, tareas, shuffle, spill, executors"],
    ["Logs", "stdout, stderr y log4j del driver y los executors"],
    ["system.lakeflow.*", "Historial de jobs, tareas y pipelines consultable con SQL"],
    ["system.query.history / billing.usage", "Consultas y consumo"],
], anchos=[2.3, 3.7])
el.append(P("En serverless no hay Spark UI: se usa el Query Profile" + L("Query profile", DBX + "sql/user/queries/query-profile") + "."))

el.append(P("2. Historial con tablas del sistema", "h1"))
el.append(codigo('''
SELECT j.name, COUNT(*) AS ejecuciones,
       COUNT_IF(r.result_state <> 'SUCCEEDED') AS no_exitosas,
       AVG(timestampdiff(SECOND, period_start_time, period_end_time)) AS seg
FROM system.lakeflow.job_run_timeline r
JOIN system.lakeflow.jobs j USING (workspace_id, job_id)
WHERE period_start_time >= current_date() - INTERVAL 30 DAYS
GROUP BY j.name
'''))
el += tabla(["Columna", "Valores"], [
    ["result_state", "SUCCEEDED, FAILED, CANCELLED, TIMED_OUT, SKIPPED, ERROR, BLOCKED"],
    ["termination_code", "SUCCESS, RUN_EXECUTION_ERROR, CLUSTER_ERROR, LIBRARY_INSTALLATION_ERROR..."],
    ["trigger_type", "CRON, FILE_ARRIVAL, TABLE, ONETIME, RETRY..."],
], anchos=[1.8, 4.2])
el.append(P("En job_task_run_timeline cada intento de tarea es una fila; los reintentos permiten distinguir errores "
            "transitorios (un reintento los arregla) de deterministas (fallan siempre)" +
            L("Jobs system tables", DBX + "admin/system-tables/jobs") + "."))

el.append(SALTO())
el.append(P("3. Diagnóstico de errores", "h1"))
el.append(figura(fig["diagnostico"], "Figura 1. Del mensaje de error a la causa probable.", 16))
el += lista([
    "<b>OOM en el driver</b>: collect(), toPandas(), broadcast de una tabla grande. Trae solo lo necesario.",
    "<b>OOM en executors</b> (<i>executor lost</i>): particiones enormes por sesgo, UDF que consumen memoria.",
    "<b>Librerías</b>: ModuleNotFoundError o versiones incompatibles; fija versiones y declara el entorno del job.",
    "<b>Arranque</b>: CLUSTER_ERROR (cuotas, tipo de instancia, init scripts); no aplica a serverless.",
    "<b>Timeout</b>: TIMED_OUT al superar timeout_seconds" + L("Repair failures", DBX + "jobs/repair-job-failures") + ".",
])

el.append(SALTO())
el.append(P("4. Spark UI: skew, shuffle y spill", "h1"))
el.append(figura(fig["skew"], "Figura 2. Duración de las tareas de un stage sin y con sesgo.", 16))
el += tabla(["Síntoma", "Problema"], [
    ["Máximo de un stage mucho mayor que la mediana", "Skew (clave caliente)"],
    ["Mucho Shuffle Read/Write; Exchange en el plan", "Shuffle costoso"],
    ["Spill (Memory) / Spill (Disk) &gt; 0", "Spill: la partición no cabe en memoria"],
    ["Miles de tareas diminutas", "Archivos pequeños"],
], anchos=[3.4, 2.6])
el.append(codigo('''
# filas por partición
df.repartition(8, "id_cliente").groupBy(F.spark_partition_id()).count()
# claves calientes
df.groupBy("id_cliente").count().orderBy(F.desc("count"))
'''))
el.append(P("Soluciones en el Bloque 21: AQE, salting, broadcast, OPTIMIZE y liquid clustering" +
            L("Spark UI guide", DBX + "optimizations/spark-ui-guide/") + "."))

el.append(P("5. Notificaciones y salud", "h1"))
el.append(codigo('''
email_notifications:
  on_failure: [equipo@empresa.example]
  on_duration_warning_threshold_exceeded: [equipo@empresa.example]
health:
  rules:
    - {metric: RUN_DURATION_SECONDS, op: GREATER_THAN, value: 1800}
timeout_seconds: 3600
'''))
el.append(P("La regla de salud avisa; timeout_seconds cancela" + L("Notifications", DBX + "jobs/notifications") + "."))

el.append(SALTO())
el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Aviso de fallo y de duración en producción · reintentos solo para errores transitorios · "
                       "versiones fijadas · revisar system.lakeflow con SQL."))
el.append(caja("mal", "collect/toPandas de tablas grandes · subir memoria sin buscar el sesgo · reintentos que "
                      "esconden errores de datos · librerías sin versión."))
el.append(caja("examen", "Tarea lenta entre rápidas → skew. Spill &gt; 0 → spill. Exchange → shuffle. "
                         "OutOfMemoryError en driver → collect. CLUSTER_ERROR → arranque. Serverless → Query Profile."))

el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Sesgo", "Skew", "Pocas claves concentran los datos"],
    ["Barajado", "Shuffle", "Intercambio de datos entre máquinas"],
    ["Derrame", "Spill", "Datos que pasan de memoria a disco"],
    ["Falta de memoria", "Out of memory (OOM)", "El proceso supera su memoria"],
    ["Historial de ejecuciones", "Run history", "Lista de ejecuciones de un job"],
    ["Regla de salud", "Health rule", "Umbral que dispara un aviso"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Jobs system table reference</i>. " + LK("docs.databricks.com", DBX + "admin/system-tables/jobs"),
    "Databricks. <i>Diagnose cost and performance issues using the Spark UI</i>. " +
    LK("docs.databricks.com", DBX + "optimizations/spark-ui-guide/"),
    "Databricks. <i>Monitoring and observability for Lakeflow Jobs</i>. " + LK("docs.databricks.com", DBX + "jobs/monitor"),
])

construir(DESTINO, el, "Bloque 20 - Monitoreo y diagnóstico", "Bloque 20 · Monitoreo y diagnóstico")
