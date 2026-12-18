"""Construye la guía teórica en PDF del Bloque 14 (pipelines declarativos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_14 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_pipelines_declarativos" / "B14_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 14<br/>Lakeflow Spark Declarative Pipelines", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B14_teoria_pipelines_declarativos</b>, que crea y ejecuta un pipeline real en "
            "Databricks (y lo emula en local). Objetivos del examen: 2.1, 2.3, 3.1, 3.6 y 3.7. Nombres anteriores: "
            "Delta Live Tables (DLT) y Lakeflow Declarative Pipelines; APPLY CHANGES INTO es el nombre antiguo de "
            "AUTO CDC."))

el.append(P("1. Declarativo frente a imperativo", "h1"))
el.append(P("En un pipeline declarativo describes <b>qué</b> tablas quieres y con qué consulta; Lakeflow deduce el "
            "grafo, gestiona checkpoints y estado, reintenta y pone el cómputo" +
            L("Lakeflow Spark Declarative Pipelines", DBX + "ldp/") + "."))
el += tabla(["Concepto", "Qué es"], [
    ["Pipeline", "Archivos de código (SQL o Python) + configuración (catálogo, esquema, cómputo, modo)"],
    ["Actualización (update)", "Una ejecución: crea o refresca las tablas"],
    ["Dataset", "Streaming table, vista materializada o vista"],
    ["Flujo (flow)", "Consulta que escribe en un dataset; una streaming table admite varios"],
], anchos=[1.6, 4.4])
el.append(figura(fig["grafo"], "Figura 1. Grafo (DAG) del pipeline del bloque.", 16))

el.append(SALTO())
el.append(P("2. Streaming tables y vistas materializadas", "h1"))
el.append(figura(fig["st_mv"], "Figura 2. Cuándo usar cada tipo de dataset.", 15))
el += lista([
    "<b>Streaming table</b>: ingesta (bronce), destino de AUTO CDC, fuentes append-only.",
    "<b>Vista materializada</b>: transformaciones, joins, DISTINCT, agregados (plata y oro).",
    "<b>Vista temporal</b>: paso intermedio, no se publica. <b>Vista</b>: se publica, no guarda datos.",
    "Ambas se pueden crear también desde Databricks SQL, fuera de un pipeline" +
    L("Streaming tables", DBX + "ldp/streaming-tables") + ".",
])

el.append(P("3. El código en SQL", "h1"))
el.append(codigo('''
CREATE OR REFRESH STREAMING TABLE pedidos_bronce AS
SELECT *, _metadata.file_name AS _archivo
FROM STREAM read_files('/Volumes/.../pedidos', format => 'json');

CREATE OR REFRESH MATERIALIZED VIEW pedidos_plata (
  CONSTRAINT cliente_informado EXPECT (id_cliente IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT total_positivo EXPECT (total > 0)
) AS SELECT DISTINCT id_pedido, lower(trim(canal)) AS canal, ... FROM pedidos_bronce;

CREATE OR REFRESH STREAMING TABLE clientes_scd2;
CREATE FLOW flujo_scd2 AS AUTO CDC INTO clientes_scd2
FROM STREAM(clientes_cdc_bronce)
KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia
COLUMNS * EXCEPT (operacion, _archivo)
STORED AS SCD TYPE 2;
'''))
el.append(P("Expectativas: sin cláusula = <b>warn</b> (cuenta y deja pasar), <b>DROP ROW</b> (descarta), "
            "<b>FAIL UPDATE</b> (detiene la actualización)" + L("Expectations", DBX + "ldp/expectations") + "."))

el.append(SALTO())
el.append(P("4. El mismo pipeline en Python", "h1"))
el.append(codigo('''
from pyspark import pipelines as dp            # antes: import dlt

@dp.table                                       # streaming table si devuelve readStream
def pedidos_bronce():
    return (spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json").load(RUTA))

@dp.materialized_view
@dp.expect_or_drop("cliente_informado", "id_cliente IS NOT NULL")
def pedidos_plata():
    return spark.read.table("pedidos_bronce").distinct()

dp.create_streaming_table("clientes_scd2")
dp.create_auto_cdc_flow(target="clientes_scd2", source="clientes_cdc_bronce",
                        keys=["id_cliente"], sequence_by="secuencia",
                        apply_as_deletes=F.expr("operacion = 'DELETE'"),
                        stored_as_scd_type=2)
'''))

el.append(P("5. AUTO CDC: SCD 1 y SCD 2", "h1"))
el += tabla(["Cliente", "Cambios (secuencia)", "SCD 1", "SCD 2"], [
    ["499", "UPDATE 14, DELETE 55", "No está", "1 fila: 14 → 55"],
    ["239", "UPDATE 48, DELETE 60, UPDATE 82", "Último valor", "48 → 60 y 82 → NULL"],
    ["446", "DELETE 23, UPDATE 49", "Último valor", "49 → NULL"],
], anchos=[0.8, 2.4, 1.2, 1.6])
el += lista([
    "Ordena por <b>SEQUENCE BY</b>, no por orden de llegada; un cambio más antiguo que el guardado se ignora.",
    "En SCD 2, un DELETE <b>cierra</b> la versión vigente (__END_AT); no crea fila. Vigente = __END_AT IS NULL" +
    L("AUTO CDC", DBX + "ldp/cdc") + ".",
    "TRACK HISTORY ON * EXCEPT (cols): los cambios solo en esas columnas no crean versión nueva.",
])

el.append(SALTO())
el.append(P("6. Ejecutar, configurar y monitorizar", "h1"))
el += tabla(["Opción", "Valores", "Efecto"], [
    ["Ejecución", "Triggered / Continuous", "Procesa y para / se queda procesando"],
    ["Modo", "Development / Production", "Sin reintentos y cómputo reutilizado / con reintentos"],
    ["Actualización", "Refresh / Full refresh", "Incremental / vacía y reprocesa todo"],
    ["Protección", "pipelines.reset.allowed = false", "La tabla no se vacía con full refresh"],
], anchos=[1.3, 2.2, 2.5])
el.append(P("El <b>event log</b> guarda inicio y fin de cada actualización, filas por flujo, métricas de expectativas "
            "y errores; se consulta con <font face='Courier'>event_log('&lt;id&gt;')</font>" +
            L("Event log", DBX + "ldp/monitor-event-logs") + ". En la interfaz: Jobs &amp; Pipelines → pipeline → "
            "grafo, Dry run y Run pipeline. Para programarlo, añádelo como tarea de un Lakeflow Job."))

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "ST para ingesta y CDC · MV para transformaciones y agregados · expectativas en plata · "
                       "AUTO CDC con SEQUENCE BY · parámetros en la configuración · production con reintentos."))
el.append(caja("mal", "Leer con STREAM() una tabla con UPDATE/DELETE · full refresh de bronce si ya no están los "
                      "archivos · modo continuous cuando bastan ejecuciones programadas."))
el.append(caja("examen", "ST = cada fila una vez; MV = siempre correcta. Expectativas: warn, DROP ROW, FAIL UPDATE. "
                         "AUTO CDC: KEYS, SEQUENCE BY, APPLY AS DELETE WHEN, STORED AS SCD TYPE 1|2 "
                         "(__START_AT, __END_AT)."))

el.append(SALTO())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Pipeline declarativo", "Declarative pipeline", "Declaras tablas; el motor decide cómo"],
    ["Tabla de streaming", "Streaming table", "Procesa cada fila una vez"],
    ["Vista materializada", "Materialized view", "Resultado precalculado siempre correcto"],
    ["Flujo", "Flow", "Consulta que escribe en un dataset"],
    ["Expectativa", "Expectation", "Regla de calidad con acción"],
    ["Actualización completa", "Full refresh", "Vacía y reprocesa todo"],
    ["Registro de eventos", "Event log", "Historial y métricas del pipeline"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Lakeflow Spark Declarative Pipelines</i>. " + LK("docs.databricks.com", DBX + "ldp/"),
    "Databricks. <i>The AUTO CDC APIs</i>. " + LK("docs.databricks.com", DBX + "ldp/cdc"),
    "Databricks. <i>Manage data quality with pipeline expectations</i>. " + LK("docs.databricks.com", DBX + "ldp/expectations"),
    "Databricks. <i>Monitor pipelines with the event log</i>. " + LK("docs.databricks.com", DBX + "ldp/monitor-event-logs"),
])

construir(DESTINO, el, "Bloque 14 - Pipelines declarativos", "Bloque 14 · Pipelines declarativos")
