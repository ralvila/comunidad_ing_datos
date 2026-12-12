"""Construye el notebook de teoría del Bloque 10 · Window functions."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_window_functions" / "B10_teoria_window_functions.ipynb"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 10 · Window functions

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere el Bloque 6)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué es una **ventana** y en qué se diferencia de un `groupBy`.
2. Definir ventanas con `Window.partitionBy(...).orderBy(...)` y en SQL con `OVER (PARTITION BY ... ORDER BY ...)`.
3. Usar funciones de **ranking**: `row_number`, `rank`, `dense_rank`, `percent_rank`, `ntile`.
4. Usar funciones **analíticas**: `lag`, `lead`, `first`, `last`, `nth_value`.
5. Calcular **agregados móviles y acumulados** con **marcos** (`rowsBetween`, `rangeBetween`).
6. Resolver patrones clásicos: **top-N por grupo**, **último registro** por clave, **diferencias** con el periodo
   anterior y **sesiones**.

Cubre **Developing Apache Spark DataFrame/DataSet API Applications (30 %)** y **Using Spark SQL (20 %)**.

## 📚 Contenido

1. Preparación del entorno
2. groupBy frente a ventanas
3. Definir una ventana
4. Funciones de ranking
5. Top-N por grupo y deduplicación
6. lag y lead
7. Marcos: rowsBetween y rangeBetween
8. El marco por defecto (y la trampa de last)
9. Ventanas en SQL
10. Rendimiento de las ventanas
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
ventas = (ventas.withColumn("ts", F.to_timestamp("fecha_hora"))
                .withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2)))

# Una tabla pequeña para ver cada función con claridad
notas = spark.createDataFrame([
    ("A", "Ana", 90), ("A", "Luis", 85), ("A", "Eva", 85), ("A", "Juan", 70),
    ("B", "Sara", 95), ("B", "Tomás", 80), ("B", "Rita", 80), ("B", "Pablo", 80), ("B", "Inés", 60)],
    "grupo STRING, alumno STRING, nota INT")
notas.show()
''')

nb.md(f"""
## 2. groupBy frente a ventanas

* `groupBy` **colapsa** cada grupo en una fila.
* Una **window function** calcula un valor **para cada fila** usando las filas de su ventana, **sin colapsar**{sup(1)}.

Por eso con una ventana puedes poner, en la misma fila, la nota de un alumno y el promedio de su grupo.
""" + refs([(1, "PySpark API: Window", API + "Window.html")]))
nb.code('''
notas.groupBy("grupo").agg(F.avg("nota").alias("promedio")).show()

por_grupo = Window.partitionBy("grupo")
notas.withColumn("promedio_grupo", F.round(F.avg("nota").over(por_grupo), 1)) \\
     .withColumn("diferencia", F.col("nota") - F.col("promedio_grupo")).show()
''')

nb.md("""
## 3. Definir una ventana

```python
from pyspark.sql.window import Window

w = (Window.partitionBy("grupo")        # en qué grupos se divide (opcional)
           .orderBy(F.desc("nota"))     # orden dentro de cada grupo (obligatorio para ranking, lag, lead)
           .rowsBetween(Window.unboundedPreceding, Window.currentRow))   # marco (opcional)

F.funcion(...).over(w)
```

| Pieza | Para qué |
|---|---|
| `partitionBy` | Divide las filas en grupos independientes. Sin él, **todas** las filas forman una sola ventana |
| `orderBy` | Ordena dentro de cada grupo |
| `rowsBetween` / `rangeBetween` | Qué filas, alrededor de la actual, entran en el cálculo |

> ⚠️ Una ventana **sin `partitionBy`** obliga a mover **todos** los datos a una sola partición. Spark lo avisa con
> `No Partition Defined for Window operation!`. Con datos grandes es lentísimo o falla por memoria.
""")

nb.md(f"""
## 4. Funciones de ranking

Requieren `orderBy`{sup(2)}:

| Función | Empates | Ejemplo con notas 90, 85, 85, 70 |
|---|---|---|
| `row_number()` | Números distintos (desempate arbitrario) | 1, 2, 3, 4 |
| `rank()` | Mismo puesto, **deja huecos** | 1, 2, 2, 4 |
| `dense_rank()` | Mismo puesto, **sin huecos** | 1, 2, 2, 3 |
| `percent_rank()` | `(rank - 1) / (filas - 1)` | 0.0, 0.33, 0.33, 1.0 |
| `ntile(n)` | Reparte en `n` cubetas lo más iguales posible | |
| `cume_dist()` | Fracción de filas con valor ≤ al actual | 0.25, 0.75, 0.75, 1.0 |

> 📝 **Examen:** la diferencia entre `rank` y `dense_rank` es la pregunta más típica de ventanas.
""" + refs([(2, "PySpark API: functions.rank", API + "functions.rank.html")]))
nb.code('''
w = Window.partitionBy("grupo").orderBy(F.desc("nota"))
(notas.withColumn("row_number", F.row_number().over(w))
      .withColumn("rank", F.rank().over(w))
      .withColumn("dense_rank", F.dense_rank().over(w))
      .withColumn("percent_rank", F.round(F.percent_rank().over(w), 2))
      .withColumn("ntile_2", F.ntile(2).over(w))
      .orderBy("grupo", F.desc("nota"), "alumno")
      .show())
''')
nb.md("""
> ⚠️ `row_number` con empates (Luis y Eva tienen 85) asigna 2 y 3 **de forma no determinista**. Si necesitas un
> resultado estable, añade un criterio de desempate: `orderBy(F.desc("nota"), "alumno")`.
""")

nb.md("""
## 5. Top-N por grupo y deduplicación

Dos de los usos más frecuentes en el trabajo diario:

* **Top-N por grupo:** numerar con `row_number` (o `dense_rank` si quieres incluir empates) y filtrar `<= N`.
* **Quedarse con el último registro de cada clave:** `row_number` ordenando por fecha descendente y filtrar `== 1`.
  Es la forma correcta de deduplicar cuando `dropDuplicates` (que conserva una fila cualquiera) no basta.
""")
nb.code('''
# Los 3 productos más vendidos (en unidades) de cada categoría
unidades = (ventas.join(productos.select("id_producto", "nombre", "categoria"), "id_producto")
                  .groupBy("categoria", "id_producto", "nombre").agg(F.sum("cantidad").alias("unidades")))
w_cat = Window.partitionBy("categoria").orderBy(F.desc("unidades"), "id_producto")
(unidades.withColumn("puesto", F.row_number().over(w_cat))
         .filter(F.col("puesto") <= 3)
         .orderBy("categoria", "puesto").show(15, truncate=False))

# La última compra de cada cliente
w_cli = Window.partitionBy("id_cliente").orderBy(F.desc("ts"), F.desc("id_venta"))
ultima = ventas.withColumn("rn", F.row_number().over(w_cli)).filter(F.col("rn") == 1).drop("rn")
print("Filas (una por cliente):", ultima.count())
ultima.select("id_cliente", "ts", "canal", "neto").orderBy("id_cliente").show(5)
''')

nb.md(f"""
## 6. lag y lead

* `lag(col, n, defecto)`: valor de `n` filas **antes** en la ventana (por defecto `n = 1`).
* `lead(col, n, defecto)`: valor de `n` filas **después**{sup(3)}.

Sirven para comparar con el periodo anterior (crecimiento mes a mes), calcular tiempo entre eventos, detectar
cambios de estado, etc. La primera fila de cada partición no tiene anterior: `lag` devuelve `null` (o el
valor por defecto).
""" + refs([(3, "PySpark API: functions.lag", API + "functions.lag.html")]))
nb.code('''
mensual = (ventas.groupBy(F.date_trunc("month", "ts").alias("mes")).agg(F.round(F.sum("neto"), 2).alias("total")))
w_mes = Window.orderBy("mes")     # sin partitionBy: aquí son solo 24 filas, no pasa nada
(mensual.withColumn("anterior", F.lag("total").over(w_mes))
        .withColumn("crecimiento_pct", F.round(100 * (F.col("total") - F.col("anterior")) / F.col("anterior"), 1))
        .withColumn("siguiente", F.lead("total").over(w_mes))
        .orderBy("mes").show(6))

# Días entre compras consecutivas de cada cliente
w_c = Window.partitionBy("id_cliente").orderBy("ts", "id_venta")
entre = ventas.withColumn("dias_desde_anterior", F.datediff("ts", F.lag("ts").over(w_c)))
entre.select("id_cliente", "ts", "dias_desde_anterior").filter("id_cliente = 1").orderBy("ts").show(5)
print("Promedio de días entre compras:", round(entre.agg(F.avg("dias_desde_anterior")).first()[0], 1))
''')

nb.md(f"""
## 7. Marcos: rowsBetween y rangeBetween

El **marco** (*frame*) define qué filas, relativas a la actual, entran en una agregación sobre la ventana{sup(4)}:

| Límite | Significado |
|---|---|
| `Window.unboundedPreceding` | Desde la primera fila de la partición |
| `Window.currentRow` (`0`) | La fila actual |
| `-n` / `n` | `n` filas (o unidades de valor) antes / después |
| `Window.unboundedFollowing` | Hasta la última fila de la partición |

* **`rowsBetween`** cuenta **filas físicas**: `rowsBetween(-2, 0)` = la fila actual y las 2 anteriores.
* **`rangeBetween`** cuenta **valores** de la columna de orden: `rangeBetween(-7, 0)` sobre un número de día =
  todas las filas cuyos valores estén entre 7 unidades antes y el actual (pueden ser muchas filas o ninguna).
  Las filas con el **mismo valor** de orden entran todas juntas.
""" + refs([(4, "PySpark API: WindowSpec.rowsBetween", API + "WindowSpec.rowsBetween.html")]))
nb.code('''
diario = (ventas.filter(F.year("ts") == 2025)
                .groupBy(F.to_date("ts").alias("dia")).agg(F.round(F.sum("neto"), 2).alias("total")))

w_acum = Window.orderBy("dia").rowsBetween(Window.unboundedPreceding, Window.currentRow)
w_movil = Window.orderBy("dia").rowsBetween(-6, 0)                        # 7 filas: hoy y 6 anteriores
dia_num = F.datediff("dia", F.lit("2025-01-01"))
w_rango = Window.orderBy(dia_num).rangeBetween(-6, 0)                      # 7 DÍAS de calendario

(diario.withColumn("acumulado", F.round(F.sum("total").over(w_acum), 2))
       .withColumn("media_7_filas", F.round(F.avg("total").over(w_movil), 2))
       .withColumn("media_7_dias", F.round(F.avg("total").over(w_rango), 2))
       .orderBy("dia").show(9))
''')
nb.md("""
> 💡 Si todos los días tienen ventas, `media_7_filas` y `media_7_dias` coinciden. Si faltara un día, la versión con
> filas tomaría un día de más hacia atrás, mientras que la de rango respeta la semana de calendario.
""")

nb.md("""
## 8. El marco por defecto (y la trampa de last)

Si **no** indicas marco:

| ¿La ventana tiene `orderBy`? | Marco por defecto |
|---|---|
| No | Toda la partición (`unboundedPreceding` a `unboundedFollowing`) |
| Sí | `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` (**acumulado** hasta la fila actual, empates incluidos) |

Consecuencias:

* `F.sum("x").over(Window.partitionBy("g").orderBy("fecha"))` es un **total acumulado**, no el total del grupo.
* `F.last("x").over(Window.partitionBy("g").orderBy("fecha"))` devuelve **la fila actual** (o la última de sus
  empates), no la última del grupo. Para el último de verdad, amplía el marco hasta `unboundedFollowing`.
""")
nb.code('''
w_orden = Window.partitionBy("grupo").orderBy("nota")
w_todo = w_orden.rowsBetween(Window.unboundedPreceding, Window.unboundedFollowing)
(notas.withColumn("suma_sin_orden", F.sum("nota").over(Window.partitionBy("grupo")))
      .withColumn("suma_con_orden", F.sum("nota").over(w_orden))
      .withColumn("last_por_defecto", F.last("alumno").over(w_orden))
      .withColumn("last_marco_completo", F.last("alumno").over(w_todo))
      .orderBy("grupo", "nota", "alumno").show())
''')
nb.md("""
> 📝 **Examen:** fíjate en el grupo B: Tomás, Rita y Pablo tienen 80. Con el marco RANGE por defecto, los tres ven
> la misma `suma_con_orden` (los empates entran juntos). Y `last_por_defecto` les da a los tres el **mismo** alumno:
> el último de los empatados, cuál de ellos sea depende del orden interno y **no es determinista**.
""")

nb.md(f"""
## 9. Ventanas en SQL

La misma lógica en SQL usa `OVER`{sup(5)}:

```sql
SELECT grupo, alumno, nota,
       RANK() OVER (PARTITION BY grupo ORDER BY nota DESC) AS puesto,
       SUM(nota) OVER (PARTITION BY grupo ORDER BY nota
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado
FROM notas
```

**Databricks** admite además la cláusula **`QUALIFY`**, que filtra por el resultado de una ventana sin subconsulta.
Apache Spark de código abierto no la incluye: allí se usa una subconsulta o un filtro posterior.
""" + refs([(5, "Spark SQL: Window Functions", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html")]))
nb.code('''
notas.createOrReplaceTempView("notas")
spark.sql("""
    SELECT grupo, alumno, nota,
           RANK() OVER (PARTITION BY grupo ORDER BY nota DESC) AS puesto,
           SUM(nota) OVER (PARTITION BY grupo ORDER BY nota
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado
    FROM notas
    ORDER BY grupo, nota DESC, alumno
""").show()

try:
    spark.sql("""SELECT grupo, alumno, nota FROM notas
                 QUALIFY ROW_NUMBER() OVER (PARTITION BY grupo ORDER BY nota DESC, alumno) = 1""").show()
except Exception as e:
    print("QUALIFY no existe en Apache Spark de código abierto (sí en Databricks):", type(e).__name__)
''')

nb.md("""
## 10. Rendimiento de las ventanas

* Una ventana con `partitionBy` provoca un **shuffle** por las columnas de partición y un **ordenamiento** dentro de
  cada partición (`Window` en el plan físico, precedido de `Exchange` y `Sort`).
* Varias ventanas con la **misma** especificación se calculan en un solo paso; con especificaciones distintas,
  Spark puede necesitar varios shuffles y ordenamientos.
* Particiones de ventana muy desiguales (un cliente con millones de filas) causan **sesgo**.
* Si solo necesitas un agregado por grupo, `groupBy` + `join` puede ser más barato que una ventana sin orden.
""")
nb.code('''
import io
from contextlib import redirect_stdout
buffer = io.StringIO()
with redirect_stdout(buffer):
    notas.withColumn("r", F.rank().over(Window.partitionBy("grupo").orderBy("nota"))).explain()
plan = buffer.getvalue()
print("¿Hay operador Window en el plan?", "Window" in plan)
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Define la ventana **una vez** (`w = Window...`) y reutilízala.
* Añade **desempates** en `orderBy` cuando el resultado deba ser determinista.
* Usa `row_number` + filtro para top-N y "último registro".
* Indica el **marco** explícitamente cuando no quieras el comportamiento por defecto.

### ❌ Malas prácticas

* Ventanas **sin `partitionBy`** sobre tablas grandes.
* `last()` con el marco por defecto esperando el último valor del grupo.
* `rangeBetween` con columnas de orden no numéricas sin convertirlas (fechas → número de días).
* Muchas especificaciones de ventana distintas en la misma consulta sin necesidad.

### 💡 Tips para el examen

* `rank` deja huecos; `dense_rank` no; `row_number` no repite.
* Con `orderBy` y sin marco, los agregados son **acumulados** (marco RANGE hasta la fila actual).
* `lag` mira hacia atrás; `lead`, hacia adelante; la primera fila de `lag` es `null`.
* `rowsBetween` cuenta filas; `rangeBetween` cuenta valores.
* `Window.unboundedPreceding`, `Window.currentRow`, `Window.unboundedFollowing`.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Peso de cada canal

Calcula el total neto por `canal` y, en la misma tabla, el **porcentaje** que representa cada canal sobre el total
general (2 decimales), usando una ventana en lugar de un segundo `groupBy`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Tras agregar por canal quedan 3 filas. Una ventana vacía (`Window.partitionBy()`) abarca todas las filas y da el
total general en cada una. Aquí no hay problema de rendimiento porque son solo 3 filas.
</details>""")
nb.code('''
por_canal = ventas.groupBy("canal").agg(F.round(F.sum("neto"), 2).alias("total"))
(por_canal.withColumn("pct", F.round(100 * F.col("total") / F.sum("total").over(Window.partitionBy()), 2))
          .orderBy(F.desc("total")).show())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Ranking de clientes por país

Para cada `pais`, muestra los 3 clientes que más gastaron (total neto) usando `dense_rank`, de modo que los empates
compartan puesto. Incluye nombre y apellido.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Primero agregamos por cliente (una fila por cliente), después unimos con `clientes` para el país y el nombre, y
aplicamos `dense_rank` por país. Filtrar `<= 3` con `dense_rank` puede devolver más de 3 filas si hay empates.
</details>""")
nb.code('''
gasto = ventas.groupBy("id_cliente").agg(F.round(F.sum("neto"), 2).alias("total"))
w_pais = Window.partitionBy("pais").orderBy(F.desc("total"))
(gasto.join(clientes.select("id_cliente", "nombre", "apellido", "pais"), "id_cliente")
      .withColumn("puesto", F.dense_rank().over(w_pais))
      .filter(F.col("puesto") <= 3)
      .orderBy("pais", "puesto").show(18, truncate=False))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Crecimiento mensual por canal

Calcula el total neto mensual de cada canal en 2025 y su variación porcentual respecto al mes anterior **del mismo
canal**. Muestra el mes con mayor crecimiento de cada canal.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`lag` sobre una ventana particionada por canal y ordenada por mes compara cada mes con el anterior del mismo canal.
Para quedarnos con el mejor mes usamos una **segunda** ventana con `row_number` sobre el crecimiento (los nulos del
primer mes quedan al final con `desc_nulls_last`).
</details>""")
nb.code('''
m = (ventas.filter(F.year("ts") == 2025)
           .groupBy("canal", F.month("ts").alias("mes")).agg(F.round(F.sum("neto"), 2).alias("total")))
w1 = Window.partitionBy("canal").orderBy("mes")
crec = m.withColumn("crec_pct", F.round(100 * (F.col("total") / F.lag("total").over(w1) - 1), 1))
w2 = Window.partitionBy("canal").orderBy(F.col("crec_pct").desc_nulls_last())
crec.withColumn("rn", F.row_number().over(w2)).filter("rn = 1").drop("rn").orderBy("canal").show()
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Rachas de compra (gaps and islands)

Una **racha** es una serie de meses **consecutivos** en los que un cliente compró al menos una vez. Calcula, para
cada cliente, la racha más larga en meses y muestra los 5 clientes con las rachas más largas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Técnica clásica de *gaps and islands*:

1. Una fila por cliente y mes con compras; convertimos el mes en un número consecutivo (`anio * 12 + mes`).
2. `row_number` por cliente ordenado por ese número. En una racha, número y `row_number` crecen a la vez, así que
   su **diferencia es constante** dentro de la racha y cambia al haber un hueco.
3. Agrupamos por cliente y esa diferencia (el identificador de la isla) y contamos meses.
</details>""")
nb.code('''
meses = (ventas.select("id_cliente", (F.year("ts") * 12 + F.month("ts")).alias("n_mes")).distinct())
w_r = Window.partitionBy("id_cliente").orderBy("n_mes")
islas = meses.withColumn("isla", F.col("n_mes") - F.row_number().over(w_r))
rachas = islas.groupBy("id_cliente", "isla").agg(F.count("*").alias("meses_seguidos"))
mejor = rachas.groupBy("id_cliente").agg(F.max("meses_seguidos").alias("racha_max"))
mejor.orderBy(F.desc("racha_max"), "id_cliente").show(5)
mejor.groupBy("racha_max").count().orderBy("racha_max").show()
''')

nb.md("""
## 13. Resumen

* Ventana = cálculo por fila sobre un grupo de filas, sin colapsar: `F.funcion().over(w)`.
* `Window.partitionBy(...).orderBy(...).rowsBetween(...)`; sin `partitionBy` todo va a una partición.
* Ranking: `row_number`, `rank` (huecos), `dense_rank` (sin huecos), `percent_rank`, `ntile`, `cume_dist`.
* Analíticas: `lag`, `lead`, `first`, `last`, `nth_value`.
* Marcos: `rowsBetween` (filas) y `rangeBetween` (valores); con `orderBy` el marco por defecto es acumulado.
* Patrones: top-N, último registro, variación con el periodo anterior, gaps and islands.
* SQL: `OVER (PARTITION BY ... ORDER BY ... ROWS BETWEEN ...)` y `QUALIFY`.

**Siguiente:** `B10_ejercicios.ipynb`, `B10_guia_teorica.pdf` y `B10_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
