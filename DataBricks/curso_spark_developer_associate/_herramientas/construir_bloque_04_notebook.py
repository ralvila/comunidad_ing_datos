"""Construye el notebook de teoría del Bloque 4 · DataFrames y datos distribuidos."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_dataframes" / "B04_teoria_dataframes.ipynb"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 4 · DataFrames y datos distribuidos

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante (requiere los Bloques 1 a 3)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** al
> final de cada sección.

---

## 🎯 Objetivos del bloque

Al terminar podrás:

1. Explicar qué es un **DataFrame** y por qué es **inmutable, perezoso y distribuido**.
2. Definir **schemas** con `StructType`/`StructField` y con cadenas **DDL**.
3. Elegir los **tipos de datos** correctos (numéricos, texto, fechas, decimales, complejos).
4. Referenciar **columnas** de varias formas y trabajar con objetos **Row**.
5. **Crear** DataFrames desde listas, diccionarios, `Row`, pandas y `spark.range`.
6. **Leer** datos con schema inferido o explícito.
7. **Explorar** datos: `show`, `printSchema`, `describe`, `summary`, `count`, `columns`, `dtypes`.
8. Navegar **estructuras complejas**: `struct`, `array` y `map`.

Este bloque cubre la base de la sección **Developing Apache Spark DataFrame/DataSet API Applications
(30 % del examen)**, la de mayor peso.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es un DataFrame?
3. Filas (Row) y columnas (Column)
4. Tipos de datos
5. Schemas: StructType, StructField y DDL
6. Crear DataFrames
7. Leer datos con schema inferido o explícito
8. Explorar datos
9. Estructuras complejas: struct, array y map
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import Row, functions as F
from pyspark.sql.types import (ArrayType, BooleanType, DateType, DecimalType, DoubleType, IntegerType,
                               LongType, MapType, StringType, StructField, StructType, TimestampType)
import datetime
from decimal import Decimal

print("Tipos importados. Spark", spark.version)
''')

# 2
nb.md(f"""
## 2. ¿Qué es un DataFrame?

Un **DataFrame** es una colección **distribuida** de filas organizadas en **columnas con nombre y tipo**,
como una tabla de una base de datos o una hoja de cálculo, pero repartida en particiones a lo largo del
cluster{sup(1)}.

| Característica | Qué significa | Consecuencia práctica |
|---|---|---|
| **Distribuido** | Las filas están repartidas en particiones en distintos executors | Puede manejar más datos de los que caben en una máquina |
| **Inmutable** | Una transformación nunca modifica el DataFrame: crea uno nuevo | Hay que **reasignar**: `df = df.filter(...)` |
| **Perezoso** | Las transformaciones solo construyen un plan | Nada se ejecuta hasta una acción |
| **Con schema** | Cada columna tiene nombre, tipo y si admite nulos | Catalyst puede optimizar; errores de tipo se detectan pronto |

### DataFrame frente a pandas y frente a RDD

| | pandas DataFrame | Spark DataFrame | RDD |
|---|---|---|---|
| Dónde vive | Memoria de **una** máquina | **Distribuido** en el cluster | Distribuido |
| Ejecución | Inmediata | Perezosa | Perezosa |
| Mutabilidad | Mutable (`df["c"] = ...`) | Inmutable | Inmutable |
| Optimizador | No | **Catalyst** | No |
| En Spark Connect | - | ✅ | ❌ |

> 📝 **Examen:** en PySpark no existe la API tipada **Dataset** (es de Scala y Java). En Python un DataFrame
> equivale a `Dataset[Row]`. La sección del examen se llama "DataFrame/DataSet API", pero en Python usarás
> DataFrames.
""" + refs([
    (1, "Spark SQL, DataFrames and Datasets Guide", "https://spark.apache.org/docs/latest/sql-programming-guide.html"),
]))
nb.code('''
ventas = (spark.read.option("header", True).option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))

# Inmutabilidad: filter devuelve un DataFrame NUEVO; "ventas" no cambia
solo_web = ventas.filter(F.col("canal") == "web")
print("Filas en ventas:  ", ventas.count())
print("Filas en solo_web:", solo_web.count())

# Error típico: llamar la transformación sin reasignar
ventas.filter(F.col("canal") == "app")       # el resultado se pierde
print("ventas sigue teniendo:", ventas.count(), "filas")
''')

# 3
nb.md(f"""
## 3. Filas (Row) y columnas (Column)

### 3.1 Row

Cada fila es un objeto **`Row`**: se comporta como una tupla con nombres{sup(2)}. Se obtiene con acciones como
`first()`, `head()`, `take(n)` o `collect()`.

```python
fila = ventas.first()
fila["canal"]      # por nombre (recomendado)
fila.canal         # como atributo
fila[5]            # por posición
fila.asDict()      # a diccionario de Python
```

### 3.2 Column

Una **columna** no contiene datos: es una **expresión** que Spark evaluará fila por fila. Hay varias formas de
referenciarla:

| Forma | Ejemplo | Comentario |
|---|---|---|
| Cadena | `df.select("canal")` | La más simple; no permite operaciones |
| `F.col` | `F.col("cantidad") * 2` | La más usada; no depende del nombre del DataFrame |
| Corchetes | `df["cantidad"]` | Útil para desambiguar en joins |
| Atributo | `df.cantidad` | Falla si el nombre tiene espacios o coincide con un método (`df.count`) |
| `F.expr` | `F.expr("cantidad * 2")` | Expresión SQL dentro de la API |

> ⚠️ `df.count` es un **método** del DataFrame, no la columna `count`. Usa `F.col("count")` o `df["count"]`.
""" + refs([
    (2, "PySpark API: Row", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.Row.html"),
]))
nb.code('''
fila = ventas.first()
print("Tipo:", type(fila).__name__)
print("canal por nombre:", fila["canal"], "| por atributo:", fila.canal, "| por posición:", fila[5])
print("Como diccionario:", fila.asDict())

# Distintas formas de referenciar columnas, mismo resultado
ventas.select("cantidad", F.col("precio_unitario"), ventas["descuento"],
              F.expr("cantidad * precio_unitario AS bruto")).show(3)

# Una columna es una expresión, no datos
expresion = (F.col("cantidad") * F.col("precio_unitario")).alias("bruto")
print("Esto es una expresión:", expresion)
''')

# 4
nb.md(f"""
## 4. Tipos de datos

Cada columna tiene un tipo de `pyspark.sql.types`{sup(3)}:

| Tipo de Spark | Nombre SQL / DDL | Tipo de Python | Ejemplo |
|---|---|---|---|
| `ByteType`, `ShortType` | `TINYINT`, `SMALLINT` | int | edades, códigos |
| `IntegerType` | `INT` | int | cantidades (32 bits) |
| `LongType` | `BIGINT` | int | ids grandes (64 bits). **Los int de Python se infieren como LongType** |
| `FloatType`, `DoubleType` | `FLOAT`, `DOUBLE` | float | medidas (aproximadas) |
| `DecimalType(p, s)` | `DECIMAL(p,s)` | `decimal.Decimal` | **dinero** (exacto) |
| `StringType` | `STRING` | str | texto |
| `BooleanType` | `BOOLEAN` | bool | banderas |
| `DateType` | `DATE` | `datetime.date` | fechas |
| `TimestampType` | `TIMESTAMP` | `datetime.datetime` | fecha y hora con zona de sesión |
| `TimestampNTZType` | `TIMESTAMP_NTZ` | `datetime.datetime` | fecha y hora **sin** zona |
| `BinaryType` | `BINARY` | bytes | imágenes, archivos |
| `ArrayType(t)` | `ARRAY<t>` | list | etiquetas |
| `MapType(k, v)` | `MAP<k,v>` | dict | atributos clave-valor |
| `StructType([...])` | `STRUCT<...>` | `Row` / dict | objetos anidados |

> 💡 **Tip:** para dinero usa **`DecimalType`**: `0.1 + 0.2` en `DoubleType` no da exactamente `0.3`.

> 📝 **Examen:** `IntegerType` es de 32 bits y `LongType` de 64 bits. Al crear un DataFrame desde enteros de
> Python sin schema, Spark infiere **`LongType`** (`bigint`).
""" + refs([
    (3, "Spark SQL Data Types", "https://spark.apache.org/docs/latest/sql-ref-datatypes.html"),
]))
nb.code('''
tipos = spark.createDataFrame(
    [(1, 2.5, "texto", True, datetime.date(2026, 1, 15), Decimal("10.10"))],
    ["entero", "decimal_flotante", "cadena", "booleano", "fecha", "dinero"])
tipos.printSchema()

# Double frente a Decimal: precisión
spark.sql("""
    SELECT 0.1D + 0.2D                                         AS suma_double,
           CAST(0.1 AS DECIMAL(10,2)) + CAST(0.2 AS DECIMAL(10,2)) AS suma_decimal
""").show()
''')

# 5
nb.md(f"""
## 5. Schemas: StructType, StructField y DDL

El **schema** describe las columnas: nombre, tipo y si admite nulos (`nullable`){sup(4)}. Hay dos formas de
escribirlo:

```python
# 1) Objetos de pyspark.sql.types
esquema = StructType([
    StructField("id_cliente", IntegerType(), nullable=False),
    StructField("nombre",     StringType(),  nullable=True),
    StructField("edad",       IntegerType(), nullable=True),
])

# 2) Cadena DDL (más corta, mismo resultado)
esquema_ddl = "id_cliente INT NOT NULL, nombre STRING, edad INT"
```

| Para consultar | Usa |
|---|---|
| Árbol legible | `df.printSchema()` |
| Objeto `StructType` | `df.schema` |
| Lista de `(nombre, tipo)` | `df.dtypes` |
| Nombres | `df.columns` |
| Un campo | `df.schema["edad"]` → `StructField` |
| Texto DDL compacto | `df.schema.simpleString()` |

> 📝 **Examen:** reconoce ambas sintaxis. En DDL, los tipos van en mayúsculas o minúsculas (`INT`, `int`), las
> columnas se separan con comas y los complejos usan `<>`: `etiquetas ARRAY<STRING>`.
""" + refs([
    (4, "PySpark API: StructType", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.types.StructType.html"),
]))
nb.code('''
esquema = StructType([
    StructField("id_cliente", IntegerType(), False),
    StructField("nombre", StringType(), True),
    StructField("edad", IntegerType(), True),
])
datos = [(1, "Ana", 31), (2, "Luis", None), (3, "Marta", 45)]

df_objetos = spark.createDataFrame(datos, esquema)
df_ddl = spark.createDataFrame(datos, "id_cliente INT NOT NULL, nombre STRING, edad INT")

df_objetos.printSchema()
print("dtypes:", df_ddl.dtypes)
print("simpleString:", df_ddl.schema.simpleString())
print("¿Schemas iguales?", df_objetos.schema == df_ddl.schema)
print("Campo edad:", df_ddl.schema["edad"])
''')

# 6
nb.md(f"""
## 6. Crear DataFrames

`spark.createDataFrame(datos, schema=None)` acepta varias fuentes{sup(5)}:

| Fuente | Ejemplo | Cómo obtiene los nombres de columna |
|---|---|---|
| Lista de tuplas + nombres | `createDataFrame([(1, "a")], ["id", "letra"])` | De la lista de nombres (tipos inferidos) |
| Lista de tuplas + schema | `createDataFrame(datos, esquema)` | Del schema (tipos exactos) |
| Lista de diccionarios | `createDataFrame([{{"id": 1, "letra": "a"}}])` | De las claves |
| Lista de `Row` | `createDataFrame([Row(id=1, letra="a")])` | De los campos de `Row` |
| pandas DataFrame | `createDataFrame(pdf)` | De las columnas de pandas |
| Rango | `spark.range(0, 10, 2)` | Una columna `id` de tipo `bigint` |

> ⚠️ Con una lista de **diccionarios**, las columnas pueden quedar en orden **alfabético** (fíjate en la salida
> de abajo: `ciudad` antes que `id`). Un `Decimal` de Python sin schema se infiere como `decimal(38,18)`.

> ⚠️ Con una lista de **valores sueltos** (`[1, 2, 3]`) necesitas indicar el tipo:
> `createDataFrame([1, 2, 3], "int")` crea una columna llamada `value`.

> 💡 `createDataFrame` envía los datos **desde el driver**. Úsalo para datos pequeños (pruebas, catálogos);
> los datos grandes se **leen** desde archivos o tablas.
""" + refs([
    (5, "PySpark API: SparkSession.createDataFrame", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.SparkSession.createDataFrame.html"),
]))
nb.code('''
import pandas as pd

desde_tuplas = spark.createDataFrame([(1, "Bogotá"), (2, "Lima")], ["id", "ciudad"])
desde_dicts = spark.createDataFrame([{"id": 1, "ciudad": "Bogotá"}, {"id": 2, "ciudad": "Lima"}])
desde_rows = spark.createDataFrame([Row(id=1, ciudad="Bogotá"), Row(id=2, ciudad="Lima")])
desde_pandas = spark.createDataFrame(pd.DataFrame({"id": [1, 2], "ciudad": ["Bogotá", "Lima"]}))
desde_valores = spark.createDataFrame([10, 20, 30], "int")
rango = spark.range(0, 10, 2)

for nombre, df in [("tuplas", desde_tuplas), ("dicts", desde_dicts), ("rows", desde_rows),
                   ("pandas", desde_pandas), ("valores", desde_valores), ("range", rango)]:
    print(f"{nombre:8s} → {df.schema.simpleString()}")
''')

# 7
nb.md(f"""
## 7. Leer datos con schema inferido o explícito

| | `inferSchema=True` | Schema explícito (`.schema(...)`) |
|---|---|---|
| Velocidad | Lee los datos **una vez extra** para adivinar tipos | No hace pasada extra |
| Exactitud | Puede equivocarse (códigos con ceros a la izquierda → número) | Tú decides los tipos |
| Reproducibilidad | El tipo puede cambiar si cambian los datos | Siempre igual |
| Recomendado para | Explorar | **Producción** |

```python
esquema_ventas = "id_venta INT, fecha_hora TIMESTAMP, id_cliente INT, ..."
ventas = spark.read.schema(esquema_ventas).option("header", True).csv(ruta)
```

Si un valor no encaja con el tipo del schema, el modo por defecto **PERMISSIVE** lo convierte en `null`
(lo verás a fondo en el Bloque 8){sup(6)}.
""" + refs([
    (6, "Spark SQL: CSV Files (opciones de lectura)", "https://spark.apache.org/docs/latest/sql-data-sources-csv.html"),
]))
nb.code('''
esquema_ventas = """id_venta INT, fecha_hora TIMESTAMP, id_cliente INT, id_producto INT, id_tienda INT,
                    canal STRING, cantidad INT, precio_unitario DECIMAL(10,2), descuento DOUBLE,
                    metodo_pago STRING"""

ventas_inferido = (spark.read.option("header", True).option("inferSchema", True)
                   .csv(f"{RUTA_DATOS}/csv/ventas.csv"))
ventas_explicito = spark.read.schema(esquema_ventas).option("header", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")

for (c1, t1), (c2, t2) in zip(ventas_inferido.dtypes, ventas_explicito.dtypes):
    marca = "" if t1 == t2 else "   ← distinto"
    print(f"{c1:16s} inferido={t1:10s} explícito={t2}{marca}")
''')

# 8
nb.md("""
## 8. Explorar datos

| Método | Tipo | Qué hace |
|---|---|---|
| `show(n=20, truncate=True, vertical=False)` | Acción | Imprime `n` filas (texto cortado a 20 caracteres si `truncate=True`) |
| `display(df)` | Acción (Databricks) | Tabla interactiva |
| `printSchema()` | Metadatos | Muestra el schema (no ejecuta un job, salvo inferencia previa) |
| `columns`, `dtypes`, `schema` | Metadatos | Información de columnas |
| `count()` | Acción | Número de filas |
| `first()`, `head(n)`, `take(n)` | Acción | Primeras filas como `Row` |
| `limit(n)` | **Transformación** | DataFrame con a lo sumo `n` filas |
| `describe(*cols)` | Acción | count, mean, stddev, min, max |
| `summary(*stats)` | Acción | Como `describe` + percentiles (25 %, 50 %, 75 %) |
| `distinct().count()` | Acción | Valores distintos |

> 📝 **Examen:** `limit()` es transformación (devuelve DataFrame); `take()` y `head()` son acciones (devuelven
> filas). `describe()` y `summary()` devuelven **DataFrames de strings**.
""")
nb.code('''
clientes = (spark.read.option("header", True).option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))

clientes.show(3, truncate=False)
clientes.show(2, vertical=True)
print("Columnas:", clientes.columns)
print("Filas:", clientes.count())
print("Primeras 2 filas con take:", clientes.take(2))
''')
nb.code('''
clientes.describe("edad").show()
clientes.select("edad").summary("count", "min", "25%", "50%", "75%", "max").show()
print("Países distintos:", clientes.select("pais").distinct().count())
print("Tipo de las columnas de describe():", clientes.describe("edad").dtypes)
''')

# 9
nb.md(f"""
## 9. Estructuras complejas: struct, array y map

Spark admite columnas que contienen **varios valores**{sup(3)}:

| Tipo | Ejemplo en productos.json | Cómo acceder |
|---|---|---|
| `struct` | `proveedor: {{nombre, pais}}` | `F.col("proveedor.pais")` o `F.col("proveedor").getField("pais")` |
| `array` | `etiquetas: ["popular", "eco"]` | `F.col("etiquetas")[0]` (falla si el array está vacío), `F.try_element_at("etiquetas", F.lit(1))`, `F.size("etiquetas")`, `F.array_contains(...)`, `F.explode(...)` |
| `map` | `{{"color": "rojo"}}` | `F.col("atributos")["color"]`, `F.map_keys`, `F.map_values` |

```python
productos.select("nombre", "proveedor.pais", F.try_element_at("etiquetas", F.lit(1)).alias("primera_etiqueta"))
productos.select("nombre", F.explode("etiquetas").alias("etiqueta"))   # una fila por elemento
productos.select("proveedor.*")                                       # despliega todos los campos del struct
```

> ⚠️ En Spark 4 el **modo ANSI** está activado por defecto: un índice fuera de rango con `[i]`, `getItem(i)`
> (base 0) o `F.element_at(col, i)` (base **1**) lanza el error `INVALID_ARRAY_INDEX`. Si el índice puede no
> existir, usa `F.try_element_at` (devuelve `null`) o comprueba antes con `F.size`. En `productos.json` hay
> productos con `etiquetas` vacío, por eso la celda siguiente usa `try_element_at`.
""")
nb.code('''
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
productos.printSchema()

productos.select(
    "nombre",
    F.col("proveedor.pais").alias("pais_proveedor"),
    # Algunos productos tienen etiquetas = [] : con ANSI, F.col("etiquetas")[0] fallaría.
    F.try_element_at("etiquetas", F.lit(1)).alias("primera_etiqueta"),
    F.size("etiquetas").alias("n_etiquetas"),
    F.array_contains("etiquetas", "eco").alias("es_eco"),
).show(5, truncate=False)

productos.select("id_producto", "proveedor.*").show(3)
''')
nb.code('''
# explode: una fila por elemento del array
etiquetas = productos.select("id_producto", F.explode("etiquetas").alias("etiqueta"))
print("Productos:", productos.count(), "→ filas tras explode:", etiquetas.count())
etiquetas.groupBy("etiqueta").count().orderBy(F.desc("count")).show()

# map: crear y consultar
con_mapa = productos.select("nombre", F.create_map(F.lit("categoria"), F.col("categoria"),
                                                   F.lit("pais"), F.col("proveedor.pais")).alias("atributos"))
con_mapa.printSchema()
con_mapa.select("nombre", F.col("atributos")["pais"].alias("pais"), F.map_keys("atributos").alias("claves")).show(3, truncate=False)
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Define **schemas explícitos** en producción (más rápido, reproducible, sin sorpresas de tipos).
* Usa **`DecimalType`** para importes de dinero.
* Prefiere `F.col("nombre")` a `df.nombre`: funciona con cualquier nombre y en cualquier DataFrame.
* Reasigna siempre el resultado de una transformación: `df = df.withColumn(...)`.
* Explora con `limit()`, `show()` o `display()`; nunca con `collect()` de todo el DataFrame.

### ❌ Malas prácticas

* `collect()` o `toPandas()` sobre millones de filas: el driver se queda sin memoria.
* Confiar en `inferSchema` para códigos como `"00123"`: se convierten en el número 123.
* Usar `count()` repetidas veces "para ver si funciona": cada `count()` es un job completo.
* Nombres de columna con espacios o tildes: obligan a usar comillas invertidas en SQL.

### 💡 Tips para el examen

* `printSchema()` muestra `nullable = true/false` por campo.
* `df.columns` es una lista de **strings**; `df.dtypes`, una lista de **tuplas** `(nombre, tipo)`.
* `spark.range(n)` crea una columna `id` de tipo `bigint`.
* `F.col("struct.campo")` accede a un campo de un struct; `F.col("arr")[0]`, al primer elemento de un array.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Crea un DataFrame con schema DDL

Crea un DataFrame con tres tiendas (`id INT`, `nombre STRING`, `metros DOUBLE`, `abierta BOOLEAN`) usando un
schema en formato DDL. Muestra su schema y sus filas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El schema DDL se pasa como segundo argumento de `createDataFrame`. Los valores deben ser compatibles: `120.0`
(float de Python) para `DOUBLE`; si escribieras `120` (int), Spark lanzaría un error de tipo al verificar
el schema.
</details>""")
nb.code('''
tiendas_ej = spark.createDataFrame(
    [(1, "Centro", 120.0, True), (2, "Norte", 85.5, False), (3, "Sur", 200.0, True)],
    "id INT, nombre STRING, metros DOUBLE, abierta BOOLEAN")
tiendas_ej.printSchema()
tiendas_ej.show()
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Explora clientes

Con `clientes`: (a) cuántos clientes hay por `segmento`; (b) cuántos tienen `email` nulo; (c) la edad mínima,
máxima y mediana usando `summary`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* `groupBy().count()` cuenta por grupo.
* `isNull()` detecta nulos (no uses `== None`).
* `summary("min", "50%", "max")` devuelve strings: conviértelos si los necesitas como números.
</details>""")
nb.code('''
clientes.groupBy("segmento").count().orderBy("segmento").show()
print("Clientes sin email:", clientes.filter(F.col("email").isNull()).count())
clientes.select("edad").summary("min", "50%", "max").show()
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Schema explícito para productos.json

Escribe un schema explícito (con `StructType`) para `productos.json`, incluyendo el struct `proveedor` y el
array `etiquetas`. Léelo con ese schema y verifica que el resultado tiene las mismas filas y columnas que la
lectura con inferencia. Usa `DECIMAL(10,2)` para el precio.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* El JSON infiere las columnas en **orden alfabético**; con schema explícito decides tú el orden.
* Los tipos anidados se escriben con `StructType` dentro de `StructField` y `ArrayType(StringType())`.
* Para comparar contenido, alinea columnas y tipos y usa `exceptAll` en ambos sentidos.
</details>""")
nb.code('''
esquema_productos = StructType([
    StructField("id_producto", IntegerType()),
    StructField("nombre", StringType()),
    StructField("categoria", StringType()),
    StructField("precio_unitario", DecimalType(10, 2)),
    StructField("activo", BooleanType()),
    StructField("proveedor", StructType([StructField("nombre", StringType()), StructField("pais", StringType())])),
    StructField("etiquetas", ArrayType(StringType())),
])
p_explicito = spark.read.schema(esquema_productos).json(f"{RUTA_DATOS}/json/productos.json")
p_explicito.printSchema()

p_inferido_alineado = productos.select([F.col(c).cast(p_explicito.schema[c].dataType) for c in p_explicito.columns])
diferencias = p_explicito.exceptAll(p_inferido_alineado).count() + p_inferido_alineado.exceptAll(p_explicito).count()
print("Filas:", p_explicito.count(), "| Diferencias con la lectura inferida:", diferencias)
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Aplanar un schema anidado

Escribe una función `aplanar(df)` que convierta **todos** los campos de tipo struct (en cualquier nivel) en
columnas planas con nombre `padre_hijo`, sin tocar arrays ni maps. Pruébala con `productos` y con un DataFrame
que tenga un struct dentro de otro struct.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Recorremos el schema de forma **recursiva**: si un campo es `StructType`, bajamos un nivel acumulando el
prefijo; si no, generamos `F.col("ruta.al.campo").alias("ruta_al_campo")`. Un único `select` con todas las
expresiones mantiene el plan simple (en lugar de muchos `withColumn`).
</details>""")
nb.code('''
def _columnas_planas(esquema, prefijo=""):
    columnas = []
    for campo in esquema.fields:
        ruta = f"{prefijo}.{campo.name}" if prefijo else campo.name
        if isinstance(campo.dataType, StructType):
            columnas += _columnas_planas(campo.dataType, ruta)
        else:
            columnas.append(F.col(ruta).alias(ruta.replace(".", "_")))
    return columnas


def aplanar(df):
    return df.select(_columnas_planas(df.schema))


aplanar(productos).printSchema()

anidado = spark.createDataFrame(
    [(1, (("Bogotá", "Colombia"), "Calle 1"))],
    "id INT, direccion STRUCT<ciudad: STRUCT<nombre: STRING, pais: STRING>, calle: STRING>")
aplanar(anidado).show()
''')

nb.md("""
## 12. Resumen

* Un **DataFrame** es distribuido, inmutable, perezoso y tiene schema.
* **Row** = una fila (acceso por nombre, atributo o posición). **Column** = una expresión.
* Tipos clave: `IntegerType` (32 bits), `LongType` (64 bits, inferido desde int de Python), `DoubleType`,
  `DecimalType` (dinero), `DateType`, `TimestampType`, y complejos `ArrayType`, `MapType`, `StructType`.
* Schemas con `StructType([StructField(...)])` o DDL (`"id INT, nombre STRING"`).
* `createDataFrame` acepta tuplas, diccionarios, `Row` y pandas; `spark.range` crea una columna `id`.
* Schema explícito en producción; `inferSchema` para explorar.
* Exploración: `show`, `printSchema`, `describe`, `summary`, `count`, `take`, `limit`.
* Complejos: `F.col("s.campo")`, `F.col("arr")[i]`, `F.explode`, `F.col("mapa")["clave"]`.

**Siguiente:** practica con `B04_ejercicios.ipynb`, lee `B04_guia_teorica.pdf` y haz `B04_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
