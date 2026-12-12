"""Construye el notebook de teoría del Bloque 8 · Lectura y escritura de datos."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lectura_escritura" / "B08_teoria_lectura_escritura.ipynb"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
DOCS = "https://spark.apache.org/docs/latest/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out



nb = Notebook()
nb.md("""
# Bloque 8 · Lectura y escritura de datos

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante-intermedio (requiere los Bloques 4 a 6)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Usar **`DataFrameReader`** y **`DataFrameWriter`**: `format`, `option`, `schema`, `load`, `save`, `mode`.
2. Leer y escribir **CSV, JSON, Parquet, ORC, texto, Delta**, y conocer **Avro** y **JDBC**.
3. Definir **esquemas explícitos** y elegir el **modo de lectura** ante registros corruptos.
4. Elegir el **modo de escritura**: `errorifexists`, `overwrite`, `append`, `ignore`.
5. **Particionar** la salida con `partitionBy` y aprovechar la **poda de particiones** al leer.
6. Entender el **número de archivos** que se escriben y cómo controlarlo.
7. Escribir **tablas** con `saveAsTable`, `insertInto` y conocer `bucketBy`.

Cubre **Developing Apache Spark DataFrame/DataSet API Applications (30 %)**.

## 📚 Contenido

1. Preparación del entorno
2. DataFrameReader y DataFrameWriter
3. CSV: opciones y esquemas
4. Modos de lectura y registros corruptos
5. JSON (una línea y multilínea)
6. Parquet y ORC: formatos columnares
7. Modos de escritura
8. Número de archivos de salida
9. partitionBy y poda de particiones
10. Delta Lake
11. Tablas: saveAsTable, insertInto y bucketBy
12. Texto, Avro y JDBC
13. Buenas prácticas, malas prácticas y tips
14. Ejercicios con soluciones explicadas
15. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b08"\n' + CODIGO_SALIDA.strip() + '''

from pyspark.sql import functions as F
ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
''')

nb.md(f"""
## 2. DataFrameReader y DataFrameWriter

* **Leer:** `spark.read` devuelve un **`DataFrameReader`**{sup(1)}.
* **Escribir:** `df.write` devuelve un **`DataFrameWriter`**{sup(2)}.

```python
df = (spark.read.format("csv")            # formato
                .option("header", True)   # opciones del formato
                .schema(esquema)          # esquema (opcional pero recomendado)
                .load(ruta))              # ruta (archivo, carpeta o comodín)

(df.write.format("parquet")
         .mode("overwrite")               # qué hacer si ya existe
         .partitionBy("anio")             # carpetas por valor
         .option("compression", "snappy")
         .save(ruta))
```

Los atajos `spark.read.csv(ruta)`, `.json`, `.parquet`, `.orc`, `.text`, `.table` y `df.write.csv(ruta)`, `.json`,
`.parquet`... equivalen a `format(...).load/save(...)`. Si no indicas formato, el predeterminado es **Parquet**
(`spark.sql.sources.default`); en Databricks es **Delta**.

> 📝 **Examen:** la escritura es una **acción**: lanza un job. La lectura es lazy, salvo que Spark necesite leer
> datos para **inferir el esquema** (`inferSchema=True` en CSV, o JSON sin esquema).
""" + refs([(1, "PySpark API: DataFrameReader", API + "DataFrameReader.html"),
            (2, "PySpark API: DataFrameWriter", API + "DataFrameWriter.html")]))

nb.md(f"""
## 3. CSV: opciones y esquemas

Opciones más usadas{sup(3)}:

| Opción | Por defecto | Para qué |
|---|---|---|
| `header` | `false` | La primera línea son nombres de columna |
| `inferSchema` | `false` | Deducir tipos (lee los datos una vez más) |
| `sep` / `delimiter` | `,` | Separador |
| `nullValue` | `""` | Texto que representa nulo |
| `dateFormat`, `timestampFormat` | ISO | Formato de fechas |
| `quote`, `escape` | `"` y `\\` | Comillas y escape |
| `mode` | `PERMISSIVE` | Qué hacer con filas corruptas |
| `encoding` | `UTF-8` | Codificación |

Sin `inferSchema`, **todas** las columnas son `string`. Un **esquema explícito** evita la lectura extra y fija
los tipos. Se puede escribir como `StructType` o como **cadena DDL**.
""" + refs([(3, "Spark SQL: CSV Files", DOCS + "sql-data-sources-csv.html")]))
nb.code('''
sin_tipos = spark.read.option("header", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
print("Sin inferSchema:", sin_tipos.dtypes[:4])

esquema_ddl = """id_venta INT, fecha_hora TIMESTAMP, id_cliente INT, id_producto INT, id_tienda INT,
                 canal STRING, cantidad INT, precio_unitario DOUBLE, descuento DOUBLE, metodo_pago STRING"""
ventas_tipadas = spark.read.option("header", True).schema(esquema_ddl).csv(f"{RUTA_DATOS}/csv/ventas.csv")
print("Con esquema DDL:", ventas_tipadas.dtypes[:4])

from pyspark.sql.types import StructType, StructField, IntegerType, StringType
esquema_struct = StructType([StructField("id_tienda", IntegerType(), False),
                             StructField("nombre_tienda", StringType(), True)])
# Si el esquema tiene menos columnas que el archivo, se leen las primeras por POSICIÓN
spark.read.option("header", True).schema(esquema_struct).csv(f"{RUTA_DATOS}/csv/tiendas.csv").show(3)
''')
nb.md("""
> ⚠️ En CSV, el esquema se aplica **por posición**, no por nombre: si el orden de tu esquema no coincide con el
> del archivo, los datos quedan en columnas equivocadas (o nulos si el tipo no encaja).
""")

nb.md(f"""
## 4. Modos de lectura y registros corruptos

| `mode` | Qué hace con una fila que no encaja en el esquema |
|---|---|
| `PERMISSIVE` (por defecto) | La conserva con `null` en los campos malos; puede guardar la línea original en `columnNameOfCorruptRecord` |
| `DROPMALFORMED` | La descarta |
| `FAILFAST` | Lanza una excepción en cuanto la encuentra |

Además, la opción `badRecordsPath` (específica de Databricks) guarda las filas malas en archivos aparte{sup(4)}.
""" + refs([(4, "Databricks: Handling bad records", "https://docs.databricks.com/aws/en/ingestion/bad-records")]))
nb.code('''
ruta_sucio = f"{RUTA_SALIDA}/sucio.csv"
with open(ruta_sucio, "w", encoding="utf-8") as f:
    f.write("id,producto,cantidad\\n1,lapiz,10\\n2,cuaderno,abc\\n3,borrador,5\\n4,regla\\n")

esquema = "id INT, producto STRING, cantidad INT, _corrupt_record STRING"
permisivo = (spark.read.option("header", True).schema(esquema)
                  .option("columnNameOfCorruptRecord", "_corrupt_record").csv(ruta_sucio))
permisivo.show(truncate=False)

descartar = spark.read.option("header", True).option("mode", "DROPMALFORMED").schema("id INT, producto STRING, cantidad INT").csv(ruta_sucio)
print("DROPMALFORMED conserva", len(descartar.collect()), "filas")
# ¡Ojo! count() puede dar 4: si no se pide ninguna columna, Spark no las convierte y no detecta filas malas
print("DROPMALFORMED con count():", descartar.count(), "filas")

try:
    spark.read.option("header", True).option("mode", "FAILFAST").schema("id INT, producto STRING, cantidad INT").csv(ruta_sucio).collect()
except Exception as e:
    print("FAILFAST → error:", type(e).__name__)
''')
nb.md("""
> 💡 En `PERMISSIVE`, la fila con `cantidad = "abc"` queda con `cantidad` nula y la línea original en
> `_corrupt_record`. La fila con columnas de menos (`4,regla`) se completa con `null` y también se marca como
> corrupta.

> ⚠️ **Trampa clásica:** `count()` no necesita convertir ninguna columna, así que el lector CSV puede no
> detectar las filas malas y devolver todas. Para auditar, materializa las columnas (`collect`, `cache`, o
> filtra por `_corrupt_record`).
""")

nb.md(f"""
## 5. JSON (una línea y multilínea)

Por defecto Spark espera **JSON Lines**: un objeto JSON completo por línea{sup(5)}. Si el archivo es un único
documento (por ejemplo, un array con saltos de línea), usa `option("multiLine", True)`.

Sin esquema, Spark **recorre los datos** para inferirlo: los objetos anidados se convierten en `struct` y los
arrays en `array`.
""" + refs([(5, "Spark SQL: JSON Files", DOCS + "sql-data-sources-json.html")]))
nb.code('''
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
productos.printSchema()

ruta_multilinea = f"{RUTA_SALIDA}/multilinea.json"
with open(ruta_multilinea, "w", encoding="utf-8") as f:
    f.write("""[
  {
    "id": 1,
    "nombre": "Ana",
    "contacto": {"email": "ana@ejemplo.com"}
  },
  {
    "id": 2,
    "nombre": "Luis",
    "contacto": {"email": null}
  }
]""")
print("Sin multiLine:", spark.read.json(ruta_multilinea).columns)
spark.read.option("multiLine", True).json(ruta_multilinea).select("id", "nombre", "contacto.email").show()
''')
nb.md("""
> 💡 Sin `multiLine`, cada línea suelta no es un JSON válido y Spark devuelve solo la columna `_corrupt_record`.
""")

nb.md(f"""
## 6. Parquet y ORC: formatos columnares

**Parquet** es el formato por defecto de Spark{sup(6)}: columnar, comprimido (snappy por defecto) y **guarda el
esquema** dentro del archivo, así que no hace falta inferirlo. Permite leer solo las columnas necesarias
(*column pruning*) y saltarse bloques con filtros (*predicate pushdown*). **ORC** ofrece ventajas similares y es
habitual en ecosistemas Hive.

| | CSV | JSON | Parquet | ORC |
|---|---|---|---|---|
| Esquema incluido | No | No (se infiere) | **Sí** | **Sí** |
| Columnar | No | No | **Sí** | **Sí** |
| Legible por personas | Sí | Sí | No | No |
| Compresión por defecto al escribir | Ninguna | Ninguna | snappy | snappy |

Con `mergeSchema=True`, Spark combina esquemas distintos de varios archivos Parquet.
""" + refs([(6, "Spark SQL: Parquet Files", DOCS + "sql-data-sources-parquet.html")]))
nb.code('''
ventas_tipadas.write.mode("overwrite").parquet(f"{RUTA_SALIDA}/ventas_parquet")
ventas_tipadas.write.mode("overwrite").orc(f"{RUTA_SALIDA}/ventas_orc")

desde_parquet = spark.read.parquet(f"{RUTA_SALIDA}/ventas_parquet")
print("Esquema recuperado de Parquet:", desde_parquet.dtypes[:3])
print("Filas Parquet:", desde_parquet.count(), "| Filas ORC:", spark.read.orc(f"{RUTA_SALIDA}/ventas_orc").count())

# Evolución de esquema: dos escrituras con columnas distintas
spark.createDataFrame([(1, "a")], "id INT, x STRING").write.mode("overwrite").parquet(f"{RUTA_SALIDA}/evol/p=1")
spark.createDataFrame([(2, 3.5)], "id INT, y DOUBLE").write.mode("overwrite").parquet(f"{RUTA_SALIDA}/evol/p=2")
print("Sin mergeSchema:", sorted(spark.read.parquet(f"{RUTA_SALIDA}/evol").columns))
print("Con mergeSchema:", sorted(spark.read.option("mergeSchema", True).parquet(f"{RUTA_SALIDA}/evol").columns))
''')

nb.md(f"""
## 7. Modos de escritura

| `mode` | Si el destino **ya existe** |
|---|---|
| `errorifexists` / `error` (**por defecto**) | Lanza un error |
| `overwrite` | Reemplaza los datos |
| `append` | Añade los datos nuevos |
| `ignore` | No hace nada (ni error ni escritura) |

Ver `DataFrameWriter.mode`{sup(7)}.
""" + refs([(7, "PySpark API: DataFrameWriter.mode", API + "DataFrameWriter.mode.html")]))
nb.code('''
destino = f"{RUTA_SALIDA}/modos"
pocos = ventas_tipadas.limit(100)
pocos.write.parquet(destino)                                   # primera vez: OK
try:
    pocos.write.parquet(destino)                               # errorifexists por defecto
except Exception as e:
    print("Segunda escritura sin mode → error:", type(e).__name__)

pocos.write.mode("append").parquet(destino)
print("Tras append:", spark.read.parquet(destino).count())
pocos.write.mode("ignore").parquet(destino)
print("Tras ignore:", spark.read.parquet(destino).count())
pocos.limit(10).write.mode("overwrite").parquet(destino)
print("Tras overwrite:", spark.read.parquet(destino).count())
''')

nb.md("""
## 8. Número de archivos de salida

Spark escribe **un archivo por partición** del DataFrame (más archivos de control como `_SUCCESS`). Por eso:

* `repartition(n)` antes de escribir → `n` archivos (con shuffle).
* `coalesce(1)` → un único archivo (sin shuffle, pero **una sola tarea** escribe todo: lento con muchos datos).
* `option("maxRecordsPerFile", n)` limita las filas por archivo.
* Con `partitionBy`, cada partición en memoria puede escribir un archivo **en cada carpeta** que toque.

> ⚠️ El resultado es siempre una **carpeta**, aunque el nombre termine en `.csv`.
""")
nb.code('''
ventas_tipadas.repartition(4).write.mode("overwrite").option("header", True).csv(f"{RUTA_SALIDA}/csv_4")
ventas_tipadas.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{RUTA_SALIDA}/csv_1")
print("repartition(4) →", len(archivos_de_datos(f"{RUTA_SALIDA}/csv_4", ".csv")), "archivos CSV")
print("coalesce(1)    →", len(archivos_de_datos(f"{RUTA_SALIDA}/csv_1", ".csv")), "archivo CSV")

ventas_tipadas.coalesce(1).write.mode("overwrite").option("maxRecordsPerFile", 5000).parquet(f"{RUTA_SALIDA}/max5000")
print("maxRecordsPerFile=5000 →", len(archivos_de_datos(f"{RUTA_SALIDA}/max5000", ".parquet")), "archivos Parquet")
listar(f"{RUTA_SALIDA}/csv_1")
''')

nb.md(f"""
## 9. partitionBy y poda de particiones

`partitionBy("col")` crea **una carpeta por valor**: `canal=app/`, `canal=tienda/`, `canal=web/`{sup(8)}. La columna
de partición **desaparece de los archivos** y se reconstruye a partir del nombre de la carpeta al leer
(*partition discovery*).

Al filtrar por esa columna, Spark **solo lee las carpetas necesarias** (*partition pruning*): en el plan aparece
como `PartitionFilters`.

> ⚠️ No particiones por columnas con **muchos valores distintos** (por ejemplo `id_cliente`): generarías miles de
> carpetas con archivos diminutos (*small files problem*). Regla práctica: particiones de al menos ~1 GB.
""" + refs([(8, "Spark SQL: Partition Discovery", DOCS + "sql-data-sources-parquet.html#partition-discovery")]))
nb.code('''
(ventas_tipadas.withColumn("anio", F.year("fecha_hora"))
               .write.mode("overwrite").partitionBy("anio", "canal").parquet(f"{RUTA_SALIDA}/ventas_part"))
listar(f"{RUTA_SALIDA}/ventas_part")

leidas = spark.read.parquet(f"{RUTA_SALIDA}/ventas_part")
print("Columnas al leer (anio y canal reconstruidas al final):", leidas.columns[-3:])

solo_web_2025 = leidas.filter((F.col("anio") == 2025) & (F.col("canal") == "web"))
print("Ventas web 2025:", solo_web_2025.count())

import io
from contextlib import redirect_stdout
buffer = io.StringIO()
with redirect_stdout(buffer):
    solo_web_2025.explain()
print("¿Poda de particiones en el plan?", "PartitionFilters" in buffer.getvalue() or "partition" in buffer.getvalue().lower())

# Leer directamente una carpeta de partición: la columna canal ya NO aparece
print("Sin basePath:", spark.read.parquet(f"{RUTA_SALIDA}/ventas_part/anio=2025/canal=web").columns[-2:])
# ...salvo que indiques basePath
print("Con basePath:", spark.read.option("basePath", f"{RUTA_SALIDA}/ventas_part")
           .parquet(f"{RUTA_SALIDA}/ventas_part/anio=2025/canal=web").columns[-2:])
''')

nb.md(f"""
## 10. Delta Lake

**Delta Lake** añade a Parquet un **registro de transacciones** (`_delta_log`){sup(9)}. Es el formato por defecto en
Databricks y aporta:

* Transacciones **ACID**: una escritura que falla no deja datos a medias.
* **Esquema obligatorio** (*schema enforcement*) y evolución controlada (`mergeSchema`).
* **Time travel**: leer versiones anteriores (`versionAsOf`, `timestampAsOf`).
* Operaciones `MERGE`, `UPDATE`, `DELETE` y optimización (`OPTIMIZE`, Z-ORDER, liquid clustering).

En el examen basta con saber leer y escribir Delta con la API de DataFrames. Fuera de Databricks necesitas el
paquete `delta-spark`; por eso esta celda solo se ejecuta en Databricks.
""" + refs([(9, "Delta Lake documentation", "https://docs.delta.io/latest/index.html")]))
nb.code('''
if EN_DATABRICKS:
    ruta_delta = f"{RUTA_SALIDA}/ventas_delta"
    ventas_tipadas.limit(1000).write.format("delta").mode("overwrite").save(ruta_delta)          # versión 0
    ventas_tipadas.limit(500).write.format("delta").mode("append").save(ruta_delta)              # versión 1
    print("Filas actuales:", spark.read.format("delta").load(ruta_delta).count())
    print("Filas en la versión 0:", spark.read.format("delta").option("versionAsOf", 0).load(ruta_delta).count())
    listar(ruta_delta)

    # Schema enforcement: una columna nueva sin mergeSchema falla
    try:
        ventas_tipadas.limit(5).withColumn("extra", F.lit(1)).write.format("delta").mode("append").save(ruta_delta)
    except Exception as e:
        print("Esquema distinto sin mergeSchema → error:", type(e).__name__)
else:
    print("Delta Lake: esta demo se ejecuta en Databricks (en local requiere el paquete delta-spark).")
''')

nb.md(f"""
## 11. Tablas: saveAsTable, insertInto y bucketBy

* `df.write.saveAsTable("esquema.tabla")`: crea (o reemplaza / añade, según `mode`) una tabla en el catálogo.
  En Databricks es una tabla **Delta administrada** por Unity Catalog.
* `df.write.insertInto("tabla")`: inserta en una tabla **existente** emparejando columnas **por posición**, no
  por nombre{sup(10)}.
* `spark.read.table("tabla")` o `spark.table("tabla")`: lee una tabla del catálogo.
* `bucketBy(n, "col")`: reparte los datos en `n` *buckets* por hash de la columna; solo funciona con
  `saveAsTable` y evita shuffles en joins y agregaciones por esa columna. Las tablas Delta no lo admiten (usan
  liquid clustering o Z-ORDER).
""" + refs([(10, "PySpark API: DataFrameWriter.insertInto", API + "DataFrameWriter.insertInto.html")]))
nb.code('''
tabla = f"{CATALOGO}.{ESQUEMA}.b08_tiendas" if EN_DATABRICKS else "b08_tiendas"
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
tiendas.write.mode("overwrite").saveAsTable(tabla)
print("Filas en la tabla:", spark.table(tabla).count())

# insertInto empareja por POSICIÓN: aquí las columnas van en otro orden a propósito
nueva = spark.createDataFrame([("Tienda Nueva", 99, "Perú", "Cusco", 150)],
                              "nombre_tienda STRING, id_tienda INT, pais STRING, ciudad STRING, metros_cuadrados INT")
try:
    nueva.write.insertInto(tabla)
    spark.table(tabla).filter(F.col("ciudad") == "Cusco").show()
except Exception as e:
    print("insertInto falló por tipos incompatibles (posición equivocada):", type(e).__name__)

# Lo correcto: seleccionar las columnas en el orden de la tabla
nueva.select(spark.table(tabla).columns).write.insertInto(tabla)
spark.table(tabla).filter(F.col("ciudad") == "Cusco").select("id_tienda", "nombre_tienda").show()
spark.sql(f"DROP TABLE IF EXISTS {tabla}")
''')
nb.code('''
# bucketBy: solo con saveAsTable y con tablas que no sean Delta
try:
    nombre = f"{CATALOGO}.{ESQUEMA}.b08_buckets" if EN_DATABRICKS else "b08_buckets"
    (ventas_tipadas.write.mode("overwrite").format("parquet")
                   .bucketBy(8, "id_cliente").sortBy("id_cliente").saveAsTable(nombre))
    print("Tabla con 8 buckets creada:", nombre)
    spark.sql(f"DROP TABLE IF EXISTS {nombre}")
except Exception as e:
    print("bucketBy no está disponible en este entorno:", type(e).__name__)

try:
    ventas_tipadas.write.bucketBy(8, "id_cliente").parquet(f"{RUTA_SALIDA}/buckets")
except Exception as e:
    print("bucketBy con save() → error:", type(e).__name__, "(solo funciona con saveAsTable)")
''')

nb.md(f"""
## 12. Texto, Avro y JDBC

* **Texto:** `spark.read.text(ruta)` devuelve una sola columna `value` con cada línea. `df.write.text` exige
  **una sola columna string**.
* **Avro:** formato de filas con esquema, muy usado con Kafka. `format("avro")`; viene incluido en Databricks y en
  local requiere el paquete `spark-avro`{sup(11)}.
* **JDBC:** leer y escribir bases de datos relacionales{sup(12)}. Para leer en paralelo indica `partitionColumn`,
  `lowerBound`, `upperBound` y `numPartitions`; si no, una sola tarea lee toda la tabla.

```python
(spark.read.format("jdbc")
      .option("url", "jdbc:postgresql://servidor:5432/tienda")
      .option("dbtable", "public.ventas")              # o .option("query", "SELECT ...")
      .option("user", usuario).option("password", clave)   # ¡desde un secreto, nunca en el código!
      .option("partitionColumn", "id_venta").option("lowerBound", 1)
      .option("upperBound", 20000).option("numPartitions", 8)
      .load())
```
""" + refs([(11, "Spark SQL: Avro Files", DOCS + "sql-data-sources-avro.html"),
            (12, "Spark SQL: JDBC To Other Databases", DOCS + "sql-data-sources-jdbc.html")]))
nb.code('''
frases = spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")
print("Columnas:", frases.columns, "| Líneas:", frases.count())
frases.show(3, truncate=60)

frases.select(F.upper("value").alias("value")).write.mode("overwrite").text(f"{RUTA_SALIDA}/frases_mayus")
try:
    ventas_tipadas.select("id_venta", "canal").write.mode("overwrite").text(f"{RUTA_SALIDA}/texto_malo")
except Exception as e:
    print("write.text con dos columnas → error:", type(e).__name__)

try:
    ventas_tipadas.limit(10).write.mode("overwrite").format("avro").save(f"{RUTA_SALIDA}/avro")
    print("Avro escrito:", spark.read.format("avro").load(f"{RUTA_SALIDA}/avro").count(), "filas")
except Exception as e:
    print("Avro no disponible en este entorno (en local falta el paquete spark-avro):", type(e).__name__)
''')

nb.md("""
## 13. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Define **esquemas explícitos** en producción (CSV y JSON).
* Usa formatos columnares (**Parquet / Delta**) para datos analíticos.
* Particiona por columnas de **baja cardinalidad** que se usen en filtros (fecha, país).
* Controla el tamaño y número de archivos (`repartition`, `maxRecordsPerFile`).
* Indica siempre el **`mode`** de escritura.
* Guarda credenciales JDBC en **secretos**, nunca en el código.

### ❌ Malas prácticas

* `inferSchema` sobre archivos enormes en cada ejecución.
* `coalesce(1)` sobre grandes volúmenes "para tener un solo archivo".
* Particionar por columnas con miles de valores (*small files*).
* `insertInto` sin comprobar el orden de las columnas.
* CSV como formato intermedio entre pasos de un pipeline.

### 💡 Tips para el examen

* Modo de escritura por defecto: **errorifexists**. Modo de lectura por defecto: **PERMISSIVE**.
* `spark.read.csv` sin `header` ni `inferSchema` → columnas `_c0, _c1...` de tipo string.
* Formato por defecto: Parquet (Delta en Databricks).
* `partitionBy` → carpetas `col=valor`; la columna sale de los archivos.
* `bucketBy` solo con `saveAsTable`. `insertInto` empareja por posición.
* `write.text` exige una sola columna de tipo string.
""")

nb.md("## 14. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · De CSV a Parquet

Lee `tiendas.csv` con un esquema DDL explícito, escríbelo en Parquet en `RUTA_SALIDA/tiendas_parquet` (modo
overwrite) y vuelve a leerlo comprobando que el esquema se conserva.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El esquema DDL evita la lectura extra de `inferSchema`. Parquet guarda el esquema, así que al leerlo no hace falta
ninguna opción.
</details>""")
nb.code('''
esquema_tiendas = "id_tienda INT, nombre_tienda STRING, pais STRING, ciudad STRING, metros_cuadrados INT"
t = spark.read.option("header", True).schema(esquema_tiendas).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
t.write.mode("overwrite").parquet(f"{RUTA_SALIDA}/tiendas_parquet")
t2 = spark.read.parquet(f"{RUTA_SALIDA}/tiendas_parquet")
print(t2.dtypes)
print("¿Mismo esquema?", [c.dataType for c in t.schema] == [c.dataType for c in t2.schema], "| Filas:", t2.count())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Auditoría de un archivo sucio

Con el archivo `sucio.csv` de la sección 4, cuenta cuántas filas son correctas y cuántas corruptas usando el modo
`PERMISSIVE` y la columna de registros corruptos. Muestra solo las corruptas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Las filas corruptas tienen `_corrupt_record` no nulo. Spark **no permite** una consulta sobre el archivo crudo
que solo use la columna de registros corruptos (por ejemplo, `filter(_corrupt_record IS NOT NULL).count()`):
lanzaría un error. Por eso traemos las filas completas (son pocas) y contamos en Python. Con archivos grandes, la
alternativa es `cache()` (en clúster clásico) o escribir primero el resultado en una tabla.
</details>""")
nb.code('''
auditoria = (spark.read.option("header", True)
                  .schema("id INT, producto STRING, cantidad INT, _corrupt_record STRING")
                  .csv(f"{RUTA_SALIDA}/sucio.csv"))
filas = auditoria.collect()
malas = [f for f in filas if f["_corrupt_record"] is not None]
print("Correctas:", len(filas) - len(malas), "| Corruptas:", len(malas))
for f in malas:
    print("  ", f["_corrupt_record"])
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Particionar y leer solo lo necesario

Escribe las ventas en Parquet particionadas por `metodo_pago` en `RUTA_SALIDA/por_pago`. Después, sin volver al
CSV, calcula el total de `cantidad` de los pagos en `efectivo` leyendo **solo** esa carpeta de dos formas
(filtro y ruta directa) y comprueba que dan lo mismo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con el filtro sobre la columna de partición, Spark poda las demás carpetas. Leyendo la ruta
`metodo_pago=efectivo` directamente también se lee una sola carpeta, pero la columna `metodo_pago` desaparece.
</details>""")
nb.code('''
ventas_tipadas.write.mode("overwrite").partitionBy("metodo_pago").parquet(f"{RUTA_SALIDA}/por_pago")
con_filtro = (spark.read.parquet(f"{RUTA_SALIDA}/por_pago").filter(F.col("metodo_pago") == "efectivo")
                   .agg(F.sum("cantidad")).first()[0])
con_ruta = spark.read.parquet(f"{RUTA_SALIDA}/por_pago/metodo_pago=efectivo").agg(F.sum("cantidad")).first()[0]
print("Con filtro:", con_filtro, "| Con ruta:", con_ruta, "| ¿Iguales?", con_filtro == con_ruta)
print("Carpetas:", sorted(p.name for p in Path(f"{RUTA_SALIDA}/por_pago").iterdir() if p.is_dir()))
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Carga incremental idempotente

Simula una carga diaria: escribe las ventas de **enero de 2025** particionadas por `dia` (fecha sin hora). Luego
"llegan correcciones" para el **15 de enero**: vuelve a escribir solo ese día **sin borrar los demás días**.
Verifica que el número de días no cambia y que el día 15 tiene los datos nuevos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un `overwrite` normal sobre una tabla particionada **borra todas las particiones**. Con
`spark.sql.sources.partitionOverwriteMode = dynamic` (o la opción de escritura `partitionOverwriteMode`), Spark
solo reemplaza las particiones presentes en los datos que escribes. Así la carga es **idempotente**: repetirla
deja el mismo resultado.
</details>""")
nb.code('''
destino = f"{RUTA_SALIDA}/carga_diaria"
enero = (ventas_tipadas.filter((F.year("fecha_hora") == 2025) & (F.month("fecha_hora") == 1))
                       .withColumn("dia", F.to_date("fecha_hora").cast("string")))
enero.write.mode("overwrite").partitionBy("dia").parquet(destino)
dias_antes = spark.read.parquet(destino).select("dia").distinct().count()

correccion = enero.filter(F.col("dia") == "2025-01-15").withColumn("cantidad", F.lit(0))
(correccion.write.mode("overwrite").option("partitionOverwriteMode", "dynamic")
           .partitionBy("dia").parquet(destino))

final = spark.read.parquet(destino)
print("Días antes:", dias_antes, "| Días después:", final.select("dia").distinct().count())
print("Cantidad total del 15 de enero tras la corrección:",
      final.filter(F.col("dia") == "2025-01-15").agg(F.sum("cantidad")).first()[0])
''')

nb.code('''
# 🧹 Limpieza: borramos lo que escribió este cuaderno
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
## 15. Resumen

* `spark.read.format().option().schema().load()` y `df.write.format().mode().partitionBy().save()`.
* CSV: `header`, `inferSchema`, `sep`, `nullValue`; esquema DDL o `StructType` (se aplica por posición).
* Modos de lectura: PERMISSIVE (por defecto), DROPMALFORMED, FAILFAST; `columnNameOfCorruptRecord`.
* JSON Lines por defecto; `multiLine` para documentos con saltos de línea.
* Parquet y ORC guardan el esquema y son columnares; `mergeSchema`.
* Modos de escritura: errorifexists (por defecto), overwrite, append, ignore.
* Un archivo por partición; `repartition`, `coalesce`, `maxRecordsPerFile`.
* `partitionBy` → carpetas y poda de particiones; overwrite dinámico de particiones.
* Delta: ACID, schema enforcement, time travel. `saveAsTable`, `insertInto` (por posición), `bucketBy`.

**Siguiente:** `B08_ejercicios.ipynb`, `B08_guia_teorica.pdf` y `B08_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
