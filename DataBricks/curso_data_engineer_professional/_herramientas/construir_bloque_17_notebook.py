"""Construye el notebook de teoría del Bloque 17 · Optimización I: diseño y mantenimiento de tablas."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B17
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 17
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Leer el **registro de transacciones** de Delta: commits, checkpoints y estadísticas.",
    "Elegir entre **particiones**, **ZORDER** y **liquid clustering** según el patrón de acceso.",
    "Compactar archivos pequeños y usar **deletion vectors**.",
    "Aprovechar las **tablas gestionadas** y la **optimización predictiva**.",
    "Conocer las propiedades de tabla que importan (estadísticas, tamaño, UniForm, table features).",
], [
    "Preparación del entorno",
    "El registro de transacciones",
    "Data skipping: estadísticas por archivo",
    "El problema de los archivos pequeños",
    "Particiones",
    "Liquid clustering",
    "Deletion vectors",
    "Tablas gestionadas y optimización predictiva",
    "Propiedades, table features e interoperabilidad",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b17", PREP_B17, """
La preparación escribe 300 000 eventos (500 clientes, 60 días, 3 canales) en **200 archivos pequeños**, como los que
deja un streaming con micro-lotes frecuentes. A partir de ella construimos una tabla particionada por fecha, una con
liquid clustering y una con deletion vectors.

`archivos(t)` cuenta los archivos de la versión actual y `archivos_con(t, condición)` cuenta cuántos archivos
contienen filas que cumplen un filtro: **lo mínimo que una consulta tendría que leer**. Cuantos menos, mejor está
organizada la tabla para ese filtro. Las propiedades `SIN_AUTO` desactivan la compactación automática para ver el
efecto de cada operación.
""")

# 2
nb.md(f"""
## 2. El registro de transacciones

Una tabla Delta es una carpeta de archivos Parquet más un **`_delta_log`**: un commit JSON por versión
(`00000000000000000000.json`, `...001.json`…) con **acciones**{sup(1)}:

| Acción | Qué registra |
|---|---|
| `protocol` | Versión mínima de lector y escritor y **table features** |
| `metaData` | Esquema, columnas de partición o clustering, propiedades |
| `add` / `remove` | Archivo que entra o sale de la tabla, con **estadísticas** (filas, mín, máx, nulos) |
| `commitInfo` | Operación, usuario, métricas |

* Cada cierto número de commits se escribe un **checkpoint** (Parquet) que resume el estado para no leer todos los JSON.
* La versión actual = todos los `add` sin su `remove`. **Time travel** = reconstruir una versión anterior.
* `remove` no borra el archivo: lo hace `VACUUM` cuando pasa la retención (`delta.deletedFileRetentionDuration`).
""" + refs([(1, "What is Delta Lake? (transaction log)", DBX + "delta/")]))
nb.code('''
if not EN_DATABRICKS:
    log = log_local(T["eventos_pequenos"])
    print("Commits:", sorted(r.commit for r in log.select("commit").distinct().collect()))
    print("Archivos añadidos:", log.filter("add IS NOT NULL").count())
    ejemplo = log.filter("add IS NOT NULL").select("add.path", "add.size", "add.stats").first()
    print("\\nUn archivo:", ejemplo.path, "|", ejemplo.size, "bytes")
    print("Estadísticas:", json.dumps(json.loads(ejemplo.stats), indent=1)[:500])
else:
    print("En Unity Catalog no se lee la ruta de una tabla gestionada: usa DESCRIBE HISTORY y DESCRIBE DETAIL.")
spark.sql(f"DESCRIBE HISTORY {T['eventos_pequenos']}").select("version", "operation", "operationMetrics").show(truncate=90)
''')

# 3
nb.md(f"""
## 3. Data skipping: estadísticas por archivo

Con un filtro, Delta compara el valor con el **mínimo y el máximo** de cada archivo y salta los que no pueden
contenerlo{sup(2)}. Solo funciona si los datos parecidos están **juntos**: si cada archivo tiene clientes del 0 al 499,
ningún archivo se puede saltar.

* Se recogen estadísticas de las **primeras 32 columnas** (`delta.dataSkippingNumIndexedCols`) o de las que digas en
  `delta.dataSkippingStatsColumns`. Columnas de texto largas en esas posiciones encarecen la escritura.
""" + refs([(2, "Data skipping for Delta Lake", DBX + "delta/data-skipping")]))
nb.code('''
print("Archivos de la tabla:", archivos(T["eventos_pequenos"]))
print("Archivos con filas del cliente 7:", archivos_con(T["eventos_pequenos"], "id_cliente = 7"))
print("Archivos con filas del 2026-03-15:", archivos_con(T["eventos_pequenos"], "fecha = '2026-03-15'"))
''')
nb.md("Los datos están repartidos al azar: un cliente o un día aparecen en casi todos los archivos. Hay que organizarlos.")

# 4
nb.md(f"""
## 4. El problema de los archivos pequeños

Muchos archivos pequeños significan más metadatos, más aperturas de archivo y peor compresión. Soluciones{sup(3)}:

* `OPTIMIZE tabla`: compacta en archivos grandes (bin-packing), con un tamaño objetivo automático.
* **Optimized writes** (`delta.autoOptimize.optimizeWrite`): reparte mejor antes de escribir.
* **Auto compaction** (`delta.autoOptimize.autoCompact`): compacta tras escribir si quedaron archivos pequeños.
* **Optimización predictiva**: lo hace Databricks solo en tablas gestionadas (sección 8).
""" + refs([(3, "Optimize data file layout", DBX + "delta/optimize")]))
nb.code('''
antes = archivos(T["eventos_pequenos"])
spark.sql(f"OPTIMIZE {T['eventos_pequenos']}")
m = metricas(T["eventos_pequenos"])
print(f"Archivos: {antes} → {archivos(T['eventos_pequenos'])} | eliminados {m['numRemovedFiles']}, añadidos {m['numAddedFiles']}")
print("Historial:", historial(T["eventos_pequenos"]))
''')

# 5
nb.md("""
## 5. Particiones

`PARTITIONED BY (col)` crea una carpeta por valor y el filtro por esa columna **descarta carpetas enteras**. Reglas:

* Solo columnas de **baja cardinalidad** que se usan siempre en los filtros (fecha, país).
* Cada partición debería tener **al menos 1 GB**; tablas de menos de 1 TB normalmente no se particionan.
* No se cambia sin **reescribir** la tabla. No se combina con liquid clustering.
* `ZORDER BY` (dentro de cada partición) agrupa por otras columnas, pero **no es incremental**: cada `OPTIMIZE
  ZORDER` reescribe lo que toca.
""")
nb.code('''
spark.sql(f"""CREATE TABLE {T['eventos_por_fecha']} PARTITIONED BY (fecha) TBLPROPERTIES ({SIN_AUTO})
              AS SELECT * FROM {T['eventos_pequenos']}""")
d = spark.sql(f"DESCRIBE DETAIL {T['eventos_por_fecha']}").first()
print("Particiones:", spark.table(T["eventos_por_fecha"]).select("fecha").distinct().count(),
      "| columnas:", d.partitionColumns, "| archivos:", d.numFiles)
print("Filas por partición:", spark.table(T["eventos_por_fecha"]).count() // 60, "(¡diminutas!)")
print("Archivos con el 2026-03-15:", archivos_con(T["eventos_por_fecha"], "fecha = '2026-03-15'"))
print("Archivos con el cliente 7:", archivos_con(T["eventos_por_fecha"], "id_cliente = 7"))
''')
nb.md("""
Para la fecha la partición funciona, pero para el cliente no ayuda nada, y con 5 000 filas por partición esta tabla está
**sobreparticionada**. Con 60 particiones de unos pocos KB, cada consulta abre decenas de archivos minúsculos.
""")
casos(nb, N, "particionar")

# 6
nb.md(f"""
## 6. Liquid clustering

`CLUSTER BY (col1, col2)` organiza los datos por esas columnas sin carpetas{sup(4)}:

* **Incremental**: `OPTIMIZE` solo reorganiza lo que no está agrupado todavía.
* Se pueden **cambiar las claves** (`ALTER TABLE ... CLUSTER BY (...)`) sin reescribir; los datos nuevos usan las
  nuevas y `OPTIMIZE ... FULL` reagrupa todo.
* Hasta 4 claves; sirve para columnas de alta cardinalidad y para filtros por varias columnas.
* `CLUSTER BY AUTO` (tablas gestionadas con optimización predictiva): Databricks elige las claves según las consultas.
* `CLUSTER BY NONE` lo desactiva. No se combina con particiones ni con `ZORDER`.

> 🎯 Databricks recomienda liquid clustering para **todas las tablas nuevas**, incluidas streaming tables y vistas
> materializadas.
""" + refs([(4, "Use liquid clustering for tables", DBX + "delta/clustering")]))
nb.code('''
spark.sql(f"""CREATE TABLE {T['eventos_lc']} CLUSTER BY (id_cliente, fecha) TBLPROPERTIES ({SIN_AUTO})
              AS SELECT * FROM {T['eventos_pequenos']}""")
spark.sql(f"OPTIMIZE {T['eventos_lc']}")
print("Claves:", spark.sql(f"DESCRIBE DETAIL {T['eventos_lc']}").first().clusteringColumns,
      "| archivos:", archivos(T["eventos_lc"]))
DIA = "fecha = '2026-03-15'"
for t in ("eventos_pequenos", "eventos_por_fecha", "eventos_lc"):
    print(f"{t:18s} cliente 7 → {archivos_con(T[t], 'id_cliente = 7'):3d} archivos | "
          f"2026-03-15 → {archivos_con(T[t], DIA):3d} archivos")
''')
nb.md("""
Con un volumen de datos tan pequeño, `OPTIMIZE` deja muy pocos archivos y las diferencias se ven poco: en tablas de
cientos de GB, el clustering hace que un filtro por cliente lea una fracción mínima de los archivos. Cambiemos las
claves sin reescribir:
""")
nb.code('''
spark.sql(f"ALTER TABLE {T['eventos_lc']} CLUSTER BY (canal)")
print("Claves nuevas:", spark.sql(f"DESCRIBE DETAIL {T['eventos_lc']}").first().clusteringColumns)
print("Historial:", historial(T["eventos_lc"]))
''')
casos(nb, N, "mantenimiento")

# 7
nb.md(f"""
## 7. Deletion vectors

Sin deletion vectors, un `DELETE`, `UPDATE` o `MERGE` que toca una fila **reescribe el archivo entero**. Con ellos
(`delta.enableDeletionVectors = true`, activo por defecto en tablas nuevas de Databricks), se escribe un pequeño
archivo que marca las filas borradas y los lectores las ignoran (*merge-on-read*){sup(5)}:

* Escrituras mucho más rápidas en cambios pequeños y dispersos.
* Los lectores pagan un poco al filtrar las filas marcadas: `OPTIMIZE` o `REORG TABLE ... APPLY (PURGE)` (o la
  optimización predictiva) reescriben los archivos y limpian.
* Requiere lectores que soporten la table feature `deletionVectors`.
""" + refs([(5, "What are deletion vectors?", DBX + "delta/deletion-vectors")]))
nb.code('''
for dv in (False, True):
    spark.sql(f"DROP TABLE IF EXISTS {T['eventos_dv']}")
    spark.sql(f"""CREATE TABLE {T['eventos_dv']} TBLPROPERTIES ('delta.enableDeletionVectors' = '{str(dv).lower()}', {SIN_AUTO})
                  AS SELECT * FROM {T['eventos_lc']}""")
    spark.sql(f"DELETE FROM {T['eventos_dv']} WHERE id_evento % 1000 = 0")
    m = metricas(T["eventos_dv"])
    print(f"DV={dv!s:5s} filas copiadas={m.get('numCopiedRows')}, archivos reescritos={m.get('numAddedFiles')}, "
          f"deletion vectors añadidos={m.get('numDeletionVectorsAdded', '0')}")
''')

# 8
nb.md(f"""
## 8. Tablas gestionadas y optimización predictiva

En una **tabla gestionada** de Unity Catalog, Databricks controla la ubicación y el ciclo de vida de los archivos. Eso
habilita la **optimización predictiva**{sup(6)}:

* Ejecuta `OPTIMIZE` (compactación y clustering), `VACUUM` y `ANALYZE` (estadísticas) **cuando conviene**, en serverless.
* Se activa por cuenta, catálogo o esquema: `ALTER CATALOG c ENABLE PREDICTIVE OPTIMIZATION;` (o `INHERIT`, `DISABLE`).
  Está activada por defecto en las cuentas nuevas.
* Sus operaciones quedan en `system.storage.predictive_optimization_operations_history` (Bloque 16).
* Las tablas **externas** no la tienen: su mantenimiento es tuyo.

Además, las tablas gestionadas pueden ser **Delta o Iceberg** (*managed Iceberg tables*), legibles por motores externos
a través del catálogo REST de Iceberg de Unity Catalog.
""" + refs([(6, "Predictive optimization for Unity Catalog managed tables", DBX + "optimizations/predictive-optimization")]))
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql(f"DESCRIBE TABLE EXTENDED {T['eventos_lc']}").filter("col_name LIKE '%Predictive%'").show(truncate=False)
    except Exception as e:
        print("No disponible:", type(e).__name__)
else:
    print("La optimización predictiva solo existe en Unity Catalog.")
''')

# 9
nb.md("""
## 9. Propiedades, table features e interoperabilidad

| Propiedad | Para qué |
|---|---|
| `delta.dataSkippingNumIndexedCols` / `delta.dataSkippingStatsColumns` | Qué columnas tienen estadísticas |
| `delta.targetFileSize`, `delta.tuneFileSizesForRewrites` | Tamaño de archivo (normalmente automático) |
| `delta.autoOptimize.optimizeWrite` / `autoCompact` | Escritura optimizada y compactación automática |
| `delta.enableDeletionVectors` | Deletion vectors |
| `delta.enableChangeDataFeed` | CDF (Bloque 5) |
| `delta.deletedFileRetentionDuration`, `delta.logRetentionDuration` | Cuánto dura el time travel |
| `delta.universalFormat.enabledFormats = 'iceberg'` | **UniForm**: metadatos Iceberg para lectores externos |

* Las **table features** (deletion vectors, clustering, column mapping, tipos nuevos…) suben el protocolo de la tabla:
  los lectores que no las soportan no pueden leerla. Algunas se pueden quitar con `ALTER TABLE ... DROP FEATURE`.
* Para que Snowflake, Trino o Spark OSS lean la tabla, UniForm o una tabla Iceberg gestionada evitan copiar datos.
""")
nb.code('''
spark.sql(f"SHOW TBLPROPERTIES {T['eventos_dv']}").filter("key LIKE 'delta.%'").show(truncate=False)
''')
casos(nb, N, "propiedades")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Tablas gestionadas con optimización predictiva; liquid clustering en tablas nuevas.
* Particionar solo tablas grandes por columnas de baja cardinalidad con particiones de más de 1 GB.
* Deletion vectors para cambios pequeños; compactar archivos pequeños.
* Columnas filtradas dentro de las que tienen estadísticas.

**❌ Malas prácticas**

* Particionar por columnas de alta cardinalidad o tablas pequeñas.
* `OPTIMIZE ZORDER` nocturno sobre tablas enormes en lugar de clustering incremental.
* Jobs de mantenimiento manuales en tablas con optimización predictiva.
* Activar table features sin revisar los lectores externos.

**🎯 Tips para el examen**

* `_delta_log`: commits JSON + checkpoints Parquet; `add`/`remove` con estadísticas; `VACUUM` borra lo retirado.
* Estadísticas en las primeras 32 columnas.
* Liquid: `CLUSTER BY`, incremental, claves cambiables, `OPTIMIZE FULL`, `CLUSTER BY AUTO`; no con particiones ni ZORDER.
* Deletion vectors: merge-on-read; `REORG ... APPLY (PURGE)`.
* Optimización predictiva: OPTIMIZE + VACUUM + ANALYZE automáticos en tablas **gestionadas**.
* UniForm: `delta.universalFormat.enabledFormats = 'iceberg'`.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Qué hizo cada versión?", """
Muestra, para la tabla con liquid clustering, la versión, la operación y las métricas de archivos de cada commit.
""", """
`DESCRIBE HISTORY` es la vista SQL del `_delta_log`.
""", '''
(spark.sql(f"DESCRIBE HISTORY {T['eventos_lc']}")
 .select("version", "operation", F.col("operationMetrics")["numAddedFiles"].alias("añadidos"),
         F.col("operationMetrics")["numRemovedFiles"].alias("eliminados")).orderBy("version").show())
''')
resuelto(nb, "🟡", 2, "Time travel a antes de compactar", """
Compara el número de archivos de `eventos_pequenos` en la versión 0 y en la actual, y comprueba que las filas son las
mismas.
""", """
`OPTIMIZE` no cambia datos: los `remove` dejan los archivos viejos disponibles para time travel hasta el `VACUUM`.
""", '''
v0 = spark.read.option("versionAsOf", 0).table(T["eventos_pequenos"])
print("Archivos v0:", v0.select("_metadata.file_path").distinct().count(), "| actual:", archivos(T["eventos_pequenos"]))
print("¿Mismas filas?", v0.exceptAll(spark.table(T["eventos_pequenos"])).count() == 0)
''')
resuelto(nb, "🔴", 3, "¿Cuánto mide una partición?", """
Calcula el tamaño medio por partición de `eventos_por_fecha` y decide si tiene sentido particionar por fecha o por mes.
""", """
`DESCRIBE DETAIL` da `sizeInBytes`. Con particiones de unos KB, ni por mes llegaríamos a 1 GB: esta tabla no debería
particionarse.
""", '''
d = spark.sql(f"DESCRIBE DETAIL {T['eventos_por_fecha']}").first()
print(f"Tamaño total: {d.sizeInBytes / 1e6:.1f} MB | por día: {d.sizeInBytes / 60 / 1e3:.1f} KB | "
      f"por mes: {d.sizeInBytes / 2 / 1e6:.1f} MB")
''')
resuelto(nb, "🟣", 4, "Volver a agrupar con las claves nuevas", """
Tras cambiar las claves de `eventos_lc` a `canal`, ejecuta `OPTIMIZE ... FULL` y cuenta en cuántos archivos aparece
el canal `app`.
""", """
`FULL` reagrupa todos los datos con las claves actuales (sin `FULL`, solo los datos nuevos se agrupan por `canal`).
""", '''
try:
    spark.sql(f"OPTIMIZE {T['eventos_lc']} FULL")
except Exception as e:
    print("OPTIMIZE FULL no disponible en esta versión:", type(e).__name__)
    spark.sql(f"OPTIMIZE {T['eventos_lc']}")
print("Archivos con canal = app:", archivos_con(T["eventos_lc"], "canal = 'app'"), "de", archivos(T["eventos_lc"]))
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "El `_delta_log` guarda commits con `add`/`remove` y estadísticas; los checkpoints resumen el estado.",
    "Data skipping usa mín/máx por archivo: solo funciona si los datos parecidos están juntos.",
    "Particiones solo para tablas grandes y baja cardinalidad; liquid clustering para lo demás (incremental, claves cambiables).",
    "Deletion vectors aceleran cambios pequeños; OPTIMIZE y REORG PURGE limpian.",
    "Tablas gestionadas + optimización predictiva = mantenimiento automático.",
])
nb.guardar(notebook_teoria(N))
