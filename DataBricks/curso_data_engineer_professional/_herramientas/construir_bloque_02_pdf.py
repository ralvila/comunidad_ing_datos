"""Construye la guía teórica en PDF del Bloque 2 (streaming con estado)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_02 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(2) / "B02_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 2<br/>Structured Streaming con estado", "Watermarks, modos de salida, foreachBatch y joins",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B02_teoria_streaming_estado</b>, que procesa visitas y pedidos lote a lote para "
            "ver cómo avanzan el watermark y el estado. Objetivo 1.12: watermarks, modos de salida, foreachBatch y "
            "checkpoints."))

el.append(P("1. Micro-lotes y checkpoints", "h1"))
el += tabla(["Carpeta", "Contenido"], [
    ["offsets/", "Qué datos de la fuente forman cada micro-lote (se escribe antes de procesar)"],
    ["commits/", "Micro-lotes terminados"],
    ["state/", "Estado de agregaciones, joins y deduplicación"],
    ["sources/, metadata", "Archivos vistos e id de la consulta"],
], anchos=[1.5, 4.5])
el.append(P("Fuente re-legible + checkpoint + destino idempotente (Delta) = exactly-once" +
            L("Streaming concepts", DBX + "structured-streaming/concepts") + ". Un checkpoint pertenece a una sola "
            "consulta; cambiar la lógica con estado suele exigir uno nuevo."))
el += tabla(["Trigger", "Comportamiento"], [
    ["por defecto", "Micro-lotes seguidos"],
    ["processingTime='1 minute'", "Un micro-lote por intervalo"],
    ["availableNow=True", "Todo lo pendiente (respetando límites) y para; admitido en serverless"],
    ["once=True", "Todo en un lote y para (obsoleto)"],
    ["realTime", "Real-time mode de Databricks: milisegundos"],
], anchos=[2.2, 3.8])

el.append(SALTO())
el.append(P("2. Modos de salida", "h1"))
el += tabla(["Modo", "Escribe", "Agregaciones"], [
    ["append", "Filas nuevas y definitivas", "Solo con watermark"],
    ["update", "Filas que cambiaron", "Sí; destino con upsert (foreachBatch + MERGE)"],
    ["complete", "Toda la tabla de resultados", "Sí; estado sin límite"],
], anchos=[1.2, 2.3, 2.5])
el.append(caja("examen", "Agregación sin watermark en append → error de análisis (STREAMING_OUTPUT_MODE)."))

el.append(P("3. Watermarks y ventanas", "h1"))
el.append(figura(fig["watermark"], "Figura 1. El watermark cierra ventanas y descarta eventos tardíos.", 16))
el.append(codigo('''
(eventos.withWatermark("ts", "10 minutes")
 .groupBy(F.window("ts", "10 minutes"))                 # tumbling
 # F.window("ts", "10 minutes", "5 minutes")            # sliding
 # F.session_window("ts", "5 minutes")                  # session
 .count())
'''))
el += lista([
    "Watermark = máximo tiempo de evento visto − retraso tolerado" + L("Watermarks", DBX + "structured-streaming/watermarks") + ".",
    "Más retraso tolerado = menos datos descartados, pero más estado y más espera para emitir.",
    "Progreso: eventTime.watermark y stateOperators[].numRowsDroppedByWatermark.",
])

el.append(SALTO())
el.append(P("4. foreachBatch", "h1"))
el.append(codigo('''
def upsert(df, id_lote):
    df.createOrReplaceTempView("cambios")
    df.sparkSession.sql("""MERGE INTO destino t USING cambios c ON t.id = c.id
        WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")

(agg.writeStream.outputMode("update").foreachBatch(upsert)
    .option("checkpointLocation", chk).trigger(availableNow=True).start())
'''))
el += lista([
    "Permite MERGE, varios destinos y sinks sin soporte de streaming" + L("foreachBatch", DBX + "structured-streaming/foreach") + ".",
    "Si un lote se repite, la función se ejecuta otra vez: escribe de forma idempotente (MERGE, o txnAppId + txnVersion).",
    "Dentro de la función usa df.sparkSession, no la variable global spark.",
])

el.append(P("5. Joins", "h1"))
el.append(figura(fig["joins"], "Figura 2. Join stream-static y stream-stream.", 16))
el += tabla(["Join", "Requisitos", "Detalle"], [
    ["stream-static", "Ninguno", "La tabla Delta se relee en cada micro-lote; los lotes pasados no se reprocesan"],
    ["stream-stream inner", "Watermark y condición de tiempo recomendados", "Si faltan, el estado crece sin límite"],
    ["stream-stream outer/semi", "Watermark y condición de tiempo obligatorios", "La fila sin pareja sale cuando el watermark lo permite"],
], anchos=[1.6, 2.1, 2.9])

el.append(SALTO())
el.append(P("6. transformWithState y el almacén de estado", "h1"))
el.append(codigo('''
class Aviso(StatefulProcessor):
    def init(self, handle):
        self.n = handle.getValueState("n", "n LONG")
    def handleInputRows(self, key, rows, timerValues):
        ...  # leer/actualizar estado, registrar timers, emitir filas
    def close(self): pass

df.groupBy("id").transformWithStateInPandas(Aviso(), "id INT, n LONG", "Append", "None")
'''))
el += lista([
    "ValueState, ListState y MapState, con TTL; temporizadores por tiempo de proceso o de evento"
    + L("transformWithState", DBX + "stateful-applications/") + ".",
    "Reemplaza a applyInPandasWithState y flatMapGroupsWithState; requiere RocksDB.",
    "RocksDB + changelog checkpointing para estados grandes; leer el estado con format('statestore').",
])

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Un checkpoint por consulta · watermark en toda consulta con estado · availableNow para jobs "
                       "programados · foreachBatch idempotente · RocksDB para estados grandes."))
el.append(caja("mal", "complete con muchas claves · join stream-stream sin watermark · foreachBatch con append sin "
                      "txnVersion · borrar checkpoints a ciegas."))
el.append(caja("examen", "append + agregación → watermark. Tardío → descartado. update → filas cambiadas. "
                         "Stream-static → última versión de la dimensión. Outer stream-stream → watermark obligatorio."))

el += seccion_casos_pdf(2, 8)
el.append(SALTO())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Marca de agua", "Watermark", "Límite de retraso tolerado"],
    ["Ventana fija", "Tumbling window", "Ventanas contiguas sin solape"],
    ["Ventana deslizante", "Sliding window", "Ventanas que se solapan"],
    ["Ventana de sesión", "Session window", "Se cierra tras un periodo sin eventos"],
    ["Modo de salida", "Output mode", "append, update o complete"],
    ["Almacén de estado", "State store", "Donde vive el estado de la consulta"],
], anchos=[1.8, 1.7, 2.5])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Structured Streaming Programming Guide</i>. " + LK("spark.apache.org", "https://spark.apache.org/docs/latest/streaming/"),
    "Databricks. <i>Watermarks</i>. " + LK("docs.databricks.com", DBX + "structured-streaming/watermarks"),
    "Databricks. <i>Stateful applications</i>. " + LK("docs.databricks.com", DBX + "stateful-applications/"),
])

construir(DESTINO, el, "Bloque 2 - Streaming con estado", "Bloque 2 · Streaming con estado")
