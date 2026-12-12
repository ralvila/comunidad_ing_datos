"""Construye el notebook de teoría del Bloque 7 · Joins."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_joins" / "B07_teoria_joins.ipynb"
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
# Bloque 7 · Joins

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante-intermedio (requiere los Bloques 5 y 6)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Escribir joins con las tres formas de la condición: nombre de columna, lista de columnas y expresión.
2. Distinguir **inner, left, right, full, left_semi, left_anti y cross**, y predecir cuántas filas devuelve cada uno.
3. Evitar las **columnas ambiguas** y entender por qué las claves **nulas** nunca coinciden.
4. Escribir joins por **varias claves**, **joins no equi** (rangos) y **self joins**.
5. Conocer las **estrategias** de join (broadcast hash, sort-merge, shuffled hash) y cuándo usar `broadcast`.
6. Reconocer el **sesgo de datos** (skew) en joins y cómo lo mitigan AQE y el *salting*.

Cubre **Developing Apache Spark DataFrame/DataSet API Applications (30 %)** y parte de **Troubleshooting and
Tuning (10 %)**.

## 📚 Contenido

1. Preparación del entorno
2. Anatomía de un join
3. Tipos de join con un ejemplo pequeño
4. Joins con datos reales: inner frente a left
5. Columnas duplicadas y ambigüedad
6. Claves nulas y eqNullSafe
7. Semi y anti joins (y la trampa de NOT IN)
8. Cross join
9. Varias claves, joins no equi y self joins
10. Estrategias de join y broadcast
11. Sesgo de datos en joins
12. Buenas prácticas, malas prácticas y tips
13. Ejercicios con soluciones explicadas
14. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
import io
from contextlib import redirect_stdout
from pyspark.sql import functions as F

ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
ventas = ventas.withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))


def plan_fisico(df):
    """Devuelve como texto el plan físico que imprime df.explain()."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        df.explain()
    return buffer.getvalue()


print("ventas:", ventas.count(), "| clientes:", clientes.count(), "| tiendas:", tiendas.count(),
      "| productos:", productos.count())
''')

nb.md(f"""
## 2. Anatomía de un join

```python
izquierda.join(derecha, on=..., how="inner")
```

| Forma de `on` | Ejemplo | Columnas clave en el resultado |
|---|---|---|
| Nombre (string) | `ventas.join(tiendas, "id_tienda")` | **Una** sola `id_tienda` |
| Lista de nombres | `a.join(b, ["pais", "ciudad"])` | Una de cada clave |
| Expresión | `ventas.join(tiendas, ventas.id_tienda == tiendas.id_tienda)` | **Las dos** `id_tienda` |
| Lista de expresiones | `a.join(b, [a.x == b.x, a.y > b.y])` | Las dos de cada clave (se combinan con AND) |

Valores de `how`{sup(1)}: `inner` (por defecto), `left` / `left_outer` / `leftouter`, `right` / `right_outer`,
`full` / `outer` / `full_outer` / `fullouter`, `left_semi` / `semi`, `left_anti` / `anti`, `cross`.

> 📝 **Examen:** si no pones `how`, el join es **inner**. Con la forma de **nombre** (o lista de nombres) la clave
> aparece una sola vez; con la forma de **expresión** aparece dos veces y tendrás que desambiguarla.
""" + refs([(1, "PySpark API: DataFrame.join", API + "DataFrame.join.html")]))

nb.md("""
## 3. Tipos de join con un ejemplo pequeño

Con dos tablas diminutas se ve todo de un vistazo. Fíjate en tres detalles: Eva no tiene departamento (`null`),
Juan apunta a un departamento que **no existe** (40) y RRHH (30) no tiene empleados.

![Tipos de join](https://spark.apache.org/images/spark-logo-trademark.png)
""".replace("![Tipos de join](https://spark.apache.org/images/spark-logo-trademark.png)\n",
            "La guía PDF del bloque tiene el diagrama de Venn de cada tipo.\n"))
nb.code('''
emp = spark.createDataFrame([(1, "Ana", 10), (2, "Luis", 20), (3, "Eva", None), (4, "Juan", 40)],
                            "id INT, nombre STRING, id_depto INT")
dep = spark.createDataFrame([(10, "Ventas"), (20, "TI"), (30, "RRHH")], "id_depto INT, depto STRING")

for how in ["inner", "left", "right", "full", "left_semi", "left_anti"]:
    r = emp.join(dep, "id_depto", how)
    print(f"--- {how}: {r.count()} filas, columnas {r.columns}")
    r.orderBy(F.col("id").asc_nulls_last()).show()
''')
nb.md("""
| how | Filas | Por qué |
|---|---|---|
| inner | 2 | Solo Ana y Luis tienen pareja |
| left | 4 | Todos los empleados; Eva y Juan con `depto` nulo |
| right | 3 | Todos los departamentos; RRHH con empleado nulo |
| full | 5 | Los 4 empleados + RRHH |
| left_semi | 2 | Ana y Luis, **solo con columnas de emp** |
| left_anti | 2 | Eva y Juan (sin pareja), solo columnas de emp |

> 💡 En `full` con la forma de **nombre**, la columna clave `id_depto` combina las dos (`coalesce`): por eso RRHH
> aparece con `id_depto = 30` aunque no tenga empleado.
""")

nb.md("""
## 4. Joins con datos reales: inner frente a left

Las ventas de los canales `web` y `app` no tienen tienda (`id_tienda` es nulo). Un **inner join** con `tiendas`
las elimina **sin avisar**. Este es uno de los errores más comunes en informes: "desaparecen" ventas.
""")
nb.code('''
total = ventas.count()
con_inner = ventas.join(tiendas, "id_tienda").count()
con_left = ventas.join(tiendas, "id_tienda", "left").count()
print(f"Ventas: {total} | inner: {con_inner} | left: {con_left}")

(ventas.join(tiendas.select("id_tienda", "nombre_tienda"), "id_tienda", "left")
       .groupBy("canal").agg(F.count("*").alias("ventas"), F.count("nombre_tienda").alias("con_tienda"))
       .orderBy("canal").show())
''')
nb.md("""
> ⚠️ Comprueba siempre el número de filas **antes y después** de un join. Si baja, perdiste filas sin pareja; si
> sube, la clave de la derecha **no era única** y las filas se multiplicaron.
""")

nb.md(f"""
## 5. Columnas duplicadas y ambigüedad

`clientes` y `tiendas` tienen **las dos** columnas `pais` y `ciudad`. Si las unes por expresión y luego pides
`pais`, Spark no sabe cuál quieres{sup(2)}.

Soluciones:

1. Unir por **nombre** cuando la clave se llama igual (aparece una sola vez).
2. Referirte a la columna a través de su DataFrame: `clientes["pais"]` o `clientes.pais`.
3. Usar **alias** de DataFrame: `c = clientes.alias("c")` y luego `F.col("c.pais")`.
4. Renombrar o seleccionar antes del join.
""" + refs([(2, "PySpark API: DataFrame.alias", API + "DataFrame.alias.html")]))
nb.code('''
mismo_lugar = clientes.join(tiendas, (clientes.pais == tiendas.pais) & (clientes.ciudad == tiendas.ciudad))
print("Columnas:", mismo_lugar.columns)
try:
    mismo_lugar.select("pais").show(2)
except Exception as e:
    print("Error esperado:", type(e).__name__, "→ referencia ambigua a 'pais'")

# Solución 1: unir por nombre (lista de columnas comunes)
print(clientes.join(tiendas, ["pais", "ciudad"]).columns)

# Solución 3: alias de DataFrame
c, t = clientes.alias("c"), tiendas.alias("t")
(c.join(t, (F.col("c.pais") == F.col("t.pais")) & (F.col("c.ciudad") == F.col("t.ciudad")))
  .select("c.id_cliente", "c.ciudad", "t.nombre_tienda").show(3))
''')

nb.md(f"""
## 6. Claves nulas y eqNullSafe

En SQL, `null = null` **no** es verdadero (es `null`). Por eso las filas con clave nula **nunca** encuentran
pareja en un join por igualdad. Si de verdad quieres que `null` empareje con `null`, usa el operador null-safe
`<=>`, que en PySpark es `eqNullSafe`{sup(3)}.
""" + refs([(3, "PySpark API: Column.eqNullSafe", API + "Column.eqNullSafe.html")]))
nb.code('''
a = spark.createDataFrame([(1, "x"), (None, "y")], "k INT, va STRING")
b = spark.createDataFrame([(1, "X"), (None, "Y")], "k INT, vb STRING")
print("Igualdad normal:", a.join(b, a.k == b.k).count(), "fila(s)")
print("eqNullSafe:     ", a.join(b, a.k.eqNullSafe(b.k)).count(), "fila(s)")
''')

nb.md("""
## 7. Semi y anti joins (y la trampa de NOT IN)

* **left_semi**: filas de la izquierda que **tienen** pareja. Es un filtro: no añade columnas ni duplica filas
  aunque haya varias parejas. Equivale a `WHERE EXISTS`.
* **left_anti**: filas de la izquierda que **no tienen** pareja. Equivale a `WHERE NOT EXISTS`.

Son la forma eficiente de responder "¿qué clientes compraron X?" o "¿qué productos nunca se vendieron?".
""")
nb.code('''
# Compras hechas en la app en diciembre de 2025
fecha = F.to_timestamp("fecha_hora")
compras_app = ventas.filter((F.col("canal") == "app") & (F.year(fecha) == 2025) & (F.month(fecha) == 12))
print("Clientes que compraron en la app en dic-2025:", clientes.join(compras_app, "id_cliente", "left_semi").count())
print("Clientes que NO compraron en la app en dic-2025:", clientes.join(compras_app, "id_cliente", "left_anti").count())

# Un inner join con la tabla de ventas MULTIPLICA las filas (algunos clientes compraron varias veces)
print("Filas con inner join:", clientes.join(compras_app, "id_cliente").count())
''')
nb.md("""
**La trampa de `NOT IN`:** en SQL, si la subconsulta contiene **algún null**, `x NOT IN (...)` nunca es verdadero
y la consulta devuelve **cero filas**. `NOT EXISTS` y `left_anti` no tienen ese problema.
""")
nb.code('''
emp.createOrReplaceTempView("emp")
spark.createDataFrame([(10,), (None,)], "id_depto INT").createOrReplaceTempView("excluir")
print("NOT IN:", spark.sql("SELECT nombre FROM emp WHERE id_depto NOT IN (SELECT id_depto FROM excluir)").count(), "filas")
print("NOT EXISTS:", spark.sql("""SELECT nombre FROM emp e
                                   WHERE NOT EXISTS (SELECT 1 FROM excluir x WHERE x.id_depto = e.id_depto)""").count(), "filas")
''')

nb.md(f"""
## 8. Cross join

El producto cartesiano combina **cada** fila de la izquierda con **cada** fila de la derecha: `n × m` filas{sup(4)}.
Útil para generar combinaciones (por ejemplo, todas las tiendas × todos los meses), peligroso con tablas grandes.
""" + refs([(4, "PySpark API: DataFrame.crossJoin", API + "DataFrame.crossJoin.html")]))
nb.code('''
meses = spark.range(1, 13).withColumnRenamed("id", "mes")
calendario = tiendas.select("id_tienda").crossJoin(meses)
print("Tiendas × meses =", tiendas.count(), "×", meses.count(), "=", calendario.count())
''')
nb.md("""
> ⚠️ Una condición de join equivocada (por ejemplo, comparar una columna consigo misma) puede producir un
> producto cartesiano accidental: 20.000 × 20.000 = 400 millones de filas.
""")

nb.md("""
## 9. Varias claves, joins no equi y self joins

* **Varias claves:** lista de nombres (`["pais", "ciudad"]`) o expresiones unidas con `&`.
* **Non-equi join:** la condición no es una igualdad, por ejemplo un rango con `between`. Spark no puede usar
  hash ni sort-merge y suele recurrir a un **broadcast nested loop join**: funciona bien si una tabla es pequeña.
* **Self join:** una tabla consigo misma, con alias para distinguir los dos lados.
""")
nb.code('''
# Join por dos claves: clientes por tienda de su misma ciudad (pais + ciudad, porque podría repetirse una ciudad)
(clientes.join(tiendas.select("pais", "ciudad", "nombre_tienda"), ["pais", "ciudad"])
         .groupBy("nombre_tienda").count().orderBy(F.desc("count")).show(3))

# Non-equi join: clasificar ventas por rangos de precio
rangos = spark.createDataFrame([(0.0, 50.0, "económico"), (50.0, 200.0, "medio"), (200.0, 1e9, "premium")],
                               "desde DOUBLE, hasta DOUBLE, gama STRING")
(ventas.join(F.broadcast(rangos), (ventas.precio_unitario >= rangos.desde) & (ventas.precio_unitario < rangos.hasta))
       .groupBy("gama").count().orderBy("gama").show())

# Self join: parejas de clientes de la misma ciudad (cada pareja una sola vez)
a, b = clientes.alias("a"), clientes.alias("b")
parejas = a.join(b, (F.col("a.ciudad") == F.col("b.ciudad")) & (F.col("a.id_cliente") < F.col("b.id_cliente")))
print("Parejas de clientes de la misma ciudad:", parejas.count())
''')

nb.md(f"""
## 10. Estrategias de join y broadcast

Spark elige **cómo** ejecutar un join según el tamaño de las tablas y el tipo de condición{sup(5)}:

| Estrategia | Cuándo | Shuffle |
|---|---|---|
| **Broadcast hash join** | Una tabla es pequeña (por defecto ≤ `spark.sql.autoBroadcastJoinThreshold`, 10 MB) | No para la tabla grande |
| **Sort-merge join** | Dos tablas grandes con condición de igualdad (por defecto) | Sí, de ambas |
| **Shuffled hash join** | Igualdad, un lado cabe en memoria por partición | Sí |
| **Broadcast nested loop** | Condiciones no equi o cross join con un lado pequeño | No |
| **Cartesian product** | Cross join sin lado pequeño | Sí, muy costoso |

Puedes **sugerir** una estrategia con `F.broadcast(df)` o con hints: `df.hint("broadcast")`, `"merge"`,
`"shuffle_hash"`, `"shuffle_replicate_nl"`{sup(6)}. Con **AQE**, Spark puede convertir un sort-merge en broadcast
en tiempo de ejecución si descubre que una tabla resultó pequeña.

> 📝 **Examen:** en un `left` join solo se puede hacer broadcast de la tabla **derecha**; en un `right` join, de la
> **izquierda**. En un `full outer` join no se puede usar broadcast hash join.
""" + refs([(5, "Spark SQL: Join Strategy Hints", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-hints.html"),
            (6, "Spark SQL Performance Tuning", "https://spark.apache.org/docs/latest/sql-performance-tuning.html")]))
nb.code('''
con_broadcast = ventas.join(F.broadcast(tiendas), "id_tienda")
plan = plan_fisico(con_broadcast)
print("¿Plan con broadcast?", "Broadcast" in plan)

con_hint = ventas.join(tiendas.hint("broadcast"), "id_tienda")
print("¿Plan con broadcast (hint)?", "Broadcast" in plan_fisico(con_hint))

try:
    print("Umbral de broadcast automático:", spark.conf.get("spark.sql.autoBroadcastJoinThreshold"))
except Exception:
    print("Umbral de broadcast automático: no se puede leer en este entorno")
''')
nb.md("""
> 💡 En Databricks serverless (Photon) los operadores del plan se llaman distinto (`PhotonBroadcastHashJoin`,
> `PhotonShuffledHashJoin`...), por eso buscamos solo la palabra `Broadcast`.
""")

nb.md(f"""
## 11. Sesgo de datos en joins

Si unas pocas claves concentran la mayoría de las filas (por ejemplo, un cliente "genérico" o `id_tienda` nulo),
la tarea que procesa esa clave tarda mucho más que el resto: **una tarea rezagada** frena toda la etapa.

Remedios:

1. **AQE skew join** (`spark.sql.adaptive.skewJoin.enabled`, activo por defecto): divide automáticamente las
   particiones sesgadas{sup(7)}.
2. **Broadcast** de la tabla pequeña: sin shuffle, no hay partición sesgada.
3. **Filtrar** las claves problemáticas (como los nulos) y procesarlas aparte.
4. **Salting:** añadir un sufijo aleatorio a la clave del lado grande y replicar el lado pequeño.
""" + refs([(7, "Spark SQL: Adaptive Query Execution", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution")]))
nb.code('''
# ¿Hay sesgo en id_tienda? Más de la mitad de las ventas tiene la clave nula
ventas.groupBy("id_tienda").count().orderBy(F.desc("count")).show(4)

# Idea de salting (con 4 "sales"): la clave nula ya no se concentra en una sola partición
sal = 4
ventas_sal = ventas.withColumn("sal", (F.rand(seed=1) * sal).cast("int"))
tiendas_sal = tiendas.crossJoin(spark.range(sal).withColumnRenamed("id", "sal"))
unido = ventas_sal.join(tiendas_sal, ["id_tienda", "sal"], "left")
print("Mismas filas que el left join normal:", unido.count() == ventas.join(tiendas, "id_tienda", "left").count())
''')

nb.md("""
## 12. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Selecciona **solo las columnas necesarias** antes del join.
* Usa la forma de **nombre** cuando la clave se llama igual en ambos lados.
* Comprueba el **conteo de filas** antes y después.
* Usa `left_semi` / `left_anti` para "existe / no existe" en lugar de inner + distinct.
* Haz **broadcast** de las tablas de dimensión pequeñas.

### ❌ Malas prácticas

* Unir sin comprobar que la clave de la derecha es **única** (multiplica filas).
* Dejar columnas duplicadas y referirse a ellas por nombre (`AMBIGUOUS_REFERENCE`).
* `NOT IN` con subconsultas que pueden tener nulos.
* Forzar `broadcast` de una tabla grande: puede agotar la memoria del driver y de los executors.
* Cross joins accidentales por una condición mal escrita.

### 💡 Tips para el examen

* `how` por defecto: `inner`.
* `left_semi` y `left_anti` solo devuelven columnas de la izquierda.
* Las claves nulas no emparejan; `eqNullSafe` sí.
* Broadcast hash join: sin shuffle de la tabla grande; umbral `spark.sql.autoBroadcastJoinThreshold` (10 MB).
* Sort-merge join es la estrategia por defecto para dos tablas grandes.
""")

nb.md("## 13. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Ventas con nombre de tienda

Añade a cada venta el `nombre_tienda` **sin perder** las ventas online. Las ventas sin tienda deben mostrar
`"Online"`. Cuenta ventas por `nombre_tienda` y muestra las 5 primeras por cantidad de ventas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un `left` join conserva las ventas sin tienda; `coalesce` sustituye el `null` por `"Online"`. Seleccionamos de
`tiendas` solo las dos columnas que necesitamos y la marcamos para broadcast porque es pequeña.
</details>""")
nb.code('''
(ventas.join(F.broadcast(tiendas.select("id_tienda", "nombre_tienda")), "id_tienda", "left")
       .withColumn("nombre_tienda", F.coalesce("nombre_tienda", F.lit("Online")))
       .groupBy("nombre_tienda").count()
       .orderBy(F.desc("count")).show(5))
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Clientes sin compras de libros en 2025

¿Cuántos clientes **no** compraron ningún producto de la categoría `Libros` durante 2025? Muestra 5 de ellos con
su país.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Primero obtenemos las ventas de libros de 2025 con un `left_semi` contra los productos filtrados (sin añadir
columnas). Después, un `left_anti` de clientes contra esas ventas da los clientes sin ninguna compra.
</details>""")
nb.code('''
libros = productos.filter(F.col("categoria") == "Libros").select("id_producto")
ventas_libros = (ventas.filter(F.year(F.to_timestamp("fecha_hora")) == 2025)
                       .join(libros, "id_producto", "left_semi"))
sin_libros = clientes.join(ventas_libros, "id_cliente", "left_anti")
print("Clientes sin compras de libros en 2025:", sin_libros.count())
sin_libros.select("id_cliente", "nombre", "pais").orderBy("id_cliente").show(5)
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Productos que se vendieron por debajo del precio de catálogo

Une ventas y productos y cuenta, por categoría, cuántas ventas tienen `precio_unitario` (de la venta) **menor**
que el `precio_unitario` del catálogo. Ojo: las dos tablas tienen una columna `precio_unitario`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Para evitar la ambigüedad renombramos la columna del catálogo **antes** del join. Así el resultado tiene
`precio_unitario` (venta) y `precio_catalogo` sin conflicto.
</details>""")
nb.code('''
catalogo = productos.select("id_producto", "categoria", F.col("precio_unitario").alias("precio_catalogo"))
(ventas.join(catalogo, "id_producto")
       .withColumn("rebajada", F.col("precio_unitario") < F.col("precio_catalogo"))
       .groupBy("categoria")
       .agg(F.count("*").alias("ventas"), F.count(F.when(F.col("rebajada"), 1)).alias("rebajadas"))
       .orderBy("categoria").show())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Tiendas frente a la media de su país

Para cada tienda física calcula su total neto y compáralo con el **promedio de las tiendas de su país**. Muestra
`nombre_tienda`, `pais`, `total`, `promedio_pais` y `indice` (`total / promedio_pais`, 2 decimales), ordenado por
índice descendente. Comprueba en el plan que el join final usa broadcast.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

1. Inner join ventas–tiendas (aquí sí queremos solo ventas físicas) y agregamos por tienda.
2. Agregamos ese resultado por país para obtener el promedio.
3. Unimos los dos agregados por `pais`. El agregado por país tiene 6 filas: lo marcamos con `broadcast`.

En el Bloque 10 verás que una **función de ventana** (`avg(...).over(Window.partitionBy("pais"))`) hace lo
mismo sin el segundo join.
</details>""")
nb.code('''
por_tienda = (ventas.join(tiendas, "id_tienda")
                    .groupBy("id_tienda", "nombre_tienda", "pais")
                    .agg(F.round(F.sum("neto"), 2).alias("total")))
por_pais = por_tienda.groupBy("pais").agg(F.round(F.avg("total"), 2).alias("promedio_pais"))
informe = (por_tienda.join(F.broadcast(por_pais), "pais")
                     .withColumn("indice", F.round(F.col("total") / F.col("promedio_pais"), 2))
                     .select("nombre_tienda", "pais", "total", "promedio_pais", "indice")
                     .orderBy(F.desc("indice")))
informe.show(5)
print("Tiendas en el informe:", informe.count(), "| ¿Broadcast en el plan?", "Broadcast" in plan_fisico(informe))
''')

nb.md("""
## 14. Resumen

* `df.join(otro, on, how)`; `how` por defecto `inner`.
* Con `on` por nombre la clave aparece una vez; con expresión, dos (desambigua con alias o `df["col"]`).
* inner, left, right, full, left_semi (filtro "existe"), left_anti ("no existe"), cross (n × m).
* Las claves nulas no emparejan; `eqNullSafe` (`<=>`) sí. `NOT IN` con nulos devuelve cero filas.
* Non-equi joins y self joins con alias.
* Estrategias: broadcast hash (tabla pequeña), sort-merge (por defecto), shuffled hash, nested loop.
* Sesgo: AQE skew join, broadcast, filtrar claves problemáticas, salting.

**Siguiente:** `B07_ejercicios.ipynb`, `B07_guia_teorica.pdf` y `B07_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
