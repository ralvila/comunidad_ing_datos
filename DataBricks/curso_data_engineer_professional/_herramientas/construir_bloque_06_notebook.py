"""Construye el notebook de teoría del Bloque 6 · Ventanas, joins y agregaciones avanzadas."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B06
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 6
nb = Notebook()
cabecera(nb, N, "3 a 4 horas", [
    "Elegir el **tipo de join** correcto: inner, outer, semi, anti, cross y null-safe.",
    "Resolver un **join *as-of*** (el precio vigente en la fecha de cada venta).",
    "Usar **funciones de ventana**: ranking, `lag`/`lead`, acumulados y marcos `ROWS` frente a `RANGE`.",
    "Filtrar por ventana con **`QUALIFY`** y resolver *top-N* por grupo.",
    "Agregar a varios niveles con **`GROUPING SETS`, `ROLLUP`, `CUBE`** y girar con **`PIVOT`/`UNPIVOT`**.",
], [
    "Preparación del entorno",
    "Tipos de join",
    "Joins null-safe y claves nulas",
    "Join as-of: el valor vigente en una fecha",
    "Funciones de ventana: ranking y top-N",
    "lag, lead y acumulados",
    "Marcos: ROWS frente a RANGE",
    "Agregaciones avanzadas",
    "PIVOT y UNPIVOT",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b06", PREP_B06, """
La preparación crea cuatro tablas pequeñas: `TIENDAS` (4, la de Lima sin región ni ventas), `PRODUCTOS` (6, en tres
categorías), `PRECIOS` (historial: los productos 1, 3 y 5 suben un 10 % el 5 de marzo) y `VENTAS` (60 ventas del 2 al
10 de marzo, con tres ventas de una tienda 9 que no existe). Las ventas **no tienen importe**: hay que calcularlo con
el precio vigente en su fecha.
""")

# 2
nb.md(f"""
## 2. Tipos de join

| Join | Devuelve | Uso típico |
|---|---|---|
| `INNER` | Filas con coincidencia en ambos lados | Enriquecer cuando la dimensión está completa |
| `LEFT [OUTER]` | Todas las de la izquierda (+ nulos si no hay pareja) | Enriquecer sin perder hechos |
| `RIGHT` / `FULL [OUTER]` | Todas las de la derecha / de ambas | Reconciliar dos fuentes |
| `LEFT SEMI` | Filas de la izquierda **que tienen** pareja (solo sus columnas) | "Clientes que compraron" |
| `LEFT ANTI` | Filas de la izquierda **sin** pareja | "Tiendas sin ventas", huérfanos, deltas |
| `CROSS` | Producto cartesiano | Calendarios, combinaciones (¡con cuidado!) |

Spark admite los mismos tipos en SQL y en PySpark (`df.join(otro, on, how="left_anti")`){sup(1)}.
""" + refs([(1, "JOIN (Databricks SQL)", DBX + "sql/language-manual/sql-ref-syntax-qry-select-join")]))
nb.code('''
v, t = spark.table(VENTAS), spark.table(TIENDAS)
print("inner:", v.join(t, "id_tienda").count(),
      "| left:", v.join(t, "id_tienda", "left").count(),
      "| full:", v.join(t, "id_tienda", "full").count())
print("Ventas huérfanas (tienda inexistente):", v.join(t, "id_tienda", "left_anti").count())
print("Tiendas sin ventas:", [r.ciudad for r in t.join(v, "id_tienda", "left_anti").collect()])
print("Tiendas con ventas (semi):", t.join(v, "id_tienda", "left_semi").count(), "filas, sin duplicar")
''')
nb.md("""
* El `INNER` perdió las 3 ventas de la tienda 9: si un hecho no puede perderse, `LEFT` y una alerta de huérfanos.
* El `FULL` tiene 61 filas: 60 ventas + Lima sin ventas.
* `LEFT SEMI` devuelve **cada tienda una vez**, aunque tenga 20 ventas; un `INNER` + `DISTINCT` daría lo mismo pero
  más caro.
""")
casos(nb, N, "joins")

# 3
nb.md("""
## 3. Joins null-safe y claves nulas

En SQL, `NULL = NULL` es `NULL` (no verdadero): las claves nulas **nunca** coinciden con `=`. El operador
**null-safe** `<=>` (en PySpark `eqNullSafe`) trata dos nulos como iguales. Es útil al comparar versiones de una
misma tabla (¿cambió la región?) o al hacer joins por columnas opcionales.
""")
nb.code('''
# Ayer la tienda 3 no tenía región; hoy es 'Pacífico'. La 4 sigue sin región.
antes = spark.createDataFrame([(1, "Andina"), (3, None), (4, None)], "id_tienda INT, region STRING")
despues = spark.table(TIENDAS).select("id_tienda", "region")
cambios_igual = antes.alias("a").join(despues.alias("d"), "id_tienda").filter("NOT (a.region = d.region)").count()
cambios_nullsafe = antes.alias("a").join(despues.alias("d"), "id_tienda") \\
                        .filter(~F.col("a.region").eqNullSafe(F.col("d.region"))).count()
print("Con '=':", cambios_igual, "| con '<=>':", cambios_nullsafe, "→ solo '<=>' detecta que la tienda 3 cambió")
print(spark.sql("SELECT NULL = NULL AS igual, NULL <=> NULL AS null_safe, 'a' <=> NULL AS a_vs_null").first())
''')
nb.md("""
> ⚠️ Con `=`, `NOT (NULL = 'x')` también es `NULL` y **descarta** la fila: una detección de cambios con `=` no ve
> que una región pasó de `NULL` a `'Sur'`. Con `<=>` sí.
""")

# 4
nb.md(f"""
## 4. Join *as-of*: el valor vigente en una fecha

Para valorar cada venta con **el precio vigente en su fecha** no sirve un join por igualdad: hay que tomar, por
producto, el precio con la mayor `desde` que sea `<= fecha`. Dos formas:

1. **Join por rango + ventana**: unir con `desde <= fecha` y quedarse con la fila de mayor `desde`.
2. **Tabla con vigencias** (`desde`, `hasta`), como una SCD2 (Bloque 4): unir con
   `fecha >= desde AND (hasta IS NULL OR fecha < hasta)`. Es la más eficiente si la consulta se repite.

En Databricks, el *range join optimization* acelera los joins por rangos con la pista
`/*+ RANGE_JOIN(tabla, tamaño_del_bin) */`{sup(2)}.
""" + refs([(2, "Range join optimization", DBX + "optimizations/range-join")]))
nb.code('''
w_vigente = Window.partitionBy("id_venta").orderBy(F.desc("desde"))
ventas_valor = (spark.table(VENTAS).alias("v")
                .join(spark.table(PRECIOS).alias("p"),
                      (F.col("v.id_producto") == F.col("p.id_producto")) & (F.col("p.desde") <= F.col("v.fecha")))
                .withColumn("rn", F.row_number().over(w_vigente)).filter("rn = 1")
                .select("v.*", "p.precio", (F.col("v.cantidad") * F.col("p.precio")).alias("monto")))
ventas_valor.createOrReplaceTempView("ventas_valor")

# Variante 2: vigencias con lead()
vigencias = spark.table(PRECIOS).withColumn(
    "hasta", F.lead("desde").over(Window.partitionBy("id_producto").orderBy("desde")))
vigencias.orderBy("id_producto", "desde").show()
ventas_valor.filter("id_producto = 1").orderBy("fecha").select("id_venta", "fecha", "precio", "monto").show(5)
''')
casos(nb, N, "asof")

# 5
nb.md(f"""
## 5. Funciones de ventana: ranking y top-N

Una función de ventana calcula un valor por fila **mirando otras filas de su partición**, sin colapsarlas como un
`GROUP BY`{sup(3)}.

| Función | Empates (100, 90, 90, 80) |
|---|---|
| `row_number()` | 1, 2, 3, 4 (sin empates: desempata arbitrariamente si el orden no es único) |
| `rank()` | 1, 2, 2, 4 (salta) |
| `dense_rank()` | 1, 2, 2, 3 (no salta) |
| `percent_rank()`, `ntile(n)` | Posición relativa, cubetas |

**Top-N por grupo**: numerar dentro de la partición y filtrar. En Databricks SQL, `QUALIFY` filtra por una función
de ventana sin subconsulta{sup(4)}:

```sql
SELECT * FROM ventas_valor
QUALIFY row_number() OVER (PARTITION BY id_tienda ORDER BY monto DESC) <= 2
```
""" + refs([(3, "Window functions", DBX + "sql/language-manual/sql-ref-window-functions"),
            (4, "QUALIFY clause", DBX + "sql/language-manual/sql-ref-syntax-qry-select-qualify")]))
nb.code('''
TOP2 = "row_number() OVER (PARTITION BY id_tienda ORDER BY monto DESC, id_venta) <= 2"
if EN_DATABRICKS:
    top = spark.sql(f"SELECT id_tienda, id_venta, monto FROM ventas_valor QUALIFY {TOP2}")
else:   # Spark OSS no tiene QUALIFY: subconsulta equivalente
    top = spark.sql(f"""SELECT id_tienda, id_venta, monto FROM (
                          SELECT *, {TOP2.replace(' <= 2', '')} AS rn FROM ventas_valor) WHERE rn <= 2""")
top.orderBy("id_tienda", F.desc("monto")).show()

w = Window.partitionBy("id_tienda").orderBy(F.desc("cantidad"))
(ventas_valor.filter("id_tienda = 1")
 .select("id_venta", "cantidad", F.row_number().over(w).alias("row_number"),
         F.rank().over(w).alias("rank"), F.dense_rank().over(w).alias("dense_rank"))
 .orderBy("row_number").show(8))
''')
nb.md("""
> 🎯 Para un *top-N* **determinista**, el `ORDER BY` de la ventana debe ser único (aquí `monto DESC, id_venta`). Si
> no, `row_number()` puede devolver filas distintas en cada ejecución.
""")
casos(nb, N, "ranking")

# 6
nb.md("""
## 6. `lag`, `lead` y acumulados

* `lag(col, n, defecto)` / `lead(...)`: el valor de *n* filas antes o después. Variación día a día, tiempo entre
  eventos, detectar cambios de estado.
* Acumulados: `sum(...) OVER (PARTITION BY ... ORDER BY ...)`. Con `ORDER BY` y **sin marco**, el marco por defecto
  es `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.
* `first_value` / `last_value` con `IGNORE NULLS` para "último valor conocido" (rellenar huecos).
""")
nb.code('''
diario = ventas_valor.groupBy("id_tienda", "fecha").agg(F.round(F.sum("monto"), 2).alias("ventas"))
w = Window.partitionBy("id_tienda").orderBy("fecha")
(diario.filter("id_tienda = 1")
 .withColumn("dia_anterior", F.lag("ventas").over(w))
 .withColumn("variacion", F.round(F.col("ventas") - F.col("dia_anterior"), 2))
 .withColumn("acumulado", F.round(F.sum("ventas").over(w), 2))
 .orderBy("fecha").show())
''')

# 7
nb.md("""
## 7. Marcos: `ROWS` frente a `RANGE`

| Marco | Cuenta… | Ejemplo |
|---|---|---|
| `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | **filas** físicas | Las 3 últimas filas, aunque falten días |
| `RANGE BETWEEN INTERVAL 2 DAYS PRECEDING AND CURRENT ROW` | **valores** del `ORDER BY` | Los últimos 3 días de calendario |

Si faltan días o hay varias filas con el mismo valor de orden, los dos marcos dan resultados distintos. `RANGE` exige
una sola columna numérica o de fecha en el `ORDER BY`.
""")
nb.code('''
# La tienda 3 no vende todos los días: comparemos ambos marcos para la media móvil de 3 días
spark.sql("""
SELECT fecha, ventas,
       ROUND(AVG(ventas) OVER (ORDER BY fecha ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS media_3_filas,
       ROUND(AVG(ventas) OVER (ORDER BY fecha RANGE BETWEEN INTERVAL 2 DAYS PRECEDING AND CURRENT ROW), 2) AS media_3_dias
FROM (SELECT fecha, SUM(monto) AS ventas FROM ventas_valor WHERE id_tienda = 3 AND fecha <> DATE'2026-03-05'
      GROUP BY fecha)
ORDER BY fecha""").show()
''')
nb.md("""
Quitamos a propósito el 5 de marzo: el 6 y el 7 de marzo, `ROWS` toma filas de días más antiguos, mientras que
`RANGE` respeta la ventana de calendario.
""")
casos(nb, N, "marcos")

# 8
nb.md(f"""
## 8. Agregaciones avanzadas

| Construcción | Qué hace |
|---|---|
| `GROUPING SETS ((a, b), (a), ())` | Varios niveles de agregación en una pasada |
| `ROLLUP(a, b)` | Jerárquico: (a, b), (a), () |
| `CUBE(a, b)` | Todas las combinaciones: (a, b), (a), (b), () |
| `grouping_id()` / `grouping(col)` | Distingue un `NULL` de subtotal de un `NULL` real |
| `max_by(x, y)` / `min_by` | El valor de `x` en la fila con mayor/menor `y` |
| `percentile(x, 0.5)`, `percentile_approx`, `median` | Percentiles exactos o aproximados |
| `count_if(cond)`, `AGG(...) FILTER (WHERE ...)` | Agregados condicionales |
| `collect_list`, `collect_set`, `array_agg` | Agregar a arreglos |

Referencia: `GROUP BY` en Databricks SQL{sup(5)}.
""" + refs([(5, "GROUP BY clause", DBX + "sql/language-manual/sql-ref-syntax-qry-select-groupby")]))
nb.code('''
spark.sql(f"""
SELECT t.region, t.ciudad, grouping_id(t.region, t.ciudad) AS nivel, ROUND(SUM(v.monto), 2) AS ventas
FROM ventas_valor v JOIN {TIENDAS} t USING (id_tienda)
GROUP BY ROLLUP(t.region, t.ciudad)
ORDER BY nivel, t.region, t.ciudad""").show()

spark.sql(f"""
SELECT p.categoria,
       max_by(p.nombre, v.monto)                          AS producto_de_la_venta_mayor,
       ROUND(percentile(v.monto, 0.5), 2)                 AS mediana,
       count_if(v.cantidad >= 3)                          AS ventas_grandes,
       ROUND(SUM(v.monto) FILTER (WHERE v.fecha >= DATE'2026-03-05'), 2) AS ventas_tras_subida
FROM ventas_valor v JOIN {PRODUCTOS} p USING (id_producto)
GROUP BY p.categoria ORDER BY p.categoria""").show(truncate=False)
''')
nb.md("""
En la salida del `ROLLUP`, `nivel` 0 son las filas (región, ciudad), 1 los subtotales por región y 3 el total. Sin
`grouping_id`, el subtotal por región y una ciudad con `NULL` real serían indistinguibles.
""")
casos(nb, N, "agregaciones")

# 9
nb.md("""
## 9. `PIVOT` y `UNPIVOT`

`PIVOT` convierte valores de una columna en columnas (formato ancho); `UNPIVOT` hace lo contrario. Indicar la lista de
valores en el `PIVOT` evita una pasada extra para descubrirlos y fija el esquema de salida.
""")
nb.code('''
ancho = spark.sql(f"""
SELECT * FROM (SELECT v.id_tienda, p.categoria, v.monto FROM ventas_valor v JOIN {PRODUCTOS} p USING (id_producto))
PIVOT (ROUND(SUM(monto), 2) FOR categoria IN ('tecnología' AS tecnologia, 'hogar', 'ropa'))
ORDER BY id_tienda""")
ancho.show()
ancho.createOrReplaceTempView("ancho")
spark.sql("""SELECT * FROM ancho UNPIVOT (ventas FOR categoria IN (tecnologia, hogar, ropa))
             ORDER BY id_tienda, categoria""").show(6)
# En PySpark: df.groupBy("id_tienda").pivot("categoria", ["tecnología", "hogar", "ropa"]).sum("monto")
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* `LEFT` + vigilancia de huérfanos cuando un hecho no puede perderse; `LEFT ANTI` para encontrarlos.
* `LEFT SEMI` en lugar de `INNER` + `DISTINCT` para "existe".
* Orden único en ventanas de ranking; `QUALIFY` en Databricks SQL.
* Marco explícito (`ROWS` o `RANGE`) en medias móviles.
* `grouping_id()` con `ROLLUP`/`CUBE`; lista de valores en `PIVOT`.

**❌ Malas prácticas**

* `CROSS JOIN` accidental (falta la condición) en tablas grandes.
* Detectar cambios con `=` en columnas que pueden ser nulas.
* Ventana sin `PARTITION BY` sobre millones de filas: todo va a una sola tarea.
* `collect_list` sin límite en grupos enormes.

**🎯 Tips para el examen**

* Semi = "tiene pareja" (solo columnas de la izquierda); anti = "no tiene pareja".
* `rank` salta tras empates, `dense_rank` no, `row_number` nunca empata.
* Con `ORDER BY` y sin marco, el marco por defecto es `RANGE ... UNBOUNDED PRECEDING AND CURRENT ROW`.
* `ROLLUP(a, b)` = (a, b), (a), (); `CUBE(a, b)` añade (b).
* `max_by(x, y)` evita un join para "el x del máximo y".
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Productos nunca vendidos en una tienda", """
¿Qué combinaciones (tienda, producto) de las tiendas 1 a 3 **no** tienen ninguna venta?
""", """
`CROSS JOIN` de tiendas y productos para obtener todas las combinaciones (18) y `LEFT ANTI` contra las ventas. Es un
uso legítimo del producto cartesiano: tablas pequeñas.
""", '''
combinaciones = spark.table(TIENDAS).filter("id_tienda <= 3").select("id_tienda") \\
                     .crossJoin(spark.table(PRODUCTOS).select("id_producto"))
sin_venta = combinaciones.join(spark.table(VENTAS), ["id_tienda", "id_producto"], "left_anti")
print("Combinaciones:", combinaciones.count(), "| sin ventas:", sin_venta.count())
sin_venta.orderBy("id_tienda", "id_producto").show()
''')
resuelto(nb, "🟡", 2, "Participación de cada venta en su día", """
Para cada venta, calcula qué porcentaje representa del total vendido ese día en su tienda.
""", """
Una ventana **sin `ORDER BY`** abarca toda la partición: `sum(monto) OVER (PARTITION BY id_tienda, fecha)`. Así se
evita agregar y volver a unir.
""", '''
w = Window.partitionBy("id_tienda", "fecha")
(ventas_valor.withColumn("pct_del_dia", F.round(100 * F.col("monto") / F.sum("monto").over(w), 1))
 .filter("id_tienda = 2 AND fecha = DATE'2026-03-03'").select("id_venta", "monto", "pct_del_dia").show())
''')
resuelto(nb, "🔴", 3, "Racha de días con ventas en aumento", """
Para la tienda 1, marca cada día en que las ventas superan las del día anterior y numera las **rachas** (grupos de
días consecutivos con aumento).
""", """
Patrón *gaps and islands*: `lag` para comparar con el día anterior y un acumulado de "rupturas" (`sum` de 1 cuando
no hay aumento) como identificador de grupo.
""", '''
w = Window.orderBy("fecha")
d = diario.filter("id_tienda = 1").withColumn("sube", F.col("ventas") > F.lag("ventas").over(w))
d = d.withColumn("racha", F.sum(F.when(F.col("sube"), 0).otherwise(1)).over(w))
d.orderBy("fecha").show()
d.filter("sube").groupBy("racha").count().orderBy(F.desc("count")).show(3)
''')
resuelto(nb, "🟣", 4, "Informe con subtotales en una sola consulta", """
Calcula, en **una** consulta, las ventas por (categoría, tienda), por categoría y el total general, con una columna
legible que diga qué nivel es cada fila.
""", """
`GROUPING SETS` con los tres niveles y `grouping()` para traducir los `NULL` de subtotal a etiquetas.
""", '''
spark.sql(f"""
SELECT CASE WHEN grouping(p.categoria) = 1 THEN 'TOTAL'
            WHEN grouping(v.id_tienda) = 1 THEN 'subtotal categoría' ELSE 'detalle' END AS nivel,
       p.categoria, v.id_tienda, ROUND(SUM(v.monto), 2) AS ventas
FROM ventas_valor v JOIN {PRODUCTOS} p USING (id_producto)
GROUP BY GROUPING SETS ((p.categoria, v.id_tienda), (p.categoria), ())
ORDER BY grouping_id(p.categoria, v.id_tienda), p.categoria, v.id_tienda""").show(30)
''')

nb.md("Limpieza:")
nb.code('''
limpiar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Joins: `LEFT` + `LEFT ANTI` para huérfanos; `LEFT SEMI` para existencia; `<=>` para comparar nulos.",
    "As-of: join por rango + `row_number()`, o vigencias con `lead()` (y `RANGE_JOIN` en Databricks).",
    "Ranking: `row_number`, `rank`, `dense_rank`; *top-N* con `QUALIFY` y orden único.",
    "`lag`/`lead`, acumulados; `ROWS` cuenta filas, `RANGE` cuenta valores.",
    "`GROUPING SETS`, `ROLLUP`, `CUBE` + `grouping_id`; `max_by`, `percentile`, `FILTER`; `PIVOT`/`UNPIVOT`.",
])
nb.guardar(notebook_teoria(N))
