"""Construye la guía teórica en PDF del Bloque 15 (monitoreo de jobs y pipelines y alertas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_15 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(15) / "B15_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 15<br/>Monitoreo y alertas", "Jobs, pipelines, alertas SQL y calidad de datos",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B15_teoria_monitoreo_alertas</b>, que recorre un historial de ejecuciones con la forma "
            "de la Jobs API, investiga un fallo, evalúa alertas SQL y perfila una tabla. Cubre los objetivos 4.2, 4.4 y 4.5."))

el.append(P("1. Dónde mirar", "h1"))
el += tabla(["Herramienta", "Para qué"], [
    ["Página del job", "Ejecuciones, vista de matriz, duración, timeline, backlog"],
    ["Página del pipeline", "Grafo, flujos, calidad, event log"],
    ["API REST / CLI / SDK", "Automatizar: guardias, informes, integraciones"],
    ["Tablas de sistema (Bloque 16)", "Toda la cuenta en SQL"],
    ["Alertas SQL", "Avisar cuando una consulta cumple una condición"],
], anchos=[2.2, 4.4])

el.append(P("2. Jobs API", "h1"))
el.append(figura(fig["paginas"], "Figura 1. runs/list devuelve páginas de hasta 25 ejecuciones.", 16))
el.append(codigo('''
r = api_get("/api/2.2/jobs/runs/list", job_id=123, limit=25)
while r.get("has_more"):
    r = api_get("/api/2.2/jobs/runs/list", job_id=123, limit=25,
                page_token=r["next_page_token"])
'''))
el += lista([
    "runs/get: estado de cada tarea y su run_id; runs/get-output: error, error_trace y salida, por tarea" +
    L("Jobs API", "https://docs.databricks.com/api/workspace/jobs") + ".",
    "CLI: databricks jobs list-runs · get-run · get-run-output. SDK: w.jobs.list_runs() pagina solo.",
    "Pipelines API: /api/2.0/pipelines/{id}, /updates, /events; el detalle de calidad en event_log() (Bloque 11).",
])

el.append(SALTO())
el.append(P("3. Alertas de Databricks SQL", "h1"))
el.append(figura(fig["alerta"], "Figura 2. Evaluación de una alerta.", 16))
el += lista([
    "Cada alerta tiene su propia consulta, un horario (cron Quartz) y un SQL warehouse" +
    L("Alerts", DBX + "sql/user/alerts/") + ".",
    "Valor: primera fila de una columna o agregación (suma, media…). Operador y umbral.",
    "Estados: OK, TRIGGERED, ERROR. Estado configurable para resultado vacío.",
    "Notificación al disparar; opcional renotificar y avisar al volver a OK; plantillas; destinos del workspace.",
    "Tarea SQL alert en un job para ramificar según la alerta.",
])

el.append(P("4. Notificaciones", "h1"))
el += lista([
    "Jobs: on_start, on_success, on_failure, on_duration_warning_threshold_exceeded, on_streaming_backlog_exceeded.",
    "health.rules: RUN_DURATION_SECONDS y STREAMING_BACKLOG_BYTES / _RECORDS / _SECONDS / _FILES.",
    "Destinos de notificación (correo, Slack, Teams, PagerDuty, webhook) creados por un admin y reutilizables.",
])

el.append(SALTO())
el.append(P("5. Calidad: anomaly detection y data profiling", "h1"))
el += tabla(["", "Anomaly detection", "Data profiling"], [
    ["Alcance", "Esquema o catálogo", "Una tabla"],
    ["Vigila", "Frescura y completitud", "Nulos, distribuciones, deriva, modelos"],
    ["Configura", "Un clic; aprende el patrón", "Snapshot, TimeSeries o Inference"],
    ["Resultado", "Estado por tabla", "Tablas de métricas de perfil y de deriva + tablero"],
], anchos=[1.4, 2.6, 2.6])
el.append(P("Ambos corren en serverless (producto DATA_QUALITY_MONITORING). Sobre sus tablas se montan alertas SQL" +
            L("Data quality monitoring", DBX + "data-quality-monitoring") + "."))
el.append(caja("examen", "runs/list pagina · runs/get-output por tarea · alertas OK/TRIGGERED/ERROR y resultado vacío · "
                         "health rules · anomaly detection = frescura y completitud · profiling = perfil y deriva."))
el.append(caja("bien", "Matriz para un job, sistema/API para muchos · leer el error antes de reintentar · alertas con "
                       "aviso al volver a OK · anomaly detection por esquema."))
el.append(caja("mal", "Revisar a mano · solo la primera página · renotificar sin control · monitoreo en lugar de "
                      "expectations."))
el += seccion_casos_pdf(15, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Vista de matriz", "Matrix view", "Estado de cada tarea en cada ejecución"],
    ["Paginación", "Pagination", "Respuestas por páginas con un token"],
    ["Destino de notificación", "Notification destination", "Canal reutilizable para avisos"],
    ["Frescura", "Freshness", "Cuán reciente es la última actualización"],
    ["Deriva", "Drift", "Cambio de una métrica entre ventanas"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Monitoring and observability for Lakeflow Jobs</i>. " + LK("docs.databricks.com", DBX + "jobs/monitor"),
    "Databricks. <i>Jobs API 2.2</i>. " + LK("docs.databricks.com/api", "https://docs.databricks.com/api/workspace/jobs"),
    "Databricks. <i>Databricks SQL alerts</i>. " + LK("docs.databricks.com", DBX + "sql/user/alerts/"),
    "Databricks. <i>Data quality monitoring</i>. " + LK("docs.databricks.com", DBX + "data-quality-monitoring"),
])

construir(DESTINO, el, "Bloque 15 - Monitoreo y alertas", "Bloque 15 · Monitoreo de jobs y pipelines y alertas")
