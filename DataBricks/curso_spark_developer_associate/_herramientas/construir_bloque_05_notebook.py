"""Construye el notebook de teoría del Bloque 5 · Transformaciones básicas de DataFrames."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_transformaciones_basicas" / "B05_teoria_transformaciones_basicas.ipynb"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame."

nb = Notebook()
nb.md("""
# Bloque 5 · Transformaciones básicas de DataFrames

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante (requiere el Bloque 4)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

Al terminar podrás:

1. **Seleccionar** columnas con `select`, `selectExpr` y `alias`.
2. **Renombrar** columnas con `withColumnRenamed` y `withColumnsRenamed`.
3. **Convertir tipos** con `cast` y `try_cast`, y entender el modo ANSI.
4. **Agregar y eliminar** columnas con `withColumn`, `withColumns`, `lit` y `drop`.
5. **Filtrar** con `filter`/`where`, operadores lógicos, `isin`, `between`, `like`, `rlike`.
6. **Ordenar** con `orderBy`/`sort`, `asc`, `desc` y el manejo de nulos.
7. **Eliminar registros** duplicados con `distinct` y `dropDuplicates`.
8. **Manejar nulos** con `isNull`, `na.drop`, `na.fill`, `na.replace` y `coalesce`.
9. Calcular **estadísticas básicas**: `describe`, `summary`, `approxQuantile`, `corr`.

Cubre una parte central de **Developing Apache Spark DataFrame/DataSet API Applications (30 %)**.

## 📚 Contenido

1. Preparación del entorno
2. Seleccionar columnas
3. Renombrar columnas
4. Convertir tipos
5. Agregar y eliminar columnas
6. Filtrar filas
7. Ordenar
8. Eliminar registros duplicados
9. Manejo de valores nulos
10. Estadísticas básicas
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
print("ventas:", ventas.columns)
print("clientes:", clientes.columns)
''')

# 2
nb.md(f"""
## 2. Seleccionar columnas

`select` devuelve un DataFrame con las columnas o **expresiones** indicadas{sup(1)}. `selectExpr` hace lo mismo
pero con **expresiones SQL** en texto.

| Forma | Ejemplo |
|---|---|
| Nombres | `ventas.select("id_venta", "canal")` |
| Lista | `ventas.select(["id_venta", "canal"])` |
| Expresiones | `ventas.select((F.col("cantidad") * 2).alias("doble"))` |
| Todas + una nueva | `ventas.select("*", F.lit(1).alias("uno"))` |
| SQL | `ventas.selectExpr("id_venta", "cantidad * precio_unitario AS bruto")` |
| Por patrón | `ventas.select(ventas.colRegex("`^id_.*`"))` |

> 📝 **Examen:** `alias` (o `name`) pone nombre a una expresión. Sin alias, Spark genera nombres como
> `(cantidad * 2)`, difíciles de usar después.
""" + refs([(1, "PySpark API: DataFrame.select", API + "select.html")]))
nb.code('''
ventas.select("id_venta", "canal", "cantidad").show(3)

ventas.select(
    "id_venta",
    (F.col("cantidad") * F.col("precio_unitario")).alias("bruto"),
    F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2).alias("neto"),
).show(3)

ventas.selectExpr("id_venta", "upper(canal) AS canal", "cantidad * precio_unitario AS bruto").show(3)

# Sin alias: nombre generado automáticamente
print(ventas.select(F.col("cantidad") * 2).columns)
print("Columnas id_*:", ventas.select(ventas.colRegex("`^id_.*`")).columns)
''')

# 3
nb.md(f"""
## 3. Renombrar columnas

| Método | Uso |
|---|---|
| `withColumnRenamed("viejo", "nuevo")` | Una columna |
| `withColumnsRenamed({{"a": "x", "b": "y"}})` | Varias a la vez (Spark 3.4+) |
| `select(F.col("a").alias("x"), ...)` | Renombrar mientras seleccionas |
| `toDF("c1", "c2", ...)` | Renombrar **todas**, en orden |

> ⚠️ **Trampa de examen:** `withColumnRenamed` con una columna que **no existe no lanza error**: devuelve el
> DataFrame sin cambios{sup(2)}. Revisa `df.columns` después de renombrar.
""" + refs([(2, "PySpark API: DataFrame.withColumnRenamed", API + "withColumnRenamed.html")]))
nb.code('''
renombrado = ventas.withColumnRenamed("precio_unitario", "precio")
print(renombrado.columns)

varios = ventas.withColumnsRenamed({"id_venta": "venta", "id_cliente": "cliente"})
print(varios.columns)

# Columna inexistente: no hay error, simplemente no pasa nada
sin_cambio = ventas.withColumnRenamed("columna_que_no_existe", "x")
print("¿Cambió algo?", sin_cambio.columns != ventas.columns)

print(spark.range(2).toDF("numero").columns)
''')

# 4
nb.md(f"""
## 4. Convertir tipos

`F.col("x").cast("int")` (o `cast(IntegerType())`) convierte una columna a otro tipo{sup(3)}.

### Modo ANSI (activado por defecto en Spark 4)

| Expresión | Spark 3 (sin ANSI) | Spark 4 (ANSI) |
|---|---|---|
| `cast("abc" AS INT)` | `null` | **Error** `CAST_INVALID_INPUT` |
| `try_cast("abc" AS INT)` | - | `null` |
| `cast("12" AS INT)` | `12` | `12` |
| `cast(3.9 AS INT)` | `3` (trunca) | `3` (trunca) |

> 💡 Si los datos pueden traer basura, usa **`F.col("x").try_cast("int")`** (PySpark 4) o
> `F.expr("try_cast(x AS INT)")`: devuelve `null` en vez de fallar.

> ⚠️ Fíjate en la salida de abajo: `try_cast('7.5' AS INT)` da `null`, porque el texto `"7.5"` no es un entero
> válido. Primero conviértelo a `DOUBLE` y luego a `INT` si quieres truncarlo.

Conversiones de fecha útiles: `F.to_date("texto", "yyyy-MM-dd")`, `F.to_timestamp("texto", "yyyy-MM-dd HH:mm:ss")`.
""" + refs([(3, "Spark SQL: ANSI compliance", "https://spark.apache.org/docs/latest/sql-ref-ansi-compliance.html")]))
nb.code('''
tipos = ventas.select(
    "id_venta",
    F.col("cantidad").cast("double").alias("cantidad_double"),
    F.col("precio_unitario").cast("decimal(10,2)").alias("precio_dec"),
    F.col("fecha_hora").cast("date").alias("fecha"),
    F.col("id_cliente").cast("string").alias("id_cliente_txt"),
)
tipos.printSchema()

sucio = spark.createDataFrame([("12",), ("abc",), ("7.5",)], ["valor"])
sucio.select("valor", F.expr("try_cast(valor AS INT)").alias("try_int"),
             F.expr("try_cast(valor AS DOUBLE)").alias("try_double")).show()

try:
    sucio.select(F.col("valor").cast("int")).collect()
except Exception as e:
    print("cast normal con 'abc' en modo ANSI →", type(e).__name__)
''')

# 5
nb.md(f"""
## 5. Agregar y eliminar columnas

| Método | Uso |
|---|---|
| `withColumn("nombre", expresion)` | Agrega una columna o **reemplaza** la que tenga ese nombre |
| `withColumns({{"a": expr1, "b": expr2}})` | Varias a la vez (Spark 3.3+) |
| `F.lit(valor)` | Columna con un valor constante |
| `drop("a", "b")` | Elimina columnas (si no existen, **no hay error**) |

> ⚠️ Encadenar decenas de `withColumn` crea planes muy grandes y lentos de analizar. Para muchas columnas usa
> **`withColumns`** o un único **`select`**{sup(4)}.
""" + refs([(4, "PySpark API: DataFrame.withColumn (nota sobre rendimiento)", API + "withColumn.html")]))
nb.code('''
enriquecido = (ventas
               .withColumn("bruto", F.col("cantidad") * F.col("precio_unitario"))
               .withColumn("moneda", F.lit("USD"))
               .withColumn("cantidad", F.col("cantidad").cast("long")))   # reemplaza la columna existente
enriquecido.select("id_venta", "cantidad", "bruto", "moneda").printSchema()

varias = ventas.withColumns({
    "neto": F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2),
    "es_web": F.col("canal") == "web",
})
varias.select("id_venta", "neto", "es_web").show(3)

print("Tras drop:", ventas.drop("descuento", "metodo_pago", "no_existe").columns)
''')

# 6
nb.md(f"""
## 6. Filtrar filas

`filter` y `where` son **sinónimos**{sup(5)}. Aceptan una expresión de columna o un texto SQL.

| Operador / método | Ejemplo |
|---|---|
| Comparación | `F.col("cantidad") >= 3` |
| Y / O / NO | `(cond1) & (cond2)`, `(cond1) \\| (cond2)`, `~cond` |
| Lista de valores | `F.col("canal").isin("web", "app")` |
| Rango (inclusivo) | `F.col("cantidad").between(2, 4)` |
| Patrón SQL | `F.col("email").like("%@correo-ejemplo.com")` |
| Expresión regular | `F.col("email").rlike("^[a-z]+\\\\.")` |
| Contiene / empieza | `F.col("nombre").contains("Pro")`, `.startswith("Port")` |
| Nulos | `F.col("email").isNull()`, `.isNotNull()` |
| Texto SQL | `ventas.filter("cantidad >= 3 AND canal = 'web'")` |

> ⚠️ En Python **no** uses `and`, `or`, `not`: usa `&`, `|`, `~` y pon **cada condición entre paréntesis**
> (por la precedencia de operadores).

> ⚠️ `F.col("email") == None` no encuentra nulos: cualquier comparación con `null` da `null`. Usa `isNull()`.
""" + refs([(5, "PySpark API: DataFrame.filter", API + "filter.html")]))
nb.code('''
print("cantidad >= 3:            ", ventas.filter(F.col("cantidad") >= 3).count())
print("web o app con descuento:  ", ventas.where(F.col("canal").isin("web", "app") & (F.col("descuento") > 0)).count())
print("cantidad entre 2 y 4:     ", ventas.filter(F.col("cantidad").between(2, 4)).count())
print("texto SQL:                ", ventas.filter("cantidad >= 3 AND canal = 'web'").count())
print("NOT canal tienda:         ", ventas.filter(~(F.col("canal") == "tienda")).count())
print("email nulo con isNull:    ", clientes.filter(F.col("email").isNull()).count())
print("email nulo con == None:   ", clientes.filter(F.col("email") == None).count(), "← ¡no funciona!")  # noqa: E711
''')

# 7
nb.md(f"""
## 7. Ordenar

`orderBy` y `sort` son sinónimos y provocan un **shuffle** (transformación wide){sup(6)}.

| Ejemplo | Resultado |
|---|---|
| `orderBy("cantidad")` | Ascendente |
| `orderBy(F.desc("cantidad"))` o `F.col("cantidad").desc()` | Descendente |
| `orderBy(F.desc("cantidad"), "id_venta")` | Varios criterios |
| `orderBy("cantidad", ascending=False)` | Descendente con parámetro |
| `F.col("edad").asc_nulls_last()` | Ascendente con nulos al final |

**Nulos por defecto:** en orden **ascendente** van **primero**; en **descendente**, **al final**.

`sortWithinPartitions` ordena solo dentro de cada partición (sin shuffle): útil antes de escribir archivos.
""" + refs([(6, "PySpark API: DataFrame.orderBy", API + "orderBy.html")]))
nb.code('''
clientes.select("id_cliente", "edad").orderBy("edad").show(3)                     # nulos primero
clientes.select("id_cliente", "edad").orderBy(F.col("edad").asc_nulls_last()).show(3)
clientes.select("id_cliente", "edad").orderBy(F.desc("edad"), "id_cliente").show(3)
''')

# 8
nb.md("""
## 8. Eliminar registros duplicados

| Método | Qué compara |
|---|---|
| `distinct()` | Todas las columnas |
| `dropDuplicates()` | Todas las columnas (igual que `distinct`) |
| `dropDuplicates(["pais", "segmento"])` | Solo esas columnas; conserva **una fila cualquiera** por combinación |

Ambos son **wide** (shuffle). Para eliminar filas por condición se usa `filter` con la condición **contraria**.

> ⚠️ `dropDuplicates(subset)` no garantiza **cuál** fila se conserva. Si necesitas "la más reciente", usa una
> función de ventana (Bloque 10).
""")
nb.code('''
print("Filas de clientes:", clientes.count())
print("Combinaciones país-segmento distintas:", clientes.select("pais", "segmento").distinct().count())
print("dropDuplicates por país-segmento:     ", clientes.dropDuplicates(["pais", "segmento"]).count())

# "Eliminar" registros = quedarse con los que NO cumplen la condición
sin_efectivo = ventas.filter(F.col("metodo_pago") != "efectivo")
print("Ventas sin efectivo:", sin_efectivo.count())
''')

# 9
nb.md(f"""
## 9. Manejo de valores nulos

`null` representa un valor **desconocido**. Reglas: `null + 1` es `null`, `null == null` es `null` (no `True`),
las agregaciones como `count(col)`, `sum` y `avg` **ignoran** los nulos{sup(7)}.

| Herramienta | Ejemplo | Qué hace |
|---|---|---|
| `na.drop()` / `dropna()` | `dropna(how="any")` | Elimina filas con **algún** nulo |
| | `dropna(how="all")` | Elimina filas con **todos** nulos |
| | `dropna(thresh=8)` | Conserva filas con **al menos 8** valores no nulos |
| | `dropna(subset=["email"])` | Solo mira esas columnas |
| `na.fill()` / `fillna()` | `fillna(0)` | Rellena nulos de columnas **numéricas** |
| | `fillna("sin dato")` | Rellena nulos de columnas **de texto** |
| | `fillna({{"edad": 0, "email": "?"}})` | Un valor por columna |
| `na.replace()` | `replace("Plata", "Silver", "segmento")` | Reemplaza valores (no nulos) |
| `F.coalesce(a, b, ...)` | `F.coalesce("email", F.lit("?"))` | Primer valor no nulo |
| `F.nvl`, `F.ifnull` | `F.ifnull("edad", F.lit(0))` | Igual que coalesce con dos argumentos |
| `eqNullSafe` (`<=>`) | `F.col("a").eqNullSafe(F.col("b"))` | Igualdad que trata `null == null` como `True` |

> 📝 **Examen:** `fillna(0)` **no** toca columnas de texto, y `fillna("x")` **no** toca columnas numéricas: el
> tipo del valor debe coincidir.
""" + refs([(7, "Spark SQL: NULL semantics", "https://spark.apache.org/docs/latest/sql-ref-null-semantics.html")]))
nb.code('''
print("Filas:", clientes.count())
print("dropna(any):          ", clientes.dropna().count())
print("dropna(subset=email): ", clientes.dropna(subset=["email"]).count())
print("dropna(how='all'):    ", clientes.dropna(how="all").count())

relleno = clientes.fillna({"edad": 0, "email": "sin_email"})
print("Nulos en edad tras fillna:", relleno.filter(F.col("edad").isNull()).count())

# fillna con un número no toca columnas de texto
print("Nulos en email tras fillna(0):", clientes.fillna(0).filter(F.col("email").isNull()).count())

clientes.select("id_cliente", F.coalesce("email", F.lit("sin_email")).alias("email")).filter(
    F.col("email") == "sin_email").show(3)
clientes.na.replace({"Plata": "Silver", "Oro": "Gold"}, subset=["segmento"]).groupBy("segmento").count().show()

spark.sql("SELECT NULL = NULL AS igual, NULL <=> NULL AS igual_null_safe, NULL + 1 AS suma").show()
''')

# 10
nb.md(f"""
## 10. Estadísticas básicas

| Método | Devuelve |
|---|---|
| `describe(*cols)` | DataFrame (strings): count, mean, stddev, min, max |
| `summary(*stats)` | Como describe + percentiles |
| `approxQuantile(col, [0.25, 0.5], error)` | Lista de Python con cuantiles aproximados |
| `stat.corr(c1, c2)` / `corr` | Correlación de Pearson (float) |
| `stat.cov(c1, c2)` | Covarianza (float) |
| `stat.crosstab(c1, c2)` | Tabla de contingencia |
| `stat.freqItems(cols)` | Elementos frecuentes (aproximado) |
| `sample(fraction, seed)` | Muestra aleatoria (transformación) |

`approxQuantile` usa el algoritmo de Greenwald-Khanna: con `error=0.0` el resultado es exacto, pero más
costoso{sup(8)}.
""" + refs([(8, "PySpark API: DataFrame.approxQuantile", API + "approxQuantile.html")]))
nb.code('''
ventas.describe("cantidad", "precio_unitario").show()
print("Mediana exacta del precio:", ventas.approxQuantile("precio_unitario", [0.5], 0.0))
print("Correlación cantidad-precio:", round(ventas.stat.corr("cantidad", "precio_unitario"), 4))
ventas.stat.crosstab("canal", "metodo_pago").orderBy("canal_metodo_pago").show()
print("Muestra del 1 % (semilla 42):", ventas.sample(fraction=0.01, seed=42).count(), "filas aprox.")
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Selecciona solo las columnas que necesitas, lo antes posible.
* Usa `try_cast` cuando el origen puede traer valores inválidos.
* Agrupa muchas columnas nuevas en un `select` o `withColumns`.
* Decide **explícitamente** qué hacer con los nulos (eliminar, rellenar o conservar) y documenta por qué.
* Después de renombrar, verifica `df.columns`.

### ❌ Malas prácticas

* `F.col("x") == None` para buscar nulos.
* `and`/`or` de Python entre condiciones de Spark.
* `fillna(0)` esperando que rellene columnas de texto.
* `orderBy` en mitad de un pipeline "por si acaso": es un shuffle completo.
* `dropDuplicates(subset)` esperando una fila concreta.

### 💡 Tips para el examen

* `filter` = `where`; `orderBy` = `sort`; `dropDuplicates()` sin argumentos = `distinct()`.
* `withColumnRenamed` y `drop` con columnas inexistentes **no** fallan.
* `between(a, b)` incluye ambos extremos.
* Nulos: ascendente → primero; descendente → al final.
* `withColumn` con un nombre existente **reemplaza** la columna.
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Selección y renombrado

De `clientes`, selecciona `id_cliente`, `nombre` y `apellido` en un solo `select`, con nombres `id`,
`nombre_cliente` y `apellido_cliente`. Muestra 3 filas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`alias` dentro del `select` renombra mientras seleccionas: es más eficiente y legible que encadenar varios
`withColumnRenamed`.
</details>""")
nb.code('''
clientes.select(F.col("id_cliente").alias("id"), F.col("nombre").alias("nombre_cliente"),
                F.col("apellido").alias("apellido_cliente")).show(3)
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Ventas grandes con tarjeta

Cuenta las ventas del canal `web` o `app`, pagadas con `tarjeta_credito` o `tarjeta_debito`, con
`cantidad` entre 3 y 5 (incluidos). Muestra las 5 de mayor importe neto.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Combinamos `isin` (dos veces) y `between` con `&`, cada condición entre paréntesis implícitos (cada método
devuelve una columna booleana). El neto se calcula con `withColumn` y se ordena descendente.
</details>""")
nb.code('''
filtro = (F.col("canal").isin("web", "app") & F.col("metodo_pago").isin("tarjeta_credito", "tarjeta_debito")
          & F.col("cantidad").between(3, 5))
grandes = (ventas.filter(filtro)
           .withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2)))
print("Ventas que cumplen:", grandes.count())
grandes.orderBy(F.desc("neto")).select("id_venta", "canal", "metodo_pago", "cantidad", "neto").show(5)
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Limpieza de clientes

Crea `clientes_limpios` así:
1. `email` nulo → `"sin_email"`; `edad` nula → la **mediana** de la edad (calculada con `approxQuantile`, error 0).
2. `segmento` en mayúsculas.
3. `fecha_registro` como `date`.
4. Elimina clientes duplicados por `email` **sin contar** los `"sin_email"`.

Muestra cuántas filas quedan y verifica que no hay nulos en `email` ni en `edad`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* `approxQuantile` devuelve una lista de Python; tomamos `[0]` y la convertimos a `int` para que coincida con
  el tipo de la columna (si no, `fillna` la ignoraría por tipo).
* Para deduplicar sin afectar a los `"sin_email"`, separamos en dos DataFrames, deduplicamos uno y los unimos
  con `unionByName` (Bloque 6).
</details>""")
nb.code('''
mediana = int(clientes.approxQuantile("edad", [0.5], 0.0)[0])
base = (clientes.fillna({"email": "sin_email", "edad": mediana})
        .withColumn("segmento", F.upper("segmento"))
        .withColumn("fecha_registro", F.to_date("fecha_registro")))
con_email = base.filter(F.col("email") != "sin_email").dropDuplicates(["email"])
sin_email = base.filter(F.col("email") == "sin_email")
clientes_limpios = con_email.unionByName(sin_email)

print("Mediana usada:", mediana, "| Filas:", clientes_limpios.count())
print("Nulos email/edad:", clientes_limpios.filter(F.col("email").isNull() | F.col("edad").isNull()).count())
clientes_limpios.printSchema()
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Perfil de calidad de datos

Escribe una función `perfil(df)` que devuelva un **DataFrame** con una fila por columna de `df` y las columnas
`columna`, `tipo`, `nulos`, `pct_nulos` (2 decimales) y `distintos`, calculado con **un solo job** de agregación
(no un `count()` por columna). Pruébala con `clientes`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* Construimos **todas** las expresiones de agregación en una lista y las pasamos a un único `agg`: Spark
  calcula todo en un solo recorrido de los datos.
* `F.count(F.when(F.col(c).isNull(), 1))` cuenta nulos (`count` ignora los `null` que devuelve `when`).
* `F.countDistinct` es exacto; con datos enormes se puede usar `F.approx_count_distinct`.
* El resultado de `agg` es **una fila**; la "giramos" en Python para crear el DataFrame final (son pocos valores).
</details>""")
nb.code('''
def perfil(df):
    total = df.count()
    expresiones = []
    for c in df.columns:
        expresiones += [F.count(F.when(F.col(c).isNull(), 1)).alias(f"{c}__nulos"),
                        F.countDistinct(F.col(c)).alias(f"{c}__distintos")]
    fila = df.agg(*expresiones).first()
    tipos = dict(df.dtypes)
    filas = [(c, tipos[c], fila[f"{c}__nulos"], round(100 * fila[f"{c}__nulos"] / total, 2), fila[f"{c}__distintos"])
             for c in df.columns]
    return spark.createDataFrame(filas, "columna STRING, tipo STRING, nulos BIGINT, pct_nulos DOUBLE, distintos BIGINT")


perfil(clientes).show(truncate=False)
''')

nb.md("""
## 13. Resumen

* `select`/`selectExpr` + `alias` para elegir y calcular columnas.
* `withColumnRenamed`, `withColumnsRenamed`, `toDF` para renombrar (sin error si la columna no existe).
* `cast` falla con valores inválidos en modo ANSI; `try_cast` devuelve `null`.
* `withColumn`/`withColumns` agregan o reemplazan; `drop` elimina (sin error si no existe); `lit` para constantes.
* `filter` = `where`; `&`, `|`, `~` con paréntesis; `isin`, `between`, `like`, `rlike`, `isNull`.
* `orderBy` = `sort`; nulos primero en ascendente y al final en descendente.
* `distinct` y `dropDuplicates(subset)` eliminan duplicados (wide).
* Nulos: `dropna(how, thresh, subset)`, `fillna` (el tipo debe coincidir), `na.replace`, `coalesce`, `<=>`.
* Estadísticas: `describe`, `summary`, `approxQuantile`, `stat.corr`, `crosstab`, `sample`.

**Siguiente:** `B05_ejercicios.ipynb`, `B05_guia_teorica.pdf` y `B05_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
