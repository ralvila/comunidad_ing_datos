"""Construye el notebook de teoría del Bloque 6 · Structured Streaming."""
from pathlib import Path

from codigo_bloques import PREP_B06
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_structured_streaming" / "B06_teoria_streaming.ipynb"
SPARK = "https://spark.apache.org/docs/latest/streaming/"

nb = Notebook()
nb.md(f"""
# Bloque 6 · Structured Streaming

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 3 y 5)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender el modelo de Structured Streaming: **tabla sin límite**, **micro-lotes** y procesamiento incremental.
2. Leer un flujo con `readStream` (archivos y tablas Delta) y escribirlo con `writeStream` en una tabla Delta.
3. Dominar los **checkpoints**, los **triggers** (`availableNow`, `processingTime`) y los **modos de salida**
   (`append`, `complete`, `update`).
4. Hacer agregaciones, *joins* con tablas estáticas y *upserts* con `foreachBatch`.
5. Saber qué cambia en **serverless** y cómo se conecta todo con Auto Loader y los pipelines declarativos.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: ingesta incremental y en streaming.
* Sección **3 · Data Transformation and Modeling (22 %)**: procesamiento incremental entre capas (multi-hop).
* Es la base de los Bloques 7 (Auto Loader), 13 (multi-hop) y 14 (pipelines declarativos).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. El modelo de Structured Streaming
3. Leer un flujo: `readStream`
4. Escribir un flujo: `writeStream`, checkpoint y trigger
5. Procesamiento incremental: solo lo nuevo
6. Leer una tabla Delta en streaming (bronce → plata)
7. Agregaciones y modos de salida
8. *Joins* con tablas estáticas
9. `foreachBatch`: `MERGE` y lógica por lote
10. Monitorear, detener y reiniciar consultas
11. Buenas prácticas, malas prácticas y tips para el examen
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación define el esquema de los pedidos, las carpetas `ENTRADA` (donde \"llegan\" archivos) y "
      "`CHECKPOINTS`, y las funciones `llegan_archivos()` y `filas_por_lote()`.")
nb.code(PREP_B06)

# 2
nb.md(f"""
## 2. El modelo de Structured Streaming

Structured Streaming trata un flujo de datos como una **tabla a la que no paran de llegar filas** (*unbounded
table*){sup(1)}. Escribes la consulta **igual que en batch** (con la API de DataFrames o SQL) y Spark la ejecuta de
forma **incremental**: en cada **micro-lote** procesa solo los datos nuevos y actualiza el resultado.

```text
 fuente (archivos, Kafka, tabla Delta)  →  transformaciones (select, filter, join, groupBy)  →  destino (tabla Delta)
                                         ↑                                                   ↑
                                   readStream                                   writeStream + checkpoint
```

| Concepto | Qué es |
|---|---|
| **Fuente** (*source*) | De dónde se lee: archivos (`json`, `csv`, `cloudFiles`), tablas Delta, Kafka, Event Hubs, Kinesis |
| **Destino** (*sink*) | Dónde se escribe: tablas Delta (lo habitual), Kafka, `foreachBatch`, consola/memoria (pruebas) |
| **Micro-lote** | Cada ejecución incremental de la consulta |
| **Checkpoint** | Carpeta donde se guarda el progreso (qué se leyó) y el estado (agregaciones) |
| **Trigger** | Cuándo se ejecuta cada micro-lote |
| **Modo de salida** | Qué filas del resultado se escriben en cada micro-lote |

Gracias al checkpoint y a destinos transaccionales como Delta, Structured Streaming garantiza **exactamente una vez**
(*exactly-once*) de extremo a extremo: si la consulta falla y se reinicia, continúa donde quedó sin duplicar ni
perder datos.
""" + refs([(1, "Structured Streaming Programming Guide", SPARK + "index.html")]))

# 3
nb.md(f"""
## 3. Leer un flujo: `readStream`

`spark.readStream` es la versión streaming de `spark.read`{sup(2)}. Con archivos hay que dar el **esquema** (no se
infiere en cada lote) y se pueden limitar los archivos por micro-lote con `maxFilesPerTrigger`.
""" + refs([(2, "Structured Streaming concepts (Databricks)", DBX + "structured-streaming/concepts")]))
nb.code('''
flujo = (spark.readStream
         .format("json")
         .schema(ESQUEMA_PEDIDOS)
         .option("maxFilesPerTrigger", 2)      # como mucho 2 archivos por micro-lote
         .load(ENTRADA))
print("¿Es un flujo?", flujo.isStreaming)
flujo.printSchema()
''')
nb.md("""
Un DataFrame de streaming **no se puede** consultar con `count()`, `show()` o `collect()` directamente: no tiene fin.
Hay que **iniciar una consulta** con `writeStream`.
""")

# 4
nb.md(f"""
## 4. Escribir un flujo: `writeStream`, checkpoint y trigger

```python
(df.writeStream
   .format("delta")                                   # por defecto en Databricks
   .outputMode("append")                              # append | complete | update
   .option("checkpointLocation", "/Volumes/.../checkpoints/pedidos_bronce")
   .trigger(availableNow=True)                        # procesa lo disponible y termina
   .toTable("pedidos_bronce"))
```

| Trigger | Comportamiento | En serverless |
|---|---|---|
| *(sin trigger)* | Micro-lotes continuos, uno tras otro (por defecto cada 0 s) | ❌ |
| `processingTime="1 minute"` | Un micro-lote cada intervalo; la consulta sigue viva | ❌ |
| `availableNow=True` | Procesa **todo lo pendiente** (en varios micro-lotes si hace falta) y **se detiene** | ✅ |
| `once=True` | Un único micro-lote con todo lo pendiente (obsoleto: usa `availableNow`) | ✅ |
| `realTime=...` | *Real-time mode* para latencias de milisegundos (clusters clásicos) | ❌ |

Con `availableNow` tienes un **streaming "por lotes" incremental**: un Job programado cada hora procesa lo nuevo y
termina, sin pagar un cluster encendido 24/7{sup(3)}. En serverless, `availableNow` es el trigger habitual.

> ⚠️ Cada consulta necesita **su propio checkpoint**. Nunca compartas un checkpoint entre dos consultas distintas.
""" + refs([(3, "Configure Structured Streaming trigger intervals", DBX + "structured-streaming/triggers")]))
nb.code('''
TB = tabla("b06_pedidos_bronce")
spark.sql(f"DROP TABLE IF EXISTS {TB}")

print("Llegan:", llegan_archivos("pedidos_2025-01-0[1-4].json"))
q = (flujo
     .withColumn("archivo_origen", F.col("_metadata.file_name"))
     .writeStream
     .option("checkpointLocation", f"{CHECKPOINTS}/bronce")
     .trigger(availableNow=True)
     .toTable(TB))
q.awaitTermination()                       # espera a que termine (availableNow se detiene solo)
print("Filas por micro-lote:", filas_por_lote(q), "| filas en la tabla:", spark.table(TB).count())
''')
nb.md("Con `maxFilesPerTrigger = 2` y 4 archivos, la consulta hizo **2 micro-lotes** antes de detenerse.")

# 5
nb.md("""
## 5. Procesamiento incremental: solo lo nuevo

Si volvemos a lanzar **la misma consulta con el mismo checkpoint**, Spark sabe qué archivos ya procesó y solo lee los
nuevos.
""")
nb.code('''
def cargar_bronce():
    q = (spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).option("maxFilesPerTrigger", 2).load(ENTRADA)
         .withColumn("archivo_origen", F.col("_metadata.file_name"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/bronce")
         .trigger(availableNow=True).toTable(TB))
    q.awaitTermination()
    print(f"   micro-lotes: {filas_por_lote(q)} | total en la tabla: {spark.table(TB).count()}")


print("Sin archivos nuevos:"); cargar_bronce()
print("Llegan:", llegan_archivos("pedidos_2025-01-0[5-7].json")); cargar_bronce()
''')
nb.md("""
La primera ejecución no leyó nada (0 micro-lotes con datos) y la segunda solo los 3 archivos nuevos. El checkpoint
guarda en `offsets/` y `commits/` qué se leyó y qué se confirmó: **borrar el checkpoint** hace que la consulta empiece
de cero (y duplique datos si el destino ya tenía filas).
""")
nb.code('''
for sub in sorted(p.name for p in Path(f"{CHECKPOINTS}/bronce").iterdir() if not p.name.startswith(".")):
    print("checkpoint/", sub)
''')

# 6
nb.md(f"""
## 6. Leer una tabla Delta en streaming (bronce → plata)

Una tabla Delta también puede ser **fuente** de streaming: cada micro-lote lee las filas **añadidas** desde la última
vez{sup(4)}. Así se encadenan capas de forma incremental (arquitectura multi-hop, Bloque 13).

```python
spark.readStream.table("pedidos_bronce")          # o .format("delta").load(ruta)
```

* La fuente debe ser de **solo añadir** (*append-only*). Si la tabla de origen recibe `UPDATE`, `DELETE` o `MERGE`,
  la consulta falla, salvo que uses `.option("skipChangeCommits", "true")` (ignora esos cambios) o leas el **Change
  Data Feed** (Bloque 14).
* En SQL, dentro de los pipelines declarativos, se escribe `FROM STREAM(pedidos_bronce)`.
""" + refs([(4, "Delta table streaming reads and writes", DBX + "structured-streaming/delta-lake")]))
nb.code('''
TS = tabla("b06_pedidos_plata")
spark.sql(f"DROP TABLE IF EXISTS {TS}")


def cargar_plata():
    q = (spark.readStream.table(TB)
         .filter("id_cliente IS NOT NULL")
         .select("id_pedido", "fecha_hora", "id_cliente", F.lower("canal").alias("canal"), "estado",
                 F.round(F.aggregate("items", F.lit(0.0), lambda a, x: a + x["cantidad"] * x["precio_unitario"]),
                         2).alias("total"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/plata")
         .trigger(availableNow=True).toTable(TS))
    q.awaitTermination()
    print(f"   filas leídas de bronce: {sum(filas_por_lote(q))} | total en plata: {spark.table(TS).count()}")


cargar_plata()
print("Llegan:", llegan_archivos("pedidos_2025-01-0[89].json")); cargar_bronce(); cargar_plata()
''')

# 7
nb.md(f"""
## 7. Agregaciones y modos de salida

| Modo | Qué escribe en cada micro-lote | Cuándo |
|---|---|---|
| `append` (por defecto) | Solo filas **nuevas** que ya no cambiarán | Sin agregaciones, o agregaciones por ventana **con watermark** |
| `complete` | **Todo** el resultado, reemplazando el anterior | Agregaciones pequeñas (por ejemplo, totales por canal) |
| `update` | Solo las filas del resultado que **cambiaron** | Destinos que aceptan *upserts* (con `foreachBatch`) |

Las agregaciones guardan **estado** en el checkpoint. Para que el estado no crezca sin límite, con datos por tiempo
se usan **ventanas** y **watermarks**{sup(5)}:

```python
(df.withWatermark("fecha_hora", "1 hour")                    # acepta eventos hasta 1 h tarde
   .groupBy(F.window("fecha_hora", "1 day"), "canal")        # ventanas fijas (tumbling) de 1 día
   .agg(F.count("*").alias("pedidos")))
```

El *watermark* le dice a Spark cuánto esperar por datos tardíos: pasado ese margen, la ventana se cierra, se escribe
(en modo `append`) y su estado se borra.
""" + refs([(5, "Apply watermarks to control data processing thresholds", DBX + "structured-streaming/watermarks")]))
nb.code('''
TA = tabla("b06_pedidos_por_canal")
spark.sql(f"DROP TABLE IF EXISTS {TA}")
q = (spark.readStream.table(TS)
     .groupBy("canal").agg(F.count("*").alias("pedidos"), F.round(F.sum("total"), 2).alias("ventas"))
     .writeStream.outputMode("complete")
     .option("checkpointLocation", f"{CHECKPOINTS}/por_canal")
     .trigger(availableNow=True).toTable(TA))
q.awaitTermination()
spark.table(TA).orderBy("canal").show()
''')
nb.md("""
> 💡 En la práctica, los agregados de la capa oro se suelen calcular con **vistas materializadas** (Bloques 11 y 14),
> que Databricks refresca de forma incremental sin que gestiones estado ni checkpoints.
""")

# 8
nb.md(f"""
## 8. *Joins* con tablas estáticas

Un flujo se puede unir con una tabla **estática** (*stream-static join*){sup(6)}: en cada micro-lote, las filas nuevas
del flujo se unen con la **versión actual** de la tabla estática. Es la forma típica de **enriquecer** eventos con
dimensiones (clientes, productos).

* Si la tabla estática cambia, los micro-lotes siguientes ven los cambios, pero las filas ya procesadas **no** se
  recalculan.
* Los *joins* entre dos flujos (*stream-stream*) también existen, pero necesitan watermarks y guardan estado.
""" + refs([(6, "Stream-static joins", DBX + "transform/join#stream-static")]))
nb.code('''
productos = spark.read.json(f"{RUTA_LANDING}/productos/productos.json").select("id_producto", "categoria")
TI = tabla("b06_items_enriquecidos")
spark.sql(f"DROP TABLE IF EXISTS {TI}")
q = (spark.readStream.table(TB)
     .select("id_pedido", F.explode("items").alias("it"))
     .select("id_pedido", "it.id_producto", "it.cantidad", "it.precio_unitario")
     .join(productos, "id_producto", "left")
     .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/items")
     .trigger(availableNow=True).toTable(TI))
q.awaitTermination()
spark.table(TI).groupBy("categoria").count().orderBy("categoria").show()
''')

# 9
nb.md(f"""
## 9. `foreachBatch`: `MERGE` y lógica por lote

`foreachBatch` entrega cada micro-lote como un **DataFrame normal (batch)** a una función tuya{sup(7)}. Sirve para:

* hacer **`MERGE`** (*upsert*) en una tabla Delta, por ejemplo para deduplicar;
* escribir en varios destinos o en destinos sin soporte de streaming.

```python
def upsert(lote_df, id_lote):
    lote_df.createOrReplaceTempView("lote")
    lote_df.sparkSession.sql("MERGE INTO destino t USING lote s ON ... WHEN MATCHED ... WHEN NOT MATCHED ...")

df.writeStream.foreachBatch(upsert).option("checkpointLocation", ...).trigger(availableNow=True).start()
```

> ⚠️ Dentro de la función usa `lote_df.sparkSession` (no la variable global `spark`) y haz la lógica **idempotente**:
> si un lote se reintenta, se ejecuta otra vez.
""" + refs([(7, "Use foreachBatch to write to arbitrary data sinks", DBX + "structured-streaming/foreach")]))
nb.code('''
TU = tabla("b06_pedidos_unicos")
spark.sql(f"DROP TABLE IF EXISTS {TU}")
spark.sql(f"CREATE TABLE {TU} (id_pedido BIGINT, estado STRING, archivo_origen STRING)")


def upsert_pedidos(lote_df, id_lote):
    (lote_df.dropDuplicates(["id_pedido"])          # el MERGE exige claves únicas en el origen
            .createOrReplaceTempView("lote_pedidos"))
    lote_df.sparkSession.sql(f"""
        MERGE INTO {TU} t USING lote_pedidos s ON t.id_pedido = s.id_pedido
        WHEN MATCHED THEN UPDATE SET t.estado = s.estado, t.archivo_origen = s.archivo_origen
        WHEN NOT MATCHED THEN INSERT (id_pedido, estado, archivo_origen) VALUES (s.id_pedido, s.estado, s.archivo_origen)
    """)


q = (spark.readStream.table(TB).select("id_pedido", "estado", "archivo_origen")
     .writeStream.foreachBatch(upsert_pedidos)
     .option("checkpointLocation", f"{CHECKPOINTS}/unicos")
     .trigger(availableNow=True).start())
q.awaitTermination()
print("Filas en bronce:", spark.table(TB).count(), "| pedidos únicos:", spark.table(TU).count())
''')

# 10
nb.md(f"""
## 10. Monitorear, detener y reiniciar consultas

| Necesito | Cómo |
|---|---|
| Ver si sigue activa | `q.isActive`, `q.status` |
| Métricas del último micro-lote | `q.lastProgress` (filas leídas, duración, *watermark*...) |
| Historial reciente | `q.recentProgress` |
| Esperar o detener | `q.awaitTermination()`, `q.stop()` |
| Consultas activas | `spark.streams.active` |
| Ver errores | `q.exception()` |

En los notebooks de Databricks clásicos, cada consulta muestra un panel con gráficos; en Jobs, la pestaña de la
ejecución muestra el progreso y, en pipelines declarativos, el grafo del pipeline (Bloque 14){sup(8)}.

**Recuperación ante fallos:** si una consulta falla (por ejemplo, por un cambio de esquema), corrige la causa y
**vuelve a lanzarla con el mismo checkpoint**: continuará desde el último micro-lote confirmado. Para reprocesar
todo desde el principio, usa un checkpoint **nuevo** y vacía (o reemplaza) el destino.
""" + refs([(8, "Monitoring Structured Streaming queries", DBX + "structured-streaming/stream-monitoring")]))
nb.code('''
p = q.lastProgress
print({k: p[k] for k in ["batchId", "numInputRows", "timestamp"]})
print("Consultas activas:", len(spark.streams.active))
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Un **checkpoint por consulta**, en una ruta estable (un volumen), junto al destino.
* `trigger(availableNow=True)` en Jobs programados: incremental y sin cómputo encendido todo el día.
* Esquema explícito (o Auto Loader con inferencia) en las fuentes de archivos.
* `foreachBatch` + `MERGE` para deduplicar o hacer *upserts*; lógica idempotente.

### ❌ Malas prácticas

* Compartir o borrar checkpoints "para arreglar" un error (duplica o pierde datos).
* Agregaciones con estado sin *watermark* sobre datos infinitos (el estado crece sin límite).
* Leer en streaming una tabla que recibe `UPDATE`/`DELETE` sin `skipChangeCommits` o CDF.
* `processingTime` o triggers continuos en serverless (no están soportados).

### 💡 Tips para el examen

* `readStream` / `writeStream`; `toTable()` o `start()`; `checkpointLocation` obligatorio en producción.
* `availableNow=True` = procesa lo pendiente y para (reemplaza a `once=True`).
* `append` (nuevas filas), `complete` (todo el resultado), `update` (filas cambiadas).
* Watermark = cuánto esperar datos tardíos; limita el estado.
* Exactly-once = checkpoint + destino transaccional (Delta).
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Cuántas consultas hay activas?

Después de las secciones anteriores, ¿quedó alguna consulta activa? ¿Por qué?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Ninguna: con `availableNow` cada consulta procesa lo pendiente y **se detiene sola**. Con `processingTime` seguiría
activa hasta `q.stop()`.
</details>""")
nb.code('print([s.name for s in spark.streams.active])')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Llegan los últimos días

Simula la llegada de los archivos del 10 al 14 de enero y propaga los datos a bronce y plata. ¿Cuántas filas nuevas
entraron en cada capa?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Basta con relanzar las dos consultas: sus checkpoints saben qué falta. Plata recibe menos filas que bronce porque
filtra los pedidos sin cliente.
</details>""")
nb.code('''
antes_b, antes_s = spark.table(TB).count(), spark.table(TS).count()
llegan_archivos("pedidos_2025-01-1*.json")
cargar_bronce(); cargar_plata()
print("Nuevas en bronce:", spark.table(TB).count() - antes_b, "| nuevas en plata:", spark.table(TS).count() - antes_s)
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Ventanas diarias con watermark

Con `TS` como fuente, cuenta los pedidos por **día** (ventana de 1 día) y canal, con un *watermark* de 1 hora, y
escribe el resultado en modo `complete`. Muestra los 5 primeros días del canal `web`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`F.window("fecha_hora", "1 day")` crea una columna `window` con `start` y `end`. En modo `complete` se reescribe todo
el resultado en cada lote; en modo `append` solo se escribirían las ventanas ya cerradas por el *watermark*.
</details>""")
nb.code('''
TV = tabla("b06_pedidos_dia")
spark.sql(f"DROP TABLE IF EXISTS {TV}")
q = (spark.readStream.table(TS)
     .withWatermark("fecha_hora", "1 hour")
     .groupBy(F.window("fecha_hora", "1 day"), "canal").agg(F.count("*").alias("pedidos"))
     .select(F.col("window.start").cast("date").alias("dia"), "canal", "pedidos")
     .writeStream.outputMode("complete")
     .option("checkpointLocation", f"{CHECKPOINTS}/por_dia")
     .trigger(availableNow=True).toTable(TV))
q.awaitTermination()
spark.table(TV).filter("canal = 'web'").orderBy("dia").show(5)
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Un error de checkpoint

Un compañero lanza `cargar_bronce()` pero con un checkpoint **nuevo** (vacío). ¿Qué pasa con la tabla bronce?
Compruébalo con una copia de la consulta que escriba en otra tabla, y luego explica cómo lo arreglarías.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con un checkpoint vacío la consulta cree que no ha leído nada y **vuelve a procesar todos los archivos**: si escribe
en la tabla de siempre, **duplica** todas las filas. Soluciones: recuperar el checkpoint original; o reconstruir el
destino desde cero (`CREATE OR REPLACE` / borrar la tabla) junto con el checkpoint nuevo; o deduplicar con
`foreachBatch` + `MERGE`.
</details>""")
nb.code('''
TX = tabla("b06_bronce_copia")
spark.sql(f"CREATE OR REPLACE TABLE {TX} AS SELECT * FROM {TB}")   # simulamos la tabla con los datos de siempre
q = (spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).load(ENTRADA)
     .withColumn("archivo_origen", F.col("_metadata.file_name"))
     .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/checkpoint_nuevo")
     .trigger(availableNow=True).toTable(TX))
q.awaitTermination()
print("Bronce:", spark.table(TB).count(), "| copia tras el error:", spark.table(TX).count())
''')

nb.md("Limpieza: borramos las tablas y la carpeta de trabajo (con los checkpoints).")
nb.code('''
for t in [TB, TS, TA, TI, TU, TV, TX]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y checkpoints del Bloque 6 eliminados")
''')

nb.md("""
## 13. Resumen

* Streaming = tabla sin límite procesada en **micro-lotes** incrementales; misma API que batch.
* `readStream` (archivos con esquema, tablas Delta append-only) → transformaciones → `writeStream` (`toTable`).
* **Checkpoint**: progreso y estado; uno por consulta; garantiza *exactly-once* con Delta.
* **Triggers**: `availableNow` (procesa y para; el de serverless), `processingTime`, `once` (obsoleto).
* **Modos**: `append`, `complete`, `update`; *watermark* + ventanas para limitar el estado.
* *Stream-static joins* para enriquecer; `foreachBatch` para `MERGE` y lógica por lote.

**Siguiente:** `B06_guia_teorica.pdf` → `B06_ejercicios.ipynb` → `B06_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
