"""Construye la guía teórica en PDF del Bloque 8 (lectura y escritura de datos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_08 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lectura_escritura" / "B08_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
DOCS = "https://spark.apache.org/docs/latest/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 8<br/>Lectura y escritura de datos", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B08_teoria_lectura_escritura</b>. Todo pipeline empieza leyendo datos y "
            "termina escribiéndolos: el examen pregunta por opciones, modos, formatos y particionado."))

el.append(P("1. DataFrameReader y DataFrameWriter", "h1"))
el.append(codigo('''
df = (spark.read.format("csv")
           .option("header", True)
           .schema("id INT, canal STRING, monto DOUBLE")
           .load("/ruta/ventas.csv"))

(df.write.format("parquet")
   .mode("overwrite")
   .partitionBy("canal")
   .save("/ruta/salida"))
'''))
el.append(P("<i>spark.read</i> devuelve un DataFrameReader" + L("DataFrameReader", API + "DataFrameReader.html") +
            " y <i>df.write</i> un DataFrameWriter" + L("DataFrameWriter", API + "DataFrameWriter.html") +
            ". Los atajos <i>csv()</i>, <i>json()</i>, <i>parquet()</i>, <i>orc()</i>, <i>text()</i> y "
            "<i>table()</i> equivalen a format(...).load(...)."))
el.append(caja("examen", "Formato por defecto: Parquet (spark.sql.sources.default); en Databricks, Delta. "
                         "Escribir es una acción; leer es lazy salvo para inferir el esquema."))

el.append(SALTO())
el.append(P("2. CSV, esquemas y modos de lectura", "h1"))
el += tabla(["Opción CSV", "Por defecto", "Uso"], [
    ["header", "false", "Primera línea con nombres"],
    ["inferSchema", "false", "Deducir tipos (lectura extra)"],
    ["sep", ",", "Separador"],
    ["nullValue", "\"\"", "Texto que representa nulo"],
    ["dateFormat / timestampFormat", "ISO 8601", "Formato de fechas"],
    ["mode", "PERMISSIVE", "Tratamiento de filas corruptas"],
], anchos=[2.4, 1.4, 2.2])
el.append(P("Sin header ni esquema, las columnas se llaman _c0, _c1... y son string" +
            L("CSV Files", DOCS + "sql-data-sources-csv.html") + ". El esquema puede ser una cadena DDL o un "
            "StructType y se aplica por posición."))
el += tabla(["mode", "Fila corrupta"], [
    ["PERMISSIVE", "Se conserva con nulos; texto original en columnNameOfCorruptRecord"],
    ["DROPMALFORMED", "Se descarta"],
    ["FAILFAST", "Excepción inmediata"],
], anchos=[1.8, 4.2])
el.append(caja("alerta", "count() puede no detectar filas corruptas porque no convierte columnas. Para auditar, "
                         "materializa las columnas. Spark tampoco permite consultas sobre el archivo crudo que solo "
                         "usen la columna de registros corruptos."))

el.append(SALTO())
el.append(P("3. JSON, Parquet, ORC, texto y Avro", "h1"))
el.append(figura(fig["columnar"], "Figura 1. Almacenamiento por filas frente a columnar.", 15))
el += tabla(["Formato", "Esquema en el archivo", "Columnar", "Notas"], [
    ["CSV", "No", "No", "Legible; necesita opciones"],
    ["JSON", "No (se infiere)", "No", "JSON Lines; multiLine para documentos"],
    ["Parquet", "Sí", "Sí", "Por defecto; snappy; mergeSchema"],
    ["ORC", "Sí", "Sí", "Habitual en Hive"],
    ["Avro", "Sí", "No", "Filas; Kafka; paquete spark-avro"],
    ["Texto", "-", "No", "Una columna value; write.text exige una columna string"],
], anchos=[1.1, 1.6, 1.0, 2.3])
el.append(P("Parquet admite column pruning y predicate pushdown" + L("Parquet Files", DOCS + "sql-data-sources-parquet.html") +
            "."))

el.append(SALTO())
el.append(P("4. Modos de escritura y número de archivos", "h1"))
el += tabla(["mode", "Si el destino existe"], [
    ["errorifexists / error (por defecto)", "Error"],
    ["overwrite", "Reemplaza"],
    ["append", "Añade"],
    ["ignore", "No hace nada"],
], anchos=[3.0, 3.0])
el.append(P("Spark escribe un archivo por partición del DataFrame, dentro de una carpeta. <i>repartition(n)</i> "
            "da n archivos; <i>coalesce(1)</i>, uno solo (una única tarea); <i>maxRecordsPerFile</i> limita las "
            "filas por archivo."))

el.append(SALTO())
el.append(P("5. partitionBy y poda de particiones", "h1"))
el.append(figura(fig["particionado"], "Figura 2. partitionBy crea carpetas col=valor; los filtros podan carpetas.", 15))
el.append(P("Al leer, Spark reconstruye la columna desde el nombre de la carpeta (partition discovery)" +
            L("Partition discovery", DOCS + "sql-data-sources-parquet.html#partition-discovery") +
            ". Si lees una subcarpeta directamente, la columna desaparece salvo que indiques <i>basePath</i>."))
el.append(codigo('''
# Solo reemplaza las particiones presentes en df
(df.write.mode("overwrite")
   .option("partitionOverwriteMode", "dynamic")
   .partitionBy("dia").parquet(ruta))
'''))
el.append(caja("mal", "Particionar por columnas de alta cardinalidad (id_cliente): miles de archivos pequeños."))

el.append(SALTO())
el.append(P("6. Delta Lake y tablas", "h1"))
el.append(P("Delta añade a Parquet un registro de transacciones (_delta_log)" +
            L("Delta Lake", "https://docs.delta.io/latest/index.html") +
            ": ACID, schema enforcement, time travel (versionAsOf, timestampAsOf), MERGE/UPDATE/DELETE."))
el.append(codigo('''
df.write.format("delta").mode("append").save(ruta)
spark.read.format("delta").option("versionAsOf", 0).load(ruta)
df.write.mode("overwrite").saveAsTable("catalogo.esquema.tabla")
df.select(spark.table("t").columns).write.insertInto("t")    # por POSICIÓN
df.write.bucketBy(8, "id").sortBy("id").saveAsTable("t_b")   # solo con saveAsTable
'''))
el.append(caja("examen", "insertInto empareja columnas por posición; bucketBy solo funciona con saveAsTable y no "
                         "con tablas Delta."))
el.append(P("JDBC: para leer en paralelo indica partitionColumn, lowerBound, upperBound y numPartitions" +
            L("JDBC", DOCS + "sql-data-sources-jdbc.html") + ". Guarda las credenciales en secretos."))

el.append(SALTO())
el.append(P("7. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Esquemas explícitos en producción; formatos columnares para análisis."))
el.append(caja("bien", "Indicar siempre el mode de escritura y controlar el tamaño de los archivos."))
el.append(caja("mal", "coalesce(1) con grandes volúmenes; CSV como formato intermedio."))
el.append(caja("mal", "Credenciales en el código de un notebook."))
el.append(P("Resumen", "h2"))
el += lista([
    "Lectura por defecto: PERMISSIVE. Escritura por defecto: errorifexists.",
    "Parquet/ORC/Avro guardan el esquema; CSV/JSON no.",
    "Un archivo por partición; la salida siempre es una carpeta.",
    "partitionBy → carpetas col=valor y poda de particiones.",
    "Delta: ACID y time travel. insertInto por posición. bucketBy con saveAsTable.",
])

el.append(PageBreak())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Esquema", "Schema", "Nombres y tipos de las columnas"],
    ["Registro corrupto", "Corrupt record", "Fila que no encaja en el esquema"],
    ["Poda de particiones", "Partition pruning", "Leer solo las carpetas necesarias"],
    ["Poda de columnas", "Column pruning", "Leer solo las columnas necesarias"],
    ["Empuje de predicados", "Predicate pushdown", "Aplicar filtros en la fuente"],
    ["Archivos pequeños", "Small files", "Demasiados archivos diminutos"],
    ["Viaje en el tiempo", "Time travel", "Leer versiones anteriores de una tabla Delta"],
    ["Cubeta", "Bucket", "Grupo de filas por hash de una columna"],
], anchos=[1.8, 1.7, 2.5])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Data Sources</i>. <link href='" + DOCS + "sql-data-sources.html' color='#257de0'>spark.apache.org/docs/latest/sql-data-sources.html</link>",
    "Apache Spark. <i>Generic Load/Save Functions</i>. <link href='" + DOCS + "sql-data-sources-load-save-functions.html' color='#257de0'>spark.apache.org/docs/latest/sql-data-sources-load-save-functions.html</link>",
    "Delta Lake. <i>Documentation</i>. <link href='https://docs.delta.io/latest/index.html' color='#257de0'>docs.delta.io</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 9.",
    "Apache Parquet. <i>File Format</i>. <link href='https://parquet.apache.org/docs/file-format/' color='#257de0'>parquet.apache.org/docs/file-format</link>",
])

construir(DESTINO, el, "Bloque 8 - Lectura y escritura", "Bloque 8 · Lectura y escritura de datos")
