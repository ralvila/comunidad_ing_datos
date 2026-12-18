"""Construye el notebook de teoría del Bloque 3 · Calidad y deduplicación en plata."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B03
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 3
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Proteger las tablas de plata con **restricciones** de Delta (`NOT NULL`, `CHECK`) y saber qué pasa al violarlas.",
    "Separar registros válidos e inválidos (**cuarentena**) sin detener el pipeline.",
    "Deduplicar en lotes y en streaming: `dropDuplicates`, `dropDuplicatesWithinWatermark` y *insert-only merge*.",
    "Normalizar tipos, fechas y textos al pasar de bronce a plata.",
], [
    "Preparación del entorno",
    "Los problemas de calidad típicos",
    "Restricciones de Delta",
    "Cuarentena: válidos e inválidos en un solo paso",
    "Deduplicación en lotes",
    "Deduplicación en streaming",
    "Insert-only merge",
    "Normalizar tipos, fechas y textos",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b03", PREP_B03, """
La preparación genera **pedidos crudos** como los que llegan al bronce: `llegar_lote(i)` escribe los pedidos
`25·i` a `25·i + 29` en un archivo JSON. Los 5 últimos de cada lote **se reenvían** en el siguiente (reintentos del
productor) y los 2 primeros vienen **repetidos** dentro del mismo archivo. Además hay clientes nulos, cantidades en
cero, precios nulos, correos con mayúsculas y espacios, y fechas en **dos formatos**. `stream_crudos()` los lee en
streaming (un archivo por micro-lote) y `crudos()` en batch.
""")

# 2
nb.md("""
## 2. Los problemas de calidad típicos

| Problema | Ejemplo | Dónde se resuelve |
|---|---|---|
| Duplicados exactos | El productor reenvía un mensaje tras un *timeout* | Plata: deduplicación |
| Duplicados con distinta hora de llegada | El mismo pedido llega en dos lotes | Plata: deduplicación con watermark o `MERGE` |
| Nulos en campos obligatorios | `id_cliente` vacío | Plata: cuarentena o restricción |
| Valores fuera de rango | `cantidad = 0` | Plata: cuarentena o `CHECK` |
| Formatos mezclados | `01/04/2026 08:02` y `2026-04-01 08:04:00` | Plata: normalización |
| Texto inconsistente | `  Cliente3@Correo.COM ` | Plata: `lower(trim())` |

La regla de oro: **el bronce guarda todo tal como llegó**; la plata aplica reglas y deja trazas de lo que rechaza.
""")
nb.code('''
for i in range(3):
    llegar_lote(i)
c = crudos()
print("Filas crudas:", c.count(), "| pedidos distintos:", c.select("id_pedido").distinct().count())
c.groupBy(F.col("id_cliente").isNull().alias("cliente_nulo"), (F.col("cantidad") <= 0).alias("cantidad_invalida"),
          F.col("precio").isNull().alias("precio_nulo")).count().orderBy("cliente_nulo", "cantidad_invalida").show()
c.select("id_pedido", "email", "fecha_pedido").show(4, truncate=False)
''')

# 3
nb.md(f"""
## 3. Restricciones de Delta

Delta comprueba dos tipos de restricciones en **cada escritura**{sup(1)}:

```sql
ALTER TABLE plata_pedidos ALTER COLUMN id_cliente SET NOT NULL;
ALTER TABLE plata_pedidos ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0);
ALTER TABLE plata_pedidos DROP CONSTRAINT cantidad_positiva;
```

* Si **una sola fila** viola una restricción, **toda la transacción falla** y no se escribe nada.
* En streaming, el micro-lote falla y el **stream se detiene**: hay que corregir y reiniciar.
* Al añadir un `CHECK` a una tabla con datos, Delta verifica las filas existentes; si alguna lo viola, el
  `ALTER TABLE` falla.
* Las restricciones `CHECK` se ven en `SHOW TBLPROPERTIES` (`delta.constraints.*`).
* `PRIMARY KEY` y `FOREIGN KEY` en Unity Catalog son **informativas**: no se hacen cumplir (Bloque 24).

> 🎯 Las restricciones son una **red de seguridad**, no una estrategia de limpieza: si dependes de ellas para
> filtrar, tu stream se caerá cada vez que llegue un dato malo. Filtra antes (cuarentena) y deja la restricción
> para lo que *nunca* debería pasar.
""" + refs([(1, "Constraints on Databricks", DBX + "tables/constraints")]))
nb.code('''
PLATA = tabla("b03_plata_estricta")
spark.sql(f"DROP TABLE IF EXISTS {PLATA}")
spark.sql(f"""CREATE TABLE {PLATA} (id_pedido BIGINT, id_cliente INT NOT NULL, cantidad INT, precio DOUBLE)""")
spark.sql(f"ALTER TABLE {PLATA} ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0)")
print([r for r in spark.sql(f"SHOW TBLPROPERTIES {PLATA}").collect() if "constraints" in r["key"]])

lote = crudos().select("id_pedido", "id_cliente", "cantidad", "precio")
try:
    lote.write.mode("append").saveAsTable(PLATA)
except Exception as e:
    print("❌ Escritura rechazada:", error_corto(e))
print("Filas escritas:", spark.table(PLATA).count(), "(la transacción completa se anuló)")
''')

casos(nb, N, "restricciones")

# 4
nb.md(f"""
## 4. Cuarentena: válidos e inválidos en un solo paso

El patrón de **cuarentena** evalúa reglas, manda las filas buenas a plata y las malas a una tabla aparte **con el
motivo**, sin detener el pipeline. En streaming se hace con `foreachBatch` (Bloque 2), o con *expectations* en los
pipelines declarativos (Bloque 11){sup(2)}.

Guardar las reglas en un diccionario permite reutilizarlas y documentarlas:
""" + refs([(2, "Manage data quality with pipeline expectations", DBX + "ldp/expectations")]))
nb.code('''
REGLAS = {
    "cliente_presente": "id_cliente IS NOT NULL",
    "cantidad_positiva": "cantidad > 0",
    "precio_presente": "precio IS NOT NULL",
}


def evaluar(df):
    """Añade `motivos`: lista de reglas que la fila incumple (vacía si es válida)."""
    fallos = [F.when(~F.coalesce(F.expr(cond), F.lit(False)), F.lit(nombre)) for nombre, cond in REGLAS.items()]
    return df.withColumn("motivos", F.filter(F.array(*fallos), lambda x: x.isNotNull()))


VALIDOS = tabla("b03_pedidos_validos")
CUARENTENA = tabla("b03_pedidos_cuarentena")
for t in (VALIDOS, CUARENTENA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")


def separar(df, id_lote):
    e = evaluar(df)
    e.filter(F.size("motivos") == 0).drop("motivos").write.mode("append").saveAsTable(VALIDOS)
    (e.filter(F.size("motivos") > 0).withColumn("id_lote", F.lit(id_lote))
      .write.mode("append").saveAsTable(CUARENTENA))


q = (stream_crudos().writeStream.foreachBatch(separar).option("checkpointLocation", f"{RUTA_CHK}/cuarentena")
     .trigger(availableNow=True).start())
q.awaitTermination()
print("Válidos:", spark.table(VALIDOS).count(), "| en cuarentena:", spark.table(CUARENTENA).count())
spark.table(CUARENTENA).select("id_pedido", "id_cliente", "cantidad", "precio", "motivos").orderBy("id_pedido").show(6, truncate=False)
''')
nb.md("""
`F.coalesce(F.expr(cond), F.lit(False))` es importante: una condición sobre un nulo (`NULL > 0`) da **NULL**, no
`false`; sin el `coalesce`, la fila no contaría como fallo de esa regla.
""")

casos(nb, N, "cuarentena")

# 5
nb.md(f"""
## 5. Deduplicación en lotes

| Herramienta | Qué hace |
|---|---|
| `df.distinct()` | Quita filas **idénticas en todas las columnas** |
| `df.dropDuplicates(["id_pedido"])` | Deja **una fila cualquiera** por clave |
| `row_number()` sobre una ventana | Deja la fila que tú elijas por clave (p. ej. la más reciente) |
| `QUALIFY row_number() OVER (...) = 1` | Lo mismo en SQL, sin subconsulta{sup(3)} |
""" + refs([(3, "QUALIFY clause", DBX + "sql/language-manual/sql-ref-syntax-qry-select-qualify")]))
nb.code('''
c = crudos()
print("Filas:", c.count(), "| distinct:", c.distinct().count(), "| dropDuplicates(id_pedido):",
      c.dropDuplicates(["id_pedido"]).count())
c.createOrReplaceTempView("crudos_b03")
if EN_DATABRICKS:   # QUALIFY es de Databricks SQL; Apache Spark 4.0 no lo tiene
    consulta = """SELECT id_pedido, ts_evento FROM crudos_b03
                  QUALIFY row_number() OVER (PARTITION BY id_pedido ORDER BY ts_evento DESC) = 1"""
else:
    consulta = """SELECT id_pedido, ts_evento FROM (
                    SELECT *, row_number() OVER (PARTITION BY id_pedido ORDER BY ts_evento DESC) AS rn
                    FROM crudos_b03) WHERE rn = 1"""
spark.sql(consulta).selectExpr("count(*) AS pedidos_unicos").show()
''')

# 6
nb.md(f"""
## 6. Deduplicación en streaming

En streaming, `dropDuplicates` guarda en el **estado** las claves ya vistas. Hay tres variantes{sup(4)}:

| Forma | Estado | Qué elimina |
|---|---|---|
| `dropDuplicates(["id"])` sin watermark | Crece **para siempre** | Todo duplicado, venga cuando venga |
| `withWatermark("ts", "1 hour").dropDuplicates(["id", "ts"])` | Se limpia con el watermark | Duplicados con **el mismo** `id` y **el mismo** `ts` |
| `withWatermark("ts", "1 hour").dropDuplicatesWithinWatermark(["id"])` | Se limpia con el watermark | Duplicados con el mismo `id` aunque tengan **distinto** `ts`, si llegan dentro del watermark |

`dropDuplicatesWithinWatermark` (Spark 3.5+) es la opción habitual cuando los reenvíos pueden traer una hora de
evento distinta (p. ej. la hora de reenvío). La garantía es "dentro del watermark": un duplicado que llega más tarde
que el retraso tolerado **no** se detecta (para eso, el *insert-only merge* de la sección 7).
""" + refs([(4, "Deduplicate streaming records (dropDuplicatesWithinWatermark)",
             "https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html#streaming-deduplication")]))
nb.code('''
UNICOS = tabla("b03_pedidos_unicos")
spark.sql(f"DROP TABLE IF EXISTS {UNICOS}")
q = (stream_crudos().withWatermark("ts_evento", "30 minutes").dropDuplicatesWithinWatermark(["id_pedido"])
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/unicos").trigger(availableNow=True).toTable(UNICOS))
q.awaitTermination()
u = spark.table(UNICOS)
print("Filas en la tabla deduplicada:", u.count(), "| ids distintos:", u.select("id_pedido").distinct().count())
''')
nb.md("""
Funcionó porque los reenvíos llegan con la misma hora de evento y dentro del watermark. Veamos el caso difícil: un
reenvío **muy tardío** (el pedido 3 vuelve a llegar en el lote 5, cuando el watermark ya avanzó horas):
""")
nb.code('''
for lote in (3, 4):
    llegar_lote(lote)
escribir_texto(f"{RUTA_CRUDOS}/lote_005.json", json.dumps(_pedido(3)) + "\\n", 5)   # reenvío tardío del pedido 3
q = (stream_crudos().withWatermark("ts_evento", "30 minutes").dropDuplicatesWithinWatermark(["id_pedido"])
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/unicos").trigger(availableNow=True).toTable(UNICOS))
q.awaitTermination()
u = spark.table(UNICOS)
print("Filas:", u.count(), "| ids distintos:", u.select("id_pedido").distinct().count(),
      "| veces que aparece el pedido 3:", u.filter("id_pedido = 3").count())
''')
nb.md("""
El pedido 3 llegó con una hora de evento anterior al watermark, así que el operador lo **descartó como dato
tardío** (no entró ni como duplicado ni como nuevo). Si en vez de eso hubiera traído una hora de evento nueva (la
del reenvío), habría pasado como un pedido "nuevo" y estaría **duplicado**. Para garantías sobre todo el histórico
se compara contra la tabla destino.
""")

# 7
nb.md(f"""
## 7. Insert-only merge

Un `MERGE` que **solo inserta** lo que no existe es la forma más robusta de deduplicar contra todo el histórico de
la tabla destino{sup(5)}:

```sql
MERGE INTO plata t
USING lote s
ON t.id_pedido = s.id_pedido
WHEN NOT MATCHED THEN INSERT *
```

Dos detalles que el examen pregunta:

1. **Deduplica el lote antes** del `MERGE`: si el lote trae dos filas con el mismo `id_pedido` que no existe en
   destino, se insertan **las dos** (el `MERGE` compara contra el destino, no dentro del origen).
2. Si se añade una condición de fecha al `ON` (p. ej. `AND t.fecha >= current_date() - 7`), Delta lee menos
   archivos del destino (*data skipping*), a cambio de no detectar duplicados más antiguos.
""" + refs([(5, "Upsert into a Delta Lake table using merge (data deduplication)", DBX + "delta/merge#data-deduplication-when-writing-into-delta-tables")]))
nb.code('''
DEDUP = tabla("b03_plata_pedidos")
spark.sql(f"DROP TABLE IF EXISTS {DEDUP}")
spark.sql(f"CREATE TABLE {DEDUP} (id_pedido BIGINT, id_cliente INT, cantidad INT, precio DOUBLE, ts_evento TIMESTAMP)")


def insertar_nuevos(df, id_lote):
    (df.dropDuplicates(["id_pedido"])                      # 1) dentro del lote
       .select("id_pedido", "id_cliente", "cantidad", "precio", "ts_evento")
       .createOrReplaceTempView("lote_b03"))
    df.sparkSession.sql(f"""MERGE INTO {DEDUP} t USING lote_b03 s ON t.id_pedido = s.id_pedido
                            WHEN NOT MATCHED THEN INSERT *""")   # 2) contra todo el histórico


q = (stream_crudos().writeStream.foreachBatch(insertar_nuevos).option("checkpointLocation", f"{RUTA_CHK}/merge")
     .trigger(availableNow=True).start())
q.awaitTermination()
d = spark.table(DEDUP)
print("Filas:", d.count(), "| ids distintos:", d.select("id_pedido").distinct().count(),
      "| crudas leídas:", crudos().count())
''')

casos(nb, N, "dedup")

# 8
nb.md(f"""
## 8. Normalizar tipos, fechas y textos

| Problema | Función |
|---|---|
| Fechas en varios formatos | `coalesce(try_to_timestamp(col, fmt1), try_to_timestamp(col, fmt2))` |
| Texto con espacios y mayúsculas | `lower(trim(col))` |
| Conversión que puede fallar | `try_cast(col AS INT)` (NULL en vez de error){sup(6)} |
| Valores por defecto | `coalesce(col, valor)` |

Con **ANSI SQL** activo (por defecto en Databricks y en Spark 4), `CAST('abc' AS INT)` **falla**; las funciones
`try_*` devuelven NULL y permiten mandar la fila a cuarentena.
""" + refs([(6, "try_cast function", DBX + "sql/language-manual/functions/try_cast")]))
nb.code('''
normalizados = (crudos()
    .withColumn("email", F.lower(F.trim("email")))
    .withColumn("fecha_pedido", F.coalesce(F.expr("try_to_timestamp(fecha_pedido, 'yyyy-MM-dd HH:mm:ss')"),
                                           F.expr("try_to_timestamp(fecha_pedido, 'dd/MM/yyyy HH:mm')"))))
normalizados.select("id_pedido", "email", "fecha_pedido").show(4, truncate=False)
print("Fechas sin interpretar:", normalizados.filter("fecha_pedido IS NULL").count(),
      "| correos distintos:", normalizados.select("email").distinct().count())
print("try_cast('abc' AS INT) =", spark.sql("SELECT try_cast('abc' AS INT) AS x").first()["x"])
''')

casos(nb, N, "normalizar")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Bronce intacto; reglas en plata con **cuarentena** y motivo del rechazo.
* Reglas en un diccionario o tabla: reutilizables, documentadas, testeables.
* Deduplicar el lote **y** contra el destino (*insert-only merge*) cuando los duplicados pueden llegar tarde.
* `try_cast` / `try_to_timestamp` en lugar de `cast` cuando los datos pueden venir mal.
* Restricciones `CHECK` / `NOT NULL` como última red de seguridad.

**❌ Malas prácticas**

* Usar restricciones para filtrar (el stream se cae con cada dato malo).
* `dropDuplicates` en streaming **sin** watermark (estado infinito).
* `MERGE` de inserción sin deduplicar el lote.
* Borrar los registros inválidos sin dejar rastro.

**🎯 Tips para el examen**

* Violación de `CHECK` o `NOT NULL` ⇒ **falla toda la escritura** (o el micro-lote).
* `dropDuplicatesWithinWatermark(["id"])` ⇒ duplicados con distinta hora de evento, dentro del watermark.
* `dropDuplicates(["id", "ts"])` con watermark ⇒ solo duplicados con la misma `ts`.
* *Insert-only merge* = `MERGE ... WHEN NOT MATCHED THEN INSERT`; deduplica el origen antes.
* `QUALIFY` filtra por el resultado de una función de ventana.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Contar duplicados", """
En los crudos, ¿cuántos `id_pedido` aparecen más de una vez y cuántas filas sobran en total?
""", """
Se agrupa por `id_pedido`, se filtran los grupos con más de una fila y se suma `n - 1`. Cada archivo trae 2 repetidos
internos y el solapamiento de 5 pedidos con el siguiente lote.
""", '''
g = crudos().groupBy("id_pedido").count().filter("count > 1")
print("Ids repetidos:", g.count(), "| filas sobrantes:", g.agg(F.sum(F.col("count") - 1)).first()[0])
''')
resuelto(nb, "🟡", 2, "Una regla más", """
Añade la regla `email_valido` (`email LIKE '%@%'`) y calcula cuántas filas válidas quedan en batch con `evaluar()`.
""", """
Basta con añadir la regla al diccionario: `evaluar` la recoge sola. Todos los correos tienen `@`, así que no cambia
el número de válidos, pero queda documentada.
""", '''
REGLAS["email_valido"] = "email LIKE '%@%'"
print("Válidas en batch:", evaluar(crudos()).filter(F.size("motivos") == 0).count())
''')
resuelto(nb, "🔴", 3, "El más reciente por clave", """
Construye en batch una tabla con **una fila por pedido**, la de `ts_evento` más reciente y, en empate, la de mayor
precio. Hazlo con `row_number()` en PySpark.
""", """
`row_number()` sobre una ventana particionada por `id_pedido` y ordenada por `ts_evento` y `precio` descendentes
numera las filas de cada pedido; se queda la 1. A diferencia de `dropDuplicates`, controlas **cuál** fila sobrevive.
""", '''
from pyspark.sql.window import Window
w = Window.partitionBy("id_pedido").orderBy(F.desc("ts_evento"), F.desc_nulls_last("precio"))
ultimo = crudos().withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
print(ultimo.count(), "pedidos únicos")
''')
resuelto(nb, "🟣", 4, "Cuarentena + deduplicación + normalización", """
Combina todo en un solo `foreachBatch`: normaliza correo y fecha, deduplica el lote, manda los inválidos a
cuarentena y aplica un *insert-only merge* de los válidos. Procesa todos los lotes con un checkpoint nuevo.
""", """
El orden importa: normalizar → deduplicar el lote → evaluar reglas → cuarentena / `MERGE`. Así cada pedido inválido
entra **una sola vez** en cuarentena y los válidos nunca se duplican, aunque se reenvíen días después.
""", '''
FINAL = tabla("b03_plata_final")
CUAR2 = tabla("b03_cuarentena_final")
for t in (FINAL, CUAR2):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
spark.sql(f"CREATE TABLE {FINAL} (id_pedido BIGINT, id_cliente INT, email STRING, cantidad INT, precio DOUBLE, "
          "fecha_pedido TIMESTAMP, ts_evento TIMESTAMP)")


def procesar(df, id_lote):
    n = (df.withColumn("email", F.lower(F.trim("email")))
           .withColumn("fecha_pedido", F.coalesce(F.expr("try_to_timestamp(fecha_pedido, 'yyyy-MM-dd HH:mm:ss')"),
                                                  F.expr("try_to_timestamp(fecha_pedido, 'dd/MM/yyyy HH:mm')")))
           .dropDuplicates(["id_pedido"]))
    e = evaluar(n)
    e.filter(F.size("motivos") > 0).write.mode("append").saveAsTable(CUAR2)
    e.filter(F.size("motivos") == 0).drop("motivos").createOrReplaceTempView("validos_b03")
    df.sparkSession.sql(f"MERGE INTO {FINAL} t USING validos_b03 s ON t.id_pedido = s.id_pedido "
                        "WHEN NOT MATCHED THEN INSERT *")


q = (stream_crudos().writeStream.foreachBatch(procesar).option("checkpointLocation", f"{RUTA_CHK}/final")
     .trigger(availableNow=True).start())
q.awaitTermination()
print("Plata:", spark.table(FINAL).count(), "| cuarentena:", spark.table(CUAR2).count(),
      "| ids distintos en cuarentena:", spark.table(CUAR2).select("id_pedido").distinct().count())
''')
nb.md("""
¿Por qué la cuarentena puede tener más filas que ids distintos? Porque un pedido inválido reenviado en otro lote
vuelve a entrar en cuarentena (allí no hay `MERGE`). Si te importa, aplica también un *insert-only merge* a la
cuarentena.
""")

nb.md("Limpieza:")
nb.code('''
for t in ("b03_plata_estricta", "b03_pedidos_validos", "b03_pedidos_cuarentena", "b03_pedidos_unicos",
          "b03_plata_pedidos", "b03_plata_final", "b03_cuarentena_final"):
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
reiniciar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "`NOT NULL` y `CHECK`: una fila inválida anula toda la escritura; son red de seguridad, no filtro.",
    "Cuarentena: reglas con nombre, filas válidas a plata y las inválidas con su motivo, en un `foreachBatch`.",
    "Deduplicación: `dropDuplicates`, `row_number`/`QUALIFY`, `dropDuplicatesWithinWatermark` en streaming.",
    "*Insert-only merge* contra el destino para duplicados tardíos; deduplicar el lote antes.",
    "Normalizar con `try_cast`, `try_to_timestamp`, `lower(trim())`.",
])
nb.guardar(notebook_teoria(N))
