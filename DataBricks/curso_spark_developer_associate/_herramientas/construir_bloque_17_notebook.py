"""Construye el notebook de teoría del Bloque 17 · Structured Streaming."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from codigo_streaming import CODIGO_STREAMING
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_structured_streaming" / "B17_teoria_structured_streaming.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
GUIA = DOCS + "streaming/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 17 · Structured Streaming

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio-avanzado (requiere los Bloques 5 a 10 y 14)
**Tiempo estimado:** 3,5 horas

> ⏱️ En Databricks Free Edition cada consulta de streaming tarda unos segundos en arrancar: ejecutar el notebook
> completo lleva unos **10-12 minutos**. Es normal.

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender el modelo de Structured Streaming: un flujo como una **tabla que no deja de crecer**.
2. Leer un flujo con `readStream` y escribirlo con `writeStream`.
3. Elegir el **modo de salida** (`append`, `update`, `complete`), el **sink** y el **trigger** correctos.
4. Usar **checkpoints** para que una consulta continúe donde se quedó, sin duplicar datos.
5. Agrupar por **ventanas de tiempo** y controlar los datos atrasados con **watermarks**.
6. Unir un flujo con una tabla, eliminar duplicados y usar `foreachBatch`.

Cubre **Structured Streaming (10 %)** del examen.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es Structured Streaming?
3. Leer un flujo: `readStream`
4. Transformaciones: con y sin estado
5. Escribir un flujo: sinks, modos de salida y triggers
6. Checkpoints y tolerancia a fallos
7. Monitorear y detener consultas
8. Ventanas de tiempo y watermarks
9. Joins y eliminación de duplicados
10. `foreachBatch`
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b17"\n' + CODIGO_SALIDA.strip())
nb.md("""
Para practicar sin Kafka ni servicios externos, **simulamos** que llegan archivos a una carpeta: la función
`llegar(carpeta, mes)` escribe un archivo JSON con las ventas de un mes de 2024. Así funciona igual en Databricks y en
tu computador.
""")
nb.code(CODIGO_STREAMING)

nb.md(f"""
## 2. ¿Qué es Structured Streaming?

Structured Streaming{sup(1)} es el motor de Spark para procesar datos **que no dejan de llegar** (eventos, archivos,
mensajes de Kafka). La idea clave: un flujo es una **tabla sin final** (*unbounded table*). Cada dato nuevo es una fila
que se añade a esa tabla, y tu consulta es la misma que escribirías con un DataFrame normal.

```text
 datos que llegan ──► tabla de entrada (crece) ──► consulta (DataFrame API) ──► tabla de resultado ──► sink
```

Spark ejecuta la consulta de forma **incremental** en **micro-lotes** (*micro-batches*): cada cierto tiempo mira qué
datos nuevos hay, los procesa y actualiza el resultado. No vuelve a procesar lo que ya procesó.

| Concepto | Lote (*batch*) | Streaming |
|---|---|---|
| Leer | `spark.read` | `spark.readStream` |
| Escribir | `df.write` ... `.save()` | `df.writeStream` ... `.start()` |
| Resultado de escribir | Termina | Devuelve un `StreamingQuery` que sigue vivo |
| `df.isStreaming` | `False` | `True` |

> 💡 **Para el examen:** casi todo lo que sabes de DataFrames sirve en streaming. Cambian la lectura, la escritura y
> algunas operaciones que no tienen sentido en datos infinitos (ver sección 4).

> ⚠️ **Databricks serverless (Free Edition):** solo admite triggers que **terminan**, como `availableNow`. En este
> notebook todas las consultas usan `trigger(availableNow=True)`: procesan todo lo disponible y se detienen{sup(2)}.
""" + refs([(1, "Structured Streaming Programming Guide", GUIA + "index.html"),
            (2, "Databricks: Serverless compute limitations",
             "https://docs.databricks.com/aws/en/compute/serverless/limitations")]))

nb.md(f"""
## 3. Leer un flujo: `readStream`

Fuentes más comunes{sup(3)}:

| Fuente | Uso | Nota |
|---|---|---|
| Archivos (`json`, `csv`, `parquet`, `text`, `orc`) | Archivos que aparecen en una carpeta | Requieren **esquema** |
| Kafka | Mensajes de un *topic* | Columnas `key`, `value`, `topic`, `partition`, `offset`, `timestamp` |
| Tabla Delta (`spark.readStream.table(...)`) | Filas nuevas de una tabla | Habitual en Databricks |
| `rate` | Genera filas de prueba (`timestamp`, `value`) | Solo para pruebas |
| `socket` | Texto desde un puerto | Solo para pruebas; no en Databricks |

Con archivos, Spark **no infiere el esquema** por defecto (infiere solo con
`spark.sql.streaming.schemaInference`): debes pasarlo con `.schema(...)`. La opción `maxFilesPerTrigger` limita cuántos
archivos nuevos entran en cada micro-lote.
""" + refs([(3, "Input Sources", GUIA + "apis-on-dataframes-and-datasets.html#input-sources")]))
nb.code('''
ENTRADA = nueva_carpeta("entrada")
print("Filas por archivo:", [llegar(ENTRADA, mes) for mes in (1, 2, 3)])

flujo = (spark.readStream
              .schema(ESQUEMA_VENTAS)
              .option("maxFilesPerTrigger", 1)      # un archivo por micro-lote
              .json(ENTRADA))

print("¿Es un flujo?", flujo.isStreaming)
flujo.printSchema()
''')
nb.code('''
# ❌ Mal: un flujo de archivos sin esquema
try:
    spark.readStream.json(ENTRADA)
except Exception as e:
    print(type(e).__name__, "→", str(e).strip().splitlines()[0][:150])
''')

nb.md(f"""
## 4. Transformaciones: con y sin estado

* **Sin estado** (*stateless*): `select`, `filter`, `withColumn`, `explode`... Cada fila se procesa sola; Spark no
  recuerda nada entre micro-lotes.
* **Con estado** (*stateful*): `groupBy().agg()`, `dropDuplicates`, ventanas, joins entre flujos. Spark guarda un
  **estado** (por ejemplo, el conteo acumulado por canal) entre micro-lotes, en el *state store*{sup(4)}.

Operaciones **no soportadas** sobre un flujo (fallan con `AnalysisException`):

* `count()`, `show()`, `collect()`, `toPandas()` directamente sobre el flujo: no tiene final. Usa un sink.
* `orderBy` / `sort`, salvo después de una agregación en modo `complete`.
* `limit` y `take` en la mayoría de casos, `distinct` sin watermark en algunos sinks, varias agregaciones encadenadas.
""" + refs([(4, "Stateful operations and unsupported operations",
             GUIA + "apis-on-dataframes-and-datasets.html#unsupported-operations")]))
nb.code('''
# Transformación sin estado: igual que en un DataFrame normal
web = (flujo.filter(F.col("canal") == "web")
            .withColumn("importe", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))
            .select("id_venta", "fecha_hora", "importe"))
print("¿Sigue siendo un flujo?", web.isStreaming)

# ❌ Una acción directa sobre un flujo no funciona
try:
    flujo.count()
except Exception as e:
    print(type(e).__name__, "→", str(e).strip().splitlines()[0][:150])
''')

nb.md(f"""
## 5. Escribir un flujo: sinks, modos de salida y triggers

```python
consulta = (df.writeStream
              .format("delta")                       # sink
              .outputMode("append")                  # modo de salida
              .option("checkpointLocation", ruta)    # progreso y estado
              .trigger(availableNow=True)            # cuándo procesar
              .start(ruta_o_tabla))                  # o .toTable("catalogo.esquema.tabla")
```

### Sinks{sup(5)}

| Sink | Uso | Modos |
|---|---|---|
| Archivos (`parquet`, `json`, `csv`...) | Guardar resultados | Solo `append` |
| Delta / tabla (`toTable`) | El más usado en Databricks | `append`, `complete` |
| Kafka | Publicar mensajes | `append`, `update`, `complete` |
| `memory` | **Pruebas**: el resultado queda en una tabla en memoria del driver | Todos |
| `console` | **Pruebas**: imprime cada micro-lote | Todos |
| `foreachBatch` / `foreach` | Lógica propia por lote o por fila | Todos |

### Modos de salida (`outputMode`)

| Modo | Qué escribe en cada micro-lote | Cuándo se puede |
|---|---|---|
| `append` (por defecto) | Solo las filas **nuevas** que ya no cambiarán | Sin agregaciones, o agregaciones con **watermark** |
| `update` | Solo las filas del resultado que **cambiaron** | Con o sin agregaciones |
| `complete` | **Todo** el resultado, cada vez | Solo con agregaciones |

### Triggers

| Trigger | Comportamiento |
|---|---|
| (sin trigger) | Un micro-lote tras otro, en cuanto termina el anterior |
| `processingTime="10 seconds"` | Un micro-lote cada 10 s |
| `availableNow=True` | Procesa todo lo disponible (en varios lotes, respetando `maxFilesPerTrigger`) y **se detiene** |
| `once=True` | Como `availableNow`, pero en un solo lote (obsoleto) |
| `continuous="1 second"` | Modo continuo, baja latencia, muy limitado (experimental) |
""" + refs([(5, "Output Sinks and Output Modes", GUIA + "apis-on-dataframes-and-datasets.html#output-sinks")]))
nb.code('''
# Agregación en modo complete, sink memory (solo para pruebas)
por_canal = flujo.groupBy("canal").agg(F.count("*").alias("ventas"))

q = (por_canal.writeStream
              .format("memory").queryName("ventas_por_canal")    # nombre de la tabla en memoria
              .outputMode("complete")
              .option("checkpointLocation", f"{RUTA_SALIDA}/chk/por_canal")
              .trigger(availableNow=True)
              .start())
q.awaitTermination()                  # espera a que termine (availableNow se detiene solo)

spark.table("ventas_por_canal").orderBy("canal").show()
print("Micro-lotes ejecutados:", len(q.recentProgress))
''')
nb.code('''
# ¿Qué combinaciones de modo de salida son válidas?
sin_agregar = flujo.select("id_venta", "canal")
pruebas = [("sin agregación", sin_agregar, "append"), ("sin agregación", sin_agregar, "complete"),
           ("con agregación", por_canal, "append"), ("con agregación", por_canal, "update"),
           ("con agregación", por_canal, "complete")]
for i, (tipo, df, modo) in enumerate(pruebas):
    try:
        qq = (df.writeStream.format("memory").queryName(f"prueba_{i}").outputMode(modo)
                .option("checkpointLocation", f"{RUTA_SALIDA}/chk/prueba_{i}")
                .trigger(availableNow=True).start())
        qq.awaitTermination()
        print(f"{tipo:15} + {modo:8} → ✅ válido")
    except Exception as e:
        print(f"{tipo:15} + {modo:8} → ❌ {type(e).__name__}")
''')
nb.code('''
# Trigger processingTime: en serverless no está permitido
if EN_DATABRICKS:
    try:
        qq = (flujo.writeStream.format("memory").queryName("cada_5s")
                   .option("checkpointLocation", f"{RUTA_SALIDA}/chk/cada_5s")
                   .trigger(processingTime="5 seconds").start())
        qq.awaitTermination(15)
        qq.stop()
        print("processingTime funcionó (no es serverless)")
    except Exception as e:
        print("❌", type(e).__name__, "→", str(e).strip().splitlines()[0][:150])
else:
    qq = (flujo.writeStream.format("memory").queryName("cada_5s")
               .option("checkpointLocation", f"{RUTA_SALIDA}/chk/cada_5s")
               .trigger(processingTime="5 seconds").start())
    time.sleep(8)
    print("¿Activa?", qq.isActive, "| filas en memoria:", spark.table("cada_5s").count())
    qq.stop()                               # una consulta con processingTime no termina sola
    print("¿Activa tras stop()?", qq.isActive)
''')

nb.md(f"""
## 6. Checkpoints y tolerancia a fallos

El **checkpoint**{sup(6)} es una carpeta donde Spark guarda:

* **offsets**: qué datos de la fuente se leyeron en cada micro-lote;
* **commits**: qué micro-lotes terminaron de escribirse;
* **estado**: los conteos, ventanas o claves vistos hasta ahora (consultas con estado).

Si la consulta se detiene (fallo, reinicio, o simplemente `availableNow` terminó) y la vuelves a iniciar con **el mismo
checkpoint**, continúa exactamente donde se quedó: no vuelve a procesar los archivos ya leídos. Con una fuente que se
puede releer (archivos, Kafka) y un sink idempotente (archivos, Delta), el resultado es **exactamente una vez**
(*exactly-once*).

> ℹ️ `numInputRows` cuenta las filas **leídas de la fuente**. En Databricks son todas las filas del archivo nuevo; en
> Spark local el filtro `canal = 'web'` puede aplicarse ya al leer el JSON y el número sale menor. Lo importante es
> que la segunda ejecución solo lee el archivo nuevo.

> ⚠️ **Reglas del checkpoint:** una carpeta distinta para **cada** consulta; no la borres si quieres continuar; si
> cambias mucho la consulta (por ejemplo, la agregación), usa un checkpoint nuevo.
""" + refs([(6, "Recovering from Failures with Checkpointing",
             GUIA + "apis-on-dataframes-and-datasets.html#recovering-from-failures-with-checkpointing")]))
nb.code('''
SALIDA_WEB = f"{RUTA_SALIDA}/ventas_web"
CHK_WEB = f"{RUTA_SALIDA}/chk/ventas_web"


def procesar_web():
    q = (web.writeStream.format("parquet").outputMode("append")
            .option("checkpointLocation", CHK_WEB)
            .trigger(availableNow=True).start(SALIDA_WEB))
    q.awaitTermination()
    return sum(p["numInputRows"] for p in q.recentProgress)


print("1.ª ejecución → filas leídas:", procesar_web(), "| filas en la salida:", spark.read.parquet(SALIDA_WEB).count())
print("Llega el archivo de abril:", llegar(ENTRADA, 4), "filas")
print("2.ª ejecución → filas leídas:", procesar_web(), "| filas en la salida:", spark.read.parquet(SALIDA_WEB).count())
print("3.ª ejecución sin datos nuevos → filas leídas:", procesar_web())
''')
nb.code('''
# Qué hay dentro de un checkpoint
for sub in sorted(Path(CHK_WEB).iterdir()):
    print("📁" if sub.is_dir() else "📄", sub.name)
''')

nb.md(f"""
## 7. Monitorear y detener consultas

`start()` devuelve un objeto `StreamingQuery`{sup(7)}:

| Método / atributo | Para qué |
|---|---|
| `q.id`, `q.runId`, `q.name` | Identificadores (el `id` se conserva entre reinicios con el mismo checkpoint) |
| `q.isActive`, `q.status` | ¿Sigue corriendo? ¿Qué está haciendo? |
| `q.lastProgress`, `q.recentProgress` | Métricas del último micro-lote / de los últimos |
| `q.awaitTermination(timeout)` | Espera a que termine |
| `q.stop()` | La detiene |
| `q.exception()` | La excepción si falló |
| `spark.streams.active` | Lista de consultas activas en la sesión |

En `lastProgress` encontrarás `batchId`, `numInputRows`, `inputRowsPerSecond`, `processedRowsPerSecond`,
`durationMs`, `eventTime` (watermark) y `stateOperators` (tamaño del estado). En Databricks, la celda que inicia la
consulta muestra además un panel con estas métricas.
""" + refs([(7, "Managing and Monitoring Streaming Queries",
             GUIA + "apis-on-dataframes-and-datasets.html#managing-streaming-queries")]))
nb.code('''
q = (por_canal.writeStream.format("memory").queryName("monitoreo").outputMode("update")
              .option("checkpointLocation", f"{RUTA_SALIDA}/chk/monitoreo")
              .trigger(availableNow=True).start())
q.awaitTermination()

print("¿Activa?", q.isActive, "| estado:", q.status["message"])
for p in q.recentProgress:
    print(f"lote {p['batchId']}: {p['numInputRows']:>4} filas, filas en estado: "
          f"{p['stateOperators'][0]['numRowsTotal'] if p['stateOperators'] else '-'}")
print("Consultas activas:", len(spark.streams.active))
''')

nb.md(f"""
## 8. Ventanas de tiempo y watermarks

Con datos que llegan en el tiempo, casi siempre queremos agregar por **tiempo del evento** (cuándo ocurrió la venta),
no por cuándo llegó el archivo. `F.window(columna_tiempo, duracion, deslizamiento)` crea ventanas{sup(8)}:

* **Fijas** (*tumbling*): `F.window("ts", "1 day")`. Cada evento cae en **una** ventana.
* **Deslizantes** (*sliding*): `F.window("ts", "7 days", "1 day")`. Cada evento cae en **varias** ventanas.
* **De sesión**: `F.session_window("ts", "30 minutes")`. Se cierran tras un tiempo sin eventos.

El problema: ¿cuándo está **completa** una ventana? Los datos pueden llegar **tarde**. El **watermark** dice cuánto
retraso aceptas:

```python
df.withWatermark("ts", "1 day").groupBy(F.window("ts", "1 day")).count()
```

* watermark = (máximo tiempo de evento visto) − 1 día;
* las ventanas que terminan antes del watermark se **cierran**: en modo `append` se escriben y su estado se borra;
* los eventos que llegan con tiempo anterior al watermark se **descartan**.

Sin watermark, el estado crece para siempre y **no** se puede usar `append` con agregaciones.
""" + refs([(8, "Window Operations on Event Time", GUIA + "apis-on-dataframes-and-datasets.html#window-operations-on-event-time")]))
nb.code('''
eventos = flujo.withColumn("ts", F.to_timestamp("fecha_hora"))

semanal = (eventos.withWatermark("ts", "1 day")
                  .groupBy(F.window("ts", "7 days").alias("ventana"))
                  .agg(F.count("*").alias("ventas")))

q = (semanal.writeStream.format("memory").queryName("ventas_semanales").outputMode("append")
            .option("checkpointLocation", f"{RUTA_SALIDA}/chk/semanal")
            .trigger(availableNow=True).start())
q.awaitTermination()

print("Watermark final:", q.lastProgress["eventTime"].get("watermark"))
(spark.table("ventas_semanales").select("ventana.start", "ventana.end", "ventas")
      .orderBy("start").show(20, truncate=False))
''')
nb.md("""
Solo aparecen las ventanas **cerradas** (que terminan antes del watermark). Las últimas semanas siguen abiertas
esperando datos atrasados: se escribirán cuando lleguen eventos más nuevos. Ahora simulamos datos **atrasados**:
""")
nb.code('''
ATRASO = nueva_carpeta("atraso")
llegar(ATRASO, 5)                                        # primero llega mayo...
eventos_a = (spark.readStream.schema(ESQUEMA_VENTAS).option("maxFilesPerTrigger", 1).json(ATRASO)
                  .withColumn("ts", F.to_timestamp("fecha_hora")))
diario = (eventos_a.withWatermark("ts", "1 day").groupBy(F.window("ts", "1 day")).count())


def ejecutar_diario():
    q = (diario.writeStream.format("noop").outputMode("update")      # noop: solo nos interesan las métricas
               .option("checkpointLocation", f"{RUTA_SALIDA}/chk/diario")
               .trigger(availableNow=True).start())
    q.awaitTermination()
    return q


q = ejecutar_diario()
print("Watermark tras mayo:", q.lastProgress["eventTime"].get("watermark"))
llegar(ATRASO, 1, nombre="lote_atrasado_enero.json")     # ...después llega enero, muy tarde
q = ejecutar_diario()
datos = [p for p in q.recentProgress if p["numInputRows"] > 0][-1]
print("Filas de enero leídas:", datos["numInputRows"],
      "| descartadas por el watermark:", datos["stateOperators"][0]["numRowsDroppedByWatermark"])
''')

nb.md(f"""
## 9. Joins y eliminación de duplicados

**Flujo con tabla estática** (*stream-static join*): el caso más común, por ejemplo enriquecer cada venta con los
datos del cliente. No necesita estado: cada micro-lote se une con la tabla estática{sup(9)}.

**Flujo con flujo** (*stream-stream join*): Spark guarda en estado las filas de los dos lados hasta encontrar pareja.
Para que el estado no crezca sin límite, se usan watermarks en ambos lados y una condición de tiempo.

**Duplicados:** `dropDuplicates(["id_venta"])` recuerda en el estado todas las claves vistas. Con
`withWatermark` + `dropDuplicatesWithinWatermark` (Spark 3.5+) el estado se limpia con el tiempo.
""" + refs([(9, "Support matrix for joins in streaming queries", GUIA + "apis-on-dataframes-and-datasets.html#join-operations")]))
nb.code('''
por_pais = (flujo.join(clientes.select("id_cliente", "pais"), "id_cliente")    # flujo ⋈ tabla estática
                 .groupBy("pais").agg(F.count("*").alias("ventas")))
q = (por_pais.writeStream.format("memory").queryName("ventas_por_pais").outputMode("complete")
             .option("checkpointLocation", f"{RUTA_SALIDA}/chk/por_pais")
             .trigger(availableNow=True).start())
q.awaitTermination()
spark.table("ventas_por_pais").orderBy(F.desc("ventas"), "pais").show()
''')
nb.code('''
# Un sistema reenvía por error el archivo de febrero con otro nombre
DUP = nueva_carpeta("duplicados")
for mes in (1, 2):
    llegar(DUP, mes)
llegar(DUP, 2, nombre="lote_2024_02_reenvio.json")

unicas = (spark.readStream.schema(ESQUEMA_VENTAS).json(DUP).dropDuplicates(["id_venta"]))
q = (unicas.writeStream.format("parquet").option("checkpointLocation", f"{RUTA_SALIDA}/chk/unicas")
           .trigger(availableNow=True).start(f"{RUTA_SALIDA}/unicas"))
q.awaitTermination()
print("Filas leídas:", sum(p["numInputRows"] for p in q.recentProgress),
      "| filas escritas sin duplicados:", spark.read.parquet(f"{RUTA_SALIDA}/unicas").count())
''')

nb.md(f"""
## 10. `foreachBatch`

`foreachBatch(funcion)` llama a `funcion(df_del_lote, id_del_lote)` en cada micro-lote{sup(10)}. Dentro, `df_del_lote`
es un **DataFrame normal**: puedes usar `write`, `MERGE`, escribir en varias tablas o en sinks sin soporte de streaming.

> ⚠️ El `id_del_lote` sirve para escribir de forma **idempotente**: si un lote se reintenta, puedes detectar que ya se
> escribió. En Databricks serverless la función corre en el servidor: un `print` dentro va a los logs del driver y las
> variables de Python que modifiques **no** vuelven a tu notebook. Escribe el resultado en una tabla o carpeta.
""" + refs([(10, "Using foreach and foreachBatch", GUIA + "apis-on-dataframes-and-datasets.html#using-foreach-and-foreachbatch")]))
nb.code('''
RESUMEN = f"{RUTA_SALIDA}/resumen_lotes"


def resumir_lote(df_lote, id_lote):
    (df_lote.groupBy("canal").agg(F.count("*").alias("ventas"))
            .withColumn("id_lote", F.lit(id_lote))
            .write.mode("append").parquet(RESUMEN))


q = (flujo.writeStream.foreachBatch(resumir_lote)
          .option("checkpointLocation", f"{RUTA_SALIDA}/chk/resumen")
          .trigger(availableNow=True).start())
q.awaitTermination()
(spark.read.parquet(RESUMEN).groupBy("id_lote").pivot("canal").sum("ventas").orderBy("id_lote").show())
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Define siempre el **esquema** de un flujo de archivos.
* Un **checkpoint propio** para cada consulta, en almacenamiento persistente (un Volume).
* Usa **watermark** en toda agregación por tiempo o deduplicación de larga duración.
* `availableNow` para procesos incrementales programados (un *job* cada hora): barato y con checkpoint.
* Prueba la lógica primero con `spark.read` (lote) sobre una muestra y después cámbiala a `readStream`.
* Detén las consultas que no necesitas (`q.stop()`, `spark.streams.active`).

### ❌ Malas prácticas

* Compartir o borrar checkpoints "para empezar de nuevo" sin entender que se reprocesará todo.
* Usar `memory` o `console` en producción (el resultado vive en el driver).
* Agregaciones sin watermark sobre flujos que no terminan: el estado crece sin límite.
* Llamar a `count()`/`show()` sobre un flujo, o `orderBy` antes de agregar.

### 💡 Tips para el examen

* `readStream` / `writeStream` / `start()`; `start()` devuelve `StreamingQuery`.
* `append` = solo filas nuevas finales; `update` = filas que cambiaron; `complete` = todo (solo con agregaciones).
* Sink de archivos: solo `append`. Agregación + `append` requiere watermark.
* El checkpoint guarda offsets, commits y estado → tolerancia a fallos y *exactly-once*.
* `availableNow=True` procesa lo pendiente y se detiene; `processingTime` fija el intervalo.
* `withWatermark("ts", "10 minutes")` va **antes** de la agregación y sobre la misma columna de tiempo de la ventana.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Ventas por método de pago

Con `flujo`, cuenta las ventas por `metodo_pago` en modo `complete` en un sink `memory` llamado `ej1` y muéstralas
ordenadas de mayor a menor.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Es una agregación sin ventana: `complete` (o `update`) es obligatorio; `append` fallaría sin watermark. El `orderBy`
se aplica al leer la tabla en memoria, que es un DataFrame normal. Como el checkpoint es nuevo, procesa los 4 archivos.
</details>""")
nb.code('''
q = (flujo.groupBy("metodo_pago").count()
          .writeStream.format("memory").queryName("ej1").outputMode("complete")
          .option("checkpointLocation", f"{RUTA_SALIDA}/chk/ej1")
          .trigger(availableNow=True).start())
q.awaitTermination()
spark.table("ej1").orderBy(F.desc("count")).show()
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Importe diario por canal

Calcula el importe neto (`cantidad * precio_unitario * (1 - descuento)`) por **día** y **canal** con ventanas fijas de
1 día. Usa modo `complete` y muestra los 5 días-canal con más importe.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Convertimos `fecha_hora` a timestamp, agrupamos por `F.window("ts", "1 day")` y `canal`. En `complete` no hace falta
watermark (pero el estado crece; en producción usarías watermark y `append` o `update`).
</details>""")
nb.code('''
diario_canal = (flujo.withColumn("ts", F.to_timestamp("fecha_hora"))
                     .groupBy(F.window("ts", "1 day"), "canal")
                     .agg(F.round(F.sum(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))), 2)
                          .alias("importe")))
q = (diario_canal.writeStream.format("memory").queryName("ej2").outputMode("complete")
                 .option("checkpointLocation", f"{RUTA_SALIDA}/chk/ej2")
                 .trigger(availableNow=True).start())
q.awaitTermination()
(spark.table("ej2").select(F.to_date("window.start").alias("dia"), "canal", "importe")
      .orderBy(F.desc("importe")).show(5))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Proceso incremental con checkpoint

Crea una carpeta nueva, haz llegar enero, procesa con un sink `parquet` las ventas con `cantidad >= 3`, después haz
llegar febrero y vuelve a procesar. Demuestra con números que la segunda ejecución solo leyó febrero.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Usamos **el mismo checkpoint** en las dos ejecuciones. `recentProgress` de la segunda ejecución solo suma las filas de
febrero, y la carpeta de salida acumula los dos meses sin duplicados.
</details>""")
nb.code('''
E3 = nueva_carpeta("ej3_entrada")
grandes = spark.readStream.schema(ESQUEMA_VENTAS).json(E3).filter("cantidad >= 3")


def ejecutar_ej3():
    q = (grandes.writeStream.format("parquet").option("checkpointLocation", f"{RUTA_SALIDA}/chk/ej3")
                .trigger(availableNow=True).start(f"{RUTA_SALIDA}/ej3_salida"))
    q.awaitTermination()
    return sum(p["numInputRows"] for p in q.recentProgress)


print("Enero:", llegar(E3, 1), "filas | leídas:", ejecutar_ej3())
print("Febrero:", llegar(E3, 2), "filas | leídas:", ejecutar_ej3())
print("Total en la salida:", spark.read.parquet(f"{RUTA_SALIDA}/ej3_salida").count(),
      "| comprobación en lote:", ventas.filter("fecha_hora < '2024-03' AND cantidad >= 3").count())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Upsert con `foreachBatch`

Mantén una tabla (carpeta parquet) con el **acumulado de ventas por cliente**. Cada micro-lote debe sumar sus conteos
al acumulado anterior y reescribir el resultado. Procesa `flujo` y comprueba que el total coincide con una consulta en
lote.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

En cada lote: leemos el acumulado (si existe), unimos con los conteos del lote, sumamos y escribimos en una carpeta
alternativa (no se puede sobrescribir una carpeta mientras se lee). Dentro de la función usamos
`df_lote.sparkSession`, que es la sesión correcta también en Spark Connect. En Databricks harías un `MERGE INTO` sobre una
tabla Delta, que es lo idiomático. Este patrón es la base de los *upserts* en streaming.
</details>""")
nb.code('''
ACUM = [f"{RUTA_SALIDA}/acumulado_a", f"{RUTA_SALIDA}/acumulado_b"]


def acumular(df_lote, id_lote):
    nuevo = df_lote.groupBy("id_cliente").agg(F.count("*").alias("ventas"))
    anterior, destino = ACUM[(id_lote + 1) % 2], ACUM[id_lote % 2]
    if id_lote > 0:                                       # el lote 0 crea el acumulado
        nuevo = (df_lote.sparkSession.read.parquet(anterior).unionByName(nuevo)
                      .groupBy("id_cliente").agg(F.sum("ventas").alias("ventas")))
    nuevo.write.mode("overwrite").parquet(destino)


q = (flujo.writeStream.foreachBatch(acumular)
          .option("checkpointLocation", f"{RUTA_SALIDA}/chk/acumulado")
          .trigger(availableNow=True).start())
q.awaitTermination()
ultimo = q.lastProgress["batchId"]
acumulado = spark.read.parquet(ACUM[ultimo % 2])
print("Lotes:", ultimo + 1, "| clientes:", acumulado.count(),
      "| ventas acumuladas:", acumulado.agg(F.sum("ventas")).first()[0],
      "| en lote:", ventas.filter("fecha_hora < '2024-05'").count())
''')

nb.md("Limpieza: detenemos cualquier consulta activa y borramos las salidas de este bloque.")
nb.code('''
detener_todo()
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
## 13. Resumen

* Un flujo es una tabla sin final; Spark la procesa en micro-lotes de forma incremental.
* `spark.readStream` (con esquema) → transformaciones → `writeStream` ... `start()` → `StreamingQuery`.
* Modos: `append` (filas nuevas finales), `update` (cambiadas), `complete` (todo, solo con agregaciones).
* Triggers: por defecto, `processingTime`, `availableNow` (procesa lo pendiente y para), `continuous`.
* El checkpoint guarda offsets, commits y estado: reiniciar con el mismo checkpoint continúa sin duplicar.
* Ventanas (`F.window`) por tiempo del evento + `withWatermark` para cerrar ventanas y descartar datos atrasados.
* Join flujo-tabla estática, `dropDuplicates` y `foreachBatch` para lógica de lote en cada micro-lote.

**Siguiente:** `B17_ejercicios.ipynb`, `B17_guia_teorica.pdf` y `B17_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
