"""Construye la guía teórica en PDF del Bloque 17 (Structured Streaming)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_17 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_structured_streaming" / "B17_guia_teorica.pdf"
GUIA = "https://spark.apache.org/docs/latest/streaming/"
API = GUIA + "apis-on-dataframes-and-datasets.html"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 17<br/>Structured Streaming", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B17_teoria_structured_streaming</b>. Aprenderás a leer y escribir flujos, elegir "
            "modos de salida y triggers, usar checkpoints y controlar datos atrasados con watermarks" +
            L("Structured Streaming Programming Guide", GUIA + "index.html") + "."))

el.append(P("1. El modelo: una tabla sin final", "h1"))
el.append(figura(fig["tabla"], "Figura 1. Un flujo se procesa como una tabla que crece, en micro-lotes.", 15))
el.append(P("Cada dato nuevo es una fila que se añade a la tabla de entrada. La consulta se escribe con la API de "
            "DataFrames y Spark la ejecuta de forma incremental: en cada micro-lote procesa solo lo nuevo."))
el.append(codigo('''
flujo = (spark.readStream.schema(esquema)          # los archivos requieren esquema
              .option("maxFilesPerTrigger", 1)
              .json("/Volumes/.../entrada"))
q = (flujo.groupBy("canal").count()
          .writeStream.format("delta").outputMode("complete")
          .option("checkpointLocation", "/Volumes/.../chk/por_canal")
          .trigger(availableNow=True)
          .toTable("workspace.curso_spark.ventas_por_canal"))
q.awaitTermination()
'''))
el.append(caja("examen", "readStream / writeStream / start() o toTable(). start() devuelve un StreamingQuery y la "
                         "consulta sigue viva hasta que termina o se detiene."))

el.append(SALTO())
el.append(P("2. Modos de salida, sinks y triggers", "h1"))
el += tabla(["Modo", "Qué escribe", "Requisitos"], [
    ["append", "Solo filas nuevas que ya no cambiarán", "Sin agregación, o agregación con watermark"],
    ["update", "Solo filas que cambiaron", "Cualquier consulta (no en sinks de archivos)"],
    ["complete", "Todo el resultado cada vez", "Solo con agregaciones"],
], anchos=[1.3, 2.4, 2.3])
el += tabla(["Sink", "Uso", "Modos"], [
    ["Archivos (parquet, json...)", "Guardar resultados", "append"],
    ["Delta / toTable", "Lo habitual en Databricks", "append, complete"],
    ["Kafka", "Publicar mensajes", "todos"],
    ["memory / console", "Pruebas (resultado en el driver)", "todos"],
    ["foreachBatch / foreach", "Lógica propia por lote o fila", "todos"],
], anchos=[2.0, 2.4, 1.6])
el += tabla(["Trigger", "Comportamiento"], [
    ["sin trigger", "Un micro-lote tras otro, sin pausa"],
    ["processingTime='1 minute'", "Un micro-lote por intervalo"],
    ["availableNow=True", "Procesa lo pendiente en varios lotes y se detiene"],
    ["once=True", "Un único lote y se detiene (obsoleto)"],
    ["continuous='1 second'", "Experimental, latencia de milisegundos"],
], anchos=[2.2, 3.8])
el.append(caja("nota", "Databricks serverless solo admite triggers que terminan (availableNow, once); los demás "
                       "fallan con INFINITE_STREAMING_TRIGGER_NOT_SUPPORTED" +
               L("Serverless limitations", "https://docs.databricks.com/aws/en/compute/serverless/limitations") + "."))

el.append(SALTO())
el.append(P("3. Checkpoints y tolerancia a fallos", "h1"))
el += lista([
    "<b>offsets/</b>: qué datos de la fuente entraron en cada micro-lote.",
    "<b>commits/</b>: qué micro-lotes terminaron de escribirse.",
    "<b>state/</b>: estado de agregaciones, ventanas, deduplicación y joins.",
    "<b>metadata</b>: el id de la consulta, que se conserva entre reinicios.",
])
el.append(P("Fuente que se puede releer + checkpoint + sink idempotente = exactamente una vez (exactly-once)" +
            L("Fault tolerance semantics", API + "#recovering-from-failures-with-checkpointing") + "."))
el.append(caja("mal", "Reutilizar el mismo checkpoint para dos consultas o borrarlo sin querer: la consulta "
                      "reprocesa todo o falla al arrancar."))

el.append(SALTO())
el.append(P("4. Ventanas y watermarks", "h1"))
el.append(figura(fig["watermark"], "Figura 2. El watermark cierra ventanas y descarta los eventos demasiado atrasados.", 15))
el += tabla(["Ventana", "Código", "Cada evento cae en"], [
    ["Fija (tumbling)", 'F.window("ts", "10 minutes")', "una ventana"],
    ["Deslizante (sliding)", 'F.window("ts", "10 minutes", "5 minutes")', "varias ventanas"],
    ["Sesión", 'F.session_window("ts", "5 minutes")', "una sesión de duración variable"],
], anchos=[1.6, 2.9, 1.5])
el.append(codigo('''
(eventos.withWatermark("ts", "10 minutes")          # antes de agrupar, misma columna
        .groupBy(F.window("ts", "5 minutes"), "canal")
        .count())
'''))
el.append(P("Con watermark, el modo append escribe cada ventana una sola vez, cuando se cierra, y el estado se "
            "limpia" + L("Handling late data and watermarking", API + "#handling-late-data-and-watermarking") + "."))

el.append(SALTO())
el.append(P("5. Joins, duplicados y foreachBatch", "h1"))
el += tabla(["Operación", "¿Estado?", "Nota"], [
    ["Join flujo-tabla estática", "No", "inner y left outer (flujo a la izquierda)"],
    ["Join flujo-flujo", "Sí", "Watermarks + condición de tiempo para limitar el estado"],
    ["dropDuplicates", "Sí", "Recuerda todas las claves si no hay watermark"],
    ["dropDuplicatesWithinWatermark", "Sí, acotado", "Spark 3.5+"],
], anchos=[2.2, 1.2, 2.6])
el.append(codigo('''
def escribir(df_lote, id_lote):            # df_lote es un DataFrame normal
    df_lote.write.mode("append").saveAsTable("resumen")

flujo.writeStream.foreachBatch(escribir).option("checkpointLocation", chk).start()
'''))
el.append(caja("bien", "foreachBatch permite MERGE (upsert), escribir en varios destinos y usar sinks sin soporte "
                       "de streaming" + L("foreachBatch", API + "#using-foreach-and-foreachbatch") + "."))

el.append(SALTO())
el.append(P("6. Monitoreo", "h1"))
el += tabla(["StreamingQuery", "Para qué"], [
    ["isActive, status", "¿Sigue corriendo? ¿Qué hace?"],
    ["lastProgress, recentProgress", "batchId, numInputRows, velocidades, watermark, estado"],
    ["awaitTermination(), stop()", "Esperar / detener"],
    ["exception()", "Excepción si falló"],
    ["spark.streams.active", "Consultas activas en la sesión"],
], anchos=[2.4, 3.6])
el.append(caja("examen", "count(), show() o collect() directamente sobre un flujo fallan con AnalysisException; "
                         "orderBy solo después de agregar y en modo complete."))

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Flujo", "Stream", "Datos que llegan continuamente"],
    ["Micro-lote", "Micro-batch", "Porción de datos nuevos procesada de una vez"],
    ["Destino", "Sink", "Dónde se escribe el resultado"],
    ["Modo de salida", "Output mode", "append, update o complete"],
    ["Disparador", "Trigger", "Cuándo se ejecuta cada micro-lote"],
    ["Punto de control", "Checkpoint", "Progreso y estado guardados"],
    ["Marca de agua", "Watermark", "Retraso máximo aceptado para los eventos"],
    ["Tiempo del evento", "Event time", "Cuándo ocurrió el dato, no cuándo llegó"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Structured Streaming Programming Guide</i>. <link href='" + GUIA + "index.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>Structured Streaming concepts</i>. <link href='https://docs.databricks.com/aws/en/structured-streaming/concepts' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>Serverless compute limitations</i>. <link href='https://docs.databricks.com/aws/en/compute/serverless/limitations' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 20 a 23.",
    "Damji, J. et al. (2020). <i>Learning Spark</i>, 2.ª ed. O'Reilly. Capítulo 8.",
])

construir(DESTINO, el, "Bloque 17 - Structured Streaming", "Bloque 17 · Structured Streaming")
