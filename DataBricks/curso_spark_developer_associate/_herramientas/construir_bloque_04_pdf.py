"""Construye la guía teórica en PDF del Bloque 4 (DataFrames y datos distribuidos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_04 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_dataframes" / "B04_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 4<br/>DataFrames y datos distribuidos", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Esta guía acompaña al notebook <b>B04_teoria_dataframes</b>. Cubre el modelo de datos de Spark: "
            "DataFrames, filas, columnas, tipos, schemas, creación, lectura, exploración y tipos complejos. "
            "Corresponde a la sección <b>Developing Apache Spark DataFrame/DataSet API Applications</b>, que vale "
            "el <b>30 %</b> del examen."))

el.append(P("1. ¿Qué es un DataFrame?", "h1"))
el.append(figura(fig["distribuido"], "Figura 1. Un DataFrame se ve como una tabla, pero sus filas viven repartidas "
                 "en particiones.", 16))
el.append(P("Un DataFrame es una colección <b>distribuida</b> de filas con <b>columnas con nombre y tipo</b>" +
            L("Spark SQL, DataFrames and Datasets Guide", "https://spark.apache.org/docs/latest/sql-programming-guide.html") +
            ". Es <b>inmutable</b> (cada transformación devuelve uno nuevo), <b>perezoso</b> (solo se ejecuta con "
            "una acción) y tiene <b>schema</b>, lo que permite que Catalyst optimice."))
el += tabla(["", "pandas", "Spark DataFrame", "RDD"], [
    ["Dónde vive", "Una máquina", "Cluster", "Cluster"],
    ["Ejecución", "Inmediata", "Perezosa", "Perezosa"],
    ["Mutable", "Sí", "No", "No"],
    ["Optimizador", "No", "Catalyst", "No"],
    ["Spark Connect", "-", "Sí", "No"],
], anchos=[1.4, 1.4, 1.6, 1.2])
el.append(caja("examen", "En Python no existe la API tipada <b>Dataset</b>: es de Scala y Java. Un DataFrame de "
                         "PySpark equivale a <i>Dataset[Row]</i>."))
el.append(caja("mal", "<i>df.filter(...)</i> sin reasignar no cambia <i>df</i>. Lo correcto es "
                      "<i>df = df.filter(...)</i>."))

el.append(SALTO())
el.append(P("2. Filas y columnas", "h1"))
el.append(P("Una <b>Row</b> es una tupla con nombres: se accede por nombre (<i>fila[\"canal\"]</i>), por atributo "
            "(<i>fila.canal</i>) o por posición (<i>fila[5]</i>), y se convierte con <i>asDict()</i>" +
            L("PySpark API: Row", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.Row.html") +
            ". Una <b>Column</b> es una <b>expresión</b>, no datos."))
el += tabla(["Forma", "Ejemplo", "Nota"], [
    ["Cadena", "select(\"canal\")", "Simple, sin operaciones"],
    ["F.col", "F.col(\"cantidad\") * 2", "La más usada"],
    ["Corchetes", "df[\"cantidad\"]", "Desambigua en joins"],
    ["Atributo", "df.cantidad", "Falla con espacios o nombres de métodos (df.count)"],
    ["F.expr", "F.expr(\"cantidad * 2\")", "SQL dentro de la API"],
], anchos=[1.2, 2.2, 2.8])

el.append(SALTO())
el.append(P("3. Tipos de datos", "h1"))
el += tabla(["Tipo Spark", "SQL / DDL", "Python", "Uso"], [
    ["IntegerType", "INT", "int", "32 bits"],
    ["LongType", "BIGINT", "int", "64 bits; inferido desde int de Python"],
    ["DoubleType", "DOUBLE", "float", "Medidas aproximadas"],
    ["DecimalType(p,s)", "DECIMAL(p,s)", "Decimal", "Dinero (exacto)"],
    ["StringType", "STRING", "str", "Texto"],
    ["BooleanType", "BOOLEAN", "bool", "Banderas"],
    ["DateType", "DATE", "date", "Fechas"],
    ["TimestampType", "TIMESTAMP", "datetime", "Fecha y hora (zona de sesión)"],
    ["TimestampNTZType", "TIMESTAMP_NTZ", "datetime", "Sin zona horaria"],
    ["ArrayType(t)", "ARRAY<t>", "list", "Listas"],
    ["MapType(k,v)", "MAP<k,v>", "dict", "Clave-valor"],
    ["StructType", "STRUCT<...>", "Row / dict", "Objetos anidados"],
], anchos=[1.6, 1.5, 1.0, 2.4])
el.append(P("<i>0.1 + 0.2</i> en <i>DOUBLE</i> da 0.30000000000000004; en <i>DECIMAL(10,2)</i> da 0.30" +
            L("Spark SQL Data Types", "https://spark.apache.org/docs/latest/sql-ref-datatypes.html") + "."))

el.append(SALTO())
el.append(P("4. Schemas", "h1"))
el.append(codigo('''
from pyspark.sql.types import StructType, StructField, IntegerType, StringType
esquema = StructType([
    StructField("id_cliente", IntegerType(), False),
    StructField("nombre", StringType(), True),
])
esquema_ddl = "id_cliente INT NOT NULL, nombre STRING"
'''))
el += tabla(["Consulta", "Devuelve"], [
    ["df.printSchema()", "Árbol con nombre, tipo y nullable"],
    ["df.schema", "Objeto StructType" + L("PySpark API: StructType", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.types.StructType.html")],
    ["df.dtypes", "Lista de tuplas (nombre, tipo)"],
    ["df.columns", "Lista de nombres"],
    ["df.schema[\"edad\"]", "StructField del campo"],
], anchos=[2.0, 4.0])

el.append(SALTO())
el.append(P("5. Crear DataFrames", "h1"))
el += tabla(["Fuente", "Ejemplo", "Resultado"], [
    ["Tuplas + nombres", "createDataFrame([(1, \"a\")], [\"id\", \"l\"])", "id:bigint, l:string"],
    ["Tuplas + schema", "createDataFrame(datos, \"id INT, l STRING\")", "Tipos exactos"],
    ["Diccionarios", "createDataFrame([{\"id\": 1}])", "Columnas desde las claves"],
    ["Row", "createDataFrame([Row(id=1)])", "Columnas desde los campos"],
    ["pandas", "createDataFrame(pdf)", "Columnas de pandas"],
    ["Valores sueltos", "createDataFrame([1, 2], \"int\")", "Columna value"],
    ["Rango", "spark.range(0, 10, 2)", "Columna id:bigint" +
     L("PySpark API: createDataFrame", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.SparkSession.createDataFrame.html")],
], anchos=[1.4, 3.0, 1.8])
el.append(caja("tip", "createDataFrame envía los datos desde el driver: úsalo con datos pequeños. Los datos "
                      "grandes se leen desde archivos o tablas."))

el.append(SALTO())
el.append(P("6. Leer con schema inferido o explícito", "h1"))
el += tabla(["", "inferSchema", "Schema explícito"], [
    ["Velocidad", "Pasada extra sobre los datos", "Sin pasada extra"],
    ["Exactitud", "Puede equivocarse (\"00123\" → 123)", "Tipos garantizados"],
    ["Reproducible", "No siempre", "Sí"],
    ["Uso", "Explorar", "Producción"],
], anchos=[1.4, 2.4, 2.4])
el.append(codigo('''
esquema = "id_venta INT, fecha_hora TIMESTAMP, precio_unitario DECIMAL(10,2), ..."
ventas = spark.read.schema(esquema).option("header", True).csv(ruta)
'''))
el.append(P("Si un valor no encaja con el schema, el modo <b>PERMISSIVE</b> (por defecto) lo deja en null" +
            L("Spark SQL: CSV Files", "https://spark.apache.org/docs/latest/sql-data-sources-csv.html") + "."))

el.append(SALTO())
el.append(P("7. Explorar datos", "h1"))
el += tabla(["Método", "Tipo", "Descripción"], [
    ["show(n, truncate, vertical)", "Acción", "Imprime filas"],
    ["printSchema()", "Metadatos", "Schema"],
    ["count()", "Acción", "Número de filas"],
    ["first(), head(n), take(n)", "Acción", "Filas como Row"],
    ["limit(n)", "Transformación", "DataFrame con n filas como máximo"],
    ["describe(*cols)", "Acción", "count, mean, stddev, min, max (strings)"],
    ["summary(*stats)", "Acción", "describe + percentiles"],
    ["collect()", "Acción", "Todas las filas al driver (peligroso)"],
], anchos=[2.2, 1.3, 2.7])
el.append(caja("examen", "<i>limit()</i> es transformación; <i>take()</i> y <i>head()</i> son acciones. "
                         "<i>describe()</i> y <i>summary()</i> devuelven DataFrames con columnas de tipo string."))

el.append(SALTO())
el.append(P("8. Estructuras complejas", "h1"))
el.append(figura(fig["complejos"], "Figura 2. Struct, array y map, y cómo acceder a cada uno.", 16))
el += lista([
    "<b>Struct</b>: <i>F.col(\"proveedor.pais\")</i>, <i>select(\"proveedor.*\")</i>.",
    "<b>Array</b>: <i>F.col(\"etiquetas\")[0]</i>, <i>F.size</i>, <i>F.array_contains</i>, <i>F.explode</i> "
    "(una fila por elemento).",
    "<b>Map</b>: <i>F.col(\"atributos\")[\"color\"]</i>, <i>F.map_keys</i>, <i>F.map_values</i>, <i>F.create_map</i>.",
])
el.append(caja("alerta", "En Spark 4 el modo ANSI está activo: un índice fuera de rango con <i>[i]</i>, "
                         "<i>getItem</i> o <i>element_at</i> lanza <i>INVALID_ARRAY_INDEX</i>. Usa "
                         "<i>try_element_at</i> o comprueba con <i>F.size</i>."))

el.append(SALTO())
el.append(P("9. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Schemas explícitos en producción y DecimalType para dinero."))
el.append(caja("bien", "F.col(\"nombre\") en lugar de df.nombre."))
el.append(caja("bien", "Explorar con limit(), show() o display()."))
el.append(caja("mal", "collect() o toPandas() sobre millones de filas."))
el.append(caja("mal", "Confiar en inferSchema para códigos con ceros a la izquierda."))
el.append(caja("mal", "Nombres de columna con espacios o tildes."))
el.append(P("Resumen", "h2"))
el += lista([
    "DataFrame: distribuido, inmutable, perezoso, con schema.",
    "Row = fila; Column = expresión.",
    "IntegerType 32 bits, LongType 64 bits (inferido desde int), DecimalType para dinero.",
    "Schemas con StructType o DDL.",
    "Exploración: show, printSchema, describe, summary, count, take, limit.",
    "Complejos: struct (punto), array ([i], explode), map ([clave]).",
])

el.append(PageBreak())
el.append(P("10. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Esquema", "Schema", "Nombres, tipos y nulabilidad de las columnas"],
    ["Fila", "Row", "Registro de un DataFrame"],
    ["Columna", "Column", "Expresión evaluada por fila"],
    ["Admite nulos", "Nullable", "La columna puede contener null"],
    ["Inferencia de esquema", "Schema inference", "Spark adivina los tipos leyendo datos"],
    ["Estructura", "Struct", "Conjunto de campos con nombre"],
    ["Arreglo", "Array", "Lista ordenada de elementos del mismo tipo"],
    ["Mapa", "Map", "Pares clave-valor"],
    ["Inmutable", "Immutable", "No cambia después de crearse"],
], anchos=[1.7, 1.7, 2.6])

el.append(P("11. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Spark SQL, DataFrames and Datasets Guide</i>. <link href='https://spark.apache.org/docs/latest/sql-programming-guide.html' color='#257de0'>spark.apache.org/docs/latest/sql-programming-guide.html</link>",
    "Apache Spark. <i>Data Types</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-datatypes.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-datatypes.html</link>",
    "Apache Spark. <i>PySpark API Reference</i>. <link href='https://spark.apache.org/docs/latest/api/python/reference/index.html' color='#257de0'>spark.apache.org/docs/latest/api/python/reference</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 4 a 6.",
    "Damji, J. et al. (2020). <i>Learning Spark</i> (2.ª ed.). O'Reilly. Capítulo 3.",
])

construir(DESTINO, el, "Bloque 4 - DataFrames y datos distribuidos", "Bloque 4 · DataFrames y datos distribuidos")
