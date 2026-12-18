"""Construye la guía teórica en PDF del Bloque 1 (ingesta en bronce)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_01 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(1) / "B01_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 1<br/>Ingesta en bronce", "Multiplex, buses de mensajes, Auto Loader y formatos",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B01_teoria_ingesta_bronce</b>, que simula un bus de mensajes con archivos JSON, "
            "construye un bronce multiplex y lo reparte en tablas de plata. Cubre los objetivos 1.4 (pipelines de "
            "streaming con Auto Loader) y 2.1 (ingerir distintos formatos desde buses de mensajes y almacenamiento)."))
el += tabla(["Examen Professional", "Dato"], [
    ["Preguntas", "60 puntuadas (más algunas sin puntaje), opción múltiple"],
    ["Tiempo y costo", "120 minutos · 200 USD · inglés · código en Python y SQL"],
    ["Experiencia recomendada", "1 año como ingeniero de datos en Databricks"],
    ["Vigencia", "2 años; se recertifica presentando el examen vigente"],
], anchos=[1.6, 4.4])

el.append(P("1. Singleplex y multiplex", "h1"))
el.append(figura(fig["multiplex"], "Figura 1. Un bronce multiplex y un stream por tema hacia plata.", 16))
el += tabla(["", "Singleplex", "Multiplex"], [
    ["Idea", "Una tabla bronce por fuente o tema", "Una tabla bronce para muchos temas"],
    ["Típico", "Archivos por lotes", "Buses de mensajes con muchos temas"],
    ["Ventaja", "Esquema propio por tabla", "Un solo stream y checkpoint de ingesta"],
    ["Costo", "Muchos streams si hay cientos de temas", "Hay que filtrar por tema y parsear el value"],
], anchos=[1, 2.5, 2.5])
el.append(caja("alerta", "Kafka no es un histórico: retiene los mensajes unos días. El bronce en Delta es la fuente "
                         "de verdad que permite reprocesar."))

el.append(SALTO())
el.append(P("2. Buses de mensajes", "h1"))
el.append(codigo('''
df = (spark.readStream.format("kafka")
      .option("kafka.bootstrap.servers", "broker1:9092")
      .option("subscribe", "pedidos,clientes")     # o subscribePattern
      .option("startingOffsets", "earliest")       # solo el primer arranque
      .option("maxOffsetsPerTrigger", 100000)
      .load()
      .select(F.col("topic"), F.col("key").cast("string"),
              F.col("value").cast("string"), "partition", "offset", "timestamp"))
'''))
el += lista([
    "Kafka entrega key y value en BINARY, más topic, partition, offset, timestamp y timestampType"
    + L("Kafka", DBX + "connect/streaming/kafka") + ".",
    "Kinesis (kinesis), Event Hubs (endpoint Kafka) y Pub/Sub (pubsub) siguen el mismo modelo.",
    "En SQL: <i>FROM STREAM read_kafka(bootstrapServers =&gt; ..., subscribe =&gt; ...)</i> dentro de una streaming table.",
    "Credenciales del bus siempre en secretos (dbutils.secrets.get).",
])
el.append(caja("examen", "startingOffsets solo se usa la primera vez; después manda el checkpoint. Para reprocesar "
                         "desde el principio hace falta un checkpoint nuevo."))

el.append(SALTO())
el.append(P("3. Ingesta incremental al bronce", "h1"))
el.append(codigo('''
(spark.readStream.format("cloudFiles")
 .option("cloudFiles.format", "json")
 .option("cloudFiles.schemaLocation", chk + "/esquema")
 .load(ruta)
 .withColumn("archivo_origen", F.col("_metadata.file_path"))
 .withColumn("fecha_ingesta", F.current_timestamp())
 .writeStream.option("checkpointLocation", chk)
 .trigger(availableNow=True)                  # procesa lo pendiente y para
 .toTable("bronce_eventos"))
'''))
el.append(P("Con trigger(availableNow=True) y un checkpoint, repetir la carga no duplica filas: solo se procesan "
            "archivos nuevos. Serverless solo admite los triggers availableNow y once" +
            L("Triggers", DBX + "structured-streaming/triggers") + "."))

el.append(SALTO())
el.append(P("4. Auto Loader para producción", "h1"))
el.append(figura(fig["evolucion"], "Figura 2. Modos de evolución del esquema de Auto Loader.", 16))
el += tabla(["Opción", "Para qué"], [
    ["cloudFiles.schemaLocation", "Guarda el esquema inferido y su historia"],
    ["cloudFiles.schemaHints", "Fija el tipo de columnas concretas"],
    ["cloudFiles.inferColumnTypes", "Inferir tipos en JSON y CSV (si no, todo es texto)"],
    ["cloudFiles.schemaEvolutionMode", "addNewColumns · rescue · failOnNewColumns · none"],
    ["_rescued_data", "Valores que no encajan (tipo incorrecto, columnas no previstas)"],
    ["cloudFiles.maxFilesPerTrigger / maxBytesPerTrigger", "Tamaño máximo del micro-lote"],
    ["cloudFiles.useManagedFileEvents / useNotifications", "Descubrir archivos por eventos en lugar de listar"],
    ["cloudFiles.backfillInterval", "Listado de respaldo periódico"],
    ["cloudFiles.cleanSource", "Mover o borrar los archivos ya procesados"],
], anchos=[2.6, 3.4])
el.append(caja("examen", "addNewColumns hace fallar el stream una vez a propósito: el job necesita reintentos. "
                         "Un tipo incorrecto no hace fallar: va a _rescued_data" +
               L("Schema evolution", DBX + "ingestion/cloud-object-storage/auto-loader/schema") + "."))

el.append(SALTO())
el.append(P("5. Formatos", "h1"))
el += tabla(["Formato", "Lectura", "Notas"], [
    ["Delta", "spark.read.table / readStream.table", "Fuente de streaming nativa"],
    ["Parquet", "read_files(ruta, format =&gt; 'parquet')", "Esquema en el archivo"],
    ["JSON", "read_files(ruta, format =&gt; 'json')", "multiLine para documentos de varias líneas"],
    ["CSV", "read_files(ruta, format =&gt; 'csv', header =&gt; true)", "Sin esquema todo es texto"],
    ["binaryFile", "format('binaryFile')", "path, modificationTime, length, content; pathGlobFilter"],
    ["Iceberg", "Tabla Iceberg gestionada de UC (USING ICEBERG)", "Se usa como cualquier tabla de UC"],
], anchos=[1.1, 2.7, 2.4])
el.append(P("La guía de octubre de 2026 retiró ORC, Avro, XML y texto plano del objetivo de formatos" +
            L("read_files", DBX + "sql/language-manual/functions/read_files") + "."))

el.append(P("6. De multiplex a plata", "h1"))
el.append(codigo('''
(spark.readStream.table("bronce_eventos")
 .filter("topic = 'pedidos'")
 .select(F.from_json("value", ESQUEMA_PEDIDOS).alias("v")).select("v.*")
 .writeStream.option("checkpointLocation", chk_pedidos)
 .trigger(availableNow=True).toTable("plata_pedidos"))
'''))
el.append(P("Un stream y un checkpoint por tema: un error en un tema no detiene a los demás, y cada tabla se puede "
            "reconstruir desde el bronce borrando su checkpoint."))

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Bronce completo en Delta con metadatos · un checkpoint por stream · schemaLocation, hints y "
                       "_rescued_data · eventos de archivos en directorios grandes · secretos para credenciales."))
el.append(caja("mal", "Kafka como histórico · limpiar durante la ingesta · compartir checkpoints · addNewColumns sin "
                      "reintentos · esperar que startingOffsets cambie un stream con checkpoint."))
el.append(caja("examen", "Multiplex → un stream por tema. Kafka → CAST(value AS STRING). availableNow → incremental "
                         "e idempotente. binaryFile → content binario."))

el += seccion_casos_pdf(1, 8)
el.append(SALTO())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Bus de mensajes", "Message bus", "Sistema que transporta eventos (Kafka, Kinesis)"],
    ["Tema", "Topic", "Canal de eventos de un mismo tipo"],
    ["Desplazamiento", "Offset", "Posición de un mensaje en una partición"],
    ["Punto de control", "Checkpoint", "Progreso y estado guardado de un stream"],
    ["Datos rescatados", "Rescued data", "Valores que no encajan en el esquema"],
    ["Evolución del esquema", "Schema evolution", "Adaptarse a columnas nuevas"],
], anchos=[1.8, 1.7, 2.5])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Auto Loader</i>. " + LK("docs.databricks.com", DBX + "ingestion/cloud-object-storage/auto-loader/"),
    "Databricks. <i>Stream processing with Apache Kafka</i>. " + LK("docs.databricks.com", DBX + "connect/streaming/kafka"),
    "Databricks. <i>Medallion architecture</i>. " + LK("docs.databricks.com", DBX + "lakehouse/medallion"),
    "Databricks. <i>Exam Guide: Data Engineer Professional (9 Oct 2026)</i>.",
])

construir(DESTINO, el, "Bloque 1 - Ingesta en bronce", "Bloque 1 · Ingesta en bronce")
