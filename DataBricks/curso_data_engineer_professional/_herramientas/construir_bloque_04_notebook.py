"""Construye el notebook de teoría del Bloque 4 · CDC y SCD con MERGE."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B04
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 4
nb = Notebook()
cabecera(nb, N, "3 a 4 horas", [
    "Entender qué es un feed de **captura de cambios (CDC)** y cómo llega.",
    "Quedarse con el **último cambio por clave** con `row_number()` o `max_by`.",
    "Aplicar inserciones, actualizaciones y borrados con **`MERGE`** en `foreachBatch`, tolerando cambios desordenados.",
    "Mantener historia con **SCD tipo 2** a mano y conocer los demás tipos de SCD.",
    "Saber por qué existen las APIs **AUTO CDC** y cuándo preferirlas.",
], [
    "Preparación del entorno",
    "¿Qué es CDC?",
    "El último cambio por clave",
    "SCD tipo 1 con MERGE",
    "Cambios desordenados y borrados",
    "SCD tipo 2 a mano",
    "Otros tipos de SCD",
    "¿Por qué AUTO CDC?",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b04", PREP_B04, """
La preparación simula el **feed CDC** de la tabla de clientes de la base operativa: cada fila es un cambio con
`operacion` (`INSERT`, `UPDATE`, `DELETE`), un número de `secuencia` (orden real de los cambios en la base) y la
hora del cambio. `llegar_lote(0)` es la carga inicial (10 clientes); el lote 1 trae mudanzas, una baja y un alta; el
lote 2 trae, entre otras cosas, un cambio **atrasado** (con secuencia menor que uno ya aplicado). `stream_cdc()` lee
el feed en streaming (un lote por micro-lote) y `feed()` en batch.
""")

# 2
nb.md(f"""
## 2. ¿Qué es CDC?

**Change Data Capture** (captura de cambios) es leer de una base de datos **solo lo que cambió** (inserciones,
actualizaciones y borrados), en lugar de copiar la tabla completa cada vez{sup(1)}. Las herramientas de CDC (Debezium,
GoldenGate, DMS, los conectores de Lakeflow Connect del Bloque 12) leen el *log* de transacciones de la base y
publican un evento por cambio.

Un evento CDC suele traer:

| Campo | Ejemplo | Para qué |
|---|---|---|
| Clave | `id_cliente = 3` | Qué fila cambió |
| Operación | `c`/`u`/`d` (Debezium) o `INSERT`/`UPDATE`/`DELETE` | Qué hacer en destino |
| Secuencia | LSN, SCN, *binlog position*, timestamp | **Ordenar** los cambios |
| Datos | Valores nuevos (y a veces los anteriores, `before`/`after`) | Lo que se escribe |

Dos realidades que complican todo:

1. **Varios cambios de la misma clave en el mismo lote** (el cliente 3 se muda dos veces).
2. **Cambios desordenados**: llegan tarde o en otro orden (reintentos, varias particiones de Kafka). Por eso se
   ordena por la **secuencia** de la base, nunca por la hora de llegada.
""" + refs([(1, "What is change data capture (CDC)?", DBX + "ldp/what-is-change-data-capture")]))
nb.code('''
for i in range(3):
    llegar_lote(i)
feed().orderBy("secuencia").show(truncate=False)
''')
casos(nb, N, "cdc")

# 3
nb.md(f"""
## 3. El último cambio por clave

Un `MERGE` falla si **varias filas del origen** coinciden con la misma fila del destino (`DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE`).
Antes de aplicar un lote hay que quedarse con **un cambio por clave**: el de mayor secuencia.

Dos formas equivalentes:

```python
# 1) row_number sobre una ventana
w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
ultimo = cambios.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")

# 2) max_by: el struct completo de la fila con la secuencia máxima
ultimo = (cambios.groupBy("id_cliente")
          .agg(F.max_by(F.struct("*"), "secuencia").alias("u")).select("u.*"))
```

En SQL: `max_by(struct(*), secuencia)` o `QUALIFY row_number() OVER (...) = 1`{sup(2)}.
""" + refs([(2, "max_by aggregate function", DBX + "sql/language-manual/functions/max_by")]))
nb.code('''
lote1 = feed().filter("secuencia BETWEEN 20 AND 24")
w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
ultimo = lote1.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
ultimo.orderBy("id_cliente").select("id_cliente", "ciudad", "operacion", "secuencia").show()
con_max_by = lote1.groupBy("id_cliente").agg(F.max_by(F.struct("*"), "secuencia").alias("u")).select("u.*")
print("Mismo resultado con max_by:", sorted(con_max_by.collect()) == sorted(ultimo.collect()))
''')

# 4
nb.md(f"""
## 4. SCD tipo 1 con MERGE

**SCD tipo 1** (*slowly changing dimension*): la tabla guarda **solo el estado actual**; un cambio sobrescribe el
valor anterior. Es lo que hace una réplica de la base. En streaming, se aplica cada micro-lote con `foreachBatch` y un
`MERGE`{sup(3)}:

```sql
MERGE INTO clientes t
USING cambios s                        -- ya con un cambio por clave
ON t.id_cliente = s.id_cliente
WHEN MATCHED AND s.operacion = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT *
```

El orden de las cláusulas `WHEN MATCHED` importa: se evalúan **en orden** y se aplica la primera que cumple.
""" + refs([(3, "Upsert into a Delta Lake table using merge", DBX + "delta/merge")]))
nb.code('''
SCD1 = tabla("b04_clientes_scd1")
spark.sql(f"DROP TABLE IF EXISTS {SCD1}")
spark.sql(f"""CREATE TABLE {SCD1} (id_cliente INT, nombre STRING, email STRING, ciudad STRING,
              secuencia BIGINT, ts_cambio TIMESTAMP)""")
COLS = "id_cliente, nombre, email, ciudad, secuencia, ts_cambio"


def aplicar_scd1(df, id_lote):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    (df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
       .createOrReplaceTempView("cambios_b04"))
    df.sparkSession.sql(f"""
        MERGE INTO {SCD1} t USING cambios_b04 s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED THEN UPDATE SET nombre = s.nombre, email = s.email, ciudad = s.ciudad,
                                     secuencia = s.secuencia, ts_cambio = s.ts_cambio
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ({COLS}) VALUES ({COLS})""")


q = (stream_cdc().writeStream.foreachBatch(aplicar_scd1).option("checkpointLocation", f"{RUTA_CHK}/scd1_ingenuo")
     .trigger(availableNow=True).start())
q.awaitTermination()
spark.table(SCD1).orderBy("id_cliente").select("id_cliente", "nombre", "ciudad", "secuencia").show()
''')
nb.md("""
¡Mira al cliente 2! Debía quedar en **Lima** (secuencia 20), pero quedó en **Medellín**: el lote 2 traía un cambio
**atrasado** (secuencia 15) y el `MERGE` lo aplicó encima de uno más nuevo. Es el error clásico del CDC.
""")

# 5
nb.md("""
## 5. Cambios desordenados y borrados

La solución es **comparar secuencias** en el `MERGE`: solo se aplica un cambio si es más nuevo que lo que hay en
destino.

```sql
WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET ...
WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ...
```

Queda un caso difícil: un `DELETE` seguido (más tarde) de un `UPDATE` atrasado de la misma clave. Como la fila ya no
existe, el `UPDATE` atrasado caería en `WHEN NOT MATCHED` y **resucitaría** la fila. Las soluciones manuales son
guardar "lápidas" (*tombstones*: filas marcadas como borradas con su secuencia) durante un tiempo, o usar AUTO CDC,
que lo hace solo (Bloque 10).
""")
nb.code('''
spark.sql(f"DELETE FROM {SCD1}")


def aplicar_scd1_ordenado(df, id_lote):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    (df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
       .createOrReplaceTempView("cambios_b04"))
    df.sparkSession.sql(f"""
        MERGE INTO {SCD1} t USING cambios_b04 s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET nombre = s.nombre, email = s.email,
             ciudad = s.ciudad, secuencia = s.secuencia, ts_cambio = s.ts_cambio
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ({COLS}) VALUES ({COLS})""")


q = (stream_cdc().writeStream.foreachBatch(aplicar_scd1_ordenado)
     .option("checkpointLocation", f"{RUTA_CHK}/scd1").trigger(availableNow=True).start())
q.awaitTermination()
spark.table(SCD1).orderBy("id_cliente").select("id_cliente", "nombre", "ciudad", "secuencia").show()
''')
nb.md("""
Ahora el cliente 2 sigue en **Lima**, el 3 terminó en **Bogotá** (último cambio), el 4 y el 11 desaparecieron y el 5
tiene su nombre nuevo: 9 clientes, igual que en la base de datos.
""")
casos(nb, N, "scd1")

# 6
nb.md(f"""
## 6. SCD tipo 2 a mano

**SCD tipo 2** guarda **toda la historia**: cada cambio cierra la versión vigente y abre una nueva{sup(4)}.

| id_cliente | ciudad | vigente_desde | vigente_hasta | es_actual |
|---|---|---|---|---|
| 3 | Lima | 09:03 | 09:21 | false |
| 3 | Quito | 09:21 | 09:23 | false |
| 3 | Cali | 09:23 | 09:32 | false |
| 3 | Bogotá | 09:32 | NULL | **true** |

Con un solo `MERGE` hay que hacer **dos cosas** por cada cliente que cambia: actualizar la fila vigente (cerrarla) e
**insertar** la nueva. Un `MERGE` solo hace una acción por fila del origen, así que se usa el **truco de la clave de
merge nula**: cada cambio entra dos veces en el origen,

* una con `clave_merge = id_cliente` → coincide con la fila vigente → `UPDATE` (cerrarla);
* otra con `clave_merge = NULL` → nunca coincide → `INSERT` (la versión nueva).

La cláusula de inserción lleva `AND o.clave_merge IS NULL`: si no, un cliente **nuevo** (cuya copia con clave
tampoco coincide con nada) se insertaría dos veces.

Para que el ejemplo sea manejable aplicamos **un cambio por cliente y por lote** (el último). Guardar también los
cambios intermedios del mismo lote exige procesarlos en orden de secuencia, lo que AUTO CDC hace por ti.
""" + refs([(4, "Slowly changing dimensions (SCD) type 2 with merge", DBX + "delta/merge#scd-type-2-using-merge")]))
nb.code('''
SCD2 = tabla("b04_clientes_scd2")
spark.sql(f"DROP TABLE IF EXISTS {SCD2}")
spark.sql(f"""CREATE TABLE {SCD2} (id_cliente INT, nombre STRING, ciudad STRING, secuencia BIGINT,
              vigente_desde TIMESTAMP, vigente_hasta TIMESTAMP, es_actual BOOLEAN)""")


def aplicar_scd2(df, id_lote):
    s = df.sparkSession
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    ultimos = df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
    actuales = s.table(SCD2).filter("es_actual").select("id_cliente", F.col("secuencia").alias("sec_actual"))
    # Solo cambios más nuevos que la versión vigente (o claves nuevas)
    nuevos = (ultimos.join(actuales, "id_cliente", "left")
              .filter("sec_actual IS NULL OR secuencia > sec_actual").drop("sec_actual"))
    origen = (nuevos.withColumn("clave_merge", F.col("id_cliente"))                  # cierra la vigente
              .unionByName(nuevos.filter("operacion <> 'DELETE'")
                           .withColumn("clave_merge", F.lit(None).cast("int"))))      # inserta la nueva
    origen.createOrReplaceTempView("origen_b04")
    s.sql(f"""
        MERGE INTO {SCD2} t USING origen_b04 o
        ON t.id_cliente = o.clave_merge AND t.es_actual
        WHEN MATCHED THEN UPDATE SET es_actual = false, vigente_hasta = o.ts_cambio
        WHEN NOT MATCHED AND o.clave_merge IS NULL THEN
          INSERT (id_cliente, nombre, ciudad, secuencia, vigente_desde, vigente_hasta, es_actual)
          VALUES (o.id_cliente, o.nombre, o.ciudad, o.secuencia, o.ts_cambio, NULL, true)""")


q = (stream_cdc().writeStream.foreachBatch(aplicar_scd2).option("checkpointLocation", f"{RUTA_CHK}/scd2")
     .trigger(availableNow=True).start())
q.awaitTermination()
d = spark.table(SCD2)
print("Versiones:", d.count(), "| vigentes:", d.filter("es_actual").count())
d.filter("id_cliente IN (2, 3, 4, 11)").orderBy("id_cliente", "vigente_desde") \\
 .select("id_cliente", "ciudad", "secuencia", "vigente_desde", "vigente_hasta", "es_actual").show(truncate=False)
''')
nb.md("""
Fíjate en:

* El cliente **4** (dado de baja) tiene su única versión **cerrada** y ninguna vigente: el borrado no elimina la
  historia, solo la cierra.
* El cambio atrasado del cliente **2** no creó versión: el filtro `secuencia > sec_actual` lo descartó.
* Del cliente **3** solo vemos 3 versiones (Lima → Cali → Bogotá): la mudanza a Quito ocurrió en el **mismo lote**
  que la vuelta a Cali y nos quedamos solo con la última. Es la simplificación que comentamos.

Consultas típicas sobre una SCD2:

```sql
SELECT * FROM clientes_scd2 WHERE es_actual;                                   -- foto actual
SELECT * FROM clientes_scd2
WHERE TIMESTAMP '2026-05-01 09:22:00' >= vigente_desde
  AND (vigente_hasta IS NULL OR TIMESTAMP '2026-05-01 09:22:00' < vigente_hasta);  -- foto a una fecha
```
""")
casos(nb, N, "scd2")

# 7
nb.md("""
## 7. Otros tipos de SCD

| Tipo | Qué hace | Ejemplo |
|---|---|---|
| 0 | Nunca cambia (valor original) | Fecha de alta |
| **1** | Sobrescribe | Corrección de un correo mal escrito |
| **2** | Nueva fila por versión, con vigencias | Ciudad del cliente para ventas por región histórica |
| 3 | Columna con el valor anterior (`ciudad_anterior`) | Solo importa el cambio más reciente |
| 4 | Tabla actual + tabla de historia aparte | Dimensión pequeña muy consultada |
| 6 | 1 + 2 + 3 combinados | Historia más valor actual en cada fila |

En el examen aparecen sobre todo **1** y **2**. Una misma dimensión puede mezclar: SCD2 para `ciudad` y SCD1 para
`email` (en AUTO CDC, `TRACK HISTORY ON ciudad`).
""")

# 8
nb.md(f"""
## 8. ¿Por qué AUTO CDC?

Todo lo que hicimos a mano (último por clave, comparar secuencias, lápidas para borrados, SCD2 con varios cambios por
lote) lo resuelven las APIs **AUTO CDC** de los pipelines declarativos{sup(5)}:

```sql
CREATE FLOW clientes_flow AS AUTO CDC INTO clientes_scd2
FROM STREAM(cdc_clientes)
KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia
COLUMNS * EXCEPT (operacion)
STORED AS SCD TYPE 2;
```

Lo veremos a fondo en el Bloque 10. Aun así, el `MERGE` manual sigue siendo necesario cuando no usas pipelines
declarativos (jobs con Structured Streaming), cuando la lógica de negocio no encaja en AUTO CDC o para corregir datos
puntuales.
""" + refs([(5, "The AUTO CDC APIs: Simplify change data capture", DBX + "ldp/cdc")]))
casos(nb, N, "autocdc")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Ordenar siempre por la **secuencia** de la base (LSN, SCN), no por la hora de llegada.
* Deduplicar a un cambio por clave antes del `MERGE`.
* Condición `s.secuencia > t.secuencia` para ignorar cambios atrasados.
* Guardar el feed CDC crudo en bronce: permite reconstruir cualquier tabla.

**❌ Malas prácticas**

* `MERGE` sin deduplicar el lote (falla por varias filas coincidentes).
* Aplicar cambios sin comparar secuencias.
* Borrar físicamente en una SCD2 (se pierde la historia).
* Lógica SCD2 a mano cuando un pipeline declarativo con AUTO CDC resuelve el caso.

**🎯 Tips para el examen**

* Varias filas del origen para la misma fila del destino ⇒ el `MERGE` falla: `row_number`/`max_by` antes.
* SCD1 = sobrescribir; SCD2 = nueva fila + cerrar la anterior (`es_actual`, `vigente_desde`, `vigente_hasta`).
* Truco SCD2: cada cambio dos veces en el origen, una con clave de merge nula para el `INSERT`.
* `WHEN MATCHED` se evalúa en orden; la primera cláusula que cumple gana.
* Cambios desordenados y borrados tardíos ⇒ AUTO CDC con `SEQUENCE BY`.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Contar operaciones", """
¿Cuántos cambios hay de cada tipo de operación en todo el feed?
""", """
Un `groupBy("operacion").count()`. El feed tiene 10 + 5 + 4 = 19 cambios.
""", '''
feed().groupBy("operacion").count().orderBy("operacion").show()
''')
resuelto(nb, "🟡", 2, "Foto actual desde el feed", """
Sin `MERGE`: calcula el estado actual de los clientes directamente del feed (último cambio por clave y descartar los
que terminaron en `DELETE`). ¿Coincide con la tabla SCD1?
""", """
El estado actual es "el último cambio por clave, salvo que sea un borrado". Es lo mismo que mantiene el `MERGE`, pero
recalculado desde cero: válido en batch para comprobar, caro si el feed es enorme.
""", '''
w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
foto = (feed().withColumn("rn", F.row_number().over(w)).filter("rn = 1 AND operacion <> 'DELETE'")
        .select("id_cliente", "ciudad"))
print("Coincide:", sorted(foto.collect()) == sorted(spark.table(SCD1).select("id_cliente", "ciudad").collect()))
''')
resuelto(nb, "🔴", 3, "Foto a una fecha", """
Con la tabla SCD2, ¿en qué ciudad vivía cada cliente a las **09:22** del 1 de mayo de 2026? ¿Cuántos clientes
existían en ese momento?
""", """
Se filtra la versión cuyo intervalo de vigencia contiene ese instante. El cliente 4 ya no cuenta
(se dio de baja a las 09:22: `vigente_hasta` = 09:22 y el intervalo es semiabierto) y el 11
aún no se había creado. Ojo con el cliente 3: aparece en **Lima**, pero en realidad a las 09:22 vivía en **Quito**.
Es el costo de quedarnos con un solo cambio por lote; AUTO CDC guardaría también esa versión intermedia.
""", '''
t = "TIMESTAMP '2026-05-01 09:22:00'"
foto = spark.table(SCD2).filter(f"{t} >= vigente_desde AND (vigente_hasta IS NULL OR {t} < vigente_hasta)")
print("Clientes a las 09:22:", foto.count())
foto.orderBy("id_cliente").select("id_cliente", "ciudad").show()
''')
resuelto(nb, "🟣", 4, "SCD1 que no resucita borrados", """
Demuestra el problema de la "resurrección": en una tabla SCD1 nueva aplica el feed completo **más** un cambio
atrasado `UPDATE` del cliente 4 con secuencia 10 (anterior a su baja, 22). ¿Reaparece el cliente 4? Propón una
solución con una tabla de lápidas.
""", """
Con el `MERGE` ordenado, el cliente 4 ya no existe, así que el `UPDATE` atrasado cae en `WHEN NOT MATCHED` y se
**inserta**: resucita. La solución manual es guardar los borrados (clave + secuencia) en una tabla de lápidas y
filtrar los cambios cuya secuencia sea menor que la de la lápida antes del `MERGE`. AUTO CDC hace esto con su
retención de lápidas.
""", '''
escribir_texto(f"{RUTA_CDC}/lote_003.json", json.dumps(_cambio(4, "UPDATE", 10, "Lima")) + "\\n", 3)
LAPIDAS = tabla("b04_lapidas")
spark.sql(f"DROP TABLE IF EXISTS {LAPIDAS}")
spark.sql(f"CREATE TABLE {LAPIDAS} (id_cliente INT, secuencia BIGINT)")


def con_lapidas(df, id_lote):
    s = df.sparkSession
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    u = df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
    lap = s.table(LAPIDAS).withColumnRenamed("secuencia", "sec_baja")
    u = u.join(lap, "id_cliente", "left").filter("sec_baja IS NULL OR secuencia > sec_baja").drop("sec_baja")
    u.createOrReplaceTempView("cambios_b04")
    s.sql(f"""MERGE INTO {SCD1} t USING cambios_b04 s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET nombre = s.nombre, email = s.email,
             ciudad = s.ciudad, secuencia = s.secuencia, ts_cambio = s.ts_cambio
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ({COLS}) VALUES ({COLS})""")
    u.filter("operacion = 'DELETE'").select("id_cliente", "secuencia").write.mode("append").saveAsTable(LAPIDAS)


for nombre, funcion in (("sin lápidas", aplicar_scd1_ordenado), ("con lápidas", con_lapidas)):
    spark.sql(f"DELETE FROM {SCD1}")
    spark.sql(f"DELETE FROM {LAPIDAS}")
    borrar_ruta(f"{RUTA_CHK}/ej4")
    (stream_cdc().writeStream.foreachBatch(funcion).option("checkpointLocation", f"{RUTA_CHK}/ej4")
     .trigger(availableNow=True).start().awaitTermination())
    print(nombre, "→ ¿existe el cliente 4?", spark.table(SCD1).filter("id_cliente = 4").count() == 1)
''')

nb.md("Limpieza:")
nb.code('''
for t in ("b04_clientes_scd1", "b04_clientes_scd2", "b04_lapidas"):
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
reiniciar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "CDC: clave + operación + **secuencia** + datos; ordenar por secuencia, no por llegada.",
    "Un cambio por clave antes del `MERGE` (`row_number` o `max_by`).",
    "SCD1: `MERGE` con `DELETE`/`UPDATE`/`INSERT` y `s.secuencia > t.secuencia`.",
    "SCD2: cerrar la vigente e insertar la nueva con el truco de la clave de merge nula.",
    "Borrados tardíos y varios cambios por lote ⇒ AUTO CDC (Bloque 10).",
])
nb.guardar(notebook_teoria(N))
