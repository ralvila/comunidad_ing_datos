"""Construye el notebook de teoría del Bloque 13 · Arquitectura multi-hop de punta a punta."""
from pathlib import Path

from codigo_bloques import PREP_B13
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_multi_hop" / "B13_teoria_multi_hop.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 13 · Arquitectura multi-hop de punta a punta

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio-avanzado (requiere los Bloques 6, 10 y 11)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Construir un flujo **bronce → plata → oro** incremental, donde cada salto (*hop*) procesa solo lo nuevo.
2. Hacer cada salto **idempotente** (se puede repetir sin duplicar) con checkpoints y `MERGE`.
3. Aplicar cambios **CDC** (altas, cambios y bajas) a una tabla plata: **SCD tipo 1** con control de orden.
4. Propagar cambios con el **Change Data Feed** (CDF) de Delta y construir un historial **SCD tipo 2**.
5. Saber cómo **reprocesar** y cómo se orquesta el flujo completo.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: patrones incrementales (2.1).
* Sección **3 · Data Transformation and Modeling (22 %)**: bronce → plata (3.1), deduplicar (3.4) y objetos oro (3.6).
* Es la versión "a mano" de lo que los **pipelines declarativos** automatizan (Bloque 14).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. El flujo multi-hop
3. Salto 1: bronce incremental
4. Salto 2: plata con `MERGE` (pedidos)
5. CDC de clientes: SCD tipo 1
6. Salto 3: oro
7. Llegan más datos: todo el flujo otra vez
8. Change Data Feed
9. Reprocesar y orquestar
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea las carpetas de llegada (`ENTRADA/pedidos` y `ENTRADA/cdc`), la de checkpoints, las "
      "funciones `llegan_archivos()` y `filas_leidas()` y los nombres de las tablas de cada capa.")
nb.code('PREFIJO = "b13"')
nb.code(PREP_B13)

# 2
nb.md(f"""
## 2. El flujo multi-hop

Un flujo *multi-hop* mueve los datos por capas, y cada salto es un proceso independiente{sup(1)}:

| Salto | De → a | Técnica | Garantía |
|---|---|---|---|
| 1 | Archivos → **bronce** | `readStream` (o Auto Loader) + `availableNow` | Checkpoint: cada archivo una vez |
| 2 | Bronce → **plata** | Streaming + `foreachBatch` + `MERGE` | Sin duplicados aunque se repita |
| 2b | CDC → **plata** | `MERGE` con la última versión de cada clave | Altas, cambios y bajas en orden |
| 3 | Plata → **oro** | Recalcular agregados (o `MERGE` con el CDF) | Resultado consistente |

En este bloque los construimos "a mano" para entender qué hace cada pieza. En el Bloque 14 veremos cómo
**Lakeflow Spark Declarative Pipelines** hace lo mismo declarando solo las tablas.
""" + refs([(1, "Medallion architecture", DBX + "lakehouse/medallion")]))

# 3
nb.md("""
## 3. Salto 1: bronce incremental

Bronce guarda **todo** lo que llega, tal cual, más metadatos de ingesta (archivo y momento). Con un checkpoint y
`availableNow`, cada ejecución procesa solo los archivos nuevos y termina.
""")
nb.code('''
def salto_bronce():
    q = (spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).load(f"{ENTRADA}/pedidos")
         .withColumn("_archivo", F.col("_metadata.file_name"))
         .withColumn("_ingesta", F.current_timestamp())
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/pedidos_bronce")
         .trigger(availableNow=True).toTable(PB))
    q.awaitTermination()
    return filas_leidas(q)


def salto_bronce_cdc():
    q = (spark.readStream.format("csv").option("header", True).schema(ESQUEMA_CDC).load(f"{ENTRADA}/cdc")
         .withColumn("_archivo", F.col("_metadata.file_name"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/cdc_bronce")
         .trigger(availableNow=True).toTable(CDB))
    q.awaitTermination()
    return filas_leidas(q)


print(llegan_archivos("pedidos", "pedidos_2025-01-0[1-7].json"))
print(llegan_archivos("clientes_cdc", "clientes_cdc_001.csv"))
print("Bronce pedidos, filas leídas:", salto_bronce(), "| CDC:", salto_bronce_cdc())
''')

# 4
nb.md(f"""
## 4. Salto 2: plata con `MERGE` (pedidos)

Bronce tiene pedidos **repetidos** entre archivos. Con `foreachBatch`, cada micro-lote se deduplica y se aplica con
`MERGE` por `id_pedido`: si el pedido ya está, se actualiza; si no, se inserta. Así el salto es **idempotente**{sup(2)}.

Creamos la tabla plata **antes** con su esquema, comentarios y el **Change Data Feed** activado (lo usaremos en la
sección 8).
""" + refs([(2, "Upsert from streaming queries using foreachBatch", DBX + "structured-streaming/delta-lake#upsert-from-streaming-queries-using-foreachbatch")]))
nb.code('''
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {PS} (
        id_pedido BIGINT, fecha DATE, id_cliente BIGINT, canal STRING, estado STRING,
        metodo_pago STRING, total DOUBLE COMMENT 'importe con descuento, solo ítems con cantidad > 0',
        _actualizado TIMESTAMP)
    TBLPROPERTIES (delta.enableChangeDataFeed = true)""")


def upsert_pedidos(lote, id_lote):
    limpio = (lote.dropDuplicates(["id_pedido"])
              .select("id_pedido", F.to_date("fecha_hora").alias("fecha"), "id_cliente",
                      F.lower(F.trim("canal")).alias("canal"), "estado", "metodo_pago",
                      F.round(F.aggregate(F.filter("items", lambda x: x["cantidad"] > 0), F.lit(0.0),
                                          lambda a, x: a + x["cantidad"] * x["precio_unitario"])
                              * (1 - F.col("descuento")), 2).alias("total"),
                      F.current_timestamp().alias("_actualizado")))
    limpio.createOrReplaceTempView("lote_pedidos")
    limpio.sparkSession.sql(f"""
        MERGE INTO {PS} t USING lote_pedidos s ON t.id_pedido = s.id_pedido
        WHEN MATCHED AND t.estado <> s.estado THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *""")


def salto_plata_pedidos():
    q = (spark.readStream.table(PB).writeStream.foreachBatch(upsert_pedidos)
         .option("checkpointLocation", f"{CHECKPOINTS}/pedidos_plata")
         .trigger(availableNow=True).start())
    q.awaitTermination()
    return filas_leidas(q)


print("Filas leídas de bronce:", salto_plata_pedidos())
print("Bronce:", spark.table(PB).count(), "| plata:", spark.table(PS).count())
''')

# 5
nb.md(f"""
## 5. CDC de clientes: SCD tipo 1

Un archivo **CDC** (*change data capture*) trae operaciones sobre los clientes: `INSERT`, `UPDATE` y `DELETE`, con un
número de `secuencia` que dice el orden real. Una **SCD tipo 1** (*slowly changing dimension*) guarda solo el
**último** valor de cada cliente{sup(3)}.

Reglas para aplicarlo bien:

1. En cada lote, quedarse con el **último cambio de cada cliente** (mayor `secuencia`): los archivos pueden traer
   cambios fuera de orden.
2. Guardar la `secuencia` en plata y actualizar **solo si la nueva es mayor** (por si llega un lote viejo).
3. `DELETE` → borrar; `INSERT`/`UPDATE` → actualizar o insertar.

Primero cargamos la foto inicial de clientes (secuencia 0).
""" + refs([(3, "Change data capture with MERGE", DBX + "delta/merge#data-deduplication-when-writing-into-delta-tables")]))
nb.code('''
(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
 .dropDuplicates(["id_cliente"])
 .select("id_cliente", "nombre", F.lower(F.trim("email")).alias("email"), "ciudad", "segmento",
         F.lit(0).cast("bigint").alias("secuencia"))
 .write.option("delta.enableChangeDataFeed", "true").saveAsTable(CS))
print("Clientes plata iniciales:", spark.table(CS).count())


def aplicar_cdc(lote, id_lote):
    ultimo = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    cambios = lote.withColumn("rn", F.row_number().over(ultimo)).filter("rn = 1").drop("rn")
    cambios.createOrReplaceTempView("lote_cdc")
    cambios.sparkSession.sql(f"""
        MERGE INTO {CS} t USING lote_cdc s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED AND s.secuencia > t.secuencia THEN
            UPDATE SET nombre = s.nombre, email = s.email, ciudad = s.ciudad, secuencia = s.secuencia
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN
            INSERT (id_cliente, nombre, email, ciudad, segmento, secuencia)
            VALUES (s.id_cliente, s.nombre, s.email, s.ciudad, 'estandar', s.secuencia)""")


def salto_plata_clientes():
    q = (spark.readStream.table(CDB).writeStream.foreachBatch(aplicar_cdc)
         .option("checkpointLocation", f"{CHECKPOINTS}/clientes_plata")
         .trigger(availableNow=True).start())
    q.awaitTermination()
    return filas_leidas(q)


print("Cambios leídos:", salto_plata_clientes(), "| clientes plata:", spark.table(CS).count())
display(spark.table(CDB).groupBy("operacion").count())
''')
nb.md("""
> 💡 Los clientes nuevos entran con segmento `estandar` (regla de negocio). Los pipelines declarativos hacen todo
> esto con una sola sentencia: `AUTO CDC ... KEYS (id_cliente) SEQUENCE BY secuencia APPLY AS DELETE WHEN
> operacion = 'DELETE'` (Bloque 14).
""")

# 6
nb.md("""
## 6. Salto 3: oro

Para agregados pequeños, lo más simple y robusto es **recalcular** la tabla oro completa en cada ejecución
(`CREATE OR REPLACE TABLE ... AS`): siempre es consistente con plata y es idempotente. Si el agregado es caro, se usa
una **vista materializada** (refresco incremental, Bloque 11) o un `MERGE` de las claves afectadas (sección 8).
""")
nb.code('''
def salto_oro():
    spark.sql(f"""
        CREATE OR REPLACE TABLE {GV} COMMENT 'Ventas completadas por día y canal' AS
        SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
        FROM {PS} WHERE estado = 'completado' GROUP BY ALL""")
    spark.sql(f"""
        CREATE OR REPLACE TABLE {GS} COMMENT 'Ventas completadas por segmento de cliente' AS
        SELECT c.segmento, count(*) AS pedidos, round(sum(p.total), 2) AS ventas
        FROM {PS} p JOIN {CS} c USING (id_cliente)
        WHERE p.estado = 'completado' GROUP BY ALL""")


salto_oro()
display(spark.table(GS).orderBy("segmento"))
print("Días en oro:", spark.table(GV).select("fecha").distinct().count())
''')

# 7
nb.md("""
## 7. Llegan más datos: todo el flujo otra vez

Llegan los pedidos del 8 al 14 de enero y los lotes CDC 2 y 3. Ejecutamos **los mismos** saltos: cada uno procesa
solo lo nuevo gracias a sus checkpoints.
""")
nb.code('''
def ejecutar_flujo():
    leidas = {"bronce": salto_bronce(), "bronce_cdc": salto_bronce_cdc(),
              "plata": salto_plata_pedidos(), "plata_clientes": salto_plata_clientes()}
    salto_oro()
    return leidas


version_antes = spark.sql(f"DESCRIBE HISTORY {CS}").agg(F.max("version")).first()[0]
llegan_archivos("pedidos", "pedidos_2025-01-0[89].json")
llegan_archivos("pedidos", "pedidos_2025-01-1*.json")
llegan_archivos("clientes_cdc", "clientes_cdc_00[23].csv")
print("Filas leídas por salto:", ejecutar_flujo())
print("Bronce:", spark.table(PB).count(), "| plata:", spark.table(PS).count(),
      "| clientes:", spark.table(CS).count(), "| días en oro:", spark.table(GV).select("fecha").distinct().count())
''')
nb.code('''
print("Segunda ejecución sin archivos nuevos:", ejecutar_flujo())   # idempotente: no lee nada nuevo
''')

# 8
nb.md(f"""
## 8. Change Data Feed

Con `delta.enableChangeDataFeed = true`, Delta registra **qué filas cambiaron** en cada versión{sup(4)}:

| `_change_type` | Significado |
|---|---|
| `insert` | Fila nueva |
| `update_preimage` / `update_postimage` | Valor antes / después de un `UPDATE` o `MERGE` |
| `delete` | Fila borrada |

Se lee con `table_changes('tabla', version_inicial)` en SQL o con `.option("readChangeFeed", "true")` en batch o
**streaming**. Así la capa siguiente procesa solo los cambios (no la tabla entera), incluidas las actualizaciones y
los borrados, que un `readStream` normal de Delta no admite.
""" + refs([(4, "Use Delta Lake change data feed", DBX + "delta/delta-change-data-feed")]))
nb.code('''
cambios = spark.sql(f"SELECT * FROM table_changes('{CS}', {version_antes + 1})")
display(cambios.groupBy("_change_type").count().orderBy("_change_type"))
display(cambios.filter("id_cliente = 239").select("id_cliente", "email", "_change_type", "_commit_version")
        .orderBy("_commit_version", "_change_type"))
''')
nb.md("""
Con el CDF se puede actualizar oro de forma **incremental**: leer los cambios de plata desde la última versión
procesada, calcular las claves afectadas (por ejemplo, los días de los pedidos cambiados) y hacer `MERGE` solo de
esas claves en oro. En streaming: `spark.readStream.option("readChangeFeed", "true").table(PS)`.
""")

# 9
nb.md(f"""
## 9. Reprocesar y orquestar

**Reprocesar** (por ejemplo, tras cambiar una regla de limpieza): como bronce está intacto, se borra la tabla
destino **y su checkpoint** y se vuelve a ejecutar el salto. Si solo borras la tabla, el checkpoint cree que ya
procesó todo y la tabla queda vacía; si solo borras el checkpoint, se duplican datos (salvo que el salto use
`MERGE`). En los pipelines declarativos esto es un *full refresh*.

**Orquestar**: cada salto es una tarea de un **Lakeflow Job** (Bloque 16) con dependencias
`bronce → plata → oro`, reintentos y alertas{sup(5)}. Con un *trigger* de llegada de archivos, el flujo se ejecuta
solo cuando llegan datos nuevos.
""" + refs([(5, "Lakeflow Jobs", DBX + "jobs/")]))

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Un checkpoint por consulta y por salto, en un volumen; `availableNow` en Jobs.
* Saltos idempotentes: `MERGE` en plata, `CREATE OR REPLACE` o vistas materializadas en oro.
* En CDC: último cambio por clave en cada lote y control por `secuencia`.
* CDF activado en las tablas plata que alimentan otras capas.

### ❌ Malas prácticas

* `append` directo de bronce a plata sin deduplicar.
* Aplicar cambios CDC en el orden de llegada en lugar del orden de `secuencia`.
* Borrar solo el checkpoint o solo la tabla al reprocesar.
* Leer en streaming una tabla con `UPDATE`/`DELETE` sin CDF (falla o necesita `skipChangeCommits`).

### 💡 Tips para el examen

* Multi-hop = bronce → plata → oro, cada salto incremental.
* SCD 1 = sobrescribe (solo el último valor); SCD 2 = guarda historial con vigencias.
* CDF: `delta.enableChangeDataFeed = true`, `table_changes()`, `readChangeFeed`; tipos `insert`,
  `update_preimage`, `update_postimage`, `delete`.
* `foreachBatch` + `MERGE` = upsert desde streaming.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Filas por capa

Muestra en una tabla las filas de cada tabla del flujo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Bronce tiene más filas que plata (repetidos); oro tiene muchas menos (agregados).
</details>""")
nb.code('''
display(spark.createDataFrame([(t.split(".")[-1], spark.table(t).count()) for t in [PB, PS, CDB, CS, GV, GS]],
                              "tabla STRING, filas BIGINT"))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · ¿Qué pasó con el cliente 446?

El cliente 446 se borró en el lote 1 y recibió un `UPDATE` en el lote 2. Mira sus cambios en bronce CDC y su estado
en plata. ¿Es correcto?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con nuestra regla, un `UPDATE` de un cliente que no existe se **inserta** (vuelve a aparecer). Es una decisión de
negocio: otra opción es ignorar cambios de clientes borrados guardando "lápidas" (*tombstones*), que es lo que hace
`AUTO CDC` durante un tiempo configurable.
</details>""")
nb.code('''
display(spark.table(CDB).filter("id_cliente = 446").select("operacion", "secuencia", "email", "_archivo"))
display(spark.table(CS).filter("id_cliente = 446"))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Historial SCD tipo 2

A partir de bronce CDC, construye un historial con una fila por versión de cada cliente: `valido_desde`
(`fecha_cambio`), `valido_hasta` (la fecha del siguiente cambio, `NULL` si es la vigente) y `es_actual`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`lead` sobre la secuencia de cada cliente da la fecha del cambio siguiente. Una SCD 2 conserva todas las versiones;
los `DELETE` cierran la última versión. `AUTO CDC ... STORED AS SCD TYPE 2` lo hace automáticamente.
</details>""")
nb.code('''
w = Window.partitionBy("id_cliente").orderBy("secuencia")
historial = (spark.table(CDB)
             .withColumn("valido_hasta", F.lead("fecha_cambio").over(w))
             .withColumn("es_actual", F.col("valido_hasta").isNull() & (F.col("operacion") != "DELETE"))
             .select("id_cliente", "email", "operacion", F.col("fecha_cambio").alias("valido_desde"),
                     "valido_hasta", "es_actual"))
display(historial.filter("id_cliente IN (239, 450)").orderBy("id_cliente", "valido_desde"))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Oro incremental con el CDF

Simula un cambio en plata (marca como `cancelado` el pedido `100005`) y actualiza `GV` **solo para los días
afectados**, leyendo el CDF de `PS` desde la última versión.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Los cambios dicen qué días hay que recalcular; se recalculan desde plata solo esos días y se aplican con `MERGE`
(incluido borrar combinaciones que se quedaron sin pedidos). Es la idea que usan las vistas materializadas con
refresco incremental.
</details>""")
nb.code('''
v0 = spark.sql(f"DESCRIBE HISTORY {PS}").agg(F.max("version")).first()[0]
spark.sql(f"UPDATE {PS} SET estado = 'cancelado' WHERE id_pedido = 100005")
dias = [r.fecha for r in spark.sql(f"SELECT DISTINCT fecha FROM table_changes('{PS}', {v0 + 1})").collect()]
print("Días afectados:", dias)
lista = ", ".join(f"DATE'{d}'" for d in dias)
spark.sql(f"""
    MERGE INTO {GV} t
    USING (SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
           FROM {PS} WHERE estado = 'completado' AND fecha IN ({lista})
           GROUP BY ALL) s
    ON t.fecha = s.fecha AND t.canal = s.canal
    WHEN MATCHED THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *
    WHEN NOT MATCHED BY SOURCE AND t.fecha IN ({lista}) THEN DELETE""")
display(spark.table(GV).filter(F.col("fecha").isin(dias)))
''')

nb.md("Limpieza: borramos las tablas y la carpeta de trabajo (con los checkpoints).")
nb.code('''
for t in [PB, PS, CDB, CS, GV, GS]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y checkpoints del Bloque 13 eliminados")
''')

nb.md("""
## 12. Resumen

* Multi-hop: bronce (todo, con metadatos) → plata (limpio, sin duplicados) → oro (agregados), cada salto incremental.
* Idempotencia: checkpoints + `availableNow`; `foreachBatch` + `MERGE` en plata; `CREATE OR REPLACE` en oro.
* CDC → SCD 1 con el último cambio por clave y control por `secuencia`; SCD 2 guarda el historial.
* Change Data Feed: cambios fila a fila (`table_changes`, `readChangeFeed`) para propagar solo lo cambiado.
* Reprocesar = borrar destino **y** checkpoint; orquestar con un Job `bronce → plata → oro`.

**Siguiente:** `B13_guia_teorica.pdf` → `B13_ejercicios.ipynb` → `B13_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
