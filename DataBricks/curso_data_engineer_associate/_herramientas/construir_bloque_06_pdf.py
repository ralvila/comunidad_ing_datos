"""Construye la guía teórica en PDF del Bloque 6 (Structured Streaming)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_06 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_structured_streaming" / "B06_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
SPARK = "https://spark.apache.org/docs/latest/streaming/"

el = []
el += portada("Bloque 6<br/>Structured Streaming", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B06_teoria_streaming</b>. Structured Streaming es el motor de todo el "
            "procesamiento incremental de Databricks: Auto Loader (Bloque 7), las capas multi-hop (Bloque 13) y las "
            "streaming tables de los pipelines declarativos (Bloque 14) se apoyan en él."))

el.append(P("1. El modelo", "h1"))
el.append(figura(fig["modelo"], "Figura 1. Fuente, consulta incremental, destino y checkpoint.", 16))
el.append(P("Un flujo es una <b>tabla sin límite</b>: escribes la consulta como en batch y Spark la ejecuta en "
            "<b>micro-lotes</b>, procesando solo lo nuevo" + L("Structured Streaming Programming Guide",
                                                                 SPARK + "index.html") + ". El <b>checkpoint</b> guarda "
            "el progreso y el estado; junto con un destino transaccional (Delta) garantiza <b>exactly-once</b>: tras "
            "un fallo, la consulta continúa donde quedó sin duplicar ni perder datos."))
el += tabla(["Concepto", "Qué es"], [
    ["Fuente", "Archivos (json, csv, cloudFiles), tablas Delta, Kafka, Event Hubs, Kinesis"],
    ["Destino", "Tablas Delta, Kafka, foreachBatch, consola o memoria (pruebas)"],
    ["Micro-lote", "Cada ejecución incremental"],
    ["Checkpoint", "offsets, commits y estado de la consulta"],
], anchos=[1.5, 4.5])

el.append(SALTO())
el.append(P("2. Leer y escribir", "h1"))
el.append(codigo('''
q = (spark.readStream.format("json").schema(esquema)
          .option("maxFilesPerTrigger", 2).load("/Volumes/.../entrada")
     .writeStream
          .outputMode("append")
          .option("checkpointLocation", "/Volumes/.../checkpoints/bronce")
          .trigger(availableNow=True)
          .toTable("pedidos_bronce"))
q.awaitTermination()
'''))
el += lista([
    "Las fuentes de archivos necesitan un esquema (o Auto Loader, que lo infiere).",
    "Un DataFrame de streaming no admite count(), show() ni collect(): hay que iniciar una consulta.",
    "toTable() escribe en una tabla; start() se usa con foreachBatch o destinos por ruta.",
    "Cada consulta necesita su propio checkpoint; borrarlo hace que todo se procese otra vez.",
])

el.append(SALTO())
el.append(P("3. Triggers", "h1"))
el.append(figura(fig["triggers"], "Figura 2. processingTime, availableNow y once.", 16))
el += tabla(["Trigger", "Comportamiento", "Serverless"], [
    ["(ninguno)", "Micro-lotes continuos", "No"],
    ["processingTime='1 minute'", "Un micro-lote por intervalo; sigue viva", "No"],
    ["availableNow=True", "Procesa todo lo pendiente (varios lotes) y para", "Sí"],
    ["once=True", "Un solo lote y para (obsoleto)", "Sí"],
    ["realTime", "Latencia de milisegundos (clusters clásicos)", "No"],
], anchos=[2.2, 2.8, 1.0])
el.append(P("availableNow convierte un streaming en un proceso por lotes incremental, ideal para Jobs programados" +
            L("Triggers", DBX + "structured-streaming/triggers") + "."))

el.append(SALTO())
el.append(P("4. Tablas Delta como fuente", "h1"))
el += lista([
    "spark.readStream.table(\"bronce\") lee las filas añadidas desde el último micro-lote" +
    L("Delta streaming", DBX + "structured-streaming/delta-lake") + ".",
    "La fuente debe ser de solo añadir; con UPDATE, DELETE o MERGE en el origen, la consulta falla salvo que uses "
    "skipChangeCommits o el Change Data Feed.",
    "En SQL, dentro de pipelines declarativos: FROM STREAM(bronce).",
])

el.append(P("5. Agregaciones y modos de salida", "h1"))
el.append(figura(fig["modos"], "Figura 3. Qué escribe cada modo de salida.", 16))
el.append(codigo('''
(df.withWatermark("fecha_hora", "1 hour")
   .groupBy(F.window("fecha_hora", "1 day"), "canal")
   .agg(F.count("*").alias("pedidos")))
'''))
el.append(P("Las agregaciones guardan estado. El <b>watermark</b> indica cuánto esperar datos tardíos; pasado ese "
            "margen la ventana se cierra, se emite (modo append) y su estado se libera" +
            L("Watermarks", DBX + "structured-streaming/watermarks") + "."))

el.append(SALTO())
el.append(P("6. Joins y foreachBatch", "h1"))
el += lista([
    "<b>Stream-static join</b>: cada micro-lote se une con la versión actual de la tabla estática (enriquecer con "
    "dimensiones). Las filas ya procesadas no se recalculan.",
    "<b>Stream-stream join</b>: necesita watermarks y guarda estado.",
    "<b>foreachBatch</b>: cada micro-lote llega como DataFrame batch a tu función; sirve para MERGE (upsert, "
    "deduplicación) y para escribir en varios destinos" + L("foreachBatch", DBX + "structured-streaming/foreach") +
    ". Usa lote_df.sparkSession y lógica idempotente.",
])
el.append(codigo('''
def upsert(lote_df, id_lote):
    lote_df.dropDuplicates(["id_pedido"]).createOrReplaceTempView("lote")
    lote_df.sparkSession.sql("""
        MERGE INTO destino t USING lote s ON t.id_pedido = s.id_pedido
        WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")

(df.writeStream.foreachBatch(upsert)
   .option("checkpointLocation", ruta)
   .trigger(availableNow=True).start())
'''))

el.append(P("7. Monitorear y recuperar", "h1"))
el += tabla(["Necesito", "Cómo"], [
    ["Estado", "q.isActive, q.status"],
    ["Métricas", "q.lastProgress, q.recentProgress (numInputRows, duración, watermark)"],
    ["Detener / esperar", "q.stop(), q.awaitTermination()"],
    ["Consultas activas", "spark.streams.active"],
    ["Error", "q.exception()"],
], anchos=[1.8, 4.2])
el.append(P("Tras un fallo, corrige la causa y relanza con el <b>mismo checkpoint</b>. Para reprocesar todo, usa un "
            "checkpoint nuevo y reconstruye el destino."))

el.append(SALTO())
el.append(P("8. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Un checkpoint por consulta · availableNow en Jobs · esquema explícito · foreachBatch + MERGE "
                       "idempotente · watermark en agregaciones por tiempo."))
el.append(caja("mal", "Compartir o borrar checkpoints · estado sin watermark · leer en streaming tablas con UPDATE "
                      "sin skipChangeCommits · processingTime en serverless."))
el.append(caja("examen", "append = filas nuevas; complete = todo el resultado; update = filas cambiadas. "
                         "availableNow procesa lo pendiente y para. Exactly-once = checkpoint + Delta."))

el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tabla sin límite", "Unbounded table", "Modelo de un flujo"],
    ["Micro-lote", "Micro-batch", "Ejecución incremental"],
    ["Punto de control", "Checkpoint", "Progreso y estado guardados"],
    ["Disparador", "Trigger", "Cuándo se ejecuta cada lote"],
    ["Modo de salida", "Output mode", "append, complete, update"],
    ["Marca de agua", "Watermark", "Límite de espera de datos tardíos"],
    ["Exactamente una vez", "Exactly-once", "Sin duplicar ni perder datos"],
], anchos=[2.0, 1.8, 2.2])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Structured Streaming Programming Guide</i>. " + LK("spark.apache.org", SPARK + "index.html"),
    "Databricks. <i>Structured Streaming concepts</i>. " + LK("docs.databricks.com", DBX + "structured-streaming/concepts"),
    "Databricks. <i>Configure trigger intervals</i>. " + LK("docs.databricks.com", DBX + "structured-streaming/triggers"),
    "Armbrust, M. et al. (2018). <i>Structured Streaming: A Declarative API for Real-Time Applications in Apache "
    "Spark</i>. SIGMOD. " + LK("cs.stanford.edu", "https://cs.stanford.edu/~matei/papers/2018/sigmod_structured_streaming.pdf"),
])

construir(DESTINO, el, "Bloque 6 - Structured Streaming", "Bloque 6 · Structured Streaming")
