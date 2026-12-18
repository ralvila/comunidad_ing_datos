"""Construye la guía teórica en PDF del Bloque 9 (pipelines declarativos para producción)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_09 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(9) / "B09_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 9<br/>Pipelines declarativos para producción", "Lakeflow Spark Declarative Pipelines",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B09_teoria_pipelines_declarativos</b>, que ejecuta un pipeline en Python con tres "
            "orígenes, un histórico, expectativas y una vista materializada. Cubre los objetivos 1.4, 1.6 y 1.8."))

el.append(P("1. Pipeline o Structured Streaming", "h1"))
el += tabla(["Necesidad", "Pipeline", "Structured Streaming"], [
    ["Muchas tablas con dependencias", "Grafo automático", "Orden manual"],
    ["Calidad con métricas", "Expectations + event log", "Código propio"],
    ["CDC / SCD2", "AUTO CDC", "foreachBatch + MERGE"],
    ["Lógica arbitraria por lote", "Limitado (sinks)", "foreachBatch"],
    ["Estado personalizado", "No", "transformWithState"],
], anchos=[2.2, 1.9, 1.9])
el.append(P("Referencia" + L("Pipelines", DBX + "ldp/") + "."))

el.append(P("2. Tipos de datasets", "h1"))
el += tabla(["", "Streaming table", "Vista materializada"], [
    ["Procesa", "Solo lo nuevo", "Resultado completo (incremental si puede)"],
    ["Origen", "Append-only", "Cualquiera"],
    ["Cambio de consulta", "Solo filas nuevas", "Recalcula en el siguiente refresco"],
    ["Uso", "Bronce, plata append, CDC", "Joins, agregados, oro"],
], anchos=[1.6, 2.2, 2.2])
el.append(P("El refresco incremental de vistas materializadas requiere serverless" +
            L("Incremental refresh", DBX + "optimizations/incremental-refresh") + "."))

el.append(SALTO())
el.append(P("3. Código Python del pipeline", "h1"))
el.append(figura(fig["grafo"], "Figura 1. Grafo del pipeline del bloque.", 16))
el.append(codigo('''
from pyspark import pipelines as dp
MINIMO = float(spark.conf.get("curso.monto_minimo", "0"))

dp.create_streaming_table("pedidos_bronce")

@dp.append_flow(target="pedidos_bronce")
def web(): return spark.readStream.format("cloudFiles")...

@dp.append_flow(target="pedidos_bronce", once=True)   # backfill
def historico(): return spark.read.json(".../historico")

@dp.table(name="pedidos_plata")
@dp.expect_or_drop("monto_minimo", f"monto > {MINIMO}")
def plata(): return spark.readStream.table("pedidos_bronce")

@dp.materialized_view(name="ventas_ciudad")
def oro(): return spark.read.table("pedidos_plata").groupBy(...)
'''))
el.append(P("Flujos y backfill" + L("Flows", DBX + "ldp/flows") + "; API de Python" +
            L("Python", DBX + "ldp/developer/python-dev") + "."))

el.append(SALTO())
el.append(P("4. Cambios de código y full refresh", "h1"))
el.append(figura(fig["semantica"], "Figura 2. Cambiar la regla de una streaming table.", 15))
el += tabla(["Opción", "Efecto"], [
    ["Actualización normal", "Lo nuevo en streaming tables; refresco de vistas materializadas"],
    ["full_refresh=True", "Todo desde cero (incluye flujos once)"],
    ["full_refresh_selection", "Solo esas tablas desde cero"],
    ["refresh_selection", "Actualización normal de esas tablas"],
    ["pipelines.reset.allowed = false", "Prohíbe el full refresh de la tabla"],
], anchos=[2.4, 3.6])
el.append(caja("alerta", "Un full refresh de bronce pierde datos si el origen ya no los conserva (Kafka, archivos "
                         "borrados)" + L("Updates", DBX + "ldp/updates") + "."))

el.append(P("5. Producción", "h1"))
el += lista([
    "Triggered + programación (o tarea de job) salvo latencia de segundos; continuous solo si hace falta.",
    "Modo production: reintentos y reinicios; development: cómputo reutilizado, sin reintentos.",
    "Serverless; run as service principal; parámetros en configuration por entorno (bundles).",
    "Sinks: dp.create_sink para Kafka o Delta externa; foreach_batch_sink para lógica a medida" +
    L("Sinks", DBX + "ldp/ldp-sinks") + ".",
])
el.append(caja("examen", "ST = solo lo nuevo; MV = siempre correcta. append_flow = varios orígenes; once = backfill. "
                         "Cambio en una ST → solo filas nuevas salvo full refresh."))
el.append(caja("bien", "ST para ingesta · MV para agregados · flujos separados por origen · parámetros · reset.allowed en "
                       "bronces irrecuperables."))
el.append(caja("mal", "MV para ingerir archivos · ST sobre tablas con UPDATE · continuous para datos diarios · full "
                      "refresh de bronce sin respaldo."))
el += seccion_casos_pdf(9, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tabla de streaming", "Streaming table", "Tabla que procesa cada fila nueva una vez"],
    ["Vista materializada", "Materialized view", "Resultado guardado de una consulta"],
    ["Flujo", "Flow", "Consulta que escribe en un dataset"],
    ["Carga histórica", "Backfill", "Carga única de datos antiguos"],
    ["Recarga completa", "Full refresh", "Vaciar y recalcular una tabla"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Lakeflow Spark Declarative Pipelines</i>. " + LK("docs.databricks.com", DBX + "ldp/"),
    "Databricks. <i>Flows</i>. " + LK("docs.databricks.com", DBX + "ldp/flows"),
    "Databricks. <i>Incremental refresh for materialized views</i>. " +
    LK("docs.databricks.com", DBX + "optimizations/incremental-refresh"),
    "Databricks. <i>Run an update</i>. " + LK("docs.databricks.com", DBX + "ldp/updates"),
])

construir(DESTINO, el, "Bloque 9 - Pipelines declarativos", "Bloque 9 · Pipelines declarativos para producción")
