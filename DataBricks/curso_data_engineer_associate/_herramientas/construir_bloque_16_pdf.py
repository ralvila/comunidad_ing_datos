"""Construye la guía teórica en PDF del Bloque 16 (Lakeflow Jobs I)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_16 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_lakeflow_jobs" / "B16_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 16<br/>Lakeflow Jobs I", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B16_teoria_lakeflow_jobs</b>, que crea y ejecuta un job real en Databricks (y lo "
            "ejecuta en local con el mismo código). Objetivos del examen 4.2, 4.3 y 4.4. Antes: Databricks Workflows."))

el.append(P("1. Conceptos", "h1"))
el += tabla(["Concepto", "Qué es"], [
    ["Job", "Tareas + dependencias + parámetros + disparador + notificaciones + permisos"],
    ["Tarea (task)", "Unidad de trabajo: notebook, script, SQL, pipeline, otro job..."],
    ["Dependencia", "depends_on: forma un DAG (grafo dirigido sin ciclos)"],
    ["Ejecución (run)", "Una ejecución del job, con una ejecución por tarea"],
], anchos=[1.6, 4.4])
el.append(figura(fig["dag"], "Figura 1. DAG del job del bloque: paralelismo y camino crítico.", 16))
el.append(P("Las tareas sin dependencias pendientes corren en paralelo; la duración del job es la del <b>camino "
            "crítico</b>" + L("Lakeflow Jobs", DBX + "jobs/") + "."))

el.append(SALTO())
el.append(P("2. Tipos de tarea", "h1"))
el += tabla(["Tipo", "Ejecuta"], [
    ["Notebook", "Un notebook del workspace o de Git"],
    ["Python script / wheel", "Un .py o un paquete .whl"],
    ["SQL", "Consulta, archivo .sql, dashboard o alerta en un SQL warehouse"],
    ["Pipeline", "Una actualización de un pipeline declarativo"],
    ["dbt", "Un proyecto dbt"],
    ["Run Job", "Otro job"],
    ["If/else, For each", "Control de flujo (Bloque 17)"],
    ["JAR, Spark Submit", "Java/Scala (no en serverless)"],
], anchos=[1.8, 4.2])
el.append(P("Configuración de tareas" + L("Task types", DBX + "jobs/configure-task") + "."))

el.append(P("3. Un job como JSON", "h1"))
el.append(codigo('''
{"name": "curso_de_b16", "max_concurrent_runs": 1,
 "parameters": [{"name": "prefijo", "default": "b16"}],
 "tasks": [
   {"task_key": "bronce_pedidos",
    "notebook_task": {"notebook_path": ".../bronce_pedidos"}},
   {"task_key": "pedidos_plata",
    "notebook_task": {"notebook_path": ".../pedidos_plata"},
    "depends_on": [{"task_key": "bronce_pedidos"}]}],
 "schedule": {"quartz_cron_expression": "0 30 6 * * ?", "timezone_id": "America/Bogota",
              "pause_status": "PAUSED"}}
'''))
el.append(P("Los parámetros del job llegan a los notebooks como widgets (dbutils.widgets.get). El mismo JSON aparece "
            "en la API 2.2, en <i>View as code</i> y, en YAML, en los bundles."))

el.append(SALTO())
el.append(P("4. Cómputo", "h1"))
el += tabla(["Opción", "Cuándo"], [
    ["Serverless", "Recomendado; el único en Free Edition (estándar u optimizado para rendimiento)"],
    ["Job cluster", "Se crea y destruye con la ejecución; varias tareas pueden compartirlo"],
    ["All-purpose cluster", "Solo pruebas: más caro y compartido"],
    ["SQL warehouse", "Tareas SQL"],
], anchos=[1.6, 4.4])
el.append(P("Serverless para jobs" + L("Serverless jobs", DBX + "jobs/run-serverless-jobs") +
            ". Límite de Free Edition: 5 tareas en ejecución a la vez."))

el.append(P("5. Programación y disparadores", "h1"))
el.append(figura(fig["disparadores"], "Figura 2. Formas de iniciar un job.", 15))
el += tabla(["Cron Quartz", "Significado"], [
    ["0 30 6 * * ?", "Todos los días a las 6:30"],
    ["0 0 6 ? * MON-FRI", "Lunes a viernes a las 6:00"],
    ["0 0 */4 * * ?", "Cada 4 horas"],
    ["0 15 2 1 * ?", "El día 1 de cada mes a las 2:15"],
], anchos=[2.2, 3.8])
el += lista([
    "Campos: segundos, minutos, horas, día del mes, mes, día de la semana [año]; <b>?</b> en uno de los dos días.",
    "Siempre con timezone_id; PAUSED desactiva sin borrar" + L("Triggers", DBX + "jobs/triggers") + ".",
    "<b>Llegada de archivos</b>: volumen o ubicación externa de UC" +
    L("File arrival", DBX + "jobs/file-arrival-triggers") + ".",
    "<b>Actualización de tablas</b>: hasta 25 tablas de UC, cualquiera o todas" +
    L("Table update", DBX + "jobs/trigger-table-update") + ".",
    "Opciones: min_time_between_triggers_seconds y wait_after_last_change_seconds.",
    "<b>Continuo</b>: al acabar una ejecución empieza otra.",
])

el.append(SALTO())
el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Una tarea por paso lógico · paralelizar lo independiente · serverless o job clusters · "
                       "parámetros del job · max_concurrent_runs = 1 si escribe en las mismas tablas · jobs como código."))
el.append(caja("mal", "Un notebook gigante · programar cada 5 minutos en vez de usar llegada de archivos · "
                      "all-purpose en producción · cron sin zona horaria."))
el.append(caja("examen", "Pipeline task = pipeline declarativo; Run Job = otro job. Cron Quartz empieza por segundos. "
                         "File arrival = volumen/ubicación externa; table update = tablas UC. Duración = camino crítico."))

el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tarea", "Task", "Unidad de trabajo del job"],
    ["Ejecución", "Run", "Una ejecución concreta del job"],
    ["Grafo acíclico dirigido", "DAG", "Dependencias sin ciclos"],
    ["Disparador", "Trigger", "Lo que inicia una ejecución"],
    ["Programación", "Schedule", "Ejecución a horas fijas (cron)"],
    ["Camino crítico", "Critical path", "Cadena más larga del DAG"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Lakeflow Jobs</i>. " + LK("docs.databricks.com", DBX + "jobs/"),
    "Databricks. <i>Automating jobs with schedules and triggers</i>. " + LK("docs.databricks.com", DBX + "jobs/triggers"),
    "Databricks. <i>Jobs API 2.2</i>. " + LK("docs.databricks.com", "https://docs.databricks.com/api/workspace/jobs"),
    "Quartz Scheduler. <i>Cron Trigger Tutorial</i>. " +
    LK("quartz-scheduler.org", "https://www.quartz-scheduler.org/documentation/quartz-2.3.0/tutorials/crontrigger.html"),
])

construir(DESTINO, el, "Bloque 16 - Lakeflow Jobs I", "Bloque 16 · Lakeflow Jobs I")
