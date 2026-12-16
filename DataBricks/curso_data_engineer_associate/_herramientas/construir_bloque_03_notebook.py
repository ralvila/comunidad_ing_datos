"""Construye el notebook de teoría del Bloque 3 · Delta Lake a fondo."""
from pathlib import Path

from codigo_bloques import PREP_B03
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_delta_lake" / "B03_teoria_delta_lake.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 3 · Delta Lake a fondo

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Inicial-intermedio (requiere el Bloque 1)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Explicar cómo funciona una tabla **Delta**: archivos Parquet + **registro de transacciones** (`_delta_log`).
2. Crear tablas Delta y modificarlas con `INSERT`, `UPDATE`, `DELETE` y **`MERGE`** (*upsert*).
3. Consultar el **historial**, viajar en el tiempo (**time travel**) y deshacer errores con **`RESTORE`**.
4. Entender el **esquema obligatorio** (*schema enforcement*), la **evolución del esquema** y las **restricciones**
   (`NOT NULL`, `CHECK`).
5. Mantener las tablas: problema de los archivos pequeños, **`OPTIMIZE`**, **Z-order**, **liquid clustering**,
   **`VACUUM`**, *deletion vectors* y **optimización predictiva**.
6. Copiar tablas con **`CLONE`** (*deep* y *shallow*).

## 🧭 Relación con el examen

* Sección **1 · Databricks Intelligence Platform (6 %)**: Delta Lake como componente central.
* Sección **2 · Data Ingestion and Loading (21 %)**: escritura incremental en tablas, evolución del esquema.
* Sección **3 · Data Transformation and Modeling (22 %)**: escribir tablas plata y oro, `MERGE`, deduplicación.
* Sección **6 · Troubleshooting, Monitoring and Optimization (10 %)**: objetivo 6.4, *Liquid Clustering y
  optimización predictiva*.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es una tabla Delta? El registro de transacciones
3. Crear tablas Delta
4. Modificar datos: `INSERT`, `UPDATE`, `DELETE` y `MERGE`
5. Historial, *time travel* y `RESTORE`
6. Esquema: obligatorio, evolución y restricciones
7. Distribución de archivos: `OPTIMIZE`, Z-order y liquid clustering
8. `VACUUM`, *deletion vectors* y optimización predictiva
9. `CLONE`: copias profundas y superficiales
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La siguiente celda prepara un DataFrame `pedidos` con **una fila por pedido** (sin duplicados, canal en minúsculas y
el `total` del pedido) y dos utilidades: `con_reintentos` (para serverless) e `historial`.
""")
nb.code(PREP_B03)
nb.code("display(pedidos.limit(5))")

# 2
nb.md(f"""
## 2. ¿Qué es una tabla Delta? El registro de transacciones

**Delta Lake**{sup(1)} es un formato de tabla **abierto** (proyecto de la Linux Foundation). Una tabla Delta es una
carpeta con:

* **archivos de datos Parquet** (columnar y comprimido), y
* una subcarpeta **`_delta_log/`** con el **registro de transacciones**: un archivo JSON por cada *commit*
  (`00000000000000000000.json`, `...001.json`, ...) y, cada cierto número de *commits*, un **checkpoint** en
  Parquet que resume el estado para no leer todos los JSON.

Cada *commit* dice qué archivos se **añaden** (`add`) y cuáles se **quitan** (`remove`). La **versión** actual de la
tabla es el resultado de aplicar todos los *commits* en orden. Esto aporta:

| Propiedad | Cómo la logra el log |
|---|---|
| **Atomicidad** | Un *commit* se escribe entero o no se escribe: los lectores nunca ven escrituras a medias |
| **Aislamiento** | Control de concurrencia **optimista**: si dos escritores chocan, uno reintenta o falla |
| **Durabilidad** | Todo queda en almacenamiento de objetos |
| **Historial y *time travel*** | Las versiones anteriores siguen descritas en el log |
| **Metadatos escalables** | El log y las estadísticas por archivo (mín./máx. por columna) permiten saltarse archivos (*data skipping*) |

Escribamos una tabla Delta **por ruta** en el volumen del curso para poder ver sus archivos:
""" + refs([(1, "What is Delta Lake?", DBX + "delta/"),
            (2, "Delta Lake transaction log protocol", "https://github.com/delta-io/delta/blob/master/PROTOCOL.md")]))
nb.code('''
ruta_delta = f"{RUTA_SALIDA}/pedidos_delta"
pedidos.filter("fecha_hora < '2025-01-03'").write.format("delta").mode("overwrite").save(ruta_delta)
pedidos.filter("fecha_hora >= '2025-01-03' AND fecha_hora < '2025-01-04'").write.format("delta").mode("append").save(ruta_delta)

print("Contenido de la carpeta de la tabla:")
for nombre in sorted(os.listdir(ruta_delta)):
    if not nombre.startswith("."):
        print("  ", nombre)
print("\\nRegistro de transacciones (_delta_log):")
for nombre in sorted(os.listdir(f"{ruta_delta}/_delta_log")):
    if not nombre.startswith("."):          # los .crc ocultos son sumas de verificación locales
        print("  ", nombre)
''')
nb.md("Abramos el JSON del **segundo** *commit* (versión 1, el `append`): cada línea es una acción.")
nb.code('''
import json as _json

with open(f"{ruta_delta}/_delta_log/00000000000000000001.json", encoding="utf-8") as f:
    for linea in f:
        accion = _json.loads(linea)
        tipo = next(iter(accion))
        detalle = accion[tipo]
        if tipo == "add":
            print(f"add        → {detalle['path'][:50]}... ({detalle['size']} bytes)")
        elif tipo == "commitInfo":
            print(f"commitInfo → operación: {detalle.get('operation')} | modo: {detalle.get('operationParameters', {}).get('mode')}")
        else:
            print(f"{tipo:10} → {str(detalle)[:80]}")
''')
nb.md("""
> 💡 **Idea clave para el examen:** borrar o actualizar filas **no** modifica los archivos Parquet existentes (son
> inmutables). Delta escribe archivos nuevos y marca los viejos como `remove` en el log. Los archivos viejos siguen ahí
> hasta que `VACUUM` los borra; por eso existe el *time travel*.

En Databricks casi siempre trabajarás con **tablas gestionadas de Unity Catalog** (no por ruta). Delta es el formato
**por defecto**: `saveAsTable` y `CREATE TABLE` crean tablas Delta aunque no lo digas.
""")

# 3
nb.md(f"""
## 3. Crear tablas Delta

| Forma | Ejemplo | Comentario |
|---|---|---|
| **CTAS** | `CREATE OR REPLACE TABLE t AS SELECT ...` | Esquema inferido de la consulta |
| **Definición explícita** | `CREATE TABLE t (id INT NOT NULL, nombre STRING) ...` | Controlas tipos, comentarios, restricciones |
| **PySpark** | `df.write.saveAsTable("t")` | Modos: `append`, `overwrite`, `error` (por defecto), `ignore` |
| **Desde archivos** | `CREATE TABLE t AS SELECT * FROM read_files('/Volumes/...')` | Bloque 5 |

`CREATE OR REPLACE TABLE` reemplaza el contenido **conservando el historial** (es una nueva versión), a diferencia de
`DROP TABLE` + `CREATE TABLE`, que lo pierde{sup(3)}.
""" + refs([(3, "CREATE TABLE [USING]", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-using")]))
nb.code('''
T = tabla("b03_pedidos")
pedidos.createOrReplaceTempView("v_pedidos")

spark.sql(f"""
    CREATE OR REPLACE TABLE {T}
    COMMENT 'Pedidos de TiendaDatos (una fila por pedido) - Bloque 3'
    AS SELECT * FROM v_pedidos WHERE fecha_hora < '2025-01-08'
""")
print("Filas:", spark.table(T).count())
detalle = spark.sql(f"DESCRIBE DETAIL {T}").first()
print("Formato:", detalle["format"], "| archivos:", detalle["numFiles"], "| tamaño:", detalle["sizeInBytes"], "bytes")
''')
nb.md("""
`DESCRIBE DETAIL` devuelve los metadatos de la tabla (formato, ubicación, número de archivos, tamaño, columnas de
partición o *clustering*, propiedades). `DESCRIBE EXTENDED` añade el esquema y si la tabla es `MANAGED` o `EXTERNAL`.
""")
nb.code('''
(spark.sql(f"DESCRIBE EXTENDED {T}")
      .filter(F.col("col_name").isin("Type", "Provider", "Comment", "Owner", "Table Properties"))
      .show(truncate=60))
''')

# 4
nb.md(f"""
## 4. Modificar datos: `INSERT`, `UPDATE`, `DELETE` y `MERGE`

| Sentencia | Qué hace |
|---|---|
| `INSERT INTO t SELECT ...` / `mode("append")` | Añade filas |
| `INSERT OVERWRITE t SELECT ...` / `mode("overwrite")` | Reemplaza **todo** el contenido (o una parte con `replaceWhere`) |
| `UPDATE t SET col = ... WHERE ...` | Modifica filas |
| `DELETE FROM t WHERE ...` | Borra filas |
| `MERGE INTO t USING s ON ...` | *Upsert*: actualiza, inserta y borra en **una sola transacción**{sup(4)} |
""" + refs([(4, "Upsert into a Delta Lake table using merge", DBX + "delta/merge")]))
nb.code('''
# INSERT: añadimos el día 8
con_reintentos(f"INSERT INTO {T} SELECT * FROM v_pedidos WHERE CAST(fecha_hora AS DATE) = '2025-01-08'")
# UPDATE: los pedidos en efectivo no tienen descuento
con_reintentos(f"UPDATE {T} SET descuento = 0 WHERE metodo_pago = 'efectivo'")
# DELETE: quitamos los pedidos cancelados
con_reintentos(f"DELETE FROM {T} WHERE estado = 'cancelado'")
print("Filas:", spark.table(T).count(), "| cancelados que quedan:", spark.table(T).filter("estado = 'cancelado'").count())
''')
nb.md("""
### `MERGE`: la herramienta clave del ingeniero de datos

Llega un lote de **cambios**: algunos pedidos existentes cambian de estado (por ejemplo, pasan a `devuelto`) y llegan
pedidos nuevos. Con `INSERT` duplicaríamos; con `MERGE` cada fila del origen se **empareja** con la tabla destino por
la clave:

```sql
MERGE INTO destino AS t
USING cambios AS s
ON t.id_pedido = s.id_pedido
WHEN MATCHED AND s.estado = 'eliminado' THEN DELETE            -- borrar
WHEN MATCHED THEN UPDATE SET t.estado = s.estado               -- actualizar
WHEN NOT MATCHED THEN INSERT *                                 -- insertar nuevos
-- WHEN NOT MATCHED BY SOURCE THEN DELETE                      -- (opcional) borrar lo que ya no viene en el origen
```

* Las cláusulas se evalúan **en orden**; puede haber varias `WHEN MATCHED` con condiciones distintas.
* `UPDATE SET *` e `INSERT *` usan todas las columnas por nombre.
* Si **varias filas del origen** coinciden con la misma fila del destino, `MERGE` falla: deduplica antes el origen.
""")
nb.code('''
cambios = (spark.table(T).filter("estado = 'completado'").orderBy("id_pedido").limit(5)   # 5 que se devuelven
           .withColumn("estado", F.lit("devuelto"))
           .unionByName(pedidos.filter("CAST(fecha_hora AS DATE) = '2025-01-09'")))         # pedidos nuevos
cambios.createOrReplaceTempView("cambios")

antes = spark.table(T).count()
resultado_merge = con_reintentos(f"""
    MERGE INTO {T} AS t
    USING cambios AS s
    ON t.id_pedido = s.id_pedido
    WHEN MATCHED THEN UPDATE SET t.estado = s.estado
    WHEN NOT MATCHED THEN INSERT *
""")
resultado_merge.show()   # filas afectadas, actualizadas, borradas e insertadas
print(f"Filas antes: {antes} | después: {spark.table(T).count()}")
''')
nb.md("""
También existe la API de Python `DeltaTable` (`from delta.tables import DeltaTable`), con
`DeltaTable.forName(spark, T).alias("t").merge(...).whenMatchedUpdate(...).whenNotMatchedInsertAll().execute()`.
En el examen verás sobre todo la sintaxis **SQL**.
""")

# 5
nb.md(f"""
## 5. Historial, *time travel* y `RESTORE`

Cada operación crea una **versión**. `DESCRIBE HISTORY` muestra quién hizo qué y cuándo{sup(5)}:
""" + refs([(5, "Work with Delta Lake table history", DBX + "delta/history")]))
nb.code("display(historial(T))")
nb.md("""
> ⚠️ **En Databricks serverless** pueden aparecer versiones que tú no hiciste, como `OPTIMIZE` (*auto compaction* u
> **optimización predictiva**). Por eso **nunca supongas números de versión fijos**: búscalos en el historial.

**Time travel** permite leer una versión anterior:

| SQL | PySpark |
|---|---|
| `SELECT * FROM t VERSION AS OF 3` | `spark.read.option("versionAsOf", 3).table("t")` |
| `SELECT * FROM t TIMESTAMP AS OF '2026-12-01 10:00'` | `spark.read.option("timestampAsOf", "2026-12-01 10:00").table("t")` |
| `SELECT * FROM t@v3` | — |

Usos: auditoría, reproducir un informe tal como era, comparar versiones y **deshacer errores**.
""")
nb.code('''
v_delete = (spark.sql(f"DESCRIBE HISTORY {T}").filter("operation = 'DELETE'")
            .agg(F.max("version")).first()[0])
antes_delete = spark.sql(f"SELECT * FROM {T} VERSION AS OF {v_delete - 1}")
print(f"El DELETE fue la versión {v_delete}.")
en_delete = spark.sql(f"SELECT * FROM {T} VERSION AS OF {v_delete}")
print("Cancelados justo antes del DELETE:", antes_delete.filter("estado = 'cancelado'").count(),
      "| en la versión del DELETE:", en_delete.filter("estado = 'cancelado'").count())
''')
nb.md("""
`RESTORE TABLE t TO VERSION AS OF n` devuelve la tabla al estado de la versión `n`. **No borra** el historial: crea una
**versión nueva** con ese contenido (así también puedes deshacer el `RESTORE`).
""")
nb.code('''
total_antes = spark.table(T).agg(F.round(F.sum("total"), 2)).first()[0]
con_reintentos(f"UPDATE {T} SET total = 0")                       # 😱 ¡olvidamos el WHERE!
print("Suma de totales tras el error:", spark.table(T).agg(F.sum("total")).first()[0])

v_error = spark.sql(f"DESCRIBE HISTORY {T}").filter("operation = 'UPDATE'").agg(F.max("version")).first()[0]
con_reintentos(f"RESTORE TABLE {T} TO VERSION AS OF {v_error - 1}")
print("Suma antes:", total_antes, "| tras RESTORE:", spark.table(T).agg(F.round(F.sum("total"), 2)).first()[0])
historial(T).select("version", "operation").orderBy(F.desc("version")).show(3)
''')

# 6
nb.md(f"""
## 6. Esquema: obligatorio, evolución y restricciones

### 6.1 Esquema obligatorio (*schema enforcement*)

Delta **rechaza** escrituras cuyo esquema no encaja con el de la tabla (columnas nuevas o tipos incompatibles){sup(6)}.
Así una fuente que cambia no corrompe la tabla en silencio.

### 6.2 Evolución del esquema (*schema evolution*)

| Opción | Efecto |
|---|---|
| `.option("mergeSchema", "true")` en una escritura | Añade las columnas nuevas (las filas antiguas quedan en `NULL`) |
| `.option("overwriteSchema", "true")` con `mode("overwrite")` | Reemplaza el esquema completo (cambiar tipos, quitar columnas) |
| `ALTER TABLE t ADD COLUMNS (c TIPO)` | Añade columnas explícitamente |
| `MERGE WITH SCHEMA EVOLUTION INTO ...` | Evolución del esquema dentro de un `MERGE` |
""" + refs([(6, "Schema enforcement", DBX + "tables/schema-enforcement"),
            (7, "Update Delta Lake table schema", DBX + "delta/update-schema"),
            (8, "Constraints on Databricks", DBX + "tables/constraints")]))
nb.code('''
nuevas = spark.table(T).limit(3).withColumn("cupon", F.lit("NAVIDAD"))
try:
    nuevas.write.mode("append").saveAsTable(T)
except Exception as e:
    print("❌ Rechazado por el esquema:", type(e).__name__, "-", str(e).splitlines()[0][:110])

nuevas.write.mode("append").option("mergeSchema", "true").saveAsTable(T)
print("✅ Con mergeSchema. Últimas columnas:", spark.table(T).columns[-3:])
print("Filas con cupón nulo (las antiguas):", spark.table(T).filter("cupon IS NULL").count())
''')
nb.md("""
### 6.3 Restricciones (*constraints*)

* **`NOT NULL`**: la columna no admite nulos.
* **`CHECK`**: una condición booleana que **toda** fila debe cumplir. Si una escritura la viola, falla **entera**
  (atomicidad).
* Al **añadir** una restricción, Delta comprueba las filas que ya existen: si alguna la incumple, el `ALTER TABLE`
  falla.
* `PRIMARY KEY` y `FOREIGN KEY` existen en Unity Catalog, pero son **informativas**: no se hacen cumplir.
""")
nb.code('''
# 1) Una restricción que los datos actuales NO cumplen: hay pedidos con total negativo (cantidades negativas en origen)
try:
    con_reintentos(f"ALTER TABLE {T} ADD CONSTRAINT total_no_negativo CHECK (total >= 0)")
except Exception as e:
    print("❌ No se puede añadir: hay filas que la incumplen →", str(e).splitlines()[0][:110])
print("Pedidos con total negativo:", spark.table(T).filter("total < 0").count(), "(¡un problema para la capa plata!)")

# 2) Una restricción que sí se cumple; después intentamos violarla
con_reintentos(f"ALTER TABLE {T} ADD CONSTRAINT descuento_valido CHECK (descuento BETWEEN 0 AND 0.5)")
try:
    con_reintentos(f"UPDATE {T} SET descuento = 2 WHERE metodo_pago = 'billetera'")
except Exception as e:
    print("❌ UPDATE rechazado por la restricción CHECK:", type(e).__name__)
print("Restricciones:", spark.sql(f"SHOW TBLPROPERTIES {T}").filter("key LIKE 'delta.constraints%'").collect())
''')

# 7
nb.md(f"""
## 7. Distribución de archivos: `OPTIMIZE`, Z-order y liquid clustering

### 7.1 El problema de los archivos pequeños

Cada escritura (sobre todo en *streaming* o en `INSERT` frecuentes) crea archivos nuevos. Miles de archivos pequeños
hacen lentas las lecturas (abrir cada archivo cuesta). Soluciones:

* **`OPTIMIZE t`**: compacta archivos pequeños en archivos más grandes (objetivo ~1 GB){sup(9)}. Es idempotente.
* **Auto compaction** y **optimized writes**: Databricks compacta o escribe mejor automáticamente (activados por
  defecto en muchas operaciones y en serverless).

### 7.2 *Data skipping*, Z-order y liquid clustering

Delta guarda **estadísticas mín./máx.** por archivo para las primeras 32 columnas. Si los datos están **agrupados**
por la columna del filtro, una consulta `WHERE id_cliente = 7` puede saltarse la mayoría de archivos.

| Técnica | Cómo se usa | Estado |
|---|---|---|
| **Particionado** (`PARTITIONED BY (col)`) | Una carpeta por valor de la columna | Solo para tablas muy grandes y columnas de baja cardinalidad; fácil equivocarse |
| **Z-order** (`OPTIMIZE t ZORDER BY (col)`) | Reordena los datos al optimizar | Técnica anterior; no es incremental |
| **Liquid clustering** (`CLUSTER BY (col)`) | Declaras las columnas de *clustering* en la tabla; `OPTIMIZE` agrupa de forma **incremental** | ✅ **Recomendado** para tablas nuevas{sup(10)} |
| **Liquid automático** (`CLUSTER BY AUTO`) | Databricks elige y cambia las columnas según las consultas (con optimización predictiva) | ✅ Recomendado en Unity Catalog |

Ventajas de liquid clustering: puedes **cambiar** las columnas con `ALTER TABLE t CLUSTER BY (otra)` sin reescribir
la tabla, funciona bien con columnas de alta cardinalidad y evita los problemas del particionado. **No** se combina
con particionado ni con `ZORDER`.
""" + refs([(9, "Optimize data file layout", DBX + "delta/optimize"),
            (10, "Use liquid clustering for tables", DBX + "delta/clustering")]))
nb.code('''
TL = tabla("b03_pedidos_liquid")
spark.sql(f"DROP TABLE IF EXISTS {TL}")
spark.sql(f"""
    CREATE TABLE {TL} CLUSTER BY (id_cliente)
    AS SELECT * FROM v_pedidos WHERE fecha_hora < '2025-01-05'
""")
for dia in ["2025-01-05", "2025-01-06", "2025-01-07"]:      # varias escrituras pequeñas
    spark.sql(f"INSERT INTO {TL} SELECT * FROM v_pedidos WHERE CAST(fecha_hora AS DATE) = '{dia}'")

antes = spark.sql(f"DESCRIBE DETAIL {TL}").select("numFiles", "clusteringColumns").first()
con_reintentos(f"OPTIMIZE {TL}")
despues = spark.sql(f"DESCRIBE DETAIL {TL}").select("numFiles", "clusteringColumns").first()
print("Columnas de clustering:", despues["clusteringColumns"])
print("Archivos antes de OPTIMIZE:", antes["numFiles"], "| después:", despues["numFiles"])
''')
nb.code('''
# Z-order sobre una tabla SIN liquid clustering (la tabla T del bloque)
display(con_reintentos(f"OPTIMIZE {T} ZORDER BY (id_cliente)").select("path", "metrics.numFilesAdded", "metrics.numFilesRemoved"))
''')

# 8
nb.md(f"""
## 8. `VACUUM`, *deletion vectors* y optimización predictiva

### 8.1 `VACUUM`

Los archivos marcados como `remove` siguen en el almacenamiento. **`VACUUM t`** borra los que ya no forman parte de
ninguna versión **dentro del periodo de retención** (por defecto **7 días**){sup(11)}.

* Tras `VACUUM` ya **no** puedes hacer *time travel* a versiones cuyos archivos se borraron.
* `VACUUM t RETAIN 0 HOURS` está **bloqueado** por defecto (protección
  `spark.databricks.delta.retentionDurationCheck.enabled`): podría romper lectores en curso.
* `VACUUM t DRY RUN` lista lo que se borraría, sin borrar.
* El historial (`_delta_log`) se limpia aparte, según `delta.logRetentionDuration` (30 días por defecto).

### 8.2 *Deletion vectors*

Con los **deletion vectors** (activados por defecto en Databricks), `DELETE`, `UPDATE` y `MERGE` no reescriben el
archivo Parquet completo: anotan qué filas están borradas en un pequeño archivo aparte. Las escrituras son mucho más
rápidas; `OPTIMIZE` (o la optimización predictiva) aplica después los cambios físicamente.

### 8.3 Optimización predictiva

Con la **optimización predictiva**{sup(12)} (activada por defecto en cuentas nuevas para tablas **gestionadas** de
Unity Catalog), Databricks decide **cuándo** ejecutar `OPTIMIZE`, `VACUUM` y `ANALYZE` (estadísticas) según el uso de
cada tabla. Ya no hace falta programar esos mantenimientos a mano. Se puede activar o desactivar por cuenta, catálogo
o esquema: `ALTER CATALOG c ENABLE PREDICTIVE OPTIMIZATION`.
""" + refs([(11, "Remove unused data files with vacuum", DBX + "delta/vacuum"),
            (12, "Predictive optimization for Unity Catalog managed tables", DBX + "optimizations/predictive-optimization")]))
nb.code('''
# DRY RUN: qué archivos borraría VACUUM con la retención por defecto (7 días): seguramente ninguno, son recientes
print("Archivos que borraría VACUUM (retención por defecto):", con_reintentos(f"VACUUM {T} DRY RUN").count())
spark.sql(f"SHOW TBLPROPERTIES {T}").filter("key LIKE 'delta.%'").show(truncate=False)
''')

# 9
nb.md(f"""
## 9. `CLONE`: copias profundas y superficiales

| | `DEEP CLONE` | `SHALLOW CLONE` |
|---|---|---|
| Copia los datos | ✅ Sí, todos los archivos | ❌ No, apunta a los archivos de la tabla original |
| Costo y tiempo | Alto (copia completa) | Muy bajo |
| Independencia | Total: es una tabla nueva | Depende de los archivos del origen (un `VACUUM` del origen puede romperla) |
| Uso típico | Copias de seguridad, migraciones, archivar | Pruebas rápidas, experimentos sobre datos de producción |

```sql
CREATE OR REPLACE TABLE pedidos_backup DEEP CLONE pedidos;
CREATE OR REPLACE TABLE pedidos_pruebas SHALLOW CLONE pedidos VERSION AS OF 5;
```

Un *clone* copia también los metadatos (esquema, particionado, propiedades) y es **incremental**: si repites un
`DEEP CLONE` sobre el mismo destino, solo copia lo nuevo{sup(13)}. Los cambios en el clon no afectan al original.
""" + refs([(13, "Clone a table on Databricks", DBX + "delta/clone")]))
nb.code('''
if EN_DATABRICKS:
    TB = tabla("b03_pedidos_backup")
    spark.sql(f"CREATE OR REPLACE TABLE {TB} DEEP CLONE {T}")
    spark.sql(f"DELETE FROM {TB} WHERE canal = 'web'")      # cambiamos el clon...
    print("Original:", spark.table(T).count(), "filas | clon tras borrar 'web':", spark.table(TB).count())
    spark.sql(f"DROP TABLE {TB}")
else:
    print("DEEP CLONE es una función de Databricks; en Delta Lake de código abierto no está disponible.")
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Tablas **gestionadas** de Unity Catalog con optimización predictiva activada.
* **Liquid clustering** (o `CLUSTER BY AUTO`) en tablas nuevas en lugar de particionar.
* `MERGE` para cargas incrementales con actualizaciones; deduplica el origen antes.
* Restricciones `CHECK` y `NOT NULL` para proteger la calidad en plata y oro.
* `CREATE OR REPLACE TABLE` en lugar de `DROP` + `CREATE` (conserva historial y permisos).

### ❌ Malas prácticas

* Particionar por columnas de alta cardinalidad (`id_cliente`): millones de carpetas y archivos minúsculos.
* `VACUUM ... RETAIN 0 HOURS` desactivando la protección.
* Suponer números de versión fijos en el código.
* Usar `overwriteSchema` para "arreglar" un error de esquema sin entender el cambio.

### 💡 Tips para el examen

* Delta = **Parquet + `_delta_log`** (JSON por *commit* + checkpoints Parquet).
* `DESCRIBE HISTORY` (versiones), `DESCRIBE DETAIL` (archivos, tamaño, formato), `DESCRIBE EXTENDED` (tipo de tabla).
* `VERSION AS OF` / `TIMESTAMP AS OF` leen; `RESTORE` vuelve atrás creando una versión nueva.
* `VACUUM`: retención por defecto **7 días**; después ya no hay *time travel* a esas versiones.
* `OPTIMIZE` compacta; `ZORDER BY` agrupa (antiguo); **liquid clustering** = `CLUSTER BY`, incremental y modificable.
* `mergeSchema` añade columnas; `overwriteSchema` reemplaza el esquema; el esquema obligatorio rechaza lo que no encaja.
* `DEEP CLONE` copia datos; `SHALLOW CLONE` solo metadatos (apunta a los archivos del original).
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Contar commits

Cuenta cuántos archivos JSON de *commit* tiene el `_delta_log` de la tabla por ruta `ruta_delta` (sección 2) y
compáralo con el número de versiones de `DESCRIBE HISTORY delta.\\`ruta\\``.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Cada versión es un archivo JSON numerado. Una tabla por ruta se consulta en SQL con `delta.` y la ruta entre comillas
invertidas. Los dos números coinciden.
</details>""")
nb.code('''
commits = [n for n in os.listdir(f"{ruta_delta}/_delta_log") if n.endswith(".json")]
versiones = spark.sql(f"DESCRIBE HISTORY delta.`{ruta_delta}`").count()
print("Archivos JSON de commit:", len(commits), "| versiones en el historial:", versiones)
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · ¿Qué cambió entre dos versiones?

Usando *time travel*, calcula cuántos pedidos cambiaron de estado entre la versión anterior al `MERGE` y la versión
del `MERGE` en la tabla `T`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Buscamos la versión del `MERGE` en el historial y unimos (*join*) las dos versiones por `id_pedido`, quedándonos con
las filas donde el estado es distinto. Este patrón sirve para auditar cambios.
</details>""")
nb.code('''
v_merge = spark.sql(f"DESCRIBE HISTORY {T}").filter("operation = 'MERGE'").agg(F.max("version")).first()[0]
a = spark.sql(f"SELECT id_pedido, estado AS antes FROM {T} VERSION AS OF {v_merge - 1}")
b = spark.sql(f"SELECT id_pedido, estado AS despues FROM {T} VERSION AS OF {v_merge}")
cambiados = a.join(b, "id_pedido").filter("antes <> despues")
print("Pedidos que cambiaron de estado en el MERGE:", cambiados.count())
cambiados.show()
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · `MERGE` con borrado

Crea una tabla `b03_clientes` con `id_cliente`, `nombre` y `email` de `clientes.csv` (sin duplicados). Aplica el
primer lote de CDC (`clientes_cdc_001.csv`) con un `MERGE` que borre los `DELETE`, actualice el email en los
`UPDATE` e inserte los `INSERT`. Si un cliente aparece varias veces en el lote, quédate con el de mayor `secuencia`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`MERGE` falla si varias filas del origen coinciden con la misma fila destino, así que primero deduplicamos el lote
con una ventana por `id_cliente` ordenada por `secuencia` descendente. Después, tres cláusulas en orden: borrar,
actualizar, insertar. En el Bloque 14 verás `AUTO CDC`, que hace esto de forma declarativa.
</details>""")
nb.code('''
from pyspark.sql.window import Window

TC = tabla("b03_clientes")
(spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
      .select(F.col("id_cliente").cast("int"), "nombre", "email").dropDuplicates(["id_cliente"])
      .write.mode("overwrite").saveAsTable(TC))

lote = (spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes_cdc/clientes_cdc_001.csv")
        .withColumn("id_cliente", F.col("id_cliente").cast("int"))
        .withColumn("secuencia", F.col("secuencia").cast("int"))
        .withColumn("rn", F.row_number().over(Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))))
        .filter("rn = 1").drop("rn"))
lote.createOrReplaceTempView("lote_cdc")

antes = spark.table(TC).count()
con_reintentos(f"""
    MERGE INTO {TC} AS t USING lote_cdc AS s ON t.id_cliente = s.id_cliente
    WHEN MATCHED AND s.operacion = 'DELETE' THEN DELETE
    WHEN MATCHED AND s.operacion = 'UPDATE' THEN UPDATE SET t.email = s.email, t.nombre = s.nombre
    WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT (id_cliente, nombre, email)
                                                   VALUES (s.id_cliente, s.nombre, s.email)
""").show()
print("Clientes antes:", antes, "| después:", spark.table(TC).count())
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Carga idempotente por día con `replaceWhere`

Crea la tabla `b03_pedidos_dia` con una columna `dia` (DATE) y escribe una función `cargar_dia(fecha)` que sustituya
**solo** los pedidos de ese día. Cárgala para `2025-01-02`, `2025-01-03` y otra vez `2025-01-02`: el total de filas no
debe duplicarse.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`mode("overwrite")` con `replaceWhere` reemplaza **atómicamente** solo las filas que cumplen la condición. Si la tarea
se reintenta, el día se sobrescribe en lugar de duplicarse: la carga es **idempotente**, clave en Jobs con
reintentos.
</details>""")
nb.code('''
TD = tabla("b03_pedidos_dia")
spark.sql(f"DROP TABLE IF EXISTS {TD}")


def cargar_dia(fecha):
    datos = pedidos.withColumn("dia", F.to_date("fecha_hora")).filter(F.col("dia") == F.lit(fecha).cast("date"))
    (datos.write.mode("overwrite").option("replaceWhere", f"dia = DATE'{fecha}'").saveAsTable(TD))
    return spark.table(TD).count()


for f in ["2025-01-02", "2025-01-03", "2025-01-02"]:
    print(f"Tras cargar {f}: {cargar_dia(f)} filas")
''')

nb.md("Limpieza: borramos las tablas y archivos de este bloque.")
nb.code('''
for t in ["b03_pedidos", "b03_pedidos_liquid", "b03_clientes", "b03_pedidos_dia"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y archivos del Bloque 3 eliminados")
''')

nb.md("""
## 12. Resumen

* **Delta** = Parquet + `_delta_log`: ACID, versiones, *time travel*, estadísticas para *data skipping*.
* **DML**: `INSERT`, `INSERT OVERWRITE`/`replaceWhere`, `UPDATE`, `DELETE` y `MERGE` (`WHEN MATCHED`/`NOT MATCHED`/
  `NOT MATCHED BY SOURCE`).
* **Historial**: `DESCRIBE HISTORY`, `VERSION AS OF`, `TIMESTAMP AS OF`, `RESTORE` (nueva versión).
* **Esquema**: obligatorio; `mergeSchema`, `overwriteSchema`, `ALTER TABLE ADD COLUMNS`; restricciones `CHECK` y
  `NOT NULL`.
* **Rendimiento**: `OPTIMIZE`, Z-order, **liquid clustering** (`CLUSTER BY`, `AUTO`), *deletion vectors*.
* **Mantenimiento**: `VACUUM` (7 días), optimización predictiva. **Copias**: `DEEP CLONE` y `SHALLOW CLONE`.

**Siguiente:** `B03_guia_teorica.pdf` → `B03_ejercicios.ipynb` → `B03_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
