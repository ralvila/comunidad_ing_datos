"""Construye el notebook de teoría del Bloque 5 · Consultar archivos e ingesta por lotes."""
from pathlib import Path

from codigo_bloques import PREP_B05
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_ingesta_batch" / "B05_teoria_ingesta_batch.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 5 · Consultar archivos e ingesta por lotes

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Inicial-intermedio (requiere los Bloques 3 y 4)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.
>
> ⚠️ Este bloque usa funciones exclusivas de Databricks (`read_files`, `COPY INTO`): ejecútalo en Databricks.

---

## 🎯 Objetivos del bloque

1. Consultar archivos **directamente con SQL** (`json.`, `csv.`, `text.`, `binaryFile.`) y con **`read_files`**.
2. Controlar la lectura: formato, opciones de CSV, esquema, `schemaHints` y la columna **`_rescued_data`**.
3. Añadir **metadatos de origen** con la columna oculta **`_metadata`**.
4. Crear tablas bronce con **CTAS** y cargar de forma **incremental e idempotente** con **`COPY INTO`**.
5. Elegir entre recarga completa, `COPY INTO` y Auto Loader.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: ingesta por lotes de archivos (CSV, JSON, Parquet, texto),
  `read_files`, `COPY INTO` y metadatos de archivo.
* Sección **3 · Data Transformation and Modeling (22 %)**: crear la capa bronce con CTAS.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. La zona de aterrizaje y los volúmenes
3. Consultar archivos directamente con SQL
4. `read_files`: la forma recomendada
5. CSV con problemas: separadores, decimales y fechas
6. La columna `_metadata`
7. Esquema: inferencia, `schemaHints` y `_rescued_data`
8. Crear la capa bronce con CTAS
9. Carga incremental e idempotente con `COPY INTO`
10. Datos no estructurados: texto y binarios
11. ¿Qué método de ingesta uso?
12. Buenas prácticas, malas prácticas y tips para el examen
13. Ejercicios con soluciones explicadas
14. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea la carpeta de trabajo `RUTA_SALIDA` y la función `llegan_archivos()`, que simula la "
      "llegada de archivos nuevos copiándolos a una carpeta.")
nb.code(PREP_B05)

# 2
nb.md(f"""
## 2. La zona de aterrizaje y los volúmenes

Los sistemas de origen dejan archivos crudos en una **zona de aterrizaje** (*landing zone*). En Unity Catalog, los
archivos se guardan en **volúmenes**{sup(1)}: carpetas gobernadas con rutas de la forma

```text
/Volumes/<catalogo>/<esquema>/<volumen>/<carpeta>/<archivo>
```

| Tipo de volumen | Dónde están los archivos | Al borrarlo |
|---|---|---|
| **Gestionado** | Almacenamiento gestionado por Unity Catalog | Se borran los archivos |
| **Externo** | Una ruta de tu nube registrada como *external location* | Los archivos se conservan |

Para ver qué hay puedes usar `dbutils.fs.ls`, el comando SQL `LIST` o Catalog Explorer. También puedes subir archivos
desde la interfaz (**Catalog → volumen → Upload to this volume**) o crear una tabla desde un archivo con **New →
Add or upload data**{sup(2)}.
""" + refs([(1, "What are Unity Catalog volumes?", DBX + "volumes/"),
            (2, "Upload files to Databricks", DBX + "ingestion/file-upload/")]))
nb.code('''
for f in dbutils.fs.ls(f"{RUTA_LANDING}/pedidos")[:5]:
    print(f.name, f.size, "bytes")
spark.sql(f"LIST '{RUTA_LANDING}/clientes'").select("name", "size").show(truncate=False)
''')

# 3
nb.md(f"""
## 3. Consultar archivos directamente con SQL

Puedes consultar archivos sin crear una tabla, escribiendo el **formato** seguido de la **ruta entre acentos
graves**{sup(3)}:

```sql
SELECT * FROM json.`/Volumes/workspace/curso_de/datos/landing/pedidos/`          -- una carpeta: todos sus archivos
SELECT * FROM json.`/Volumes/.../pedidos/pedidos_2025-01-0*.json`                 -- comodines
SELECT * FROM parquet.`/ruta/`   |   csv.`/ruta/`   |   text.`/ruta/`   |   binaryFile.`/ruta/`
```

* Funciona bien con formatos **autodescriptivos** (JSON, Parquet, Avro, Delta), que llevan el esquema dentro.
* Con **CSV** no puedes pasar opciones (cabecera, separador): las columnas salen como `_c0`, `_c1`... Para CSV usa
  `read_files` (siguiente sección).
* `text.` devuelve una fila por línea (columna `value`); `binaryFile.` devuelve el contenido en bytes y metadatos.
""" + refs([(3, "Query data in files", DBX + "query/")]))
nb.code('''
spark.sql(f"SELECT id_pedido, fecha_hora, canal, size(items) AS n_items FROM json.`{RUTA_LANDING}/pedidos/` LIMIT 5").show()
spark.sql(f"SELECT * FROM csv.`{RUTA_LANDING}/clientes/clientes.csv` LIMIT 3").show()   # ⚠️ sin cabecera: _c0, _c1...
''')

# 4
nb.md(f"""
## 4. `read_files`: la forma recomendada

`read_files` es una **función de tabla** de Databricks SQL que lee archivos con opciones{sup(4)}. Es la base de
`CTAS`, de las *streaming tables* y de Auto Loader en SQL.

```sql
SELECT * FROM read_files(
  '/Volumes/workspace/curso_de/datos/landing/clientes/clientes.csv',
  format => 'csv',            -- json, csv, xml, parquet, avro, orc, text, binaryFile
  header => true,
  inferColumnTypes => true    -- por defecto true: si es false, en CSV todo es STRING
)
```

| Opción | Para qué |
|---|---|
| `format` | Formato; si no lo das, se deduce de la extensión |
| `header`, `sep` (o `delimiter`), `quote`, `escape` | CSV |
| `dateFormat`, `timestampFormat` | Patrones para fechas y horas |
| `multiLine` | JSON o CSV con registros de varias líneas |
| `schema` | Esquema explícito (texto DDL) |
| `schemaHints` | "Pistas" para algunas columnas y el resto inferido |
| `rescuedDataColumn` | Nombre de la columna de datos rescatados (por defecto `_rescued_data`) |
| `pathGlobFilter` | Filtra los archivos por nombre (`'*.csv'`) |

En PySpark la equivalencia es `spark.read.format("csv").option("header", True).load(ruta)`.
""" + refs([(4, "read_files table-valued function", DBX + "sql/language-manual/functions/read_files")]))
nb.code('''
clientes = spark.sql(f"""
    SELECT * FROM read_files('{RUTA_LANDING}/clientes/clientes.csv', format => 'csv', header => true)
""")
clientes.printSchema()
print("Filas:", clientes.count())
''')
nb.md("""
Fíjate en dos cosas: `fecha_registro` viene como `STRING` (porque el archivo mezcla dos formatos de fecha) y al final
aparece la columna **`_rescued_data`**. La veremos en la sección 7.

La versión en PySpark es equivalente:
""")
nb.code('''
clientes_df = spark.read.format("csv").option("header", True).option("inferSchema", True).load(
    f"{RUTA_LANDING}/clientes/clientes.csv")
print(clientes_df.columns)
''')

# 5
nb.md(f"""
## 5. CSV con problemas: separadores, decimales y fechas

El archivo `pagos.csv` viene en formato europeo: separador `;`, **coma decimal** y fechas `dd/MM/yyyy`:

```text
id_pago;id_pedido;monto;fecha;estado
1;100618;1475,79;08/01/2025;aprobado
```

* `sep => ';'` separa bien las columnas.
* `dateFormat => 'dd/MM/yyyy'` con `schemaHints => 'fecha DATE'` convierte la fecha.
* La coma decimal **no** tiene opción: se lee como texto y se convierte con `replace` + `CAST` (o `try_cast`, que
  devuelve `NULL` en vez de fallar){sup(5)}.
""" + refs([(5, "CSV file options", DBX + "query/formats/csv")]))
nb.code('''
pagos = spark.sql(f"""
    SELECT id_pago, id_pedido,
           CAST(replace(monto, ',', '.') AS DECIMAL(12, 2)) AS monto,
           fecha, estado
    FROM read_files('{RUTA_LANDING}/pagos/pagos.csv',
                    format => 'csv', header => true, sep => ';',
                    dateFormat => 'dd/MM/yyyy',
                    schemaHints => 'fecha DATE, monto STRING')
""")
pagos.printSchema()
pagos.show(3)
''')
nb.md("""
> 💡 Sin `schemaHints => 'monto STRING'` la inferencia podría leer `1475,79` como texto o como otro tipo según los
> valores; fijar el tipo de las columnas problemáticas hace la lectura **predecible**.
""")

# 6
nb.md(f"""
## 6. La columna `_metadata`

Todo lector de archivos expone una columna **oculta** `_metadata` (hay que pedirla explícitamente){sup(6)}:

| Campo | Contenido |
|---|---|
| `_metadata.file_path` | Ruta completa del archivo |
| `_metadata.file_name` | Nombre del archivo |
| `_metadata.file_size` | Tamaño en bytes |
| `_metadata.file_modification_time` | Fecha de modificación |
| `_metadata.file_block_start`, `file_block_length` | Bloque leído |

Guardar el **archivo de origen** y la **fecha de ingesta** en la capa bronce es una buena práctica: permite rastrear
de dónde vino cada fila y depurar errores.

> 💡 La antigua función `input_file_name()` está obsoleta y **no** funciona en Unity Catalog: usa `_metadata`.
""" + refs([(6, "File metadata column", DBX + "ingestion/file-metadata-column")]))
nb.code('''
spark.sql(f"""
    SELECT _metadata.file_name AS archivo, COUNT(*) AS filas, MIN(fecha_hora) AS desde, MAX(fecha_hora) AS hasta
    FROM read_files('{RUTA_LANDING}/pedidos/', format => 'json')
    GROUP BY ALL ORDER BY archivo
""").show(5, truncate=False)
''')
nb.md("`GROUP BY ALL` agrupa por todas las columnas que no son agregados: un atajo cómodo de Databricks SQL.")

# 7
nb.md(f"""
## 7. Esquema: inferencia, `schemaHints` y `_rescued_data`

Cuando `read_files` **infiere** el esquema, añade la columna **`_rescued_data`**{sup(7)}. Allí guarda, como JSON, los
datos que **no encajan** en el esquema: columnas que no existían, tipos incompatibles o diferencias de mayúsculas.
Así **no se pierde información** en silencio.

| Situación | Sin columna de rescate | Con `_rescued_data` |
|---|---|---|
| Un valor `"abc"` en una columna `INT` | `NULL` (dato perdido) | `NULL` y el valor original en `_rescued_data` |
| Una columna nueva en algunos archivos | Se ignora | Queda en `_rescued_data` |

Con `spark.read` (sin `read_files`) el control equivalente es `mode`: `PERMISSIVE` (por defecto; filas malas con
`NULL` y, si la defines, la columna `columnNameOfCorruptRecord`), `DROPMALFORMED` (descarta) o `FAILFAST` (falla).

Veamos la evolución del esquema de los eventos web: desde el archivo 4 aparece el campo `dispositivo`.
""" + refs([(7, "What is the rescued data column?", DBX + "ingestion/cloud-object-storage/auto-loader/schema#rescue")]))
nb.code('''
# Esquema fijado con los archivos 1-3: el campo nuevo de los archivos 4-5 acaba en _rescued_data
esquema_viejo = spark.sql(f"""
    SELECT * FROM read_files('{RUTA_LANDING}/eventos_web/eventos_00[1-3].json', format => 'json')
""").drop("_rescued_data").schema.simpleString()[7:-1]
eventos = spark.sql(f"""
    SELECT id_evento, _rescued_data, _metadata.file_name AS archivo
    FROM read_files('{RUTA_LANDING}/eventos_web/', format => 'json', schema => '{esquema_viejo}')
""")
eventos.groupBy("archivo").agg(F.count("*").alias("eventos"),
                               F.count("_rescued_data").alias("con_datos_rescatados")).orderBy("archivo").show()
print(eventos.filter("_rescued_data IS NOT NULL").first()["_rescued_data"][:120])
''')
nb.md("""
Con el esquema **inferido** sobre todos los archivos, `dispositivo` aparece como una columna más (con `NULL` en los
archivos viejos). En la ingesta continua, Auto Loader gestiona esta evolución automáticamente (Bloque 7).
""")

# 8
nb.md(f"""
## 8. Crear la capa bronce con CTAS

La forma más simple de crear una tabla bronce es un **CTAS** sobre `read_files`{sup(8)}:

```sql
CREATE OR REPLACE TABLE pedidos_bronce AS
SELECT *,
       _metadata.file_name  AS archivo_origen,
       current_timestamp()  AS fecha_ingesta
FROM read_files('/Volumes/.../landing/pedidos/', format => 'json');
```

* El CTAS **infiere** el esquema y crea la tabla Delta en un paso.
* `CREATE OR REPLACE` **recarga todo** cada vez: sencillo e idempotente, pero relee todos los archivos.
* Para refrescar sin cambiar la definición: `INSERT OVERWRITE pedidos_bronce SELECT ...` (debe mantener el esquema).
* En bronce guardamos los datos **tal como llegan** (con duplicados y errores): la limpieza llega en plata (Bloque 10).

> ⚠️ En Unity Catalog **no** puedes crear una tabla con `LOCATION` dentro de un volumen: los volúmenes son para
> archivos, las tablas viven en el almacenamiento gestionado o en *external locations*.
""" + refs([(8, "CREATE TABLE [USING]", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-using")]))
nb.code('''
TB = tabla("b05_pedidos_bronce")
spark.sql(f"""
    CREATE OR REPLACE TABLE {TB}
    COMMENT 'Pedidos crudos (bronce) del Bloque 5'
    AS SELECT *, _metadata.file_name AS archivo_origen, current_timestamp() AS fecha_ingesta
    FROM read_files('{RUTA_LANDING}/pedidos/', format => 'json')
""")
t = spark.table(TB)
print("Filas:", t.count(), "| pedidos distintos:", t.select("id_pedido").distinct().count())
t.select("id_pedido", "canal", "archivo_origen", "fecha_ingesta").show(3, truncate=False)
''')
nb.md("Hay **más filas que pedidos distintos**: el origen repite pedidos entre archivos. En bronce lo conservamos; "
      "en plata deduplicaremos.")

# 9
nb.md(f"""
## 9. Carga incremental e idempotente con `COPY INTO`

Recargar todo cada día es caro cuando hay miles de archivos. **`COPY INTO`**{sup(9)} carga **solo los archivos
nuevos**: recuerda qué archivos ya cargó (en los metadatos de la tabla) y los **omite** si vuelves a ejecutarlo.

```sql
CREATE TABLE IF NOT EXISTS pedidos_copy;          -- tabla vacía, sin esquema (lo pondrá COPY INTO)

COPY INTO pedidos_copy
FROM '/Volumes/.../entrada/pedidos/'
FILEFORMAT = JSON
FORMAT_OPTIONS ('inferSchema' = 'true')           -- opciones del lector
COPY_OPTIONS ('mergeSchema' = 'true');            -- deja evolucionar el esquema de la tabla
```

| Característica | `COPY INTO` |
|---|---|
| Idempotente | Sí: un archivo ya cargado se omite (salvo `COPY_OPTIONS ('force' = 'true')`) |
| Selección de archivos | Carpeta, `PATTERN = 'pedidos_2025-01-1*.json'` o `FILES = ('a.json', 'b.json')` |
| Transformaciones | `FROM (SELECT ..., _metadata.file_name FROM '/ruta')` |
| Escala recomendada | Miles de archivos; para millones o flujo continuo, **Auto Loader** |
| Resultado | Filas `num_affected_rows`, `num_inserted_rows`, `num_skipped_corrupt_files` |

Simulemos la llegada de archivos por días.
""" + refs([(9, "Get started using COPY INTO", DBX + "ingestion/cloud-object-storage/copy-into/")]))
nb.code('''
ENTRADA = f"{RUTA_SALIDA}/entrada_pedidos"
TC = tabla("b05_pedidos_copy")
spark.sql(f"DROP TABLE IF EXISTS {TC}")
spark.sql(f"CREATE TABLE {TC}")


def copiar():
    r = spark.sql(f"""
        COPY INTO {TC}
        FROM (SELECT *, _metadata.file_name AS archivo_origen FROM '{ENTRADA}')
        FILEFORMAT = JSON
        COPY_OPTIONS ('mergeSchema' = 'true')
    """).first()
    print(f"   insertadas: {r['num_inserted_rows']:>5} | total en la tabla: {spark.table(TC).count()}")


print("Día 1: llegan", llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-0[1-5].json"))
copiar()
print("Repetimos COPY INTO sin archivos nuevos:")
copiar()
print("Día 2: llegan", llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-0[6-9].json"))
copiar()
''')
nb.md("""
La segunda ejecución insertó **0 filas**: los archivos ya cargados se omiten. Por eso un Job puede reintentar
`COPY INTO` sin duplicar datos. Ojo: `COPY INTO` evita cargar dos veces el **mismo archivo**, pero no deduplica
**registros** repetidos dentro de archivos distintos.
""")

# 10
nb.md(f"""
## 10. Datos no estructurados: texto y binarios

No todo llega en tablas. Las facturas son archivos de texto:

* `text` lee una fila por **línea**; con `wholetext` (PySpark `wholetext=True`) una fila por **archivo**.
* `binaryFile` lee el contenido en bytes (`content`) con `path`, `length` y `modificationTime`: útil para
  imágenes o PDF, que se procesan después (por ejemplo, con `ai_parse_document`){sup(10)}.
""" + refs([(10, "Binary file", DBX + "query/formats/binary")]))
nb.code('''
facturas = (spark.read.text(f"{RUTA_LANDING}/facturas/", wholetext=True)
            .select(F.col("_metadata.file_name").alias("archivo"),
                    F.regexp_extract("value", r"Pedido: (\\\\d+)", 1).cast("bigint").alias("id_pedido"),
                    F.regexp_extract("value", r"Total: ([\\\\d.]+)", 1).cast("double").alias("total")))
facturas.orderBy("archivo").show()
spark.sql(f"SELECT path, length FROM binaryFile.`{RUTA_LANDING}/facturas/`").show(truncate=False)
''')

# 11
nb.md(f"""
## 11. ¿Qué método de ingesta uso?

| Método | Incremental | Idempotente | Cuándo |
|---|---|---|---|
| `SELECT ... FROM json.\\`ruta\\`` / `read_files` | No | — | Explorar archivos |
| `CREATE OR REPLACE TABLE ... AS SELECT` (CTAS) | No (recarga todo) | Sí | Pocos datos, cargas puntuales |
| `INSERT OVERWRITE` | No | Sí | Refrescar una tabla existente con el mismo esquema |
| `INSERT INTO ... SELECT` | No | **No** (duplica al reintentar) | Añadir datos ya controlados |
| `COPY INTO` | Sí (archivos nuevos) | Sí | Miles de archivos, cargas programadas en SQL |
| **Auto Loader** (`cloudFiles`) | Sí | Sí (*checkpoint*) | Millones de archivos, casi tiempo real, evolución de esquema (Bloque 7) |
| **Lakeflow Connect** | Sí | Sí | Bases de datos y aplicaciones SaaS (Bloque 8) |
| *Streaming tables* con `read_files` | Sí | Sí | Dentro de pipelines declarativos (Bloque 14) |

Fuente: *Ingest data into a Databricks lakehouse*{sup(11)}.
""" + refs([(11, "Ingest data into a Databricks lakehouse", DBX + "ingestion/")]))

# 12
nb.md("""
## 12. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Usa `read_files` (o Auto Loader) en lugar de `csv.\\`ruta\\``: permite opciones y añade `_rescued_data`.
* Guarda en bronce `_metadata.file_name` (o `file_path`) y la fecha de ingesta.
* Fija con `schemaHints` las columnas cuyo tipo no debe depender de la inferencia.
* Usa cargas **idempotentes** (CTAS, `COPY INTO`, Auto Loader): los Jobs se reintentan.

### ❌ Malas prácticas

* `INSERT INTO ... SELECT * FROM read_files(...)` en un Job diario: cada reintento duplica todo.
* Convertir la coma decimal con `CAST` directo (da `NULL` o falla): primero `replace`.
* Usar `input_file_name()` en Unity Catalog.
* Limpiar en bronce y perder el dato original.

### 💡 Tips para el examen

* `SELECT * FROM json.\\`/ruta\\`` → consulta directa; CSV necesita opciones → `read_files`.
* `_rescued_data`: datos que no encajan en el esquema (no se pierden).
* `_metadata` es oculta: hay que seleccionarla.
* `COPY INTO` omite archivos ya cargados; `force = true` los recarga; `mergeSchema` en `COPY_OPTIONS`.
* `COPY INTO`: miles de archivos; **Auto Loader**: millones y streaming.
""")

# 13
nb.md("## 13. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Cuántos productos hay por categoría?

Consulta directamente `productos.json` con SQL (sin `read_files`) y cuenta los productos por categoría.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

JSON es autodescriptivo: basta con `json.` y la ruta entre acentos graves.
</details>""")
nb.code('''
spark.sql(f"""
    SELECT categoria, COUNT(*) AS productos
    FROM json.`{RUTA_LANDING}/productos/productos.json`
    GROUP BY categoria ORDER BY productos DESC
""").show()
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Tiendas con tipos correctos

Lee `tiendas.csv` con `read_files` asegurando que `fecha_apertura` sea `DATE` y `metros_cuadrados` sea `INT`, y
muestra la superficie total por país.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`schemaHints` fija el tipo de las columnas indicadas y deja inferir el resto.
</details>""")
nb.code('''
spark.sql(f"""
    SELECT codigo_pais, COUNT(*) AS tiendas, SUM(metros_cuadrados) AS m2
    FROM read_files('{RUTA_LANDING}/tiendas/tiendas.csv', format => 'csv', header => true,
                    schemaHints => 'fecha_apertura DATE, metros_cuadrados INT')
    GROUP BY codigo_pais ORDER BY codigo_pais
""").show()
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Tabla bronce de clientes con trazabilidad

Crea `tabla("b05_clientes_bronce")` con todos los campos de `clientes.csv` más `archivo_origen` y `fecha_ingesta`, y
cuenta cuántas filas tienen el email vacío, en mayúsculas o con espacios.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

En bronce no corregimos nada: solo **medimos** la calidad para saber qué limpiar en plata. `email <> lower(trim(email))`
detecta mayúsculas y espacios a la vez.
</details>""")
nb.code('''
TCL = tabla("b05_clientes_bronce")
spark.sql(f"""
    CREATE OR REPLACE TABLE {TCL} AS
    SELECT *, _metadata.file_name AS archivo_origen, current_timestamp() AS fecha_ingesta
    FROM read_files('{RUTA_LANDING}/clientes/clientes.csv', format => 'csv', header => true)
""")
spark.sql(f"""
    SELECT COUNT_IF(email IS NULL) AS sin_email,
           COUNT_IF(email <> lower(trim(email))) AS email_sucio,
           COUNT(*) AS filas
    FROM {TCL}
""").show()
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · `COPY INTO` con selección de archivos y recarga forzada

Sobre la tabla `TC` de la sección 9: carga con `PATTERN` solo los archivos de los días 10 al 14 (simula que ya están
en la carpeta de entrada) y después vuelve a cargar **a la fuerza** el archivo del día 14. ¿Cuántas filas se
insertan en cada paso?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`PATTERN` filtra por nombre dentro de la carpeta; `FILES` nombra archivos concretos. `force = true` ignora el
registro de archivos ya cargados: es útil para reprocesar, pero **duplica** filas si no limpias antes.
</details>""")
nb.code('''
llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-1*.json")
r1 = spark.sql(f"""
    COPY INTO {TC} FROM (SELECT *, _metadata.file_name AS archivo_origen FROM '{ENTRADA}')
    FILEFORMAT = JSON PATTERN = 'pedidos_2025-01-1[0-4].json' COPY_OPTIONS ('mergeSchema' = 'true')
""").first()
r2 = spark.sql(f"""
    COPY INTO {TC} FROM (SELECT *, _metadata.file_name AS archivo_origen FROM '{ENTRADA}')
    FILEFORMAT = JSON FILES = ('pedidos_2025-01-14.json') COPY_OPTIONS ('force' = 'true')
""").first()
print("Días 10-14:", r1["num_inserted_rows"], "| día 14 forzado:", r2["num_inserted_rows"],
      "| total:", spark.table(TC).count())
''')

nb.md("Limpieza: borramos las tablas y la carpeta de trabajo del bloque.")
nb.code('''
for t in [TB, TC, TCL]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y carpeta de trabajo del Bloque 5 eliminadas")
''')

nb.md("""
## 14. Resumen

* Archivos en **volúmenes**: `/Volumes/catalogo/esquema/volumen/...`; se listan con `dbutils.fs.ls` o `LIST`.
* Consulta directa: `SELECT * FROM json.\\`ruta\\``; para CSV y opciones, **`read_files`**.
* Opciones clave: `format`, `header`, `sep`, `dateFormat`, `schema`, `schemaHints`; la coma decimal se arregla con
  `replace` + `CAST`.
* `_metadata` (oculta): `file_name`, `file_path`, `file_size`, `file_modification_time`.
* `_rescued_data`: lo que no encaja en el esquema, sin perderlo.
* Bronce con **CTAS** (recarga completa) o **`COPY INTO`** (incremental e idempotente; `PATTERN`, `FILES`, `force`,
  `mergeSchema`). Para millones de archivos o streaming: **Auto Loader**.

**Siguiente:** `B05_guia_teorica.pdf` → `B05_ejercicios.ipynb` → `B05_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
