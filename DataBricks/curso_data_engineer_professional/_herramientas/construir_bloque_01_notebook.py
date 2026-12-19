"""Construye el notebook de teoría del Bloque 1 · Ingesta en bronce."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B01
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 1
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Repasar lo que el examen Professional da por sabido del Associate y presentar el escenario del curso.",
    "Distinguir los patrones de bronce **singleplex** y **multiplex** y saber cuándo usar cada uno.",
    "Leer de **buses de mensajes** (Kafka, Kinesis, Event Hubs, Pub/Sub) y entender el esquema que entregan.",
    "Configurar **Auto Loader** para una ingesta fiable en producción.",
    "Leer cada **formato** del objetivo 2.1: Delta, Parquet, JSON, CSV, `binaryFile` e Iceberg.",
    "Pasar de un bronce multiplex a tablas de plata por tema, en streaming.",
], [
    "Preparación del entorno",
    "Del Associate al Professional",
    "Patrones de ingesta en bronce: singleplex y multiplex",
    "Buses de mensajes",
    "Construir un bronce multiplex",
    "Auto Loader para producción",
    "Formatos de origen",
    "De bronce multiplex a plata",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b01", PREP_B01, """
La preparación simula un **bus de mensajes** (como Kafka) exportado a archivos: cada llamada a `llegar_lote(i)`
escribe un archivo JSON con 200 eventos de tres **temas** (`pedidos`, `clientes`, `productos`), con las columnas que
entrega Kafka (`key`, `value`, `topic`, `partition`, `offset`, `timestamp`). `llegar_devoluciones(i)` escribe
archivos JSON "planos" cuyo esquema cambia de un lote a otro. `leer_stream()` usa **Auto Loader** en Databricks y un
streaming de archivos normal en local.
""")

# 2
nb.md(f"""
## 2. Del Associate al Professional

El examen Professional supone que ya dominas lo del Associate{sup(1)}: Delta Lake (`MERGE`, *time travel*,
`OPTIMIZE`), Unity Catalog, Structured Streaming básico, Auto Loader, pipelines declarativos, Lakeflow Jobs y
bundles. Lo que cambia es el **nivel de decisión**: ya no basta con saber qué hace un comando, hay que elegir
**el diseño correcto para un escenario de producción** (latencia, costo, fiabilidad, seguridad).

| Associate pregunta... | Professional pregunta... |
|---|---|
| ¿Qué opción de Auto Loader guarda el esquema? | ¿Por qué un stream falla al llegar una columna nueva y cómo lo evitas sin perder datos? |
| ¿Qué hace `MERGE`? | ¿Cómo aplicas un feed CDC desordenado con borrados y mantienes historia? |
| ¿Qué es una streaming table? | ¿Streaming table o vista materializada para este requisito de latencia y costo? |
| ¿Qué es un job? | ¿Cómo reparas solo las tareas fallidas con otros parámetros? |

**Formato del examen** (guía del 9 de octubre de 2026): 60 preguntas puntuadas, 120 minutos, en inglés, con código
en **Python y SQL**, 200 USD, vigencia de 2 años y un año de experiencia recomendada.

**Escenario del curso.** Seguimos con *TiendaDatos*, la tienda en línea del curso Associate, pero ahora en
producción: los eventos llegan por un **bus de mensajes**, hay **CDC** desde la base de datos de clientes,
socios externos que reciben datos y reglas de privacidad que cumplir.
""" + refs([(1, "Databricks Certified Data Engineer Professional",
             "https://www.databricks.com/learn/certification/data-engineer-professional")]))

# 3
nb.md(f"""
## 3. Patrones de ingesta en bronce: singleplex y multiplex

La capa **bronce** guarda los datos **tal como llegan**, más metadatos de ingesta (cuándo, de qué archivo, de qué
offset). Hay dos patrones{sup(2)}:

| | Singleplex | Multiplex |
|---|---|---|
| Idea | Una tabla bronce por fuente o por tema | Una sola tabla bronce para muchos temas |
| Típico en | Archivos por lotes (un CSV por sistema) | Buses de mensajes (Kafka con muchos temas) |
| Ventajas | Esquema propio por tabla, fácil de entender | Un solo stream de ingesta, una sola tabla que operar, ingesta barata |
| Riesgos | Muchos streams y checkpoints si hay cientos de temas | La tabla bronce guarda el valor como texto/binario; hay que filtrar por tema al leer |

En un **multiplex** la tabla bronce guarda `topic`, `key`, `value` (sin interpretar), `offset`, `partition` y la
marca de tiempo; después, **un stream por tema** lee el bronce, filtra `topic = '...'`, interpreta el `value` con
`from_json` y escribe en plata.

> 💡 No conviene usar el bus de mensajes como "bronce": Kafka retiene los datos unos días (retención limitada), y
> si necesitas reprocesar desde el principio, los mensajes ya no estarán. El bronce en Delta es la **fuente de
> verdad reprocesable**.
""" + refs([(2, "Medallion architecture", DBX + "lakehouse/medallion")]))

casos(nb, N, "multiplex")

# 4
nb.md(f"""
## 4. Buses de mensajes

Structured Streaming lee de varios buses de mensajes con el mismo modelo{sup(3)}:

| Bus | Formato en `readStream` | Opciones clave |
|---|---|---|
| Apache Kafka (y Confluent, MSK, Event Hubs con API Kafka) | `kafka` | `kafka.bootstrap.servers`, `subscribe` / `subscribePattern` / `assign`, `startingOffsets`, `maxOffsetsPerTrigger` |
| Amazon Kinesis | `kinesis` | `streamName`, `region`, `initialPosition` |
| Azure Event Hubs | `kafka` (endpoint Kafka) o `eventhubs` | cadena de conexión en un secreto |
| Google Pub/Sub | `pubsub` | `subscriptionId`, `topicId`, `projectId` |

```python
df = (spark.readStream.format("kafka")
      .option("kafka.bootstrap.servers", "broker1:9092,broker2:9092")
      .option("subscribe", "pedidos,clientes,productos")      # o subscribePattern = "tienda.*"
      .option("startingOffsets", "earliest")                   # solo se usa la PRIMERA vez (luego manda el checkpoint)
      .option("maxOffsetsPerTrigger", 100000)                  # límite por micro-lote
      .option("kafka.security.protocol", "SASL_SSL")
      .option("kafka.sasl.jaas.config", dbutils.secrets.get("kafka", "jaas"))   # credenciales en un secreto
      .load())
```

La fuente Kafka entrega siempre el mismo esquema: `key` y `value` (**BINARY**), `topic`, `partition`, `offset`,
`timestamp` y `timestampType`. Por eso lo primero es convertir: `CAST(value AS STRING)` y luego `from_json`.

En SQL, la función de tabla `read_kafka` hace lo mismo dentro de una streaming table:

```sql
CREATE OR REFRESH STREAMING TABLE bronce_eventos AS
SELECT topic, CAST(key AS STRING) AS key, CAST(value AS STRING) AS value, offset, timestamp
FROM STREAM read_kafka(bootstrapServers => 'broker1:9092', subscribe => 'pedidos,clientes');
```

> 🎯 Examen: `startingOffsets` solo aplica al **primer** arranque; después, el stream continúa desde los offsets
> guardados en el **checkpoint**. Para "volver a empezar" hay que usar un checkpoint nuevo.

Free Edition no tiene un Kafka; nuestra preparación simula su salida con archivos JSON que tienen las mismas
columnas (con `value` ya como texto y `timestamp` en milisegundos).
""" + refs([(3, "Stream processing with Apache Kafka and Databricks", DBX + "connect/streaming/kafka")]))
nb.code('''
for i in range(3):
    llegar_lote(i)
print(sorted(os.listdir(RUTA_KAFKA)))
spark.read.schema(ESQUEMA_KAFKA).json(RUTA_KAFKA).groupBy("topic").count().orderBy("topic").show()
spark.read.schema(ESQUEMA_KAFKA).json(RUTA_KAFKA).select("topic", "key", "value").show(3, truncate=70)
''')

casos(nb, N, "kafka")

# 5
nb.md(f"""
## 5. Construir un bronce multiplex

El stream de ingesta añade **metadatos** útiles para auditar y reprocesar:

* `fecha_ingesta` con `current_timestamp()`.
* `archivo_origen` con la columna oculta **`_metadata.file_path`**{sup(4)} (también hay `file_name`,
  `file_size`, `file_modification_time`).
* `fecha_evento` (la marca de tiempo del bus convertida a `TIMESTAMP`) y una columna de **día** si se quiere
  particionar o agrupar por fecha.

Usamos `trigger(availableNow=True)`: procesa todo lo pendiente en uno o varios micro-lotes y se detiene. Es el
*trigger* recomendado para cargas incrementales programadas (y el único, junto con `once`, que admite el cómputo
serverless).
""" + refs([(4, "File metadata column", DBX + "ingestion/file-metadata-column")]))
nb.code('''
BRONCE = tabla("b01_bronce_eventos")
spark.sql(f"DROP TABLE IF EXISTS {BRONCE}")


def ingestar_bronce():
    """Ingesta incremental del bus de mensajes al bronce multiplex (procesa lo nuevo y se detiene)."""
    q = (leer_stream(RUTA_KAFKA, "json", ESQUEMA_KAFKA, f"{RUTA_CHK}/bronce_esquema")
         .withColumn("fecha_evento", (F.col("timestamp") / 1000).cast("timestamp"))
         .withColumn("dia", F.to_date("fecha_evento"))
         .withColumn("archivo_origen", F.col("_metadata.file_path"))
         .withColumn("fecha_ingesta", F.current_timestamp())
         .writeStream
         .option("checkpointLocation", f"{RUTA_CHK}/bronce")
         .trigger(availableNow=True)
         .toTable(BRONCE))
    q.awaitTermination()
    return q


q = ingestar_bronce()
print("Filas en bronce:", spark.table(BRONCE).count())
spark.table(BRONCE).groupBy("topic").count().orderBy("topic").show()
''')
nb.md("""
Llega un lote nuevo y volvemos a ejecutar la ingesta: gracias al **checkpoint**, solo se procesa el archivo nuevo.
Esto es lo que hace que la ingesta sea **incremental e idempotente**: si el job se repite, no se duplican filas.
""")
nb.code('''
llegar_lote(3)
q = ingestar_bronce()
print("Filas en bronce:", spark.table(BRONCE).count(), "| filas del último micro-lote:",
      q.lastProgress["numInputRows"] if q.lastProgress else 0)
q = ingestar_bronce()   # sin archivos nuevos: no hace nada
print("Filas en bronce tras repetir:", spark.table(BRONCE).count())
''')

# 6
nb.md(f"""
## 6. Auto Loader para producción

Auto Loader (`cloudFiles`) descubre archivos nuevos de forma incremental y guarda en el checkpoint cuáles ya
procesó{sup(5)}. Lo que diferencia una ingesta "de demo" de una **fiable** son estas opciones:

| Opción | Para qué |
|---|---|
| `cloudFiles.schemaLocation` | Dónde guarda el esquema inferido y su historia (obligatoria si infiere) |
| `cloudFiles.schemaHints` | Fija el tipo de algunas columnas (`"monto DOUBLE, fecha DATE"`) y deja inferir el resto |
| `cloudFiles.inferColumnTypes` | En JSON y CSV, inferir tipos en lugar de leer todo como texto |
| `cloudFiles.schemaEvolutionMode` | Qué hacer con columnas nuevas (tabla siguiente) |
| `rescuedDataColumn` / `_rescued_data` | Guarda lo que no encaja en el esquema en vez de perderlo |
| `cloudFiles.maxFilesPerTrigger` / `maxBytesPerTrigger` | Límite por micro-lote (controla memoria y latencia) |
| `cloudFiles.useManagedFileEvents` (o `useNotifications`) | Descubrir archivos por **eventos** en vez de listar el directorio: escala a millones de archivos |
| `cloudFiles.includeExistingFiles` | Si se cargan los archivos que ya estaban al empezar (por defecto `true`) |
| `cloudFiles.backfillInterval` | Listado periódico de respaldo para no perder archivos si un evento falla |
| `cloudFiles.cleanSource` | Mover o borrar los archivos de origen ya procesados |

**Modos de evolución del esquema** (`cloudFiles.schemaEvolutionMode`):

| Modo | Columna nueva en los datos | Uso |
|---|---|---|
| `addNewColumns` (por defecto si no das esquema) | El stream **falla** una vez, actualiza el esquema y al reiniciar la incluye | Ingesta que debe adaptarse |
| `rescue` | El esquema no cambia; la columna nueva va a `_rescued_data` | Esquema fijo, sin fallos |
| `failOnNewColumns` | Falla y no continúa hasta que alguien cambie el esquema | Contratos estrictos |
| `none` (por defecto si das esquema) | Se ignora la columna nueva (y no se rescata si no hay columna de rescate) | Esquema fijo |

> 🎯 Examen: con `addNewColumns`, el fallo es **esperado**: el job debe tener **reintentos** (o el pipeline
> declarativo reinicia solo) para que el stream continúe con el esquema nuevo. Un valor con **tipo incorrecto**
> (texto donde se esperaba número) no hace fallar el stream: va a `_rescued_data`.

Probémoslo con las devoluciones (en Databricks). El lote 1 trae una columna nueva `motivo` y el lote 2, un monto
`"diez"`:
""" + refs([(5, "What is Auto Loader?", DBX + "ingestion/cloud-object-storage/auto-loader/"),
            (6, "Configure schema inference and evolution in Auto Loader",
             DBX + "ingestion/cloud-object-storage/auto-loader/schema")]))
nb.code('''
DEVOL = tabla("b01_bronce_devoluciones")
spark.sql(f"DROP TABLE IF EXISTS {DEVOL}")


def ingestar_devoluciones(modo):
    q = (leer_stream(RUTA_DEVOLUCIONES, "json", None, f"{RUTA_CHK}/devol_esquema",
                     **{"cloudFiles.inferColumnTypes": "true", "cloudFiles.schemaHints": "monto DOUBLE",
                        "cloudFiles.schemaEvolutionMode": modo})
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/devol").option("mergeSchema", "true")
         .trigger(availableNow=True).toTable(DEVOL))
    q.awaitTermination()


llegar_devoluciones(0)
ingestar_devoluciones("addNewColumns")
llegar_devoluciones(1)
llegar_devoluciones(2)
if EN_DATABRICKS:
    try:
        ingestar_devoluciones("addNewColumns")       # 1.ª vez: falla al ver la columna nueva y guarda el esquema
    except Exception as e:
        print("Fallo esperado:", error_corto(e))
    ingestar_devoluciones("addNewColumns")           # 2.ª vez (el "reintento"): continúa con el esquema nuevo
    spark.table(DEVOL).orderBy("id_devolucion").show(truncate=False)
else:
    print("En local no hay Auto Loader: el esquema se infiere una sola vez al empezar.")
    spark.table(DEVOL).orderBy("id_devolucion").show(truncate=False)
''')
nb.md("""
En Databricks verás que las filas del lote 1 y 2 tienen `motivo`, y que la devolución con monto `"diez"` tiene
`monto = null` y el texto original en **`_rescued_data`** (junto con el nombre del archivo). Nada se perdió.

**Descubrimiento de archivos.** Por defecto Auto Loader **lista el directorio** en cada micro-lote; con millones de
archivos eso se vuelve lento y caro. Con **eventos de archivos** (`cloudFiles.useManagedFileEvents = true` sobre
una *external location* con eventos activados, o el modo clásico `cloudFiles.useNotifications`) el almacenamiento
avisa de cada archivo nuevo y Auto Loader no necesita listar.
""")

casos(nb, N, "autoloader")

# 7
nb.md(f"""
## 7. Formatos de origen

El objetivo 2.1 pide ingerir **Delta, Parquet, JSON, Iceberg, CSV y binarios**{sup(7)}. Desde la guía de octubre
de 2026 ya no aparecen ORC, Avro, XML ni texto plano.

| Formato | Lectura por lotes (SQL) | Notas |
|---|---|---|
| Delta | `SELECT * FROM delta.\\`ruta\\`` o la tabla de UC | Como fuente de streaming: `readStream.table(...)` |
| Parquet | `read_files(ruta, format => 'parquet')` | El esquema viene en el archivo |
| JSON | `read_files(ruta, format => 'json')` | `multiLine` para documentos de varias líneas |
| CSV | `read_files(ruta, format => 'csv', header => true)` | Cuidado con separadores, comillas e `inferSchema` |
| Binario | `read_files(ruta, format => 'binaryFile')` | Columnas `path`, `modificationTime`, `length`, `content` |
| Iceberg | Tabla Iceberg gestionada de UC o catálogo foráneo | Se lee y escribe como cualquier tabla de UC |

**Iceberg.** Unity Catalog crea tablas **Apache Iceberg gestionadas** (`CREATE TABLE ... USING ICEBERG`) y expone
tablas Delta a motores Iceberg con *External Iceberg Reads* (antes UniForm). Para un ingeniero de datos, leer o
escribir una tabla Iceberg de UC es igual que una Delta: `spark.read.table("cat.esq.tabla")`.

El formato `binaryFile` es útil para imágenes, PDF o audio; `pathGlobFilter` filtra por extensión:
""" + refs([(7, "read_files table-valued function", DBX + "sql/language-manual/functions/read_files")]))
nb.code('''
RUTA_BIN = f"{RUTA_LANDING}/{PREFIJO}/facturas"
for i in range(3):
    escribir_texto(f"{RUTA_BIN}/factura_{i}.txt", f"FACTURA {i}\\n" * (i + 1))
escribir_texto(f"{RUTA_BIN}/notas.md", "no es una factura")
binarios = spark.read.format("binaryFile").option("pathGlobFilter", "*.txt").load(RUTA_BIN)
binarios.printSchema()
binarios.select(F.element_at(F.split("path", "/"), -1).alias("archivo"), "length").orderBy("archivo").show()
''')
nb.code('''
# Parquet y CSV a partir de los mismos pedidos (para comparar lectores)
pedidos = (spark.read.schema(ESQUEMA_KAFKA).json(RUTA_KAFKA).filter("topic = 'pedidos'")
           .select(F.from_json("value", "id_pedido BIGINT, precio DOUBLE").alias("v")).select("v.*"))
pedidos.write.mode("overwrite").parquet(f"{RUTA_LANDING}/{PREFIJO}/parquet")
pedidos.write.mode("overwrite").option("header", True).csv(f"{RUTA_LANDING}/{PREFIJO}/csv")
print("Parquet:", spark.read.parquet(f"{RUTA_LANDING}/{PREFIJO}/parquet").schema.simpleString())
print("CSV sin inferSchema:", spark.read.option("header", True).csv(f"{RUTA_LANDING}/{PREFIJO}/csv").schema.simpleString())
print("CSV con inferSchema:", spark.read.option("header", True).option("inferSchema", True)
      .csv(f"{RUTA_LANDING}/{PREFIJO}/csv").schema.simpleString())
if EN_DATABRICKS:
    spark.sql(f"SELECT count(*) AS filas FROM read_files('{RUTA_LANDING}/{PREFIJO}/csv', format => 'csv', header => true)").show()
''')
nb.md("""
En CSV, sin `inferSchema` (o sin esquema explícito) todas las columnas son **texto**. En producción conviene dar el
esquema o usar *schema hints*.
""")

casos(nb, N, "formatos")

# 8
nb.md(f"""
## 8. De bronce multiplex a plata

Cada tema tiene su propio stream: lee el bronce como **fuente de streaming Delta**, filtra el tema, interpreta el
`value` con su esquema y escribe en su tabla de plata. Así, un error en un tema no detiene a los demás y cada tabla
tiene su propio checkpoint{sup(8)}.
""" + refs([(8, "Delta table streaming reads and writes", DBX + "structured-streaming/delta-lake")]))
nb.code('''
ESQUEMAS = {
    "pedidos": "id_pedido BIGINT, id_cliente INT, id_producto INT, cantidad INT, precio DOUBLE, fecha_pedido TIMESTAMP",
    "clientes": "id_cliente INT, nombre STRING, email STRING, ciudad STRING, actualizado TIMESTAMP",
}


def bronce_a_plata(tema):
    destino = tabla(f"b01_plata_{tema}")
    q = (spark.readStream.table(BRONCE)
         .filter(F.col("topic") == tema)
         .select(F.from_json("value", ESQUEMAS[tema]).alias("v"), "offset", "fecha_ingesta")
         .select("v.*", "offset", "fecha_ingesta")
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/plata_{tema}")
         .trigger(availableNow=True).toTable(destino))
    q.awaitTermination()
    return destino


for tema in ESQUEMAS:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(f'b01_plata_{tema}')}")
    t = bronce_a_plata(tema)
    print(tema, "→", spark.table(t).count(), "filas")
spark.table(tabla("b01_plata_pedidos")).orderBy("id_pedido").show(3)
''')
nb.md("""
Fíjate en que la tabla de clientes de plata tiene **varias filas por cliente** (cada evento es una actualización).
Quedarse con la versión más reciente de cada cliente es un problema de **CDC** (Bloque 4) y de
**deduplicación** (Bloque 3).
""")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Bronce en Delta con metadatos de ingesta (`_metadata.file_path`, hora de ingesta, offset): es la fuente de verdad
  reprocesable.
* Un checkpoint **por stream** y **por destino**; nunca compartir checkpoints.
* Auto Loader con `schemaLocation`, *schema hints* para columnas críticas y `_rescued_data`.
* Eventos de archivos para directorios con muchos archivos; `maxFilesPerTrigger` o `maxBytesPerTrigger` para
  controlar el tamaño del lote.
* Credenciales de Kafka y otros buses en **secretos**, nunca en el código.

**❌ Malas prácticas**

* Usar Kafka como almacenamiento histórico (retención limitada).
* Interpretar y limpiar en el mismo paso de ingesta (si la lógica falla, pierdes el dato crudo).
* Esperar que `startingOffsets` cambie algo en un stream que ya tiene checkpoint.
* `schemaEvolutionMode = addNewColumns` en un job **sin reintentos**.

**🎯 Tips para el examen**

* Multiplex: una tabla bronce para muchos temas; luego **un stream por tema** con `filter(topic = ...)` y
  `from_json`.
* Fuente Kafka: `key`/`value` en **BINARY** → `CAST(value AS STRING)`.
* `availableNow` = procesar lo pendiente y parar (cargas programadas e idempotentes).
* Tipo incorrecto → `_rescued_data`; columna nueva → depende del modo de evolución.
* `binaryFile` → `path`, `modificationTime`, `length`, `content`.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Contar por tema", """
Cuenta cuántos eventos de cada tema hay en el bronce **por lote de origen** (archivo). Usa `archivo_origen`.
""", """
`archivo_origen` guarda la ruta completa; con `element_at(split(..., '/'), -1)` nos quedamos con el nombre. Cada
lote de 200 eventos tiene 120 pedidos, 40 clientes y 40 productos, porque el tema se asigna por `offset % 5`.
""", '''
(spark.table(BRONCE).groupBy(F.element_at(F.split("archivo_origen", "/"), -1).alias("archivo"), "topic")
 .count().orderBy("archivo", "topic").show())
''')
resuelto(nb, "🟡", 2, "Ingesta incremental", """
Haz llegar los lotes 4 y 5, vuelve a ejecutar la ingesta del bronce y la de plata de pedidos. ¿Cuántas filas nuevas
llegaron a cada tabla?
""", """
Cada lote trae 200 eventos (120 pedidos). Los checkpoints recuerdan qué se procesó: el bronce recibe 400 filas y la
plata de pedidos 240. Si vuelves a ejecutar sin lotes nuevos, no llega nada.
""", '''
antes_b, antes_p = spark.table(BRONCE).count(), spark.table(tabla("b01_plata_pedidos")).count()
llegar_lote(4); llegar_lote(5)
ingestar_bronce(); bronce_a_plata("pedidos")
print("Nuevas en bronce:", spark.table(BRONCE).count() - antes_b,
      "| nuevas en plata de pedidos:", spark.table(tabla("b01_plata_pedidos")).count() - antes_p)
''')
resuelto(nb, "🔴", 3, "Plata de productos", """
Crea el stream de plata para el tema `productos` con el esquema
`id_producto INT, nombre STRING, categoria STRING, precio_lista DOUBLE`. ¿Cuántos productos distintos hay?
""", """
Basta con añadir el esquema al diccionario y llamar a `bronce_a_plata`. Como el stream es nuevo (checkpoint nuevo),
lee **todo** el bronce desde la versión 0. Los productos se repiten (cada evento es una actualización), así que hay
muchas filas pero solo 20 productos distintos.
""", '''
ESQUEMAS["productos"] = "id_producto INT, nombre STRING, categoria STRING, precio_lista DOUBLE"
spark.sql(f"DROP TABLE IF EXISTS {tabla('b01_plata_productos')}")
t = bronce_a_plata("productos")
print(spark.table(t).count(), "filas |", spark.table(t).select("id_producto").distinct().count(), "productos distintos")
''')
resuelto(nb, "🟣", 4, "Reprocesar un tema desde cero", """
Descubres que el esquema de pedidos estaba mal: `cantidad` debía llamarse `unidades`. ¿Cómo reconstruyes la plata de
pedidos **sin volver a leer el bus de mensajes**?
""", """
El bronce guarda los `value` originales, así que se puede **reprocesar**: borra la tabla de plata y su checkpoint
(o usa un checkpoint nuevo), corrige el esquema y vuelve a lanzar el stream: lee todo el bronce desde el principio.
Esta es la ventaja de tener un bronce completo en Delta: el bus de mensajes ya podría haber borrado esos eventos.
""", '''
ESQUEMAS["pedidos"] = ESQUEMAS["pedidos"].replace("cantidad INT", "unidades INT")
spark.sql(f"DROP TABLE IF EXISTS {tabla('b01_plata_pedidos')}")
borrar_ruta(f"{RUTA_CHK}/plata_pedidos")
t = bronce_a_plata("pedidos")
print(spark.table(t).columns, spark.table(t).count())
''')

nb.md("Limpieza (borra tablas, archivos y checkpoints del bloque):")
nb.code('''
for t in ("b01_bronce_eventos", "b01_bronce_devoluciones", "b01_plata_pedidos", "b01_plata_clientes",
          "b01_plata_productos"):
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
reiniciar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Bronce **multiplex**: una tabla para muchos temas; un stream por tema hacia plata.",
    "Fuente Kafka: `key`/`value` binarios, `topic`, `partition`, `offset`, `timestamp`; `startingOffsets` solo al inicio.",
    "Auto Loader fiable: `schemaLocation`, *hints*, modos de evolución, `_rescued_data`, eventos de archivos.",
    "Formatos: Delta, Parquet, JSON, CSV, `binaryFile` e Iceberg (tablas de UC).",
    "`availableNow` + checkpoint = cargas incrementales idempotentes.",
])
nb.guardar(notebook_teoria(N))
