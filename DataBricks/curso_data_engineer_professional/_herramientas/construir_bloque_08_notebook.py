"""Construye el notebook de teoría del Bloque 8 · UDF: Python, Pandas y Unity Catalog."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B08
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 8
nb = Notebook()
SPK = "https://spark.apache.org/docs/latest/api/python/"
cabecera(nb, N, "3 horas", [
    "Explicar **por qué** una UDF de Python es más lenta que una función nativa y cuándo se justifica.",
    "Escribir UDF de Python con **Arrow** y **Pandas UDF** (Series → Series, iterador y agregación).",
    "Procesar grupos y particiones con **`applyInPandas`** y **`mapInPandas`**.",
    "Crear **funciones en Unity Catalog** (SQL y Python), compartirlas con `GRANT EXECUTE` y usarlas desde SQL.",
], [
    "Preparación del entorno",
    "¿Por qué las UDF de Python son lentas?",
    "UDF de Python y Arrow",
    "Pandas UDF",
    "applyInPandas y mapInPandas",
    "Funciones en Unity Catalog",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b08", PREP_B08, """
La preparación crea `TX` (200.000 transacciones de 500 clientes en COP, USD, PEN y MXN, con una descripción con
espacios y mayúsculas sobrantes) y `TASAS` (conversión a USD). `cronometrar(nombre, df)` ejecuta un DataFrame
completo sin traer filas y mide el tiempo.
""")

# 2
nb.md(f"""
## 2. ¿Por qué las UDF de Python son lentas?

Una UDF (*user-defined function*) de Python ejecuta tu código **fuera de la JVM** de Spark{sup(1)}:

1. Spark **serializa** las filas y las envía a un proceso Python.
2. Python ejecuta la función fila a fila y **devuelve** los resultados serializados.
3. El optimizador **no ve dentro** de la UDF: no puede reordenarla, empujar filtros a través de ella ni generar código
   (*codegen*). En Databricks, Photon tampoco la acelera.

**Orden de preferencia**:

| Opción | Velocidad | Cuándo |
|---|---|---|
| Funciones nativas (`F.*`, SQL) | ⭐⭐⭐⭐ | Siempre que exista una (hay más de 400) |
| UDF SQL (`CREATE FUNCTION ... RETURN expr`) | ⭐⭐⭐⭐ | Reutilizar una expresión: se expande en línea |
| Pandas UDF / UDF con Arrow | ⭐⭐⭐ | Lógica Python vectorizable (numpy, pandas, librerías) |
| UDF de Python fila a fila | ⭐ | Última opción: librerías que solo trabajan con un valor |
""" + refs([(1, "User-defined functions (UDFs)", DBX + "udf/")]))
nb.code('''
base = spark.table(TX).cache()
cronometrar("calentamiento (lee la tabla y la deja en caché)", base)


def iva_py(monto):
    return round(monto * 1.19, 2) if monto is not None else None


iva_udf = udf(iva_py, "double")
t_nativa = cronometrar("nativa: F.round(monto * 1.19, 2)", base.select(F.round(F.col("monto") * 1.19, 2).alias("iva")))
t_udf = cronometrar("UDF de Python fila a fila", base.select(iva_udf("monto").alias("iva")))
print(f"La UDF tardó {t_udf / max(t_nativa, 0.01):.1f} veces lo que la expresión nativa")
''')
nb.md("""
Los tiempos exactos dependen del cómputo (y con pocas filas pesa más el arranque), pero la UDF fila a fila suele ser
**varias veces** más lenta, y la diferencia crece con el volumen. Antes de escribir una UDF, busca la función nativa.
""")
casos(nb, N, "udf")

# 3
nb.md(f"""
## 3. UDF de Python y Arrow

Con **Arrow**, los datos viajan entre la JVM y Python en formato columnar por lotes, en lugar de fila a fila con
*pickle*. Se activa por UDF (`useArrow=True`) o para todas (`spark.sql.execution.pythonUDF.arrow.enabled`){sup(2)}.
La función sigue recibiendo **un valor** cada vez, pero la serialización es mucho más barata.

```python
@udf("string", useArrow=True)
def limpiar(s): ...
spark.udf.register("limpiar", limpiar)      # para usarla desde SQL en esta sesión
```
""" + refs([(2, "Arrow-optimized Python UDFs", SPK + "user_guide/sql/arrow_pandas.html")]))
nb.code('''
iva_arrow = udf(iva_py, "double", useArrow=True)
cronometrar("UDF de Python con Arrow", base.select(iva_arrow("monto").alias("iva")))


def limpiar_py(s):
    return " ".join(s.split()).lower() if s is not None else None


spark.udf.register("limpiar", udf(limpiar_py, "string", useArrow=True))   # disponible en SQL en esta sesión
spark.sql(f"SELECT descripcion, limpiar(descripcion) AS limpia FROM {TX} LIMIT 3").show(truncate=False)
''')

# 4
nb.md(f"""
## 4. Pandas UDF

Una **Pandas UDF** (vectorizada) recibe **lotes** como `pandas.Series` y devuelve lotes{sup(3)}. El tipo se deduce de
las anotaciones:

| Firma | Tipo | Uso |
|---|---|---|
| `Series → Series` | Escalar | Transformar una columna con numpy/pandas |
| `Iterator[Series] → Iterator[Series]` | Escalar con estado inicial | Cargar algo caro **una vez** por partición (un modelo, un diccionario) |
| `Series → escalar` | Agregación | Con `groupBy().agg()` o en ventanas |
""" + refs([(3, "pandas user-defined functions", DBX + "udf/pandas")]))
nb.code('''
tasas = {r.moneda: r.a_usd for r in spark.table(TASAS).collect()}


@pandas_udf("double")
def iva_pandas(monto: pd.Series) -> pd.Series:
    return (monto * 1.19).round(2)


cronometrar("Pandas UDF (Series → Series)", base.select(iva_pandas("monto").alias("iva")))


@pandas_udf("double")
def a_usd(monto: pd.Series, moneda: pd.Series) -> pd.Series:
    return (monto * moneda.map(tasas)).round(4)

from typing import Iterator, Tuple


@pandas_udf("double")
def a_usd_iter(lotes: Iterator[Tuple[pd.Series, pd.Series]]) -> Iterator[pd.Series]:
    tabla_tasas = dict(tasas)            # aquí iría la carga cara (un modelo, un archivo): una vez por partición
    for monto, moneda in lotes:
        yield (monto * moneda.map(tabla_tasas)).round(4)


@pandas_udf("double")
def rango_intercuartil(x: pd.Series) -> float:
    return float(x.quantile(0.75) - x.quantile(0.25))


con_usd = base.withColumn("usd", a_usd_iter("monto", "moneda"))
# Una Pandas UDF de agregación no puede mezclarse con agregados nativos en el mismo agg(): se calculan aparte
totales = con_usd.groupBy("moneda").agg(F.round(F.sum("usd"), 2).alias("total_usd"))
iqr = con_usd.groupBy("moneda").agg(F.round(rango_intercuartil("usd"), 2).alias("iqr_usd"))
totales.join(iqr, "moneda").orderBy("moneda").show()
''')
nb.md("""
> 💡 La conversión de este ejemplo se puede hacer **sin UDF** con un join a `TASAS` (o un `CASE`/`map` literal), y es
> lo correcto en producción. La Pandas UDF tiene sentido cuando la lógica necesita una librería de Python (por
> ejemplo `scipy`, un modelo de `scikit-learn` o un parser especializado).
""")
casos(nb, N, "tipo_udf")

# 5
nb.md(f"""
## 5. `applyInPandas` y `mapInPandas`

| API | Recibe | Devuelve | Uso |
|---|---|---|---|
| `df.groupBy(...).applyInPandas(f, schema)` | Un `DataFrame` de pandas **por grupo** | Un `DataFrame` de pandas | Lógica por cliente, por dispositivo: normalizar, ajustar un modelo, detectar anomalías |
| `df.mapInPandas(f, schema)` | Un **iterador** de `DataFrame` por partición | Un iterador | Filtrar o expandir filas con pandas, inferencia por lotes |

Con `applyInPandas`, **todo el grupo** debe caber en la memoria de un ejecutor: un grupo gigante (*skew*) provoca
errores de memoria{sup(4)}.
""" + refs([(4, "Pandas function APIs", DBX + "pandas/pandas-function-apis")]))
nb.code('''
def zscore_por_cliente(pdf: pd.DataFrame) -> pd.DataFrame:
    std = pdf["usd"].std(ddof=0) or 1.0
    pdf["z"] = (pdf["usd"] - pdf["usd"].mean()) / std
    return pdf[["id_tx", "id_cliente", "usd", "z"]]


anomalias = (con_usd.groupBy("id_cliente")
             .applyInPandas(zscore_por_cliente, "id_tx LONG, id_cliente INT, usd DOUBLE, z DOUBLE")
             .filter("abs(z) > 3"))
print("Transacciones anómalas (|z| > 3 respecto a su cliente):", anomalias.count())


def solo_grandes(lotes):
    for pdf in lotes:
        yield pdf[pdf["usd"] > 1000][["id_tx", "usd"]]


print("Transacciones > 1.000 USD:", con_usd.mapInPandas(solo_grandes, "id_tx LONG, usd DOUBLE").count())
''')

# 6
nb.md(f"""
## 6. Funciones en Unity Catalog

Una función creada con `CREATE FUNCTION catalogo.esquema.nombre` queda **registrada en Unity Catalog**: cualquiera
con permiso `EXECUTE` (y `USE` en catálogo y esquema) puede usarla desde SQL, notebooks, tableros o Genie{sup(5)}.

| Tipo | Sintaxis | Notas |
|---|---|---|
| SQL escalar | `RETURNS DOUBLE RETURN x * 1.19` | Se **expande en línea**: tan rápida como escribir la expresión |
| SQL de tabla | `RETURNS TABLE (...) RETURN SELECT ...` | Una "vista con parámetros" |
| Python | `RETURNS ... LANGUAGE PYTHON AS $$ ... $$` | Se ejecuta en un entorno aislado; útil para lógica que solo existe en Python |

```sql
CREATE OR REPLACE FUNCTION main.finanzas.a_usd(monto DOUBLE, moneda STRING)
  RETURNS DOUBLE
  COMMENT 'Convierte a USD con tasas fijas'
  RETURN monto * CASE moneda WHEN 'COP' THEN 0.00025 WHEN 'PEN' THEN 0.27 WHEN 'MXN' THEN 0.055 ELSE 1 END;

GRANT EXECUTE ON FUNCTION main.finanzas.a_usd TO `analistas`;
```

Las funciones de Unity Catalog son también la base de los **filtros de filas** y las **máscaras de columnas**
(Bloque 22).
""" + refs([(5, "CREATE FUNCTION (SQL and Python)", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-sql-function")]))
nb.code('''
F_IVA = tabla("b08_iva")
F_USD = tabla("b08_a_usd")
F_CLIENTES = tabla("b08_clientes_de")
spark.sql(f"CREATE OR REPLACE FUNCTION {F_IVA}(monto DOUBLE) RETURNS DOUBLE RETURN ROUND(monto * 1.19, 2)")
spark.sql(f"""CREATE OR REPLACE FUNCTION {F_USD}(monto DOUBLE, moneda STRING) RETURNS DOUBLE
              COMMENT 'Convierte a USD con tasas fijas'
              RETURN ROUND(monto * CASE moneda WHEN 'COP' THEN 0.00025 WHEN 'PEN' THEN 0.27
                                               WHEN 'MXN' THEN 0.055 ELSE 1 END, 4)""")
spark.sql(f"""CREATE OR REPLACE FUNCTION {F_CLIENTES}(m STRING)
              RETURNS TABLE (id_cliente INT, transacciones BIGINT)
              RETURN SELECT id_cliente, COUNT(*) FROM {TX} WHERE moneda = m GROUP BY id_cliente""")
spark.sql(f"SELECT id_tx, monto, moneda, {F_IVA}(monto) AS con_iva, {F_USD}(monto, moneda) AS usd FROM {TX} LIMIT 4").show()
if EN_DATABRICKS:
    spark.sql(f"SELECT * FROM {F_CLIENTES}('PEN') ORDER BY transacciones DESC, id_cliente LIMIT 3").show()
else:   # Spark OSS no admite llamar a funciones de tabla con nombre de esquema
    print("En local la función de tabla se crea, pero solo Databricks permite llamarla como esquema.funcion(...)")
cronometrar("UDF SQL de Unity Catalog", spark.sql(f"SELECT {F_USD}(monto, moneda) AS usd FROM {TX}"))
''')
nb.code('''
if EN_DATABRICKS:
    F_NORM = tabla("b08_normalizar")
    try:
        spark.sql(f"""CREATE OR REPLACE FUNCTION {F_NORM}(s STRING) RETURNS STRING LANGUAGE PYTHON AS $$
import unicodedata
return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower() if s else None
$$""")
        spark.sql(f"SELECT {F_NORM}('Bogotá Medellín') AS normalizado").show()
    except Exception as e:
        print("Las funciones Python de UC no están disponibles en este cómputo:", error_corto(e))
else:
    print("LANGUAGE PYTHON en Unity Catalog solo existe en Databricks; en local mostramos solo las funciones SQL.")
''')
casos(nb, N, "uc")

# 7
nb.md("""
## 7. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Primero funciones nativas; después UDF SQL; después Pandas UDF; la UDF fila a fila al final.
* `useArrow=True` cuando no queda más remedio que una UDF escalar de Python.
* Iterador de Series para cargar recursos caros una vez por partición.
* Funciones reutilizables **en Unity Catalog**, con `COMMENT` y `GRANT EXECUTE`, en lugar de copiar código.

**❌ Malas prácticas**

* UDF de Python para algo que hace `F.regexp_replace`, `F.when` o un join.
* `applyInPandas` con grupos enormes o desbalanceados.
* `collect()` + bucle de Python para transformar datos.
* Registrar con `spark.udf.register` lógica que otros equipos deben reutilizar (solo vive en tu sesión).

**🎯 Tips para el examen**

* La UDF de Python es una caja negra: sin *pushdown*, sin *codegen*, con serialización JVM↔Python.
* Pandas UDF = lotes de `pd.Series`; el tipo lo dan las anotaciones.
* `applyInPandas` = por grupo; `mapInPandas` = por partición (iterador).
* UDF SQL de UC: se expande en línea; permiso `EXECUTE`.
""")

# 8
nb.md("## 8. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Reemplazar una UDF por funciones nativas", """
Una UDF extrae el número de tienda de la descripción (`"TIENDA-3"` → `3`). Reescríbela sin UDF.
""", """
`regexp_extract` hace exactamente eso, dentro de la JVM y visible para el optimizador.
""", '''
tienda_udf = udf(lambda s: int(s.split("TIENDA-")[1].split()[0]), "int")
con_udf = base.select("id_tx", tienda_udf("descripcion").alias("tienda"))
nativa = base.select("id_tx", F.regexp_extract("descripcion", r"TIENDA-(\\d+)", 1).cast("int").alias("tienda"))
print("¿Mismo resultado?", con_udf.exceptAll(nativa).count() == 0)
nativa.groupBy("tienda").count().orderBy("tienda").show()
''')
resuelto(nb, "🟡", 2, "Agregación con Pandas UDF en una ventana", """
Calcula, para cada transacción, la **mediana** del importe en USD de su cliente usando una Pandas UDF de agregación
sobre una ventana.
""", """
Las Pandas UDF de agregación funcionan también con `.over(Window...)` (ventanas sin marco o con marco completo). Para
la mediana también existe `F.median` nativa: compara ambos.
""", '''
from pyspark.sql.window import Window


@pandas_udf("double")
def mediana(x: pd.Series) -> float:
    return float(x.median())


w = Window.partitionBy("id_cliente")
r = (con_usd.filter("id_cliente <= 3")
     .withColumn("mediana_pandas", F.round(mediana("usd").over(w), 4))
     .withColumn("mediana_nativa", F.round(F.median("usd").over(w), 4)))
r.select("id_cliente", "mediana_pandas", "mediana_nativa").distinct().orderBy("id_cliente").show()
''')
resuelto(nb, "🔴", 3, "Un modelo por grupo", """
Con `applyInPandas`, ajusta por moneda una recta `usd ≈ a · id_tx + b` (tendencia) y devuelve una fila por moneda con
la pendiente.
""", """
Cada grupo llega como un `DataFrame` de pandas: se puede usar numpy (`polyfit`) o cualquier librería. La salida no
tiene por qué tener el mismo número de filas que la entrada.
""", '''
import numpy as np


def tendencia(pdf: pd.DataFrame) -> pd.DataFrame:
    a, b = np.polyfit(pdf["id_tx"].astype(float), pdf["usd"], 1)
    return pd.DataFrame({"moneda": [pdf["moneda"].iloc[0]], "usd_por_cada_1000_tx": [round(a * 1000, 4)],
                         "filas": [len(pdf)]})


(con_usd.groupBy("moneda").applyInPandas(tendencia, "moneda STRING, usd_por_cada_1000_tx DOUBLE, filas LONG")
 .orderBy("moneda").show())
''')
resuelto(nb, "🟣", 4, "Función de tabla con parámetros", """
Crea en Unity Catalog una función de tabla `top_clientes(moneda, n)` que devuelva los *n* clientes con más importe
en esa moneda, y úsala para COP y USD.
""", """
`RETURNS TABLE` + `RETURN SELECT ...` con los parámetros dentro de la consulta. Es una "vista con parámetros" que
se puede compartir con `GRANT EXECUTE`. `LIMIT` exige una constante, así que el *top-N* se hace con `row_number()`.
""", '''
F_TOP = tabla("b08_top_clientes")
spark.sql(f"""CREATE OR REPLACE FUNCTION {F_TOP}(m STRING, n INT)
              RETURNS TABLE (id_cliente INT, total DOUBLE)
              RETURN SELECT id_cliente, total FROM (
                       SELECT id_cliente, ROUND(SUM(monto), 2) AS total,
                              row_number() OVER (ORDER BY SUM(monto) DESC, id_cliente) AS rn
                       FROM {TX} WHERE moneda = m GROUP BY id_cliente)
                     WHERE rn <= n""")
if EN_DATABRICKS:
    spark.sql(f"SELECT 'COP' AS moneda, * FROM {F_TOP}('COP', 3) UNION ALL SELECT 'USD', * FROM {F_TOP}('USD', 3)").show()
else:
    print("Función creada; en Databricks se consulta con SELECT * FROM", F_TOP + "('COP', 3)")
spark.sql(f"DROP FUNCTION IF EXISTS {F_TOP}")
''')

nb.md("Limpieza:")
nb.code('''
base.unpersist()
limpiar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "UDF de Python = caja negra con serialización: primero nativas, luego UDF SQL, luego Pandas UDF.",
    "`useArrow=True` abarata la serialización de las UDF escalares.",
    "Pandas UDF: Series → Series, iterador (carga única por partición) y agregación.",
    "`applyInPandas` por grupo (cuidado con el *skew*), `mapInPandas` por partición.",
    "Funciones de Unity Catalog (SQL, de tabla y Python) con `GRANT EXECUTE`; base de filtros y máscaras.",
])
nb.guardar(notebook_teoria(N))
