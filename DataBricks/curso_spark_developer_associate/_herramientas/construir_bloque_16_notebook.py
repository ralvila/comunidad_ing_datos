"""Construye el notebook de teoría del Bloque 16 · Depuración y resolución de problemas."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_depuracion" / "B16_teoria_depuracion.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
PYAPI = "https://spark.apache.org/docs/latest/api/python/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 16 · Depuración y resolución de problemas

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio-avanzado (requiere los Bloques 2 y 5 a 15)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. **Leer** un error de Spark: la parte de Python, la de la JVM, la **clase de error** y el **SQLSTATE**.
2. Reconocer los **errores más frecuentes** y su causa.
3. Entender el **modo ANSI** de Spark 4 y usar las funciones `try_*`.
4. Diagnosticar errores en **UDF**, problemas de **memoria** y errores de **serialización**.
5. Usar la **Spark UI**, los **logs** y técnicas de aislamiento para encontrar la causa.
6. Escribir **pruebas** sencillas para DataFrames.

Cubre **Troubleshooting and Tuning Apache Spark DataFrame API Applications (10 %)**.

## 📚 Contenido

1. Preparación del entorno
2. Cómo leer un error de Spark
3. Catálogo de errores frecuentes
4. Modo ANSI y funciones `try_*`
5. Errores dentro de UDF
6. Problemas de memoria y de serialización
7. La Spark UI y los logs
8. Registrar mensajes (*logging*)
9. Técnicas para aislar un problema
10. Pruebas de DataFrames
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.errors import PySparkException
from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")


def diagnosticar(etiqueta, accion):
    """Ejecuta `accion` y, si falla, muestra el tipo, la clase de error y el SQLSTATE."""
    try:
        accion()
        print(f"{etiqueta:34} → sin error")
    except PySparkException as e:
        primera = str(e).strip().splitlines()[0][:90]
        print(f"{etiqueta:34} → {type(e).__name__} | clase: {e.getErrorClass()} | SQLSTATE: {e.getSqlState()}")
        print(f"{'':34}   {primera}")


try:
    print("Modo ANSI:", spark.conf.get("spark.sql.ansi.enabled"))
except Exception:
    print("Modo ANSI: no se puede leer en este entorno")
''')

nb.md(f"""
## 2. Cómo leer un error de Spark

Un error de PySpark suele tener tres partes:

1. **El *traceback* de Python**: dónde, en **tu** código, se llamó a la operación que falló. Busca la línea de tu
   notebook (`Cell In[...]`, `line N`).
2. **El mensaje con la clase de error**, por ejemplo
   `[UNRESOLVED_COLUMN.WITH_SUGGESTION] A column ... with name 'x' cannot be resolved. Did you mean ...? SQLSTATE: 42703`.
3. **El *stack trace* de la JVM** (líneas `at org.apache.spark...`): útil para quien desarrolla Spark; tú casi siempre
   puedes ignorarlo.

Desde Spark 3.4 los errores tienen una **clase de error** estable (`DIVIDE_BY_ZERO`, `PATH_NOT_FOUND`...) y un
**SQLSTATE** estándar de 5 caracteres{sup(1)}. Los dos primeros caracteres indican la familia:

| SQLSTATE empieza por | Familia | Ejemplos |
|---|---|---|
| `42` | Error de sintaxis o de análisis | Columna o tabla inexistente, tipos incompatibles |
| `22` | Excepción de datos | División por cero, conversión inválida, desbordamiento |
| `0A` | Función no soportada | Algo que el entorno no permite |
| `XX` | Error interno | Un fallo de Spark: busca o informa del *bug* |

Desde Python puedes leerlos con la API de `PySparkException`: `e.getErrorClass()` (o `e.getCondition()` en
Spark 4), `e.getSqlState()` y `e.getMessageParameters()`.

> 💡 **Evaluación perezosa:** un error de **análisis** (columna inexistente) aparece al **definir** la transformación
> (en Spark Connect, al primer uso). Un error de **datos** (división por cero en una fila) solo aparece al ejecutar una
> **acción**, aunque la culpa sea de una transformación escrita muchas líneas antes.
""" + refs([(1, "Spark: Error Conditions", DOCS + "sql-error-conditions.html")]))
nb.code('''
try:
    ventas.select("monto").collect()
except PySparkException as e:
    print("Tipo:      ", type(e).__name__)
    print("Clase:     ", e.getErrorClass())
    print("SQLSTATE:  ", e.getSqlState())
    print("Parámetros:", e.getMessageParameters())
''')

nb.md(f"""
## 3. Catálogo de errores frecuentes

| Clase de error | Causa típica | Solución |
|---|---|---|
| `UNRESOLVED_COLUMN` | Columna mal escrita o que no existe en ese punto del plan | Revisa `df.columns` / `printSchema()`; lee la sugerencia *Did you mean* |
| `AMBIGUOUS_REFERENCE` | Dos columnas con el mismo nombre tras un join | Selecciona antes, usa alias o `df["col"]` |
| `TABLE_OR_VIEW_NOT_FOUND` | Tabla o vista inexistente, o esquema/catálogo equivocado | Nombre completo `catalogo.esquema.tabla` |
| `PATH_NOT_FOUND` | Ruta de archivo inexistente | Revisa la ruta (Volume, mayúsculas) |
| `DATATYPE_MISMATCH` | Operación con tipos incompatibles | `cast` explícito |
| `NUM_COLUMNS_MISMATCH` | `union` de DataFrames con distinto número de columnas | `unionByName(allowMissingColumns=True)` |
| `DIVIDE_BY_ZERO` | División por cero con ANSI activo | `try_divide` o `F.when` |
| `CAST_INVALID_INPUT` | Conversión de un texto inválido con ANSI | `try_cast`, `try_to_timestamp` |
| `ARITHMETIC_OVERFLOW` | Un entero se sale de rango | Usa `long`/`decimal`, `try_add` |
| `PythonException` | Excepción dentro de una UDF | Lee el *traceback* de Python que va dentro |
| `OutOfMemoryError` | Driver: `collect`/`toPandas` grandes. Ejecutor: particiones enormes o sesgo | Ver sección 6 |

Más información y la lista completa en la documentación de clases de error{sup(2)}.
""" + refs([(2, "PySpark: Errors (pyspark.errors)", PYAPI + "reference/pyspark.errors.html")]))
nb.code('''
diagnosticar("Columna inexistente", lambda: ventas.select("monto").collect())
diagnosticar("Ruta inexistente", lambda: spark.read.parquet(f"{RUTA_DATOS}/no_existe").collect())
diagnosticar("union con columnas distintas", lambda: ventas.select("canal").union(ventas.select("canal", "cantidad")).collect())
diagnosticar("División por cero", lambda: ventas.select(F.col("cantidad") / F.lit(0)).collect())
diagnosticar("Conversión inválida", lambda: ventas.select(F.lit("abc").cast("int")).collect())
diagnosticar("Desbordamiento de entero", lambda: spark.range(1).select(F.lit(2147483647).cast("int") + F.lit(1)).collect())
''')

nb.md(f"""
## 4. Modo ANSI y funciones `try_*`

Desde **Spark 4.0** el **modo ANSI** está activo por defecto (`spark.sql.ansi.enabled = true`){sup(3)}. Con ANSI,
Spark **falla** ante datos inválidos en lugar de devolver `null` en silencio:

| Operación | ANSI desactivado (Spark 3) | ANSI activado (Spark 4) |
|---|---|---|
| `1 / 0` | `null` | Error `DIVIDE_BY_ZERO` |
| `cast('abc' as int)` | `null` | Error `CAST_INVALID_INPUT` |
| `2147483647 + 1` (int) | `-2147483648` (se da la vuelta) | Error `ARITHMETIC_OVERFLOW` |

Cuando **esperas** datos sucios y prefieres `null`, usa las versiones `try_`:

`try_cast`, `try_divide`, `try_add`, `try_subtract`, `try_multiply`, `try_to_timestamp`, `try_to_number`,
`try_element_at`, `try_sum`, `try_avg`...
""" + refs([(3, "Spark SQL: ANSI compliance", DOCS + "sql-ref-ansi-compliance.html")]))
nb.code('''
sucios = spark.createDataFrame([("10",), ("x",), ("7.5",), (None,), ("-3",), ("2025-13-01",)], "valor string")
sucios.select(
    "valor",
    F.expr("try_cast(valor AS INT)").alias("como_entero"),
    F.expr("try_cast(valor AS DOUBLE)").alias("como_double"),
    F.try_to_timestamp("valor").alias("como_fecha"),
).show()

ventas.select(F.try_divide("precio_unitario", "descuento").alias("ratio")) \\
      .agg(F.count("*").alias("filas"), F.sum(F.col("ratio").isNull().cast("int")).alias("nulos_por_division_cero")).show()
''')

nb.md(f"""
## 5. Errores dentro de UDF

Si una UDF lanza una excepción, Spark muestra un **`PythonException`** con el *traceback* de Python **dentro** del
mensaje (busca `Traceback (most recent call last)` y la línea de tu función){sup(4)}. Causas típicas: no controlar
`None`, una división por cero en Python, un tipo inesperado.

**Truco:** prueba la función de Python **sin Spark** con algunos valores (incluido `None`) antes de convertirla en
UDF.
""" + refs([(4, "PySpark: Debugging PySpark", PYAPI + "development/debugging.html")]))
nb.code('''
def ratio(precio, descuento):
    return precio / descuento                       # ¡falla si descuento es 0!


# 1. Prueba en Python puro
for p, d in [(100.0, 0.1), (100.0, 0.0)]:
    try:
        print(p, d, "→", ratio(p, d))
    except Exception as e:
        print(p, d, "→ error de Python:", type(e).__name__)

# 2. El mismo fallo dentro de Spark
ratio_udf = F.udf(ratio, "double")
try:
    ventas.select(ratio_udf("precio_unitario", "descuento")).collect()
except PySparkException as e:
    texto = str(e)
    print("Tipo:", type(e).__name__, "| ¿Contiene ZeroDivisionError?", "ZeroDivisionError" in texto)
''')

nb.md(f"""
## 6. Problemas de memoria y de serialización

**Memoria del driver**

* `collect()`, `toPandas()` o `take(n)` grande traen datos al driver → `OutOfMemoryError` o el error
  `Total size of serialized results ... is bigger than spark.driver.maxResultSize` (1 GB por defecto){sup(5)}.
* Un broadcast de una tabla demasiado grande también pasa por el driver.
* Solución: agrega o filtra antes, escribe el resultado en una tabla en lugar de traerlo, `limit()`.

**Memoria de los ejecutores**

* Particiones enormes, sesgo, ventanas sin `partitionBy` → `OutOfMemoryError`, *spill* excesivo o ejecutores
  perdidos (*ExecutorLostFailure*, *Container killed ... exceeding memory limits*).
* Solución: más particiones, corregir el sesgo, más memoria o más `spark.executor.memoryOverhead` (procesos de
  Python, buffers nativos).

**Serialización**

* Una UDF que captura un objeto **no serializable** (una conexión a base de datos, la propia `SparkSession`, un
  cliente HTTP) falla con `PicklingError` o *Task not serializable*.
* Solución: crea el objeto **dentro** de la función (o una vez por partición con `mapInPandas` o una Pandas UDF de
  iterador) y no uses `spark` dentro de una UDF.
""" + refs([(5, "Spark Configuration: spark.driver.maxResultSize", DOCS + "configuration.html#application-properties")]))
nb.code('''
# Patrón seguro para resultados grandes: comprueba el tamaño antes de traer datos al driver
LIMITE = 1000
n = ventas.count()
if n > LIMITE:
    print(f"{n} filas: demasiadas para collect(); traemos una muestra con limit({LIMITE // 100})")
    muestra = ventas.limit(LIMITE // 100).collect()
else:
    muestra = ventas.collect()
print("Filas en el driver:", len(muestra))
''')

nb.md(f"""
## 7. La Spark UI y los logs

| Dónde | Qué buscar |
|---|---|
| **Jobs** | Qué acción lanzó cada job; jobs fallidos y su error |
| **Stages** | Duración por tarea (mín., mediana, máx.: **sesgo**), *shuffle read/write*, *spill*, GC; tareas fallidas y reintentos |
| **SQL / DataFrame** | El plan ejecutado con métricas por operador (filas, tiempo); el plan final de AQE |
| **Storage** | Qué está en caché y cuánto ocupa |
| **Executors** | Memoria, GC Time, tareas fallidas por ejecutor; enlaces a `stdout`/`stderr` |
| **Environment** | Configuración efectiva (útil para comprobar un `spark.conf`) |

En **Databricks**{sup(6)}: el **perfil de consulta** (*query profile*) muestra el plan con tiempos; los **logs del
driver** (`stdout`, `stderr`, `log4j`) están en la página del cómputo; en serverless, el panel de rendimiento de
cada celda (*See performance*) lleva al perfil de la consulta.

> 💡 Un `print` dentro de una UDF **no** aparece en el notebook: se ejecuta en el ejecutor y va a su `stderr`.
""" + refs([(6, "Spark: Web UI", DOCS + "web-ui.html")]))

nb.md(f"""
## 8. Registrar mensajes (*logging*)

En código que se ejecuta como *job*, usa el módulo estándar **`logging`** en lugar de `print`: tiene niveles
(`DEBUG`, `INFO`, `WARNING`, `ERROR`), marca de tiempo y se puede redirigir a archivos{sup(7)}.

Para reducir el ruido de los logs de Spark en un clúster clásico o en local: `spark.sparkContext.setLogLevel("WARN")`
(no existe en Spark Connect).
""" + refs([(7, "Python: Logging HOWTO", "https://docs.python.org/3/howto/logging.html")]))
nb.code('''
import logging

log = logging.getLogger("curso_spark.b16")
if not log.handlers:
    manejador = logging.StreamHandler()
    manejador.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"))
    log.addHandler(manejador)
log.setLevel(logging.INFO)

filas = ventas.count()
log.info("Ventas leídas: %d", filas)
nulos = ventas.filter(F.col("id_tienda").isNull()).count()
if nulos / filas > 0.5:
    log.warning("El %.1f %% de las ventas no tiene tienda (¿esperado para ventas online?)", 100 * nulos / filas)
log.debug("Este mensaje no se ve: el nivel es INFO")
''')

nb.md(f"""
## 9. Técnicas para aislar un problema

1. **Reproduce en pequeño:** `df.limit(1000)` o `df.sample(fraction=0.01, seed=42)`. Un error de datos suele
   reproducirse con pocas filas si filtras las sospechosas.
2. **Divide el pipeline:** ejecuta una acción barata (`limit(1).collect()`) después de cada paso para encontrar el
   **primer paso que falla** (búsqueda binaria si el pipeline es largo).
3. **Inspecciona:** `printSchema()`, `show()`, `explain()`, `df.columns` en el punto sospechoso.
4. **Comprueba supuestos con datos:** conteos antes y después de un join (¿se multiplicaron filas por claves
   duplicadas?), nulos en las claves, valores fuera de rango.
5. **Busca las filas culpables:** con `try_*`, filtra las filas que producen `null` donde no debería haberlo.
""")
nb.code('''
pasos = [
    ("filtrar app", lambda df: df.filter(F.col("canal") == "app")),
    ("añadir neto", lambda df: df.withColumn("neto", F.col("cantidad") * F.col("precio_unitario"))),
    ("convertir fecha", lambda df: df.withColumn("dia", F.to_date("fecha_hora"))),
    ("columna errónea", lambda df: df.withColumn("iva", F.col("monto") * 0.19)),
    ("agrupar", lambda df: df.groupBy("dia").agg(F.sum("neto"))),
]


def primer_paso_roto(df, pasos):
    for i, (nombre, paso) in enumerate(pasos):
        try:
            df = paso(df)
            df.limit(1).collect()                 # fuerza análisis y ejecución
        except PySparkException as e:
            return i, nombre, e.getErrorClass()
    return None


print("Primer paso que falla:", primer_paso_roto(ventas, pasos))
''')
nb.code('''
# Comprobar supuestos: ¿un join multiplicó filas?
antes = ventas.count()
duplicados = clientes.union(clientes.limit(5))              # simulamos 5 clientes duplicados
despues = ventas.join(duplicados, "id_cliente").count()
print("Filas antes:", antes, "| después del join:", despues, "| ¿se multiplicaron?", despues > antes)
claves_repetidas = duplicados.groupBy("id_cliente").count().filter("count > 1").count()
print("Claves repetidas en la tabla de clientes:", claves_repetidas)
''')

nb.md(f"""
## 10. Pruebas de DataFrames

Desde Spark 3.5, `pyspark.testing` incluye `assertDataFrameEqual` y `assertSchemaEqual`{sup(8)}: comparan DataFrames
(sin importar el orden de las filas, por defecto) y muestran las diferencias de forma legible. Son la base de las
pruebas unitarias con `pytest`.

> ℹ️ En Databricks serverless puede aparecer antes un aviso *"Tried to attach usage logger
> `pyspark.databricks.usage_logger`, but an exception was raised..."*. Es un mensaje interno de la plataforma, no un
> error de tu prueba: si después ves ✅, la comparación pasó.
""" + refs([(8, "PySpark: Testing PySpark", PYAPI + "getting_started/testing_pyspark.html")]))
nb.code('''
esperado = spark.createDataFrame([("app", 6632), ("tienda", 6686), ("web", 6682)], "canal string, count long")
obtenido = ventas.groupBy("canal").count()

try:
    from pyspark.testing import assertDataFrameEqual, assertSchemaEqual
    assertDataFrameEqual(obtenido, esperado)          # el orden de las filas no importa
    assertSchemaEqual(obtenido.schema, esperado.schema)
    print("✅ assertDataFrameEqual y assertSchemaEqual: iguales")
except ImportError as e:
    # Algunas combinaciones de versiones de pandas y PySpark no permiten importar pyspark.testing
    print("pyspark.testing no disponible aquí:", e)
    iguales = obtenido.exceptAll(esperado).count() == 0 and esperado.exceptAll(obtenido).count() == 0
    print("Comparación manual con exceptAll → iguales:", iguales)
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Lee primero la **clase de error** y la línea de tu código en el traceback; ignora el stack de la JVM.
* Prueba las funciones de Python antes de convertirlas en UDF, incluido el caso `None`.
* Usa `try_*` cuando los datos pueden venir sucios; deja que falle cuando un dato inválido es un error real.
* Comprueba conteos antes y después de joins.
* Usa `logging` en jobs; escribe pruebas con `assertDataFrameEqual`.

### ❌ Malas prácticas

* Capturar todas las excepciones y seguir (`except: pass`): ocultas errores de datos.
* Desactivar ANSI para "arreglar" errores de conversión: los datos inválidos se convierten en `null` sin aviso.
* `collect()` para depurar un DataFrame grande.
* `print` dentro de UDF esperando verlo en el notebook.

### 💡 Tips para el examen

* `AnalysisException` = error de análisis (nombres, tipos), aparece antes de ejecutar. SQLSTATE `42xxx`.
* Errores de datos (`DIVIDE_BY_ZERO`, `CAST_INVALID_INPUT`) aparecen al ejecutar una acción. SQLSTATE `22xxx`.
* Spark 4: ANSI activo por defecto; `try_cast`, `try_divide`... devuelven `null`.
* OOM en el driver → `collect`/`toPandas`/`maxResultSize`. OOM en ejecutores → particiones, sesgo, memoria.
* `PythonException` = error dentro de una UDF.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Clasificar errores

Usa `diagnosticar` con: (a) `clientes.select("telefono")`, (b) `spark.table("tabla_que_no_existe")`,
(c) `ventas.select(F.col("canal").cast("int"))`. ¿Cuáles son de análisis y cuáles de datos?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

(a) y (b) son errores de **análisis** (SQLSTATE `42...`): el nombre no existe. (c) es un error de **datos**
(`CAST_INVALID_INPUT`, SQLSTATE `22018`): la consulta es válida, pero los valores `'app'`, `'web'`... no se pueden
convertir a entero con ANSI activo.
</details>""")
nb.code('''
diagnosticar("a) columna inexistente", lambda: clientes.select("telefono").collect())
diagnosticar("b) tabla inexistente", lambda: spark.table("tabla_que_no_existe").collect())
diagnosticar("c) cast de texto a entero", lambda: ventas.select(F.col("canal").cast("int")).collect())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Arreglar un pipeline

Este código falla. Encuentra y corrige los tres errores:

```python
r = (ventas.join(clientes, "id_cliente")
           .withColumn("ticket", F.col("precio_unitario") * F.col("cantidad") / F.col("descuento"))
           .groupBy("Pais").agg(F.avg("ticket")))
```
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

1. `Pais` no existe: la columna es `pais` (por defecto Spark no distingue mayúsculas, pero en otros entornos sí;
   escríbela bien). 2. Dividir por `descuento` falla cuando es 0 (`DIVIDE_BY_ZERO`): seguramente se quería multiplicar
   por `(1 - descuento)`. 3. No es un error de Spark, pero sí lógico: el ticket debe ser el neto de la venta.
</details>""")
nb.code('''
r = (ventas.join(clientes.select("id_cliente", "pais"), "id_cliente")
           .withColumn("ticket", F.col("precio_unitario") * F.col("cantidad") * (1 - F.col("descuento")))
           .groupBy("pais").agg(F.round(F.avg("ticket"), 2).alias("ticket_medio"))
           .orderBy("pais"))
r.show()
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Encontrar las filas culpables

Con el DataFrame `sucios` de la sección 4, separa los valores que **no** se pueden convertir a entero (pero no son
nulos) de los que sí, y cuenta cada grupo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`try_cast` devuelve `null` tanto para los nulos originales como para los inválidos. La clave es la condición
`valor IS NOT NULL AND try_cast(valor AS INT) IS NULL`: esas son las filas culpables.
</details>""")
nb.code('''
clasificado = sucios.withColumn("entero", F.expr("try_cast(valor AS INT)")).withColumn(
    "estado",
    F.when(F.col("valor").isNull(), "nulo")
     .when(F.col("entero").isNull(), "inválido")
     .otherwise("válido"))
clasificado.groupBy("estado").count().orderBy("estado").show()
clasificado.filter("estado = 'inválido'").select("valor").show()
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una prueba unitaria propia

Escribe una función `iguales(a, b)` que devuelva `True` si dos DataFrames tienen el mismo esquema (nombres y tipos)
y las mismas filas **sin importar el orden** (incluidos duplicados). Pruébala con tres casos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Primero comparamos los esquemas (barato, sin ejecutar nada). Después `exceptAll` en los dos sentidos: a diferencia
de `subtract`, respeta los duplicados. Si ninguno deja filas, los DataFrames son iguales como multiconjuntos.
</details>""")
nb.code('''
def iguales(a, b):
    if [(f.name, f.dataType) for f in a.schema] != [(f.name, f.dataType) for f in b.schema]:
        return False
    return a.exceptAll(b).count() == 0 and b.exceptAll(a).count() == 0


print("Mismo contenido, otro orden:", iguales(ventas, ventas.orderBy(F.desc("id_venta"))))
print("Una fila menos:             ", iguales(ventas, ventas.limit(19999)))
print("Otro tipo en una columna:   ", iguales(ventas, ventas.withColumn("cantidad", F.col("cantidad").cast("double"))))
''')

nb.md("""
## 13. Resumen

* Un error tiene traceback de Python (tu línea), clase de error + SQLSTATE, y stack de la JVM.
* SQLSTATE `42` = análisis; `22` = datos. `PySparkException.getErrorClass()`, `getSqlState()`.
* Spark 4 usa ANSI por defecto: errores ante datos inválidos; `try_*` devuelve `null`.
* `PythonException` = fallo en una UDF; prueba la función en Python antes.
* OOM en el driver (collect, toPandas) o en ejecutores (particiones, sesgo); objetos no serializables en UDF.
* Spark UI: Jobs, Stages, SQL, Storage, Executors, Environment. `logging` en lugar de `print`.
* Aísla: muestra pequeña, divide el pipeline, comprueba conteos; prueba con `assertDataFrameEqual`.

**Siguiente:** `B16_ejercicios.ipynb`, `B16_guia_teorica.pdf` y `B16_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
