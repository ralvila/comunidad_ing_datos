"""Construye el notebook de teoría del Bloque 5 · Change Data Feed, propagación de borrados y purga."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B05
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 5
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Activar y leer el **Change Data Feed** (CDF) de una tabla Delta, en lotes y en streaming.",
    "Usar CDF para **propagar** actualizaciones y borrados de plata a oro de forma incremental.",
    "Atender **solicitudes de borrado** (derecho al olvido) en cascada.",
    "Diseñar la **purga física**: *deletion vectors*, `REORG ... APPLY (PURGE)`, `VACUUM` y retenciones.",
], [
    "Preparación del entorno",
    "¿Qué es el Change Data Feed?",
    "Leer el CDF en lotes",
    "Leer el CDF en streaming y propagar cambios",
    "Streaming desde tablas que cambian: skipChangeCommits",
    "Solicitudes de borrado en cascada",
    "Purga física: borrar de verdad",
    "Diseñar la retención",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b05", PREP_B05, """
La preparación crea dos tablas de plata con **CDF activado**: `CLIENTES` (10 clientes) y `PEDIDOS` (40 pedidos, 4 por
cliente). La versión 0 de cada tabla es el `CREATE` y la 1, la carga inicial. `crear_tablas()` las vuelve a crear y
`version(t)` devuelve la última versión de una tabla.
""")

# 2
nb.md(f"""
## 2. ¿Qué es el Change Data Feed?

Con `delta.enableChangeDataFeed = true`, Delta registra **qué filas cambiaron en cada versión**: inserciones,
actualizaciones (con la imagen anterior y la posterior) y borrados{sup(1)}. Es el CDC **de Delta hacia afuera**:
lo que permite que la capa siguiente procese solo los cambios.

| `_change_type` | Significado |
|---|---|
| `insert` | Fila nueva |
| `update_preimage` | Valores **antes** de un `UPDATE` o `MERGE` |
| `update_postimage` | Valores **después** |
| `delete` | Fila borrada |

Además vienen `_commit_version` y `_commit_timestamp`.

```sql
CREATE TABLE t (...) TBLPROPERTIES (delta.enableChangeDataFeed = true);
ALTER TABLE t SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
SET spark.databricks.delta.properties.defaults.enableChangeDataFeed = true;   -- todas las tablas nuevas
```

> 🎯 El CDF **solo registra cambios desde que se activa**: no puedes leer cambios de versiones anteriores a la
> activación. Y ocupa almacenamiento extra (carpeta `_change_data`), que `VACUUM` limpia como el resto.
""" + refs([(1, "Use Delta Lake change data feed on Databricks", DBX + "delta/delta-change-data-feed")]))

# 3
nb.md(f"""
## 3. Leer el CDF en lotes

```sql
SELECT * FROM table_changes('clientes', 2);          -- desde la versión 2
SELECT * FROM table_changes('clientes', 2, 5);       -- versiones 2 a 5
SELECT * FROM table_changes('clientes', '2026-06-01 00:00:00');   -- desde una fecha
```

```python
spark.read.option("readChangeFeed", "true").option("startingVersion", 2).table("clientes")
```

Hagamos cambios en clientes: una mudanza, una corrección de correo con `MERGE` y una baja.
""")
nb.code('''
spark.sql(f"UPDATE {CLIENTES} SET ciudad = 'Lima' WHERE id_cliente = 2")                       # versión 2
spark.createDataFrame([(3, "cliente3@nuevo.com"), (11, "cliente11@correo.com")], "id_cliente INT, email STRING") \\
     .createOrReplaceTempView("cambios_email")
spark.sql(f"""MERGE INTO {CLIENTES} t USING cambios_email s ON t.id_cliente = s.id_cliente
              WHEN MATCHED THEN UPDATE SET email = s.email
              WHEN NOT MATCHED THEN INSERT (id_cliente, nombre, email, ciudad)
                                    VALUES (s.id_cliente, 'Cliente 11', s.email, 'Cali')""")   # versión 3
spark.sql(f"DELETE FROM {CLIENTES} WHERE id_cliente = 4")                                     # versión 4
cambios = spark.read.option("readChangeFeed", "true").option("startingVersion", 2).table(CLIENTES)
cambios.select("id_cliente", "ciudad", "email", "_change_type", "_commit_version") \\
       .orderBy("_commit_version", "id_cliente", "_change_type").show(truncate=False)
''')
nb.md("""
* La versión 2 (`UPDATE`) generó la imagen anterior y la posterior del cliente 2.
* La versión 3 (`MERGE`) generó un `update_pre/postimage` para el 3 y un `insert` para el 11.
* La versión 4 (`DELETE`) generó un `delete` con los valores que tenía el cliente 4.

Para propagar cambios casi nunca hace falta la `update_preimage`: se filtra.
""")
casos(nb, N, "cdf")

# 4
nb.md(f"""
## 4. Leer el CDF en streaming y propagar cambios

Con `readStream` el CDF se lee **incrementalmente**: el checkpoint recuerda la última versión procesada{sup(2)}.
Para propagar a oro, en cada micro-lote:

1. Quitar las `update_preimage`.
2. Quedarse con el **último cambio por clave** (mayor `_commit_version`; un lote puede abarcar varias versiones).
3. `MERGE`: borrar si el último cambio es `delete`; si no, actualizar o insertar.

Ejemplo: una tabla oro `clientes_por_ciudad` con el **nombre y la ciudad actuales** de cada cliente (una dimensión
de consumo).
""" + refs([(2, "Read changes in streaming", DBX + "delta/delta-change-data-feed#read-changes-in-streaming-queries")]))
nb.code('''
ORO = tabla("b05_oro_clientes")
spark.sql(f"DROP TABLE IF EXISTS {ORO}")
spark.sql(f"CREATE TABLE {ORO} (id_cliente INT, nombre STRING, ciudad STRING, version_origen BIGINT)")


def propagar(df, id_lote):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("_commit_version"))
    (df.filter("_change_type <> 'update_preimage'")
       .withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
       .createOrReplaceTempView("cambios_b05"))
    df.sparkSession.sql(f"""
        MERGE INTO {ORO} t USING cambios_b05 s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s._change_type = 'delete' THEN DELETE
        WHEN MATCHED THEN UPDATE SET nombre = s.nombre, ciudad = s.ciudad, version_origen = s._commit_version
        WHEN NOT MATCHED AND s._change_type <> 'delete' THEN
          INSERT (id_cliente, nombre, ciudad, version_origen) VALUES (s.id_cliente, s.nombre, s.ciudad, s._commit_version)""")


def correr_propagacion():
    q = (spark.readStream.option("readChangeFeed", "true").option("startingVersion", 0).table(CLIENTES)
         .writeStream.foreachBatch(propagar).option("checkpointLocation", f"{RUTA_CHK}/oro")
         .trigger(availableNow=True).start())
    q.awaitTermination()


correr_propagacion()
print("Clientes en oro:", spark.table(ORO).count())
spark.sql(f"UPDATE {CLIENTES} SET ciudad = 'Quito' WHERE id_cliente IN (5, 6)")
correr_propagacion()
spark.table(ORO).filter("id_cliente IN (2, 4, 5, 6, 11)").orderBy("id_cliente").show()
''')
nb.md("""
La segunda ejecución solo leyó la versión nueva (dos filas `update_postimage`) y actualizó dos clientes. Sin CDF
habría que comparar la tabla entera o reconstruir el oro completo.

> 💡 `startingVersion` solo cuenta la **primera** vez (después manda el checkpoint), igual que `startingOffsets` en
> Kafka.
""")

# 5
nb.md(f"""
## 5. Streaming desde tablas que cambian: `skipChangeCommits`

Una fuente de streaming Delta **normal** (sin CDF) espera tablas de **solo inserción**. Si la tabla origen recibe un
`UPDATE`, `DELETE` o `MERGE`, el stream falla al llegar a esa versión{sup(3)}. Opciones:

| Opción | Qué hace | Cuándo |
|---|---|---|
| `skipChangeCommits = true` | Ignora **completas** las versiones que modifican o borran filas | Solo te interesan las inserciones (p. ej. borrados de cumplimiento en bronce) |
| `readChangeFeed = true` | Lee los cambios fila a fila | Hay que propagar actualizaciones y borrados |
| Reiniciar con checkpoint nuevo | Relee la tabla actual | Reconstrucción completa |

(`ignoreDeletes` e `ignoreChanges` son las opciones antiguas; Databricks recomienda `skipChangeCommits`.)
""" + refs([(3, "Delta table streaming reads: ignore updates and deletes", DBX + "structured-streaming/delta-lake#ignore-updates-and-deletes")]))
nb.code('''
COPIA = tabla("b05_pedidos_copia")
spark.sql(f"DROP TABLE IF EXISTS {COPIA}")


def copiar(opciones):
    lector = spark.readStream
    for k, v in opciones.items():
        lector = lector.option(k, v)
    q = (lector.table(PEDIDOS).writeStream.option("checkpointLocation", f"{RUTA_CHK}/copia")
         .trigger(availableNow=True).toTable(COPIA))
    q.awaitTermination()


copiar({})
spark.sql(f"DELETE FROM {PEDIDOS} WHERE id_pedido = 1")
spark.range(41, 43).selectExpr("CAST(id AS INT) AS id_pedido", "1 AS id_cliente", "CAST(10.0 AS DOUBLE) AS monto",
                               "DATE'2026-06-10' AS fecha").write.mode("append").saveAsTable(PEDIDOS)
try:
    copiar({})
except Exception as e:
    print("❌ Sin opciones:", error_corto(e))
copiar({"skipChangeCommits": "true"})
print("Filas en la copia:", spark.table(COPIA).count(), "(el pedido 1 sigue: el DELETE se ignoró; llegaron 41 y 42)")
''')
casos(nb, N, "skip")

# 6
nb.md(f"""
## 6. Solicitudes de borrado en cascada

El **derecho al olvido** (GDPR, leyes de protección de datos de cada país) obliga a borrar los datos de una persona
de **todas** las tablas, dentro de un plazo{sup(4)}. Un diseño habitual:

1. Una tabla de **solicitudes** (`id_cliente`, fecha de solicitud, estado).
2. Un job que borra en la tabla "maestra" (plata de clientes) y en las tablas que tienen datos de esa persona.
3. **CDF** de la maestra para propagar el `delete` a las capas siguientes (oro, tablas derivadas) sin buscar a mano.
4. Purga física (sección 7) para que el dato desaparezca también del almacenamiento.
5. Registro de qué se borró y cuándo (sin guardar los datos borrados).
""" + refs([(4, "GDPR and CCPA compliance with Delta Lake", DBX + "security/privacy/gdpr-delta")]))
nb.code('''
SOLICITUDES = tabla("b05_solicitudes_borrado")
spark.createDataFrame([(7, "2026-06-15"), (9, "2026-06-15")], "id_cliente INT, fecha_solicitud STRING") \\
     .write.mode("overwrite").saveAsTable(SOLICITUDES)
for t in (CLIENTES, PEDIDOS):
    # En Databricks también vale DELETE FROM t WHERE id_cliente IN (SELECT ...); MERGE funciona en todas partes
    spark.sql(f"""MERGE INTO {t} USING (SELECT DISTINCT id_cliente FROM {SOLICITUDES}) s
                  ON {t}.id_cliente = s.id_cliente WHEN MATCHED THEN DELETE""")
correr_propagacion()                      # el CDF lleva los 'delete' hasta oro
print("¿Quedan clientes 7 y 9 en plata, pedidos u oro?",
      [spark.table(t).filter("id_cliente IN (7, 9)").count() for t in (CLIENTES, PEDIDOS, ORO)])
print("Pero siguen en versiones anteriores (time travel):",
      spark.read.option("versionAsOf", 1).table(CLIENTES).filter("id_cliente IN (7, 9)").count())
''')
nb.md("""
El último resultado es el punto clave: **`DELETE` no borra los archivos**. Los datos siguen accesibles con *time
travel* (y en el CDF) hasta que se purguen.
""")

# 7
nb.md(f"""
## 7. Purga física: borrar de verdad

| Paso | Qué hace |
|---|---|
| `DELETE` | Crea una versión nueva sin esas filas. Con **deletion vectors**, ni siquiera reescribe archivos: marca las filas como borradas |
| `REORG TABLE t APPLY (PURGE)` | Reescribe los archivos con filas marcadas por *deletion vectors*, para que ya no contengan los datos |
| `VACUUM t [RETAIN n HOURS]` | Borra del almacenamiento los archivos que ya no usa ninguna versión dentro de la retención (incluidos los del CDF) |

Retenciones que intervienen{sup(5)}:

| Propiedad | Por defecto | Controla |
|---|---|---|
| `delta.deletedFileRetentionDuration` | 7 días | Antigüedad mínima de un archivo para que `VACUUM` lo borre |
| `delta.logRetentionDuration` | 30 días | Cuánto historial del log se conserva (*time travel*) |

Para cumplir un plazo de borrado de, por ejemplo, 30 días: `DELETE` → `REORG ... PURGE` (si hay deletion vectors) →
`VACUUM` con una retención menor que el plazo. `VACUUM ... RETAIN 0 HOURS` exige desactivar una comprobación de
seguridad y rompe lecturas en curso y el *time travel*: no se usa en producción.
""" + refs([(5, "Remove unused data files with vacuum", DBX + "delta/vacuum"),
            (6, "REORG TABLE", DBX + "sql/language-manual/delta-reorg-table")]))
nb.code('''
# Usamos una copia para no perder el historial de CLIENTES, que los ejercicios necesitan
DEMO = tabla("b05_demo_purga")
spark.sql(f"DROP TABLE IF EXISTS {DEMO}")
spark.sql(f"CREATE TABLE {DEMO} AS SELECT * FROM {CLIENTES}")                       # versión 0
spark.sql(f"DELETE FROM {DEMO} WHERE id_cliente = 1")                               # versión 1
if EN_DATABRICKS:
    spark.sql(f"REORG TABLE {DEMO} APPLY (PURGE)")
    spark.sql(f"VACUUM {DEMO}")     # retención por defecto (7 días): todavía no borra nada
    print("REORG ... APPLY (PURGE) y VACUUM ejecutados; los archivos recientes se conservan 7 días.")
else:
    # En local simulamos el efecto con retención 0 (¡nunca en producción!)
    spark.conf.set("spark.databricks.delta.retentionDurationCheck.enabled", "false")
    spark.sql(f"VACUUM {DEMO} RETAIN 0 HOURS")
try:
    n = spark.read.option("versionAsOf", 0).table(DEMO).filter("id_cliente = 1").count()
    print("La versión 0 todavía se puede leer; el cliente 1 sigue ahí:", n)
except Exception as e:
    print("❌ Time travel a la versión 0 tras VACUUM:", error_corto(e))
''')
casos(nb, N, "purga")

# 8
nb.md("""
## 8. Diseñar la retención

| Regla | Diseño típico |
|---|---|
| "Borrar los pedidos de más de 5 años" | Job diario `DELETE WHERE fecha < add_months(current_date(), -60)` + `VACUUM`; con liquid clustering por fecha, el `DELETE` toca pocos archivos |
| "Borrar a un cliente en 30 días" | Tabla de solicitudes + borrado en cascada + CDF + `REORG PURGE` + `VACUUM` semanal |
| "Conservar 7 días de *time travel* para recuperar errores" | `deletedFileRetentionDuration = 7 days` y `VACUUM` diario |
| "Anonimizar en lugar de borrar (estadísticas)" | `UPDATE` que reemplaza los datos personales por valores seudónimos (Bloque 23), y purga |

Ten en cuenta que **cada copia cuenta**: clones, tablas derivadas, exportaciones y *shares* también deben limpiarse.
""")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* CDF en las tablas de plata que alimentan capas incrementales.
* Propagar con `foreachBatch` + `MERGE`, filtrando `update_preimage` y quedándose con el último cambio por clave.
* Tabla de solicitudes de borrado + CDF + purga física programada.
* Retenciones explícitas y documentadas.

**❌ Malas prácticas**

* Creer que `DELETE` cumple el derecho al olvido (los datos siguen en versiones antiguas).
* `VACUUM RETAIN 0 HOURS` en producción.
* Activar CDF "por si acaso" en tablas de solo inserción (costo sin beneficio: basta el streaming normal).
* `ignoreChanges` en código nuevo.

**🎯 Tips para el examen**

* `_change_type`: `insert`, `update_preimage`, `update_postimage`, `delete`.
* CDF registra desde la activación; `table_changes('t', inicio[, fin])` o `readChangeFeed`.
* Stream normal desde una tabla con `UPDATE`/`DELETE` ⇒ falla; `skipChangeCommits` las ignora; CDF las procesa.
* Borrado real = `DELETE` + (`REORG ... APPLY (PURGE)` si hay deletion vectors) + `VACUUM` tras la retención.
* `VACUUM` por defecto conserva 7 días; el log, 30.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Cambios por tipo", """
¿Cuántas filas de cada `_change_type` hay en el CDF de clientes desde la versión 1?
""", """
`table_changes` (o `readChangeFeed`) y un `groupBy`. La versión 1 aporta 10 `insert`; después vienen las
actualizaciones, el `MERGE`, las bajas y las solicitudes de borrado.
""", '''
(spark.read.option("readChangeFeed", "true").option("startingVersion", 1).table(CLIENTES)
 .groupBy("_change_type").count().orderBy("_change_type").show())
''')
resuelto(nb, "🟡", 2, "Rango de versiones", """
Lee solo los cambios de las versiones 2 y 3 de clientes, sin `update_preimage`. ¿Qué clientes cambiaron?
""", """
`startingVersion` y `endingVersion` (ambos inclusive). Cambiaron el 2 (ciudad), el 3 (correo) y se insertó el 11.
""", '''
(spark.read.option("readChangeFeed", "true").option("startingVersion", 2).option("endingVersion", 3).table(CLIENTES)
 .filter("_change_type <> 'update_preimage'").select("id_cliente", "_change_type", "_commit_version")
 .orderBy("id_cliente").show())
''')
resuelto(nb, "🔴", 3, "Totales por cliente que se corrigen solos", """
Crea una tabla oro con el **monto total por cliente** y mantenla con el CDF de pedidos: un pedido borrado debe restar
y uno nuevo sumar. Recalcula solo los clientes afectados en cada micro-lote.
""", """
Con CDF sabemos **qué clientes** cambiaron, no hace falta saber cuánto: en cada lote se toman los `id_cliente`
afectados, se recalcula su total desde la tabla de pedidos actual y se aplica un `MERGE` (y se borran los que se
quedaron sin pedidos). Es el patrón "recalcular las claves afectadas", robusto y simple.
""", '''
TOTALES = tabla("b05_oro_totales")
spark.sql(f"DROP TABLE IF EXISTS {TOTALES}")
spark.sql(f"CREATE TABLE {TOTALES} (id_cliente INT, total DOUBLE)")


def recalcular(df, id_lote):
    s = df.sparkSession
    afectados = df.select("id_cliente").distinct()
    nuevos = (s.table(PEDIDOS).join(afectados, "id_cliente").groupBy("id_cliente").agg(F.sum("monto").alias("total")))
    afectados.join(nuevos, "id_cliente", "left").createOrReplaceTempView("totales_b05")
    s.sql(f"""MERGE INTO {TOTALES} t USING totales_b05 s ON t.id_cliente = s.id_cliente
              WHEN MATCHED AND s.total IS NULL THEN DELETE
              WHEN MATCHED THEN UPDATE SET total = s.total
              WHEN NOT MATCHED AND s.total IS NOT NULL THEN INSERT (id_cliente, total) VALUES (s.id_cliente, s.total)""")


q = (spark.readStream.option("readChangeFeed", "true").option("startingVersion", 0).table(PEDIDOS)
     .writeStream.foreachBatch(recalcular).option("checkpointLocation", f"{RUTA_CHK}/totales")
     .trigger(availableNow=True).start())
q.awaitTermination()
comparacion = spark.table(PEDIDOS).groupBy("id_cliente").agg(F.sum("monto").alias("total"))
print("¿Coincide con el cálculo completo?", sorted(spark.table(TOTALES).collect()) == sorted(comparacion.collect()))
''')
resuelto(nb, "🟣", 4, "Auditoría del borrado", """
Comprueba, para cada tabla (`CLIENTES`, `PEDIDOS`, `ORO`), si los clientes 7 y 9 aparecen en la **versión actual** y en
el **CDF** (cualquier versión). ¿Qué significa para el cumplimiento?
""", """
En la versión actual ya no están, pero el CDF conserva los `insert` originales y los `delete` (con los datos de
la fila). El CDF también es "dato personal": por eso la purga incluye `VACUUM`, que borra los archivos de
`_change_data` cuando superan la retención.
""", '''
for t in (CLIENTES, PEDIDOS):
    actual = spark.table(t).filter("id_cliente IN (7, 9)").count()
    en_cdf = (spark.read.option("readChangeFeed", "true").option("startingVersion", 1).table(t)
              .filter("id_cliente IN (7, 9)").count())
    print(t.split(".")[-1], "→ actual:", actual, "| filas en el CDF:", en_cdf)
''')

nb.md("Limpieza:")
nb.code('''
for t in (CLIENTES, PEDIDOS, ORO, COPIA, SOLICITUDES, DEMO, tabla("b05_oro_totales")):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "CDF: `delta.enableChangeDataFeed`; `_change_type`, `_commit_version`, `_commit_timestamp`; registra desde la activación.",
    "Leer: `table_changes()` o `readChangeFeed` en lotes y streaming (`startingVersion` solo la primera vez).",
    "Propagar: quitar `update_preimage`, último cambio por clave, `MERGE` con `DELETE`/`UPDATE`/`INSERT`.",
    "Streaming desde tablas con cambios: `skipChangeCommits` (ignorar) o CDF (procesar).",
    "Borrado real: `DELETE` + `REORG ... APPLY (PURGE)` + `VACUUM` tras la retención; el CDF también se purga.",
])
nb.guardar(notebook_teoria(N))
