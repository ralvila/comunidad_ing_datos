"""Construye el notebook de teoría del Bloque 10 · AUTO CDC: SCD tipo 1 y 2 declarativo."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B10
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 10
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Saber qué resuelve **AUTO CDC** frente al `MERGE` manual del Bloque 4.",
    "Escribir flujos AUTO CDC en **Python** (`dp.create_auto_cdc_flow`) y **SQL** (`AUTO CDC INTO`).",
    "Configurar claves, secuencia, borrados, columnas y **SCD tipo 1 o 2** con `TRACK HISTORY`.",
    "Comprobar cómo trata los **eventos desordenados** y los borrados.",
    "Hacer CDC a partir de **fotos completas** con `create_auto_cdc_from_snapshot_flow`.",
], [
    "Preparación del entorno",
    "¿Por qué AUTO CDC?",
    "La API: Python y SQL",
    "El código del pipeline",
    "Primera actualización",
    "Eventos desordenados",
    "TRACK HISTORY: historia solo de algunas columnas",
    "CDC a partir de fotos (snapshots)",
    "Consumir las tablas de AUTO CDC",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b10", PREP_B10, """
La preparación define el feed CDC de clientes en tres lotes (`LOTES_CDC`) y tres **fotos completas** del catálogo de
productos (`FOTOS`). `llegar_lote(n)` deja el lote CDC *n* y la foto *n*. El lote 2 trae **eventos atrasados**: un
cambio de ciudad del cliente 2 anterior al que ya llegó y un cambio del cliente 4 anterior a su borrado.

Igual que en el Bloque 9: en Databricks, `ejecutar_pipeline()` crea y ejecuta un pipeline real; en local, emula el
resultado de AUTO CDC.
""")

# 2
nb.md(f"""
## 2. ¿Por qué AUTO CDC?

En el Bloque 4 aplicamos CDC con `MERGE` en `foreachBatch`. Funcionaba, pero había que resolver a mano{sup(1)}:

| Problema | MERGE manual | AUTO CDC |
|---|---|---|
| Varios cambios de la misma clave en un lote | `row_number()` / `max_by` | Automático |
| Cambios desordenados | Comparar secuencias en el `MERGE` | `SEQUENCE BY` |
| Un `UPDATE` atrasado después de un `DELETE` | Lápidas (*tombstones*) propias | Lápidas gestionadas |
| SCD tipo 2 | El truco de la clave nula, cerrar y abrir versiones | `STORED AS SCD TYPE 2` |
| Historia solo de algunas columnas | Lógica a medida | `TRACK HISTORY ON` |
| CDC desde fotos completas | Comparar fotos (`EXCEPT`, joins) | `create_auto_cdc_from_snapshot_flow` |

> 🎯 AUTO CDC es el nombre actual de `APPLY CHANGES INTO` / `dlt.apply_changes`. Solo existe **dentro de pipelines
> declarativos**; fuera de ellos, el patrón sigue siendo el `MERGE` del Bloque 4.
""" + refs([(1, "The AUTO CDC APIs", DBX + "ldp/cdc")]))
casos(nb, N, "autocdc")

# 3
nb.md(f"""
## 3. La API: Python y SQL

| Python (`dp.create_auto_cdc_flow`) | SQL (`AUTO CDC INTO`) | Para qué |
|---|---|---|
| `target`, `source` | `INTO destino FROM STREAM(origen)` | Destino (streaming table creada antes) y origen |
| `keys=[...]` | `KEYS (...)` | Clave del registro |
| `sequence_by=F.col(...)` o `F.struct(a, b)` | `SEQUENCE BY col` o `STRUCT(a, b)` | Orden real de los cambios (con desempate) |
| `apply_as_deletes=F.expr(...)` | `APPLY AS DELETE WHEN ...` | Qué evento es un borrado |
| `apply_as_truncates=...` | `APPLY AS TRUNCATE WHEN ...` | Vaciar la tabla (solo SCD 1) |
| `column_list` / `except_column_list` | `COLUMNS ...` / `COLUMNS * EXCEPT (...)` | Columnas que se guardan |
| `ignore_null_updates=True` | `IGNORE NULL UPDATES` | Un `NULL` en el evento no sobrescribe el valor |
| `stored_as_scd_type=1` o `2` | `STORED AS SCD TYPE 1` / `2` | Estado actual o historia |
| `track_history_column_list` / `..._except_column_list` | `TRACK HISTORY ON (...)` / `ON * EXCEPT (...)` | Columnas que generan versiones (SCD 2) |

El mismo flujo SCD 2 en SQL{sup(2)}:

```sql
CREATE OR REFRESH STREAMING TABLE clientes_scd2;
CREATE FLOW flujo_scd2 AS AUTO CDC INTO clientes_scd2
FROM STREAM(clientes_cdc_bronce)
KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia
COLUMNS * EXCEPT (operacion)
STORED AS SCD TYPE 2
TRACK HISTORY ON (ciudad);
```

En SCD 2, Databricks añade **`__START_AT`** y **`__END_AT`** (del tipo de la secuencia): la versión vigente tiene
`__END_AT` nulo.
""" + refs([(2, "AUTO CDC INTO (SQL)", DBX + "ldp/developer/ldp-sql-ref-apply-changes-into")]))

# 4
nb.md("## 4. El código del pipeline")
nb.code("print(CODIGO_PIPELINE)")
nb.md("""
* Bronce es una streaming table normal con Auto Loader: guarda los eventos **tal como llegan** (útil para auditar
  y para reprocesar).
* Las dos tablas de clientes se alimentan del **mismo** bronce con dos flujos AUTO CDC distintos.
* El flujo de productos no lee eventos: recibe **fotos completas** de una función que devuelve
  `(DataFrame, versión)` o `None` cuando no hay foto nueva.
""")

# 5
nb.md("## 5. Primera actualización")
nb.code('''
print("Eventos CDC y productos en la foto:", llegar_lote(1))
ejecutar_pipeline()
print("SCD 1 (estado actual):")
spark.table(T["clientes_scd1"]).orderBy("id_cliente").show()
print("SCD 2 (historia de la ciudad):")
spark.table(T["clientes_scd2"]).orderBy("id_cliente", "__START_AT").show()
''')
nb.md("""
* El cliente 4 se borró (secuencia 12): no está en SCD 1 y en SCD 2 su versión quedó **cerrada** (`__END_AT = 12`).
* El cliente 3 cambió de **nombre** (secuencia 11) pero no de ciudad: en SCD 2 **no** hay versión nueva (solo se
  rastrea la ciudad) y su fila vigente muestra el nombre nuevo.
""")

# 6
nb.md("""
## 6. Eventos desordenados

El lote 2 trae dos eventos **atrasados**:

* Cliente 2 → Cali con secuencia 8 (ya teníamos Lima con secuencia 10).
* Cliente 4 → Quito con secuencia 9 (ya estaba borrado con secuencia 12).
""")
nb.code('''
llegar_lote(2)
ejecutar_pipeline()
spark.table(T["clientes_scd1"]).filter("id_cliente IN (2, 4, 5, 7)").orderBy("id_cliente").show()
spark.table(T["clientes_scd2"]).filter("id_cliente IN (2, 4)").orderBy("id_cliente", "__START_AT").show()
''')
nb.md("""
* **SCD 1**: el cliente 2 sigue en Lima (10 > 8) y el 4 sigue borrado: AUTO CDC guarda una **lápida** del borrado
  para descartar cambios atrasados.
* **SCD 2**: la versión de Cali se **intercala** en la historia del cliente 2 (Medellín → Cali → Lima) y el cliente 4
  gana su versión de Quito antes del borrado. La historia queda como si los eventos hubieran llegado en orden.
""")
casos(nb, N, "secuencia")

# 7
nb.md("""
## 7. TRACK HISTORY: historia solo de algunas columnas

Con `track_history_column_list=["ciudad"]`, un cambio de `nombre` **actualiza** la versión vigente en lugar de crear
otra. Útil para columnas que cambian mucho y no interesan históricamente (última conexión, contadores), que harían
crecer la dimensión sin aportar nada.
""")
nb.code('''
llegar_lote(3)
ejecutar_pipeline()
spark.table(T["clientes_scd2"]).filter("id_cliente IN (1, 2, 3)").orderBy("id_cliente", "__START_AT").show()
print("Versiones totales:", spark.table(T["clientes_scd2"]).count(),
      "| vigentes:", spark.table(T["clientes_scd2"]).filter("__END_AT IS NULL").count())
''')
nb.md("""
El cliente 2 cambia de ciudad **y** de nombre (secuencia 31): versión nueva. El cliente 3 cambia de ciudad: versión
nueva con el nombre que ya tenía. El cliente 1 se borra: su única versión se cierra.
""")

# 8
nb.md(f"""
## 8. CDC a partir de fotos (snapshots)

Muchos sistemas no tienen log de cambios: solo pueden entregar **la tabla completa** cada cierto tiempo.
`create_auto_cdc_from_snapshot_flow` compara cada foto con la anterior y deduce inserciones, cambios y borrados{sup(3)}:

* Una clave que **desaparece** de la foto = borrado.
* Una clave **nueva** = inserción; una clave con valores distintos = cambio.
* El origen puede ser una **tabla** (se toma una foto en cada actualización) o una **función** que devuelve
  `(DataFrame, versión)` para procesar fotos históricas en orden.
""" + refs([(3, "create_auto_cdc_from_snapshot_flow", DBX + "ldp/developer/ldp-python-ref-apply-changes-from-snapshot")]))
nb.code('''
spark.table(T["productos_scd2"]).orderBy("id_producto", "__START_AT").show()
''')
nb.md("""
El producto 3 desapareció en la foto 2 (versión cerrada en 2) y **reapareció** en la foto 3 (versión nueva). El
precio del 1 subió en la foto 2 y el del 2 bajó en la 3.
""")
casos(nb, N, "snapshot")

# 9
nb.md("""
## 9. Consumir las tablas de AUTO CDC

* La tabla destino **no es *append-only*** (AUTO CDC actualiza y borra): un stream normal sobre ella falla. Léela con
  una **vista materializada**, con el **CDF** (`readChangeFeed`) o con `skipChangeCommits` si solo te interesan las
  inserciones.
* Vigentes en SCD 2: `WHERE __END_AT IS NULL`. Foto a una secuencia *s*: `__START_AT <= s AND (__END_AT IS NULL OR
  s < __END_AT)`.
* No escribas en estas tablas fuera del pipeline: el pipeline es su único dueño.
* Las lápidas se guardan un tiempo (`pipelines.cdc.tombstoneGCThresholdInSeconds`); un evento que llega **después**
  de ese plazo ya no se compara con el borrado.
""")
nb.code('''
s = 20
foto = spark.table(T["clientes_scd2"]).filter(f"__START_AT <= {s} AND (__END_AT IS NULL OR {s} < __END_AT)")
print(f"Ciudad de cada cliente en la secuencia {s}:")
foto.select("id_cliente", "ciudad").orderBy("id_cliente").show()
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Guardar el feed crudo en bronce y aplicar AUTO CDC desde ahí.
* `SEQUENCE BY` con la secuencia de la base (LSN, SCN), con desempate `STRUCT(...)` si puede repetirse.
* `TRACK HISTORY ON` solo para las columnas con valor histórico.
* Fotos completas → `create_auto_cdc_from_snapshot_flow`, no comparaciones a mano.

**❌ Malas prácticas**

* `SEQUENCE BY` con la hora de llegada.
* Leer la tabla destino con un stream normal.
* Escribir en la tabla destino desde fuera del pipeline.
* SCD 2 rastreando columnas que cambian en cada evento.

**🎯 Tips para el examen**

* AUTO CDC = `APPLY CHANGES` (nombre antiguo). Destino creado antes con `create_streaming_table`.
* `KEYS`, `SEQUENCE BY`, `APPLY AS DELETE WHEN`, `COLUMNS * EXCEPT`, `STORED AS SCD TYPE 1|2`.
* SCD 2 añade `__START_AT` y `__END_AT`; vigente = `__END_AT IS NULL`.
* `APPLY AS TRUNCATE WHEN` solo en SCD 1. `IGNORE NULL UPDATES` para actualizaciones parciales.
* Eventos desordenados y borrados tardíos se resuelven con la secuencia y las lápidas.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Cuántas versiones tiene cada cliente?", """
Cuenta las versiones de cada cliente en SCD 2 y marca los que ya no están vigentes.
""", """
`groupBy` + `count_if(__END_AT IS NULL)`: un cliente sin versión vigente fue borrado.
""", '''
(spark.table(T["clientes_scd2"]).groupBy("id_cliente")
 .agg(F.count("*").alias("versiones"), F.expr("count_if(__END_AT IS NULL) = 0").alias("borrado"))
 .orderBy("id_cliente").show())
''')
resuelto(nb, "🟡", 2, "SCD 1 desde la SCD 2", """
Comprueba que la SCD 1 coincide con las versiones vigentes de la SCD 2 (id, ciudad).
""", """
Las versiones vigentes de una SCD 2 son, por definición, el estado actual. El nombre también coincide porque las
columnas sin historia se actualizan en la versión vigente.
""", '''
vigentes = spark.table(T["clientes_scd2"]).filter("__END_AT IS NULL").select("id_cliente", "nombre", "ciudad")
actual = spark.table(T["clientes_scd1"]).select("id_cliente", "nombre", "ciudad")
print("¿Iguales?", vigentes.exceptAll(actual).count() == 0 and actual.exceptAll(vigentes).count() == 0)
''')
resuelto(nb, "🔴", 3, "Reconstruir la historia desde bronce", """
Con los eventos de bronce, reconstruye la historia **completa** (todas las columnas) del cliente 2 ordenada por
secuencia, y compárala con la SCD 2.
""", """
Bronce guarda los eventos tal como llegaron; ordenarlos por `secuencia` da el orden real. La SCD 2 tiene menos filas
porque solo rastrea la ciudad.
""", '''
spark.table(T["clientes_cdc_bronce"]).filter("id_cliente = 2").orderBy("secuencia").show()
spark.table(T["clientes_scd2"]).filter("id_cliente = 2").orderBy("__START_AT").show()
''')
resuelto(nb, "🟣", 4, "Precio vigente en cada foto", """
Con `productos_scd2`, calcula el precio de cada producto en cada versión de la foto (1, 2 y 3), con `NULL` si no
existía.
""", """
Producto cartesiano de productos × versiones y join por rango de vigencia (`__START_AT <= v < __END_AT`): un join
*as-of* como en el Bloque 6.
""", '''
p = spark.table(T["productos_scd2"])
versiones = spark.range(1, 4).select(F.col("id").alias("v"))
(p.select("id_producto").distinct().crossJoin(versiones).alias("x")
 .join(p.alias("p"), (F.col("x.id_producto") == F.col("p.id_producto")) & (F.col("p.__START_AT") <= F.col("x.v"))
       & (F.col("p.__END_AT").isNull() | (F.col("x.v") < F.col("p.__END_AT"))), "left")
 .groupBy("x.id_producto").pivot("x.v", [1, 2, 3]).agg(F.first("p.precio")).orderBy("id_producto").show())
''')

nb.md("Limpieza:")
nb.code('''
borrar_pipeline()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "AUTO CDC resuelve deduplicación, desorden, lápidas y SCD 2 que en el `MERGE` manual son trabajo propio.",
    "Python `dp.create_auto_cdc_flow` = SQL `AUTO CDC INTO`; destino creado con `create_streaming_table`.",
    "`SEQUENCE BY` ordena; `APPLY AS DELETE WHEN` borra; `TRACK HISTORY ON` limita las versiones.",
    "SCD 2: `__START_AT`/`__END_AT`; vigente = `__END_AT IS NULL`.",
    "Fotos completas → `create_auto_cdc_from_snapshot_flow`; la tabla destino se consume con MV, CDF o `skipChangeCommits`.",
])
nb.guardar(notebook_teoria(N))
