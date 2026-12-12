"""Construye el notebook de teoría del Bloque 12 · UDF, Pandas UDF y Apache Arrow."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_udf_pandas_udf" / "B12_teoria_udf_pandas_udf.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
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
# Bloque 12 · UDF, Pandas UDF y Apache Arrow

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 5 a 11)
**Tiempo estimado:** 3-4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Saber **cuándo** una UDF está justificada y cuándo basta una función nativa.
2. Crear **UDF de Python** con su tipo de retorno y manejar los **nulos**.
3. Registrar funciones para **SQL** (`spark.udf.register` y funciones SQL con `CREATE FUNCTION`).
4. Entender qué es **Apache Arrow** y cómo acelera el paso de datos entre la JVM y Python.
5. Escribir **Pandas UDF** (Series → Series, Iterator y agregación) y usar `applyInPandas` y `mapInPandas`.
6. Reconocer en el plan físico el coste de una UDF.

Cubre parte de **Developing Apache Spark DataFrame/DataSet API Applications (30 %)**.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es una UDF y cuánto cuesta?
3. UDF de Python
4. UDF en SQL: `spark.udf.register` y funciones SQL
5. Apache Arrow
6. Pandas UDF
7. Pandas Function API: `applyInPandas` y `mapInPandas`
8. Funciones de tabla en Python (UDTF)
9. El coste en el plan físico
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql import types as T

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
print("ventas:", ventas.count(), "| clientes:", clientes.count(), "| productos:", productos.count())
''')

nb.md(f"""
## 2. ¿Qué es una UDF y cuánto cuesta?

Una **UDF** (*User Defined Function*) es una función tuya que Spark aplica a cada fila{sup(1)}. Es útil cuando no
existe una función nativa para tu lógica, pero tiene un precio:

1. **Serialización.** Las funciones nativas se ejecutan dentro de la JVM (o de Photon en Databricks). Una UDF de
   Python obliga a enviar cada fila a un proceso de Python, ejecutar tu código y devolver el resultado.
2. **Caja negra para Catalyst.** El optimizador no sabe qué hace tu función: no puede empujar filtros al origen de
   datos, ni simplificarla, ni generar código para ella.
3. **Sin Photon.** En Databricks, la parte del plan que ejecuta Python no se acelera con Photon.

**Orden de preferencia** (del más rápido al más lento):

| Opción | Dónde se ejecuta | Cuándo |
|---|---|---|
| Función nativa (`F.*`, SQL) | JVM / Photon | Siempre que exista |
| Función SQL (`CREATE FUNCTION ... RETURN`) | JVM / Photon | Lógica reutilizable expresable en SQL |
| **Pandas UDF** | Python, por lotes con Arrow | Lógica de Python (librerías, pandas, NumPy) |
| UDF de Python | Python, fila a fila | Casos pequeños o lógica imposible de vectorizar |

> 💡 **Regla de oro:** antes de escribir una UDF, busca en `pyspark.sql.functions`. Hay más de 400 funciones.
""" + refs([(1, "Spark SQL: Scalar User Defined Functions", DOCS + "sql-ref-functions-udf-scalar.html")]))

nb.md(f"""
## 3. UDF de Python

Se crea con `F.udf(funcion, tipo_retorno)` o con el decorador `@F.udf(tipo_retorno)`{sup(2)}. El **tipo de retorno**
es obligatorio en la práctica: si no lo indicas, Spark asume **`StringType`**.

Ejemplo: quitar las tildes de los nombres. Python lo resuelve con `unicodedata`.
""" + refs([(2, "PySpark API: functions.udf", API + "functions.udf.html")]))
nb.code('''
import unicodedata


@F.udf(returnType=T.StringType())
def sin_tildes(texto):
    if texto is None:                         # 👈 la UDF recibe None cuando la columna es nula
        return None
    normal = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normal if not unicodedata.combining(c))


productos.select("nombre", sin_tildes("nombre").alias("sin_tildes")).show(5, truncate=False)
''')
nb.md("""
La misma tarea **sin UDF**, con la función nativa `translate`, que cambia cada carácter de la primera lista por el de
la misma posición en la segunda:
""")
nb.code('''
nativa = F.translate("nombre", "áéíóúÁÉÍÓÚñÑ", "aeiouAEIOUnN")
comparacion = productos.select(sin_tildes("nombre").alias("udf"), nativa.alias("nativa"))
print("Filas donde difieren:", comparacion.filter("udf <> nativa").count())
''')
nb.md("""
### ⚠️ Tres trampas de las UDF de Python

1. **Nulos.** Si la columna es nula, tu función recibe `None`. Si no lo controlas, la tarea falla con un
   `PythonException` (por ejemplo `TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'`).
2. **Tipo de retorno equivocado.** Si declaras `IntegerType` y devuelves un texto, Spark **no da error**: pone `null`.
3. **Sin tipo de retorno.** `F.udf(f)` devuelve **texto** aunque tu función devuelva números.
""")
nb.code('''
@F.udf(returnType=T.IntegerType())
def doble_mal(x):
    return str(x * 2)              # devuelve texto, pero declaramos entero


@F.udf                             # sin tipo de retorno → StringType
def doble_sin_tipo(x):
    return x * 2


df = spark.range(3).select(doble_mal("id").alias("mal"), doble_sin_tipo("id").alias("sin_tipo"))
df.show()
df.printSchema()
''')
nb.md("""
👆 La columna `mal` sale llena de `null` sin ningún aviso, y `sin_tipo` es de tipo `string`. Las dos situaciones son
preguntas clásicas del examen.
""")

nb.md(f"""
## 4. UDF en SQL: `spark.udf.register` y funciones SQL

Para usar una función de Python dentro de `spark.sql(...)` hay que **registrarla con un nombre**{sup(3)}:

```python
spark.udf.register("sin_tildes", sin_tildes)            # una UDF ya creada
spark.udf.register("cuadrado", lambda x: x * x, "int")  # o una función normal con su tipo
```

Si la lógica se puede escribir en SQL, es mejor una **función SQL**{sup(4)}: Catalyst la expande dentro del plan
como si hubieras escrito la expresión a mano, sin pasar por Python.

```sql
CREATE OR REPLACE TEMPORARY FUNCTION neto(c INT, p DOUBLE, d DOUBLE)
RETURNS DOUBLE
RETURN c * p * (1 - d)
```

En Databricks, si quitas `TEMPORARY` y usas un nombre de tres niveles (`catalogo.esquema.funcion`), la función queda
guardada en Unity Catalog y la pueden usar otras personas con permisos.
""" + refs([(3, "PySpark API: UDFRegistration.register", API + "UDFRegistration.register.html"),
            (4, "Databricks: CREATE FUNCTION (SQL y Python)",
             "https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-sql-function")]))
nb.code('''
ventas.createOrReplaceTempView("ventas")
productos.createOrReplaceTempView("productos")

spark.udf.register("sin_tildes", sin_tildes)
spark.sql("SELECT nombre, sin_tildes(nombre) AS limpio FROM productos WHERE nombre RLIKE '[áéíóú]' LIMIT 3").show(truncate=False)

spark.sql("""
    CREATE OR REPLACE TEMPORARY FUNCTION neto(c INT, p DOUBLE, d DOUBLE)
    RETURNS DOUBLE
    RETURN c * p * (1 - d)
""")
spark.sql("SELECT canal, ROUND(SUM(neto(cantidad, precio_unitario, descuento)), 2) AS neto FROM ventas GROUP BY canal ORDER BY canal").show()
''')

nb.md(f"""
## 5. Apache Arrow

**Apache Arrow** es un formato **columnar en memoria** que entienden la JVM y Python sin conversiones fila a
fila{sup(5)}. Spark lo usa para:

* `df.toPandas()` y `spark.createDataFrame(pandas_df)`: pasar datos entre Spark y pandas.
* **Pandas UDF**: enviar a Python **lotes** de filas como columnas de pandas.
* UDF de Python **optimizadas con Arrow** (`useArrow=True`, Spark 3.5+).

| Configuración | Qué controla |
|---|---|
| `spark.sql.execution.arrow.pyspark.enabled` | Usar Arrow en `toPandas` / `createDataFrame(pandas)` |
| `spark.sql.execution.arrow.pyspark.fallback.enabled` | Volver al método lento si Arrow no soporta un tipo |
| `spark.sql.execution.arrow.maxRecordsPerBatch` | Filas por lote enviadas a Python (por defecto 10 000) |
| `spark.sql.execution.pythonUDF.arrow.enabled` | Usar Arrow en todas las UDF de Python |

> ⚠️ `toPandas()` trae **todos** los datos al driver. Con Arrow es más rápido, pero sigue sin ser apto para tablas
> grandes. Filtra o agrega antes.
""" + refs([(5, "PySpark: Apache Arrow in PySpark", DOCS + "api/python/user_guide/sql/arrow_pandas.html")]))
nb.code('''
try:
    spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
except Exception as e:  # en algunos entornos gestionados no se puede cambiar (Arrow ya está activo)
    print("No se pudo cambiar la configuración:", type(e).__name__)

resumen = ventas.groupBy("canal").agg(F.sum("cantidad").alias("unidades")).toPandas()   # pequeño: cabe en el driver
print(type(resumen))
print(resumen.sort_values("canal").to_string(index=False))

de_vuelta = spark.createDataFrame(resumen)            # y de pandas a Spark
de_vuelta.printSchema()
''')
nb.code('''
# UDF de Python optimizada con Arrow: el mismo código, pero los datos viajan en lotes columnares
@F.udf(returnType=T.StringType(), useArrow=True)
def sin_tildes_arrow(texto):
    if texto is None:
        return None
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


productos.select(sin_tildes_arrow("nombre").alias("limpio")).show(3, truncate=False)
''')

nb.md(f"""
## 6. Pandas UDF

Una **Pandas UDF** (o *UDF vectorizada*) recibe **una `pandas.Series` por lote** en lugar de un valor por fila{sup(6)}.
Se declara con `@F.pandas_udf(tipo)` y el **tipo de función se deduce de las anotaciones de tipo** de Python:

| Anotación | Tipo | Uso |
|---|---|---|
| `pd.Series → pd.Series` | Escalar (Series a Series) | `select`, `withColumn` |
| `Iterator[pd.Series] → Iterator[pd.Series]` | Iterador | Cargar algo caro **una vez por partición** (un modelo) |
| `pd.Series → float` (o un escalar) | Agregación | `groupBy().agg()`, ventanas |

La Series de salida debe tener **la misma longitud** que la de entrada (en la versión escalar).
""" + refs([(6, "PySpark API: functions.pandas_udf", API + "functions.pandas_udf.html")]))
nb.code('''
@F.pandas_udf("double")
def neto_pd(cantidad: pd.Series, precio: pd.Series, descuento: pd.Series) -> pd.Series:
    return cantidad * precio * (1 - descuento)        # operación vectorizada de pandas: todo el lote de una vez


con_pandas = ventas.select(F.round(F.sum(neto_pd("cantidad", "precio_unitario", "descuento")), 2)).first()[0]
nativo = ventas.select(F.round(F.sum(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))), 2)).first()[0]
print("Pandas UDF:", con_pandas, "| Nativo:", nativo)
''')
nb.code('''
from typing import Iterator


@F.pandas_udf("string")
def categoria_corta(lotes: Iterator[pd.Series]) -> Iterator[pd.Series]:
    abreviaturas = {"Tecnología": "TEC", "Hogar": "HOG", "Deportes": "DEP"}   # imagina que esto es caro de cargar
    for lote in lotes:                                                    # se carga una vez y se usa en cada lote
        yield lote.map(lambda c: abreviaturas.get(c, c[:3].upper()))


productos.groupBy(categoria_corta("categoria").alias("cat")).count().orderBy("cat").show()
''')
nb.code('''
@F.pandas_udf("double")
def descuento_ponderado(descuento: pd.Series, cantidad: pd.Series) -> float:
    return float((descuento * cantidad).sum() / cantidad.sum())      # devuelve UN valor por grupo


ventas.groupBy("canal").agg(F.round(descuento_ponderado("descuento", "cantidad"), 4).alias("desc_ponderado")) \\
      .orderBy("canal").show()
''')
nb.md("""
> ⚠️ **Trampa de los lotes.** Una Pandas UDF escalar ve **un lote**, no la columna completa. Si calculas
> `(s - s.mean()) / s.std()` dentro de ella, la media es la **del lote**, no la de toda la tabla, y el resultado
> cambia con el tamaño del lote. Para estadísticas por grupo usa una Pandas UDF de agregación o `applyInPandas`.
""")

nb.md(f"""
## 7. Pandas Function API: `applyInPandas` y `mapInPandas`

Estas funciones no devuelven una columna, sino **un DataFrame completo**, y hay que declarar su esquema de salida{sup(7)}.

| Método | Qué recibe tu función | Uso típico |
|---|---|---|
| `df.groupBy(...).applyInPandas(f, schema)` | Un `pd.DataFrame` con **todas las filas de un grupo** | Lógica por grupo con pandas |
| `df.mapInPandas(f, schema)` | Un iterador de `pd.DataFrame` (lotes de una partición) | Transformar o filtrar lotes |
| `df1.groupBy(k).cogroup(df2.groupBy(k)).applyInPandas(f, schema)` | Dos `pd.DataFrame` del mismo grupo | Uniones complejas por grupo |

> ⚠️ Con `applyInPandas` **todo el grupo** debe caber en la memoria de un ejecutor. Un grupo gigante (sesgo) puede
> provocar errores de memoria.
""" + refs([(7, "PySpark: Pandas Function APIs", DOCS + "api/python/user_guide/sql/arrow_pandas.html#pandas-function-apis")]))
nb.code('''
def normalizar_precio(pdf: pd.DataFrame) -> pd.DataFrame:
    """Precio relativo al precio medio de la categoría (todo el grupo está en pdf)."""
    pdf = pdf.copy()
    pdf["precio_relativo"] = (pdf["precio_unitario"] / pdf["precio_unitario"].mean()).round(3)
    return pdf[["categoria", "nombre", "precio_unitario", "precio_relativo"]]


relativos = productos.groupBy("categoria").applyInPandas(
    normalizar_precio,
    schema="categoria string, nombre string, precio_unitario double, precio_relativo double")
relativos.orderBy(F.desc("precio_relativo")).show(5, truncate=False)
''')
nb.code('''
def solo_grandes(lotes):
    for pdf in lotes:                                   # cada pdf es un lote de una partición
        grandes = pdf[pdf["cantidad"] >= 4]
        yield grandes.assign(neto=grandes["cantidad"] * grandes["precio_unitario"] * (1 - grandes["descuento"]))


grandes = ventas.select("id_venta", "cantidad", "precio_unitario", "descuento").mapInPandas(
    solo_grandes, schema="id_venta long, cantidad long, precio_unitario double, descuento double, neto double")
print("Ventas con 4 o más unidades:", grandes.count())
''')

nb.md(f"""
## 8. Funciones de tabla en Python (UDTF)

Una **UDTF** devuelve **varias filas** por cada llamada{sup(8)}. Se define como una clase con un método `eval` que usa
`yield`. Es menos frecuente en el examen, pero conviene reconocerla:
""" + refs([(8, "PySpark: Python User-defined Table Functions", DOCS + "api/python/user_guide/sql/python_udtf.html")]))
nb.code('''
from pyspark.sql.functions import udtf


@udtf(returnType="n: int, cuadrado: int")
class Cuadrados:
    def eval(self, hasta: int):
        for i in range(1, hasta + 1):
            yield i, i * i


Cuadrados(F.lit(4)).show()
''')

nb.md(f"""
## 9. El coste en el plan físico

En el plan físico, una UDF de Python aparece como **`BatchEvalPython`** y una Pandas UDF (o una UDF con Arrow) como
**`ArrowEvalPython`**{sup(9)}. Las funciones nativas no añaden ningún operador: se integran en la proyección.

Además, como Catalyst no entiende la UDF, **un filtro con UDF no se empuja al origen de datos**: Spark lee todas las
filas y filtra después.
""" + refs([(9, "Databricks: User-defined functions (UDFs) in Unity Catalog / rendimiento de UDF",
             "https://docs.databricks.com/aws/en/udf/")]))
nb.code('''
import io
import re
from contextlib import redirect_stdout


def plan(df):
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain()
    return b.getvalue()


es_app = F.udf(lambda c: c == "app", "boolean")
con_nativa = ventas.filter(F.col("canal") == "app")
con_udf = ventas.filter(es_app("canal"))

for nombre, df in [("Nativa", con_nativa), ("UDF", con_udf)]:
    p = plan(df)
    print(f"{nombre:7} | ¿operador EvalPython?:", "EvalPython" in p,
          "| ¿filtro empujado al Parquet?:", bool(re.search(r"(PushedFilters|DataFilters): \\[[^\\]]*canal", p)))
print("Mismo resultado:", con_nativa.count() == con_udf.count())
''')
nb.md("""
👆 Con la función nativa el filtro llega al lector de Parquet (en Spark aparece como
`PushedFilters: [EqualTo(canal,app)]`; en Photon, como `DataFilters: [(canal = app)]` en el `PhotonScan`), que puede
saltarse bloques enteros del archivo. Con la UDF, Spark lee todo, envía la columna a Python y filtra al final.
""")

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Busca primero una **función nativa**; después una función SQL; después una **Pandas UDF**.
* Declara siempre el **tipo de retorno** y controla los **nulos** dentro de la función.
* Usa la versión **Iterator** de Pandas UDF para cargar recursos caros (modelos, diccionarios) una vez.
* Prueba la función de Python **por separado** con algunos valores antes de convertirla en UDF.
* Filtra con funciones nativas **antes** de aplicar la UDF, para que procese menos filas.

### ❌ Malas prácticas

* Usar una UDF para algo que ya existe (`upper`, `regexp_replace`, `when`...).
* Calcular estadísticas de "toda la columna" dentro de una Pandas UDF escalar (solo ve un lote).
* Llamar a `toPandas()` sobre una tabla grande.
* Capturar en la UDF objetos enormes o no serializables (conexiones a bases de datos, la SparkSession).

### 💡 Tips para el examen

* `F.udf(f)` sin tipo → `StringType`. Tipo incorrecto → `null` sin error.
* `spark.udf.register("nombre", f, tipo)` para usarla en SQL.
* Pandas UDF: `@pandas_udf("tipo")` y el comportamiento lo deciden las **anotaciones de tipo**.
* Arrow acelera `toPandas`, `createDataFrame(pandas)` y las Pandas UDF.
* `applyInPandas` necesita `groupBy` y un **esquema de salida**; `mapInPandas` trabaja sobre lotes.
* Plan: `BatchEvalPython` (UDF) y `ArrowEvalPython` (Pandas UDF).
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · UDF y su versión nativa

Crea una UDF `tramo_edad` que devuelva `"joven"` (menos de 30), `"adulto"` (menos de 60) o `"senior"`, y cuenta los
clientes por tramo. Después escribe la misma lógica con `F.when` y comprueba que los resultados coinciden.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La UDF necesita el control de `None` y el tipo de retorno. La versión con `F.when` es más corta, se ejecuta en la JVM
y Catalyst la entiende. Comparamos los resultados con `exceptAll`: si no queda ninguna fila, son iguales.

⚠️ Hay 19 clientes sin edad. En la UDF devolvemos `None`, pero en `F.when` una comparación con nulo es falsa y la fila
cae en `otherwise("senior")`. Por eso el primer intento nativo **no coincide**: hay que tratar el nulo explícitamente.
</details>""")
nb.code('''
@F.udf("string")
def tramo_edad(edad):
    if edad is None:
        return None
    return "joven" if edad < 30 else "adulto" if edad < 60 else "senior"


con_udf = clientes.groupBy(tramo_edad("edad").alias("tramo")).count()
iguales = lambda a, b: a.exceptAll(b).count() == 0 and b.exceptAll(a).count() == 0

# Primer intento nativo: ¡olvida los nulos!
ingenuo = clientes.groupBy(
    F.when(F.col("edad") < 30, "joven").when(F.col("edad") < 60, "adulto").otherwise("senior").alias("tramo")).count()
# Versión correcta: una edad nula no es "senior"
nativo = clientes.groupBy(
    F.when(F.col("edad").isNull(), None).when(F.col("edad") < 30, "joven").when(F.col("edad") < 60, "adulto")
     .otherwise("senior").alias("tramo")).count()
con_udf.orderBy("tramo").show()
print("¿Iguales (ingenuo)?:", iguales(con_udf, ingenuo), "| ¿Iguales (con nulos)?:", iguales(con_udf, nativo))
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Una función SQL reutilizable

Crea una función SQL temporal `tramo_precio(p DOUBLE)` que devuelva `"bajo"` (menos de 50), `"medio"` (menos de 300)
o `"alto"`. Úsala en una consulta que cuente los productos por tramo y muestre su precio medio.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una función SQL con `CASE` no pasa por Python: Catalyst la sustituye por la expresión. Es la opción más eficiente para
reutilizar lógica en SQL.
</details>""")
nb.code('''
spark.sql("""
    CREATE OR REPLACE TEMPORARY FUNCTION tramo_precio(p DOUBLE)
    RETURNS STRING
    RETURN CASE WHEN p < 50 THEN 'bajo' WHEN p < 300 THEN 'medio' ELSE 'alto' END
""")
spark.sql("""
    SELECT tramo_precio(precio_unitario) AS tramo, COUNT(*) AS productos, ROUND(AVG(precio_unitario), 2) AS precio_medio
    FROM productos GROUP BY 1 ORDER BY precio_medio
""").show()
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Pandas UDF de agregación

Calcula, por `metodo_pago`, el **ticket mediano** (neto de cada venta) con una Pandas UDF de agregación. Compara con la
función nativa `F.median` (Spark 3.4+).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La anotación `pd.Series -> float` convierte la Pandas UDF en una agregación: recibe todos los valores del grupo y
devuelve uno. `F.median` hace lo mismo de forma nativa; ambas coinciden (redondeadas a 2 decimales).

⚠️ Una Pandas UDF de agregación **no se puede mezclar** con agregaciones nativas en el mismo `agg`
(`INVALID_PANDAS_UDF_PLACEMENT`). Por eso calculamos cada una por separado y las unimos.
</details>""")
nb.code('''
@F.pandas_udf("double")
def mediana(v: pd.Series) -> float:
    return float(v.median())


neto = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))
con_neto = ventas.withColumn("neto", neto)
pandas_ = con_neto.groupBy("metodo_pago").agg(F.round(mediana("neto"), 2).alias("mediana_pandas"))
nativa = con_neto.groupBy("metodo_pago").agg(F.round(F.median("neto"), 2).alias("mediana_nativa"))
pandas_.join(nativa, "metodo_pago").orderBy("metodo_pago").show()
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Top 2 por categoría con `applyInPandas`

Con `applyInPandas`, devuelve para cada categoría los **2 productos con más neto vendido** y su porcentaje sobre el
neto de la categoría. Comprueba el resultado con una solución nativa basada en ventanas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Primero agregamos con Spark (neto por producto); así cada grupo que llega a pandas es pequeño. Dentro de la función,
pandas ordena, calcula el porcentaje y se queda con dos filas. La versión nativa usa `row_number` y una ventana sin
orden para el total de la categoría. La versión nativa suele ser preferible; `applyInPandas` brilla cuando la lógica
por grupo es difícil de expresar con funciones de Spark.
</details>""")
nb.code('''
por_producto = (ventas.join(productos.select("id_producto", "nombre", "categoria"), "id_producto")
                .groupBy("categoria", "nombre")
                .agg(F.round(F.sum(neto), 2).alias("neto")))


def top2(pdf: pd.DataFrame) -> pd.DataFrame:
    pdf = pdf.sort_values(["neto", "nombre"], ascending=[False, True])
    pdf["pct"] = (100 * pdf["neto"] / pdf["neto"].sum()).round(1)
    return pdf.head(2)


con_pandas = por_producto.groupBy("categoria").applyInPandas(
    top2, schema="categoria string, nombre string, neto double, pct double")

from pyspark.sql.window import Window
orden = Window.partitionBy("categoria").orderBy(F.desc("neto"), "nombre")
total = Window.partitionBy("categoria")
nativa = (por_producto.withColumn("pct", F.round(100 * F.col("neto") / F.sum("neto").over(total), 1))
          .withColumn("rn", F.row_number().over(orden)).filter("rn <= 2").drop("rn"))

con_pandas.orderBy("categoria", F.desc("neto")).show(truncate=False)
print("¿Iguales?:", con_pandas.exceptAll(nativa).count() == 0)
''')

nb.md("""
## 12. Resumen

* Una UDF ejecuta tu código por fila; cuesta serialización, es opaca para Catalyst y no usa Photon.
* Preferencia: nativa → función SQL → Pandas UDF → UDF de Python.
* `F.udf(f, tipo)`: sin tipo → `string`; tipo incorrecto → `null`; controla los `None`.
* `spark.udf.register` para SQL; `CREATE [TEMPORARY] FUNCTION ... RETURN` para funciones SQL.
* Arrow: formato columnar que acelera `toPandas`, `createDataFrame(pandas)` y las Pandas UDF.
* Pandas UDF: Series→Series, Iterator, Series→escalar (agregación); `applyInPandas` y `mapInPandas`.
* Plan físico: `BatchEvalPython` / `ArrowEvalPython`; los filtros con UDF no se empujan al origen.

**Siguiente:** `B12_ejercicios.ipynb`, `B12_guia_teorica.pdf` y `B12_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
