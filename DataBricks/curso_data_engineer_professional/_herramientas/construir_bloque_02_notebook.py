"""Construye el notebook de teoría del Bloque 2 · Structured Streaming con estado."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B02
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 2
SS = "https://spark.apache.org/docs/latest/streaming/"
nb = Notebook()
cabecera(nb, N, "3 a 4 horas", [
    "Explicar qué guarda un **checkpoint** y cómo da garantías *exactly-once*.",
    "Elegir el **trigger** adecuado: `availableNow`, `processingTime`, `realTime`.",
    "Usar **watermarks** con ventanas *tumbling*, *sliding* y *session*, y entender qué datos tardíos se descartan.",
    "Elegir el **modo de salida** (`append`, `update`, `complete`) según la consulta y el destino.",
    "Escribir con **`foreachBatch`** (MERGE, varios destinos) de forma idempotente.",
    "Hacer joins **stream-static** y **stream-stream**.",
    "Programar estado personalizado con **`transformWithState`**.",
], [
    "Preparación del entorno",
    "Modelo de ejecución: micro-lotes, checkpoints y triggers",
    "Agregaciones con estado y modos de salida",
    "Watermarks y ventanas",
    "foreachBatch",
    "Join stream-static",
    "Join stream-stream",
    "Estado personalizado: transformWithState",
    "El almacén de estado",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b02", PREP_B02, """
La preparación simula la web de *TiendaDatos*: `llegar_lote(i)` escribe 20 **visitas** (cada 30 segundos, en la
franja de 10 minutos que empieza a las 10:00 + 10·i) y 8 **pedidos** hechos entre 1 y 20 minutos después de una
visita. Con `tardios=k` añade k visitas de **hace 40 minutos**, que llegan tarde. `stream_de(ruta, esquema)` lee los
archivos en streaming **un archivo por micro-lote**, para ver qué produce cada lote.
""")

# 2
nb.md(f"""
## 2. Modelo de ejecución: micro-lotes, checkpoints y triggers

Structured Streaming trata un stream como una **tabla que crece**: escribes una consulta normal de DataFrame y Spark
la ejecuta de forma incremental, **micro-lote** a micro-lote{sup(1)}. En cada micro-lote:

1. Mira qué datos nuevos hay en la fuente (offsets) y lo **anota en el checkpoint** (`offsets/`) *antes* de procesar.
2. Procesa esos datos, actualizando el **estado** si la consulta lo tiene (agregaciones, joins, deduplicación).
3. Escribe el resultado en el destino y marca el lote como terminado (`commits/`).

Si algo falla, al reiniciar se repite el **mismo** micro-lote con los **mismos** offsets. Con una fuente que se
puede releer (archivos, Kafka, Delta) y un destino **idempotente** (Delta, que ignora un lote ya escrito), el
resultado es **exactly-once** de punta a punta.

| Carpeta del checkpoint | Contenido |
|---|---|
| `offsets/` | Qué datos de la fuente corresponden a cada micro-lote |
| `commits/` | Qué micro-lotes terminaron |
| `state/` | El estado (agregados, claves vistas, buffers de join) |
| `sources/`, `metadata` | Archivos ya vistos, id de la consulta |

> 🎯 El checkpoint pertenece a **una** consulta. Cambiar la lógica con estado (agregación, claves) suele exigir un
> **checkpoint nuevo**; dos consultas no pueden compartirlo.

**Triggers**{sup(2)}:

| Trigger | Comportamiento | Uso |
|---|---|---|
| (por defecto) | Un micro-lote tras otro | Baja latencia, cómputo siempre encendido |
| `processingTime="1 minute"` | Un micro-lote cada intervalo | Latencia de minutos |
| `availableNow=True` | Procesa todo lo pendiente (en varios lotes si hay límites) y **para** | Jobs programados; único con `once` en serverless |
| `once=True` | Todo lo pendiente en **un** lote y para | Obsoleto: usa `availableNow` |
| `realTime="5 minutes"` | *Real-time mode* (Databricks): latencia de milisegundos | Casos operativos de latencia muy baja |
""" + refs([(1, "Structured Streaming concepts", DBX + "structured-streaming/concepts"),
            (2, "Configure Structured Streaming trigger intervals", DBX + "structured-streaming/triggers")]))
nb.code('''
for i in range(3):
    llegar_lote(i)
VISITAS = tabla("b02_visitas")
spark.sql(f"DROP TABLE IF EXISTS {VISITAS}")
q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).writeStream
     .option("checkpointLocation", f"{RUTA_CHK}/visitas").trigger(availableNow=True).toTable(VISITAS))
q.awaitTermination()
print("Micro-lotes ejecutados:", len(q.recentProgress), "| filas:", spark.table(VISITAS).count())
print("Carpetas del checkpoint:", sorted(os.listdir(f"{RUTA_CHK}/visitas")))
''')
nb.md("""
Con `maxFilesPerTrigger = 1` y tres archivos, `availableNow` hizo **tres micro-lotes** (respeta los límites de
tamaño) y se detuvo.
""")

casos(nb, N, "triggers")

# 3
nb.md(f"""
## 3. Agregaciones con estado y modos de salida

Una agregación en streaming guarda en el **estado** el resultado parcial de cada grupo. El **modo de salida** dice
qué filas se escriben en cada micro-lote{sup(3)}:

| Modo | Qué escribe | Con agregaciones |
|---|---|---|
| `append` (por defecto) | Solo filas **nuevas y definitivas** | Solo si hay **watermark** (la fila sale cuando el grupo ya no puede cambiar) |
| `update` | Las filas que **cambiaron** en este micro-lote | Sí; el destino debe hacer *upsert* (p. ej. `MERGE` en `foreachBatch`) |
| `complete` | **Toda** la tabla de resultados cada vez | Sí; el estado nunca se limpia (crece sin límite) |

> 🎯 Escribir una agregación **sin watermark** en modo `append` falla con un error de análisis. A una tabla Delta
> se puede escribir en `append` o `complete`; para `update` se usa `foreachBatch`.
""" + refs([(3, "Output modes", SS + "apis-on-dataframes-and-datasets.html#output-modes")]))
nb.code('''
TOTALES = tabla("b02_totales_pagina")
spark.sql(f"DROP TABLE IF EXISTS {TOTALES}")
q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).groupBy("pagina").count()
     .writeStream.outputMode("complete").option("checkpointLocation", f"{RUTA_CHK}/totales")
     .trigger(availableNow=True).toTable(TOTALES))
q.awaitTermination()
spark.table(TOTALES).orderBy("pagina").show()

try:   # la misma agregación en modo append, sin watermark
    (stream_de(RUTA_VISITAS, ESQ_VISITAS).groupBy("pagina").count().writeStream.outputMode("append")
     .option("checkpointLocation", f"{RUTA_CHK}/totales_append").trigger(availableNow=True)
     .toTable(tabla("b02_totales_append"))).awaitTermination()
except Exception as e:
    print("❌", type(e).__name__, "→", error_corto(e))
''')

casos(nb, N, "modos")

# 4
nb.md(f"""
## 4. Watermarks y ventanas

En streaming hay dos tiempos: el del **evento** (cuándo ocurrió la visita) y el de **procesamiento** (cuándo llega
a Spark). Las ventanas se calculan sobre el tiempo del evento. El **watermark**{sup(4)} le dice a Spark cuánto
retraso tolerar:

```python
.withWatermark("ts_visita", "10 minutes")   # watermark = máximo ts visto − 10 minutos
```

* Una ventana se **cierra** cuando el watermark supera su final: en `append` se emite entonces, una sola vez.
* Un evento con hora **anterior al watermark** se **descarta** (llega demasiado tarde).
* El estado de las ventanas cerradas se **borra**: sin watermark, el estado crecería para siempre.

| Ventana | Función | Ejemplo |
|---|---|---|
| *Tumbling* (fija, sin solapes) | `window("ts", "10 minutes")` | Visitas por bloque de 10 min |
| *Sliding* (deslizante) | `window("ts", "10 minutes", "5 minutes")` | Ventanas de 10 min cada 5 min (cada evento cae en 2) |
| *Session* | `session_window("ts", "5 minutes")` | Sesión: se cierra tras 5 min sin eventos de esa clave |

Procesamos los lotes **uno a uno** y miramos qué ventanas salen en modo `append`:
""" + refs([(4, "Apply watermarks to control data processing thresholds", DBX + "structured-streaming/watermarks")]))
nb.code('''
reiniciar_bloque()
POR_VENTANA = tabla("b02_visitas_10min")
spark.sql(f"DROP TABLE IF EXISTS {POR_VENTANA}")


def contar_por_ventana():
    q = (stream_de(RUTA_VISITAS, ESQ_VISITAS)
         .withWatermark("ts_visita", "10 minutes")
         .groupBy(F.window("ts_visita", "10 minutes").alias("ventana"))
         .agg(F.count("*").alias("visitas"))
         .select(F.date_format("ventana.start", "HH:mm").alias("inicio"), "visitas")
         .writeStream.outputMode("append").option("checkpointLocation", f"{RUTA_CHK}/ventanas")
         .trigger(availableNow=True).toTable(POR_VENTANA))
    q.awaitTermination()
    return q


for lote in range(4):
    llegar_lote(lote, tardios=2 if lote == 3 else 0)
    q = contar_por_ventana()
    wm = q.lastProgress["eventTime"].get("watermark", "-") if q.lastProgress else "-"
    print(f"Tras el lote {lote}: ventanas emitidas =",
          [tuple(r) for r in spark.table(POR_VENTANA).orderBy("inicio").collect()], "| watermark:", wm)
''')
nb.md("""
Lee la salida con calma:

* Tras el lote 0 no sale nada: la ventana de las 10:00 sigue abierta (podrían llegar más visitas).
* Cada lote nuevo **avanza el watermark** (máximo visto − 10 min) y libera las ventanas cuyo final quedó por detrás.
  Por eso las ventanas aparecen con un lote de retraso: es el precio del modo `append`.
* El lote 3 trae 2 visitas de **las 9:50** (40 minutos tarde). El watermark ya está más allá, así que se
  **descartan**: no se crea una ventana de las 09:50. Un watermark más largo las habría aceptado, a cambio de más
  estado y más espera.

El progreso de la consulta (`lastProgress`) informa del watermark y de cuántas filas se descartaron por tardías
(`stateOperators[...]["numRowsDroppedByWatermark"]`).
""")
nb.code('''
print("Filas descartadas por el watermark al procesar el lote 3:",
      sum(op.get("numRowsDroppedByWatermark", 0) for p in q.recentProgress for op in p["stateOperators"]))
# Ventanas deslizantes y de sesión (en batch, para ver el resultado completo)
v = spark.read.schema(ESQ_VISITAS).json(RUTA_VISITAS)
print("Deslizantes (10 min cada 5):", v.groupBy(F.window("ts_visita", "10 minutes", "5 minutes")).count().count(), "ventanas")
(v.filter("id_cliente = 3").groupBy("id_cliente", F.session_window("ts_visita", "3 minutes").alias("s"))
 .agg(F.count("*").alias("visitas")).select("id_cliente", "s.start", "s.end", "visitas").orderBy("start").show(truncate=False))
''')

casos(nb, N, "watermark")

# 5
nb.md(f"""
## 5. `foreachBatch`

`foreachBatch(funcion)` entrega cada micro-lote como un **DataFrame normal** junto con su id{sup(5)}. Dentro puedes
usar cualquier operación de lotes:

* `MERGE` en una tabla Delta (modo `update`, *upserts*, CDC: Bloque 4).
* Escribir en **varios destinos** (p. ej. válidos y cuarentena, Bloque 3).
* Escribir en sistemas sin *sink* de streaming (JDBC, APIs).

**Idempotencia.** Si el micro-lote falla a mitad y se repite, la función se vuelve a ejecutar. Para no duplicar
escrituras en Delta, usa las opciones `txnAppId` (un id fijo de la consulta) y `txnVersion` (el id del lote):
Delta ignora una escritura con una versión ya aplicada. Un `MERGE` bien escrito ya es idempotente.

```python
def escribir(df, id_lote):
    (df.write.format("delta").mode("append")
       .option("txnAppId", "visitas_a_destinos").option("txnVersion", id_lote)
       .saveAsTable("destino"))
```
""" + refs([(5, "Use foreachBatch to write to arbitrary data sinks", DBX + "structured-streaming/foreach")]))
nb.code('''
POR_CLIENTE = tabla("b02_visitas_por_cliente")
spark.sql(f"DROP TABLE IF EXISTS {POR_CLIENTE}")
spark.sql(f"CREATE TABLE {POR_CLIENTE} (id_cliente INT, visitas BIGINT)")


def upsert_visitas(df, id_lote):
    """Modo update: llegan solo los clientes cuyo conteo cambió; se aplican con MERGE."""
    df.createOrReplaceTempView("cambios")
    df.sparkSession.sql(f"""
        MERGE INTO {POR_CLIENTE} t USING cambios c ON t.id_cliente = c.id_cliente
        WHEN MATCHED THEN UPDATE SET t.visitas = c.visitas
        WHEN NOT MATCHED THEN INSERT *""")


q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).groupBy("id_cliente").agg(F.count("*").alias("visitas"))
     .writeStream.outputMode("update").foreachBatch(upsert_visitas)
     .option("checkpointLocation", f"{RUTA_CHK}/por_cliente").trigger(availableNow=True).start())
q.awaitTermination()
print("Clientes:", spark.table(POR_CLIENTE).count(), "| visitas totales:",
      spark.table(POR_CLIENTE).agg(F.sum("visitas")).first()[0])
''')
nb.md("""
> ⚠️ Dentro de `foreachBatch` usa `df.sparkSession` (no la variable global `spark`) para crear vistas temporales y
> ejecutar SQL: la vista temporal pertenece a la sesión del DataFrame del lote.
""")

casos(nb, N, "foreachbatch")

# 6
nb.md(f"""
## 6. Join stream-static

Unir un stream con una tabla "estática" (una dimensión) es lo más común: enriquecer cada pedido con los datos del
cliente{sup(6)}.

* No necesita estado ni watermark: cada micro-lote se une con la tabla.
* Si la tabla estática es **Delta**, en cada micro-lote se lee su **última versión**: los cambios en la dimensión
  se ven en los lotes siguientes (no se recalculan los ya procesados).
* Se admiten `inner` y `left outer` con el stream a la izquierda.

> 🎯 Pregunta típica: "un cliente nuevo se insertó en la dimensión después de que llegara su pedido; ¿aparece el
> pedido en la tabla de salida?" Con un join interno, **no**: ese micro-lote ya se procesó sin coincidencia y no se
> reprocesa.
""" + refs([(6, "Stream-static joins", DBX + "transform/join#stream-static")]))
nb.code('''
CLIENTES = tabla("b02_clientes")
spark.createDataFrame([(i, f"Cliente {i}", "oro" if i <= 3 else "estándar") for i in range(1, 9)],
                      "id_cliente INT, nombre STRING, nivel STRING").write.mode("overwrite").saveAsTable(CLIENTES)
ENRIQ = tabla("b02_pedidos_enriquecidos")
spark.sql(f"DROP TABLE IF EXISTS {ENRIQ}")


def enriquecer():
    q = (stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).join(spark.read.table(CLIENTES), "id_cliente")
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/enriq").trigger(availableNow=True).toTable(ENRIQ))
    q.awaitTermination()


enriquecer()
total = spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS).count()
print("Pedidos:", total, "| enriquecidos:", spark.table(ENRIQ).count(), "(los clientes 9, 10 y 11 no están en la dimensión)")
spark.createDataFrame([(9, "Cliente 9", "estándar"), (10, "Cliente 10", "oro")], "id_cliente INT, nombre STRING, nivel STRING") \\
     .write.mode("append").saveAsTable(CLIENTES)
llegar_lote(4)
enriquecer()
print("Tras añadir 9 y 10 y llegar el lote 4: enriquecidos =", spark.table(ENRIQ).count(),
      "de", spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS).count())
''')
nb.md("""
Los pedidos de los clientes 9 y 10 de los lotes 0 a 3 **no se recuperan** (y los del cliente 11 nunca se unen): ya se procesaron. Los del lote 4 sí se
unen, porque ese micro-lote ya vio la dimensión actualizada. Si necesitas que los pedidos "esperen" a su cliente,
hace falta otro diseño (p. ej. un join stream-stream o reprocesar con un `MERGE` posterior).
""")

# 7
nb.md(f"""
## 7. Join stream-stream

Para unir **dos streams** (visitas y pedidos), Spark guarda en el estado las filas de ambos lados esperando su
pareja{sup(7)}. Para que ese estado no crezca sin límite hacen falta:

1. **Watermark en ambos lados**.
2. Una **condición de tiempo** que acote cuánto se espera: p. ej. el pedido ocurre entre 0 y 30 minutos después de
   la visita.

```python
visitas.withWatermark("ts_visita", "30 minutes").alias("v").join(
    pedidos.withWatermark("ts_pedido", "30 minutes").alias("p"),
    F.expr("v.id_cliente = p.id_cliente AND "
           "p.ts_pedido BETWEEN v.ts_visita AND v.ts_visita + INTERVAL 30 MINUTES"))
```

| Tipo | ¿Watermark y condición de tiempo? |
|---|---|
| `inner` | Recomendados (sin ellos, estado infinito) |
| `left/right outer` | **Obligatorios**: la fila sin pareja se emite (con nulos) cuando el watermark garantiza que ya no llegará |
| `left semi` | Obligatorios, como outer |
| `full outer` | Obligatorios |
""" + refs([(7, "Stream-stream joins", DBX + "transform/join#stream-stream")]))
nb.code('''
CONV = tabla("b02_conversiones")
spark.sql(f"DROP TABLE IF EXISTS {CONV}")
visitas = stream_de(RUTA_VISITAS, ESQ_VISITAS).withWatermark("ts_visita", "30 minutes").alias("v")
pedidos = stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).withWatermark("ts_pedido", "30 minutes").alias("p")
q = (visitas.join(pedidos, F.expr("""v.id_cliente = p.id_cliente AND
                                     p.ts_pedido BETWEEN v.ts_visita AND v.ts_visita + INTERVAL 30 MINUTES"""))
     .select("v.id_visita", "p.id_pedido", "v.id_cliente", "v.pagina", "v.ts_visita", "p.ts_pedido")
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/conversiones").trigger(availableNow=True).toTable(CONV))
q.awaitTermination()
c = spark.table(CONV)
print("Parejas visita-pedido:", c.count(), "| pedidos con al menos una visita previa:",
      c.select("id_pedido").distinct().count())
c.orderBy("id_pedido", "id_visita").show(5)
''')

casos(nb, N, "joins")

# 8
nb.md(f"""
## 8. Estado personalizado: `transformWithState`

Cuando las agregaciones, joins y ventanas no bastan (p. ej. "avisar cuando un cliente acumula 3 visitas sin
comprar"), se programa el estado a mano. La API moderna es **`transformWithState`**{sup(8)} (en Python,
`transformWithStateInPandas` sobre pandas o `transformWithState` sobre filas). Reemplaza a
`applyInPandasWithState` y `flatMapGroupsWithState`.

* Una clase que hereda de `StatefulProcessor` con `init`, `handleInputRows` y `close`.
* Varios **estados** por clave: `ValueState`, `ListState`, `MapState`, con **TTL** opcional.
* **Temporizadores** (por tiempo de proceso o de evento) para emitir o limpiar estado sin que lleguen datos.
* Requiere el almacén de estado **RocksDB**.
""" + refs([(8, "Build a custom stateful application (transformWithState)", DBX + "stateful-applications/")]))
nb.code('''
import pandas as pd
from pyspark.sql.streaming import StatefulProcessor, StatefulProcessorHandle
from pyspark.sql.types import LongType, StructField, StructType

spark.conf.set("spark.sql.streaming.stateStore.providerClass",
               "org.apache.spark.sql.execution.streaming.state.RocksDBStateStoreProvider")


class AvisoVisitas(StatefulProcessor):
    """Emite un aviso la primera vez que un cliente llega a 3 visitas."""

    def init(self, handle: StatefulProcessorHandle):
        self.visitas = handle.getValueState("visitas", StructType([StructField("n", LongType())]))

    def handleInputRows(self, key, rows, timerValues):
        antes = self.visitas.get()[0] if self.visitas.exists() else 0
        ahora = antes + sum(len(pdf) for pdf in rows)
        self.visitas.update((ahora,))
        if antes < 3 <= ahora:
            yield pd.DataFrame({"id_cliente": [key[0]], "visitas": [ahora]})

    def close(self):
        pass


AVISOS = tabla("b02_avisos")
spark.sql(f"DROP TABLE IF EXISTS {AVISOS}")
try:
    q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).groupBy("id_cliente")
         .transformWithStateInPandas(AvisoVisitas(), "id_cliente INT, visitas LONG", "Append", "None")
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/avisos").trigger(availableNow=True).toTable(AVISOS))
    q.awaitTermination()
    print("Clientes avisados:", spark.table(AVISOS).count())
except Exception as e:
    print("transformWithState no está disponible en este cómputo:", error_corto(e))
''')

casos(nb, N, "estado")

# 9
nb.md(f"""
## 9. El almacén de estado

* Por defecto el estado vive en memoria (HDFS-backed) y se copia al checkpoint. Con **RocksDB** vive en disco local
  y escala a millones de claves; Databricks lo recomienda para estados grandes, junto con el
  **changelog checkpointing** (solo se suben los cambios).
* El estado se puede **leer** para depurar con el lector `statestore`{sup(9)}:
  `spark.read.format("statestore").load(ruta_checkpoint)` y los metadatos con `format("state-metadata")`.
* Señales de problema: `stateOperators[].numRowsTotal` creciendo sin parar (falta watermark), micro-lotes cada vez
  más lentos, memoria del driver o de los ejecutores.
""" + refs([(9, "Read Structured Streaming state information", DBX + "structured-streaming/read-state")]))
nb.code('''
if not EN_DATABRICKS:
    estado = spark.read.format("statestore").load(f"{RUTA_CHK}/por_cliente")
    print("Claves en el estado de la agregación por cliente:", estado.count())
    estado.select("key.id_cliente", "value").orderBy("id_cliente").show(3)
else:
    display(spark.read.format("statestore").load(f"{RUTA_CHK}/por_cliente").limit(3))
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Un checkpoint por consulta, en almacenamiento duradero; nunca borrarlo "para arreglar algo" sin entender el efecto.
* Watermark en toda consulta con estado (agregaciones, joins stream-stream, deduplicación).
* `availableNow` para cargas programadas; `foreachBatch` + `MERGE` para *upserts*.
* RocksDB para estados grandes; vigilar `numRowsTotal` y `numRowsDroppedByWatermark`.

**❌ Malas prácticas**

* Modo `complete` en agregaciones con muchas claves (reescribe todo y el estado crece sin fin).
* `foreachBatch` no idempotente (append sin `txnVersion`).
* Join stream-stream sin watermark ni condición de tiempo.
* Usar la variable global `spark` dentro de `foreachBatch` para vistas temporales.

**🎯 Tips para el examen**

* Agregación + `append` ⇒ necesita watermark; la ventana sale cuando el watermark pasa su final.
* Datos más viejos que el watermark ⇒ se descartan. Watermark más largo ⇒ más estado y más latencia.
* `update` ⇒ solo filas que cambiaron; `complete` ⇒ toda la tabla.
* Stream-static con Delta ⇒ cada micro-lote ve la última versión de la dimensión; los lotes pasados no se reprocesan.
* Outer join stream-stream ⇒ watermark y condición de tiempo obligatorios.
* Estado personalizado ⇒ `transformWithState` (RocksDB, TTL, timers).
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Leer el progreso", """
Usando la última consulta de conversiones (`q` de la sección 7 ya terminó, pero `CONV` existe), vuelve a lanzarla con
el mismo checkpoint. ¿Cuántas filas procesó?
""", """
Ninguna: el checkpoint dice que todos los archivos ya se procesaron. `lastProgress` puede ser `None` o mostrar
`numInputRows = 0`.
""", '''
q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).writeStream.format("noop")
     .option("checkpointLocation", f"{RUTA_CHK}/visitas_noop").trigger(availableNow=True).start())
q.awaitTermination()
q2 = (stream_de(RUTA_VISITAS, ESQ_VISITAS).writeStream.format("noop")
      .option("checkpointLocation", f"{RUTA_CHK}/visitas_noop").trigger(availableNow=True).start())
q2.awaitTermination()
print("Primera vez:", sum(p["numInputRows"] for p in q.recentProgress), "| segunda:",
      sum(p["numInputRows"] for p in q2.recentProgress))
''')
resuelto(nb, "🟡", 2, "Ventanas deslizantes", """
Cuenta en **batch** cuántas visitas hay por ventana deslizante de 10 minutos que avanza cada 5. ¿Por qué la suma de
los conteos es el doble del número de visitas (sin contar las tardías de los bordes)?
""", """
Con un paso de 5 minutos y una duración de 10, **cada evento cae en dos ventanas**. Por eso la suma de los conteos
es aproximadamente el doble de las visitas.
""", '''
v = spark.read.schema(ESQ_VISITAS).json(RUTA_VISITAS)
w = v.groupBy(F.window("ts_visita", "10 minutes", "5 minutes")).count()
print("Visitas:", v.count(), "| suma de conteos de las ventanas:", w.agg(F.sum("count")).first()[0])
''')
resuelto(nb, "🔴", 3, "Un watermark más tolerante", """
Repite el conteo por ventanas de 10 minutos (sección 4) con un watermark de **1 hora**, procesando todos los lotes
existentes con un checkpoint nuevo. ¿Aparece ahora la ventana de las 09:50 con las visitas tardías?
""", """
Sí. Con 1 hora de tolerancia, las visitas de 40 minutos de retraso están por encima del watermark y se cuentan.
Pero hay un costo: las ventanas tardan una hora (de tiempo de evento) en cerrarse y emitirse, así que con nuestros
datos (solo 50 minutos) en modo `append` todavía no saldría ninguna. En `update` con `MERGE` sí se ven, y se
corregirían si llegaran más visitas tardías.
""", '''
T = tabla("b02_ventanas_1h")
spark.sql(f"DROP TABLE IF EXISTS {T}")
spark.sql(f"CREATE TABLE {T} (inicio STRING, count BIGINT)")


def upsert(df, _):
    df.createOrReplaceTempView("cambios")
    df.sparkSession.sql(f"""MERGE INTO {T} t USING cambios c ON t.inicio = c.inicio
                            WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")


q = (spark.readStream.schema(ESQ_VISITAS).json(RUTA_VISITAS).withWatermark("ts_visita", "1 hour")
     .groupBy(F.window("ts_visita", "10 minutes").alias("w")).count()
     .select(F.date_format("w.start", "HH:mm").alias("inicio"), "count")
     .writeStream.outputMode("update").foreachBatch(upsert)
     .option("checkpointLocation", f"{RUTA_CHK}/ventanas_1h").trigger(availableNow=True).start())
q.awaitTermination()
spark.table(T).orderBy("inicio").show()
''')
resuelto(nb, "🟣", 4, "Pedidos sin visita previa", """
Encuentra los pedidos que **no** tienen una visita del mismo cliente en los 30 minutos anteriores. Hazlo en batch
con un `left_anti` join (en streaming haría falta un *left outer* con watermark y esperar a que se cierre la
condición de tiempo).
""", """
El `left_anti` devuelve las filas de la izquierda sin pareja. En streaming, la equivalencia sería un `left outer`
(pedidos a la izquierda) con watermark en ambos lados: la fila con nulos solo se emite cuando el watermark
garantiza que la visita ya no puede llegar.
""", '''
v = spark.read.schema(ESQ_VISITAS).json(RUTA_VISITAS).alias("v")
p = spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS).alias("p")
sin_visita = p.join(v, F.expr("""v.id_cliente = p.id_cliente AND
                                 v.ts_visita BETWEEN p.ts_pedido - INTERVAL 30 MINUTES AND p.ts_pedido"""), "left_anti")
print("Pedidos:", p.count(), "| sin visita previa en 30 min:", sin_visita.count())
''')

nb.md("Limpieza:")
nb.code('''
for t in ("b02_visitas", "b02_totales_pagina", "b02_totales_append", "b02_visitas_10min", "b02_visitas_por_cliente",
          "b02_clientes", "b02_pedidos_enriquecidos", "b02_conversiones", "b02_avisos", "b02_ventanas_1h"):
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
reiniciar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Checkpoint = offsets + commits + estado; con fuente re-legible y destino idempotente, *exactly-once*.",
    "`availableNow` procesa lo pendiente respetando los límites por lote y se detiene.",
    "Watermark = máximo tiempo de evento visto − retraso; cierra ventanas, descarta tardíos y limpia estado.",
    "`append` necesita watermark en agregaciones; `update` para *upserts*; `complete` reescribe todo.",
    "`foreachBatch`: MERGE y varios destinos; idempotencia con `txnAppId`/`txnVersion`.",
    "Stream-static: la dimensión Delta se relee en cada lote. Stream-stream: watermark + condición de tiempo.",
    "`transformWithState` para estado personalizado con RocksDB, TTL y temporizadores.",
])
nb.guardar(notebook_teoria(N))
