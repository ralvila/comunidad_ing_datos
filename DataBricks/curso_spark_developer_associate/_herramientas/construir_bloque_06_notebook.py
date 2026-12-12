"""Construye el notebook de teoría del Bloque 6 · Transformaciones avanzadas."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_transformaciones_avanzadas" / "B06_teoria_transformaciones_avanzadas.ipynb"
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
# Bloque 6 · Transformaciones avanzadas

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante-intermedio (requiere el Bloque 5)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Agrupar con **`groupBy`** y calcular varias **agregaciones** a la vez con `agg`.
2. Conocer las **funciones de agregación** más usadas: conteos, sumas, promedios, listas, conjuntos, `max_by`,
   percentiles y agregaciones condicionales.
3. Girar datos con **`pivot`** y calcular subtotales con **`rollup`** y **`cube`**.
4. Combinar DataFrames con **`union`**, **`unionByName`**, `intersect` y `exceptAll`, conociendo sus trampas.
5. Usar **`distinct`**, `countDistinct` y `approx_count_distinct`.
6. Calcular **funciones estadísticas** (desviación, varianza, correlación, asimetría).
7. Escribir **expresiones** y **lógica condicional** con `when`/`otherwise`, `expr`, `greatest`, `least`.
8. Organizar **transformaciones complejas** reutilizables con `DataFrame.transform`.

Cubre **Developing Apache Spark DataFrame/DataSet API Applications (30 %)**.

## 📚 Contenido

1. Preparación del entorno
2. groupBy y agg
3. Funciones de agregación
4. Agregaciones condicionales
5. pivot, rollup y cube
6. Combinar DataFrames: union y compañía
7. distinct y conteos de distintos
8. Funciones estadísticas
9. Operaciones entre columnas y expresiones
10. Transformaciones complejas reutilizables
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import functions as F

ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")

# Columna de importe neto que usaremos en todo el bloque
ventas = ventas.withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))
print("Listo. Columnas de ventas:", ventas.columns)
''')

# 2
nb.md(f"""
## 2. groupBy y agg

`groupBy(cols)` devuelve un objeto **`GroupedData`** (todavía no es un DataFrame). Sobre él aplicas una
agregación{sup(1)}:

| Forma | Ejemplo | Nombre de la columna resultante |
|---|---|---|
| Atajo | `groupBy("canal").count()` | `count` |
| Atajo | `groupBy("canal").sum("neto")` | `sum(neto)` |
| `agg` con funciones | `groupBy("canal").agg(F.sum("neto").alias("total"))` | `total` |
| `agg` con diccionario | `groupBy("canal").agg({{"neto": "sum", "cantidad": "max"}})` | `sum(neto)`, `max(cantidad)` |
| Sin agrupar | `ventas.agg(F.sum("neto"))` | Una sola fila con el total general |

> 📝 **Examen:** con el diccionario **no** puedes poner alias ni repetir la misma columna con dos funciones.
> La forma con funciones (`F.sum(...).alias(...)`) es la más flexible y la más usada.

> ⚠️ `groupBy` es una transformación **wide**: provoca un shuffle (Bloque 2).
""" + refs([(1, "PySpark API: GroupedData", API + "GroupedData.html")]))
nb.code('''
print(type(ventas.groupBy("canal")).__name__)

ventas.groupBy("canal").count().orderBy("canal").show()

(ventas.groupBy("canal", "metodo_pago")
       .agg(F.count("*").alias("ventas"),
            F.round(F.sum("neto"), 2).alias("total"),
            F.round(F.avg("neto"), 2).alias("ticket_promedio"),
            F.max("cantidad").alias("max_cantidad"))
       .orderBy("canal", F.desc("total"))
       .show(6))

ventas.groupBy("canal").agg({"neto": "sum", "cantidad": "max"}).orderBy("canal").show()
ventas.agg(F.round(F.sum("neto"), 2).alias("total_general")).show()
''')

# 3
nb.md(f"""
## 3. Funciones de agregación

| Función | Qué calcula | Nulos |
|---|---|---|
| `count("*")` / `count(F.lit(1))` | Filas | Cuenta todas |
| `count("col")` | Valores **no nulos** de la columna | Los ignora |
| `countDistinct("col")` / `count_distinct` | Valores distintos (exacto) | Los ignora |
| `approx_count_distinct("col", rsd)` | Distintos aproximado (HyperLogLog++) | Los ignora |
| `sum`, `avg`/`mean`, `min`, `max` | Lo obvio | Los ignoran |
| `first`, `last` | Primer/último valor **según el orden de llegada** (no determinista) | `ignorenulls=False` por defecto |
| `collect_list("col")` | Lista con todos los valores (con duplicados) | Los ignora |
| `collect_set("col")` | Conjunto sin duplicados (orden no garantizado) | Los ignora |
| `max_by("x", "y")` / `min_by` | El valor de `x` en la fila con el `y` máximo/mínimo | |
| `percentile_approx("col", 0.5)` / `median` | Percentil aproximado / mediana | Los ignora |
| `count_if(cond)` | Filas que cumplen la condición (Spark 3.5+) | |
| `sum_distinct("col")` | Suma de valores distintos | |

> ⚠️ `avg` ignora los nulos: el promedio de `[10, null, 20]` es **15**, no 10. Si quieres contar los nulos como
> cero, usa `F.avg(F.coalesce("col", F.lit(0)))`{sup(2)}.

> ⚠️ `collect_list` y `collect_set` traen **todos** los valores del grupo a una sola fila: con grupos enormes
> pueden agotar la memoria.
""" + refs([(2, "Spark SQL: funciones de agregación", "https://spark.apache.org/docs/latest/api/sql/index.html")]))
nb.code('''
(clientes.groupBy("pais")
         .agg(F.count("*").alias("clientes"),
              F.count("email").alias("con_email"),
              F.round(F.avg("edad"), 1).alias("edad_promedio"),
              F.countDistinct("ciudad").alias("ciudades"),
              F.collect_set("segmento").alias("segmentos"),
              F.max_by("id_cliente", "edad").alias("id_del_mayor"),
              F.percentile_approx("edad", 0.5).alias("mediana_edad"))
         .orderBy("pais")
         .show(truncate=False))

# avg ignora nulos
demo = spark.createDataFrame([(10,), (None,), (20,)], "x INT")
demo.agg(F.avg("x").alias("avg_ignora_nulos"), F.avg(F.coalesce("x", F.lit(0))).alias("avg_nulos_como_0"),
         F.count("*").alias("filas"), F.count("x").alias("no_nulos")).show()
''')

# 4
nb.md("""
## 4. Agregaciones condicionales

Para calcular varias métricas "filtradas" en una sola pasada, combina una agregación con **`when`**:

```python
ventas.groupBy("canal").agg(
    F.sum(F.when(F.col("metodo_pago") == "efectivo", F.col("neto")).otherwise(0)).alias("neto_efectivo"),
    F.count(F.when(F.col("descuento") > 0, 1)).alias("ventas_con_descuento"),   # count ignora los null
    F.count_if(F.col("cantidad") >= 5).alias("ventas_grandes"),
)
```

Es mucho más eficiente que filtrar y agrupar varias veces (un job por métrica).
""")
nb.code('''
(ventas.groupBy("canal")
       .agg(F.round(F.sum(F.when(F.col("metodo_pago") == "efectivo", F.col("neto")).otherwise(0)), 2).alias("neto_efectivo"),
            F.count(F.when(F.col("descuento") > 0, 1)).alias("con_descuento"),
            F.expr("count_if(cantidad >= 5)").alias("grandes"),
            F.round(100 * F.avg(F.when(F.col("descuento") > 0, 1).otherwise(0)), 1).alias("pct_con_descuento"))
       .orderBy("canal")
       .show())
''')

# 5
nb.md(f"""
## 5. pivot, rollup y cube

**`pivot`** convierte los valores de una columna en columnas{sup(3)}:

```python
ventas.groupBy("canal").pivot("metodo_pago").agg(F.sum("neto"))
ventas.groupBy("canal").pivot("metodo_pago", ["efectivo", "transferencia"]).agg(F.sum("neto"))  # más rápido
```

> 💡 Si das la **lista de valores**, Spark evita un job extra para descubrirlos y controlas el orden de columnas.

**`rollup`** y **`cube`** agregan con **subtotales**:

| Método | Grupos que calcula para (a, b) |
|---|---|
| `groupBy("a", "b")` | (a, b) |
| `rollup("a", "b")` | (a, b), (a), () → subtotales jerárquicos y total |
| `cube("a", "b")` | (a, b), (a), (b), () → todas las combinaciones |

En las filas de subtotal, la columna "agregada" aparece como `null`. `F.grouping("a")` vale 1 en esas filas.
""" + refs([(3, "PySpark API: GroupedData.pivot", API + "GroupedData.pivot.html")]))
nb.code('''
(ventas.groupBy("canal")
       .pivot("metodo_pago", ["efectivo", "tarjeta_credito", "tarjeta_debito", "transferencia", "billetera_digital"])
       .agg(F.round(F.sum("neto"), 0))
       .orderBy("canal")
       .show())

(ventas.rollup("canal", "metodo_pago")
       .agg(F.count("*").alias("ventas"), F.grouping("metodo_pago").alias("es_subtotal"))
       .orderBy(F.col("canal").asc_nulls_last(), F.col("metodo_pago").asc_nulls_last())
       .show(20))
''')

# 6
nb.md(f"""
## 6. Combinar DataFrames: union y compañía

| Método | Qué hace | Duplicados | Empareja columnas por |
|---|---|---|---|
| `union(otro)` / `unionAll` | Apila filas | **Conserva** (como `UNION ALL` de SQL) | **Posición** |
| `unionByName(otro)` | Apila filas | Conserva | **Nombre** |
| `unionByName(otro, allowMissingColumns=True)` | Apila y rellena con `null` las columnas que faltan | Conserva | Nombre |
| `intersect(otro)` | Filas presentes en ambos | Elimina | Posición |
| `intersectAll(otro)` | Intersección respetando duplicados | Conserva | Posición |
| `subtract(otro)` | Filas de este que no están en el otro | Elimina | Posición |
| `exceptAll(otro)` | Diferencia respetando duplicados | Conserva | Posición |

> ⚠️ **Trampa clásica del examen:** `union` empareja **por posición**, no por nombre. Si las columnas están en
> distinto orden, los valores se mezclan sin error (si los tipos son compatibles). Con tipos incompatibles, en
> modo ANSI la consulta falla. Usa **`unionByName`**{sup(4)}.

> 💡 `union` **no** elimina duplicados. Para el `UNION` de SQL usa `union(...).distinct()`.
""" + refs([(4, "PySpark API: DataFrame.unionByName", API + "DataFrame.unionByName.html")]))
nb.code('''
a = spark.createDataFrame([(1, "Bogotá"), (2, "Lima")], ["id", "ciudad"])
b = spark.createDataFrame([("Quito", 3), ("Lima", 2)], ["ciudad", "id"])   # mismas columnas, otro orden
c = spark.createDataFrame([(4,)], ["id"])

try:
    print("union por posición (¡mezcla columnas!):")
    a.union(b).show()
except Exception as e:
    print("   falla por tipos incompatibles en modo ANSI:", type(e).__name__)

print("unionByName (correcto):")
a.unionByName(b).show()
print("unionByName con columnas faltantes:")
a.unionByName(c, allowMissingColumns=True).show()

print("union conserva duplicados:", a.unionByName(b).count(), "| con distinct:", a.unionByName(b).distinct().count())
print("intersect:", a.intersect(b.select("id", "ciudad")).collect())
print("exceptAll:", a.exceptAll(b.select("id", "ciudad")).collect())
''')
nb.code('''
# union con columnas del mismo tipo pero en otro orden: NO hay error y los datos quedan mal
x = spark.createDataFrame([("Ana", "Pérez")], ["nombre", "apellido"])
y = spark.createDataFrame([("Gómez", "Luis")], ["apellido", "nombre"])
x.union(y).show()          # "Gómez" queda como nombre: error silencioso
x.unionByName(y).show()    # correcto
''')

# 7
nb.md("""
## 7. distinct y conteos de distintos

| Necesidad | Opción | Costo |
|---|---|---|
| Filas únicas | `df.distinct()` | Shuffle |
| Cuántos valores distintos (exacto) | `df.select("c").distinct().count()` o `F.countDistinct("c")` | Shuffle |
| Cuántos distintos (aproximado, grande) | `F.approx_count_distinct("c", rsd=0.05)` | Mucho menor memoria |
| Distintos por grupo | `groupBy("g").agg(F.countDistinct("c"))` | Shuffle |

`approx_count_distinct` usa **HyperLogLog++**: con millones de valores distintos da un resultado con error
relativo `rsd` (5 % por defecto) usando muy poca memoria.
""")
nb.code('''
print("Clientes distintos que compraron (exacto):    ", ventas.select("id_cliente").distinct().count())
print("countDistinct:                                 ", ventas.agg(F.countDistinct("id_cliente")).first()[0])
print("approx_count_distinct (rsd=0.05):              ", ventas.agg(F.approx_count_distinct("id_cliente")).first()[0])
''')

# 8
nb.md("""
## 8. Funciones estadísticas

| Función | Calcula |
|---|---|
| `stddev` / `stddev_samp`, `stddev_pop` | Desviación estándar muestral / poblacional |
| `variance` / `var_samp`, `var_pop` | Varianza |
| `corr(a, b)` | Correlación de Pearson (como agregación, también por grupo) |
| `covar_samp`, `covar_pop` | Covarianza |
| `skewness`, `kurtosis` | Asimetría y curtosis |
| `percentile_approx(c, [0.25, 0.5, 0.75])` | Varios percentiles |

> 📝 `stddev` es la **muestral** (divide entre n-1), igual que `describe()`.
""")
nb.code('''
(ventas.groupBy("canal")
       .agg(F.round(F.stddev("neto"), 2).alias("desv"),
            F.round(F.variance("neto"), 2).alias("varianza"),
            F.round(F.skewness("neto"), 3).alias("asimetria"),
            F.round(F.corr("cantidad", "neto"), 3).alias("corr_cant_neto"),
            F.percentile_approx("neto", [0.25, 0.5, 0.75]).alias("cuartiles"))
       .orderBy("canal")
       .show(truncate=False))
''')

# 9
nb.md(f"""
## 9. Operaciones entre columnas y expresiones

| Herramienta | Ejemplo |
|---|---|
| Aritmética | `F.col("cantidad") * F.col("precio_unitario")` |
| Condicional | `F.when(cond1, v1).when(cond2, v2).otherwise(v3)` |
| SQL dentro de Python | `F.expr("CASE WHEN cantidad > 5 THEN 'grande' ELSE 'normal' END")` |
| Mayor / menor por fila | `F.greatest("a", "b")`, `F.least("a", "b")` |
| Redondeo | `F.round`, `F.bround` (redondeo bancario), `F.ceil`, `F.floor` |
| División segura | `F.try_divide("a", "b")` (null si b = 0) |

> ⚠️ Sin `otherwise`, las filas que no cumplen ninguna condición quedan en **`null`**{sup(5)}.
""" + refs([(5, "PySpark API: functions.when", API + "functions.when.html")]))
nb.code('''
clasificado = ventas.withColumn(
    "tamano",
    F.when(F.col("cantidad") >= 5, "grande").when(F.col("cantidad") >= 2, "mediana").otherwise("pequeña"))
clasificado.groupBy("tamano").count().orderBy("tamano").show()

sin_otherwise = ventas.select(F.when(F.col("cantidad") >= 5, "grande").alias("t"))
print("Nulos sin otherwise:", sin_otherwise.filter(F.col("t").isNull()).count())

ventas.select("id_venta", "cantidad", "descuento",
              F.greatest(F.col("cantidad"), F.lit(3)).alias("min_3"),
              F.expr("CASE WHEN descuento > 0 THEN 'con descuento' ELSE 'precio lleno' END").alias("tipo"),
              F.try_divide(F.col("neto"), F.col("descuento")).alias("neto_por_desc")).show(4)
''')

# 10
nb.md(f"""
## 10. Transformaciones complejas reutilizables

`DataFrame.transform(funcion)` aplica una función que recibe y devuelve un DataFrame. Permite escribir
pipelines legibles y probables (Bloque 21){sup(6)}:

```python
def con_neto(df):
    return df.withColumn("neto", ...)

def solo_canal(canal):
    def _f(df):
        return df.filter(F.col("canal") == canal)
    return _f

resultado = ventas.transform(con_neto).transform(solo_canal("web"))
```
""" + refs([(6, "PySpark API: DataFrame.transform", API + "DataFrame.transform.html")]))
nb.code('''
def con_categoria(df):
    """Agrega la categoría del producto (join con una tabla pequeña)."""
    return df.join(productos.select("id_producto", "categoria"), "id_producto")


def resumen_por(*columnas):
    def _f(df):
        return (df.groupBy(*columnas)
                  .agg(F.count("*").alias("ventas"), F.round(F.sum("neto"), 2).alias("total"))
                  .orderBy(F.desc("total")))
    return _f


ventas.transform(con_categoria).transform(resumen_por("categoria")).show()
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Calcula **todas** las métricas de un grupo en un único `agg`.
* Usa agregaciones condicionales (`sum(when(...))`) en lugar de filtrar varias veces.
* Usa **`unionByName`** para combinar DataFrames.
* Da la lista de valores a `pivot`.
* Pon **alias** a todas las agregaciones.

### ❌ Malas prácticas

* `union` entre DataFrames con columnas en distinto orden.
* `first()`/`last()` en agregaciones esperando un valor concreto sin ordenar.
* `collect_list` sobre grupos gigantes.
* `countDistinct` exacto sobre miles de millones de filas cuando un aproximado basta.
* Olvidar `otherwise` y llenar la columna de nulos.

### 💡 Tips para el examen

* `count("col")` ignora nulos; `count("*")` no.
* `avg` ignora nulos.
* `union` = `UNION ALL` (conserva duplicados) y empareja por **posición**.
* `groupBy` devuelve `GroupedData`; necesitas una agregación para obtener un DataFrame.
* `rollup` → subtotales jerárquicos; `cube` → todas las combinaciones.
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Ventas por país del cliente

Une `ventas` con `clientes` por `id_cliente` y calcula, por `pais`, el número de ventas y el total neto
(redondeado a 2). Ordena por total descendente.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Seleccionamos solo `id_cliente` y `pais` de clientes antes del join para mover menos datos. Después un único
`groupBy().agg()` con dos métricas con alias.
</details>""")
nb.code('''
(ventas.join(clientes.select("id_cliente", "pais"), "id_cliente")
       .groupBy("pais")
       .agg(F.count("*").alias("ventas"), F.round(F.sum("neto"), 2).alias("total"))
       .orderBy(F.desc("total"))
       .show())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Tabla dinámica de unidades

Construye una tabla con una fila por `categoria` de producto y una columna por `canal` (`tienda`, `web`, `app`),
con la suma de `cantidad`. Agrega una columna `total` con la suma de las tres.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`pivot` con la lista de valores crea las columnas en el orden indicado. El total por fila se calcula después con
aritmética de columnas; `coalesce` protege por si alguna combinación no existiera (quedaría `null`).
</details>""")
nb.code('''
tabla = (ventas.transform(con_categoria)
               .groupBy("categoria")
               .pivot("canal", ["tienda", "web", "app"])
               .agg(F.sum("cantidad")))
tabla = tabla.withColumn("total", sum(F.coalesce(F.col(c), F.lit(0)) for c in ["tienda", "web", "app"]))
tabla.orderBy(F.desc("total")).show()
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Unir catálogos de dos fuentes

El área comercial te envía productos nuevos con columnas en otro orden y una columna extra (`descontinuado`) que
el catálogo actual no tiene:

```python
nuevos = spark.createDataFrame(
    [("Tecnología", 61, "Monitor 4K", 499.0, False), ("Hogar", 62, "Lámpara LED", 35.5, True)],
    "categoria STRING, id_producto LONG, nombre STRING, precio_unitario DOUBLE, descontinuado BOOLEAN")
```

Combínalos con `productos` (solo `id_producto`, `nombre`, `categoria`, `precio_unitario`) en un catálogo único
que conserve `descontinuado` (`false` para los productos actuales). Cuenta productos por categoría.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`unionByName(..., allowMissingColumns=True)` empareja por nombre y rellena `descontinuado` con `null` en los
productos actuales; después `fillna` lo convierte en `false`. Con `union` por posición, `categoria` acabaría en
`id_producto` y la consulta fallaría o mezclaría datos.
</details>""")
nb.code('''
nuevos = spark.createDataFrame(
    [("Tecnología", 61, "Monitor 4K", 499.0, False), ("Hogar", 62, "Lámpara LED", 35.5, True)],
    "categoria STRING, id_producto LONG, nombre STRING, precio_unitario DOUBLE, descontinuado BOOLEAN")
catalogo = (productos.select("id_producto", "nombre", "categoria", "precio_unitario")
                     .unionByName(nuevos, allowMissingColumns=True)
                     .fillna({"descontinuado": False}))
print("Productos en el catálogo:", catalogo.count())
catalogo.groupBy("categoria").agg(F.count("*").alias("productos"),
                                  F.sum(F.col("descontinuado").cast("int")).alias("descontinuados")).orderBy("categoria").show()
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Informe de subtotales con una sola pasada

Calcula, para cada combinación `pais` (del cliente) × `segmento`, el total neto, con **subtotales por país** y un
**total general**, en una sola consulta. Marca cada fila con `nivel`: `"detalle"`, `"subtotal país"` o
`"total"`. Verifica que la suma de los subtotales coincide con el total.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`rollup("pais", "segmento")` calcula los tres niveles en un solo job. `F.grouping` distingue un `null` "real" de
un `null` de subtotal. La verificación compara dos agregaciones sobre el mismo resultado (sin volver a leer
las ventas).
</details>""")
nb.code('''
base = ventas.join(clientes.select("id_cliente", "pais", "segmento"), "id_cliente")
informe = (base.rollup("pais", "segmento")
               .agg(F.round(F.sum("neto"), 2).alias("total"),
                    F.grouping("pais").alias("g_pais"), F.grouping("segmento").alias("g_seg"))
               .withColumn("nivel", F.when(F.col("g_pais") == 1, "total")
                                     .when(F.col("g_seg") == 1, "subtotal país")
                                     .otherwise("detalle"))
               .drop("g_pais", "g_seg"))
informe.orderBy(F.col("pais").asc_nulls_last(), F.col("segmento").asc_nulls_last()).show(12)

suma_subtotales = informe.filter(F.col("nivel") == "subtotal país").agg(F.sum("total")).first()[0]
total = informe.filter(F.col("nivel") == "total").first()["total"]
print("Suma de subtotales:", round(suma_subtotales, 2), "| Total:", total, "| ¿Coinciden?", abs(suma_subtotales - total) < 0.05)
''')

nb.md("""
## 13. Resumen

* `groupBy` → `GroupedData` → `agg(...)` con alias. Diccionario: rápido pero sin alias.
* `count("*")` cuenta filas; `count(col)`, `avg`, `sum` ignoran nulos.
* `collect_list`/`collect_set`, `max_by`, `percentile_approx`, `count_if`.
* Agregaciones condicionales con `sum(when(...))` y `count(when(...))`.
* `pivot` (mejor con lista de valores), `rollup` (jerárquico), `cube` (todas las combinaciones), `grouping`.
* `union` = UNION ALL por **posición**; `unionByName` por nombre (`allowMissingColumns`); `intersect`, `exceptAll`.
* `countDistinct` exacto, `approx_count_distinct` aproximado y barato.
* `when/otherwise`, `expr`, `greatest`, `least`, `try_divide`; `transform` para pipelines reutilizables.

**Siguiente:** `B06_ejercicios.ipynb`, `B06_guia_teorica.pdf` y `B06_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
