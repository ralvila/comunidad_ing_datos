"""Construye la evaluación del Bloque 4 (DataFrames y datos distribuidos) y su solucionario."""
from pathlib import Path

from evaluacion import balancear, construir_evaluacion

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_dataframes" / "B04_evaluacion"

PREGUNTAS = [
    {"tema": "DataFrame: inmutabilidad",
     "pregunta": "¿Cuántas filas imprime el último count()?",
     "codigo": 'df = spark.range(10)\ndf.filter("id < 5")\nprint(df.count())',
     "fijar_orden": True,
     "opciones": [
         ("0", "El filtro no se aplicó a df, y aunque se aplicara no daría 0."),
         ("5", "Eso pasaría con df = df.filter(\"id < 5\")."),
         ("10", "Los DataFrames son inmutables: filter devuelve uno nuevo que no se guardó, así que df sigue con 10 filas."),
         ("Error", "El código es válido."),
     ], "correcta": 2},

    {"tema": "DataFrame: características",
     "pregunta": "¿Qué afirmación sobre los DataFrames de Spark es correcta?",
     "opciones": [
         ("Son colecciones distribuidas, inmutables y con schema; sus transformaciones son perezosas.",
          "Son las cuatro características clave."),
         ("Se almacenan completos en la memoria del driver.", "Están repartidos en particiones en los executors."),
         ("Se pueden modificar en sitio, como en pandas.", "No: cada transformación crea un DataFrame nuevo."),
         ("No tienen tipos; todo se guarda como texto.", "Cada columna tiene un tipo definido en el schema."),
     ], "correcta": 0},

    {"tema": "Dataset en Python",
     "pregunta": "¿Qué API tipada no está disponible en PySpark?",
     "opciones": [
         ("Dataset[T]", "La API tipada Dataset existe solo en Scala y Java; en Python se usan DataFrames (Dataset[Row])."),
         ("DataFrame", "DataFrame es la API principal de PySpark."),
         ("Spark SQL", "Spark SQL está disponible desde Python con spark.sql()."),
         ("Structured Streaming", "Structured Streaming se usa desde Python con readStream/writeStream."),
     ], "correcta": 0},

    {"tema": "Tipos: inferencia",
     "pregunta": "¿Qué tipo tiene la columna <i>x</i> en <i>spark.createDataFrame([(1,), (2,)], [\"x\"])</i>?",
     "opciones": [
         ("bigint (LongType)", "Los enteros de Python se infieren como LongType (64 bits)."),
         ("int (IntegerType)", "Para obtener int hay que declararlo en el schema."),
         ("double", "Solo los float de Python se infieren como double."),
         ("string", "Los enteros no se infieren como texto."),
     ], "correcta": 0},

    {"tema": "Tipos: dinero",
     "pregunta": "¿Qué tipo es el más adecuado para guardar importes de dinero con dos decimales exactos?",
     "opciones": [
         ("DecimalType(10, 2)", "Decimal es exacto; double es aproximado."),
         ("DoubleType", "Double es de punto flotante: 0.1 + 0.2 no da exactamente 0.3."),
         ("FloatType", "Float es aún menos preciso que double."),
         ("StringType", "Como texto no se pueden hacer cálculos sin convertir."),
     ], "correcta": 0},

    {"tema": "Tipos: rango",
     "pregunta": "¿Qué diferencia hay entre IntegerType y LongType?",
     "opciones": [
         ("IntegerType usa 32 bits y LongType 64 bits.", "LongType admite números mucho más grandes."),
         ("IntegerType admite decimales.", "Ninguno de los dos admite decimales."),
         ("LongType solo admite positivos.", "Ambos admiten negativos."),
         ("No hay diferencia; son alias.", "Tienen tamaños distintos: int frente a bigint."),
     ], "correcta": 0},

    {"tema": "Schema: DDL",
     "pregunta": "¿Cuál es una cadena DDL válida para un schema con un id entero no nulo y una lista de etiquetas de texto?",
     "opciones": [
         ("id INT NOT NULL, etiquetas ARRAY<STRING>", "Formato DDL: nombre TIPO separados por comas; los complejos usan <>."),
         ("id: IntegerType, etiquetas: ArrayType", "Mezcla nombres de clases de Python con sintaxis inventada."),
         ("{id: int, etiquetas: list}", "No es DDL."),
         ("id INT NOT NULL; etiquetas LIST(STRING)", "El separador es la coma y el tipo es ARRAY<...>."),
     ], "correcta": 0},

    {"tema": "Schema: StructField",
     "pregunta": "¿Qué representa el tercer argumento de <i>StructField(\"edad\", IntegerType(), True)</i>?",
     "opciones": [
         ("Que la columna admite valores nulos (nullable).", "El tercer parámetro es nullable."),
         ("Que la columna es la clave primaria.", "Spark no define claves primarias en el schema."),
         ("Que la columna está ordenada.", "El schema no guarda orden de filas."),
         ("Que la columna se debe inferir.", "El tipo ya está definido como IntegerType."),
     ], "correcta": 0},

    {"tema": "Schema: consulta",
     "pregunta": "¿Qué devuelve <i>df.dtypes</i>?",
     "opciones": [
         ("Una lista de tuplas (nombre_columna, tipo_como_texto).", "Por ejemplo [('id', 'bigint'), ('nombre', 'string')]."),
         ("Un objeto StructType.", "Eso es df.schema."),
         ("Una lista de nombres de columnas.", "Eso es df.columns."),
         ("Imprime el árbol del schema.", "Eso hace df.printSchema()."),
     ], "correcta": 0},

    {"tema": "Columnas: referencias",
     "pregunta": "Un DataFrame tiene una columna llamada <i>count</i>. ¿Qué referencia a esa columna funciona correctamente?",
     "opciones": [
         ("F.col(\"count\")", "F.col funciona con cualquier nombre."),
         ("df.count", "df.count es el método count() del DataFrame, no la columna."),
         ("df.count()", "Ejecuta la acción count y devuelve un número."),
         ("F.count", "Es la función de agregación count, no una columna."),
     ], "correcta": 0},

    {"tema": "Columnas: expresiones",
     "pregunta": "¿Qué es <i>F.col(\"cantidad\") * 2</i>?",
     "opciones": [
         ("Una expresión de tipo Column que Spark evaluará fila por fila al ejecutar la consulta.",
          "Las columnas son expresiones; no contienen datos."),
         ("Una lista de Python con los valores duplicados.", "No trae datos al driver."),
         ("Una acción que modifica el DataFrame.", "No es acción ni modifica nada."),
         ("Un error, porque no se puede multiplicar una columna.", "Las columnas admiten operadores aritméticos."),
     ], "correcta": 0},

    {"tema": "Row",
     "pregunta": "Con <i>fila = df.first()</i>, ¿qué forma de acceder a la columna canal <b>no</b> funciona?",
     "opciones": [
         ("fila.get(\"canal\")", "Row no tiene un método get; se usa fila[\"canal\"], fila.canal o fila.asDict()[\"canal\"]."),
         ("fila[\"canal\"]", "Acceso por nombre: funciona."),
         ("fila.canal", "Acceso por atributo: funciona."),
         ("fila.asDict()[\"canal\"]", "Convertir a diccionario funciona."),
     ], "correcta": 0},

    {"tema": "Crear DataFrames",
     "pregunta": "¿Qué crea <i>spark.range(0, 10, 2)</i>?",
     "opciones": [
         ("Un DataFrame con una columna id de tipo bigint y los valores 0, 2, 4, 6, 8.", "range(inicio, fin, paso); el fin no se incluye."),
         ("Una lista de Python [0, 2, 4, 6, 8].", "Devuelve un DataFrame, no una lista."),
         ("Un DataFrame con valores 0 a 10 inclusive.", "El fin es exclusivo y el paso es 2."),
         ("Un DataFrame con una columna value de tipo int.", "La columna se llama id y es bigint."),
     ], "correcta": 0},

    {"tema": "Crear DataFrames",
     "pregunta": "¿Cuál de estas llamadas crea correctamente un DataFrame de una columna de enteros?",
     "opciones": [
         ("spark.createDataFrame([1, 2, 3], \"int\")", "Con valores sueltos hay que dar el tipo; la columna se llama value."),
         ("spark.createDataFrame(1, 2, 3)", "createDataFrame recibe una colección, no argumentos sueltos."),
         ("spark.createDataFrame([1, 2, 3], [\"n\", \"m\"])", "Hay más nombres que columnas y los valores no son tuplas."),
         ("spark.DataFrame([1, 2, 3])", "Ese constructor no existe en la SparkSession."),
     ], "correcta": 0},

    {"tema": "Leer: inferSchema",
     "pregunta": "¿Por qué se recomienda un schema explícito en lugar de inferSchema en producción?",
     "opciones": [
         ("Evita una pasada extra sobre los datos y garantiza tipos estables.", "inferSchema lee los datos para adivinar y puede equivocarse."),
         ("Porque inferSchema no funciona con CSV.", "inferSchema existe precisamente para CSV y JSON."),
         ("Porque el schema explícito comprime los datos.", "El schema no comprime nada."),
         ("Porque inferSchema convierte todo a string.", "Eso pasa sin inferSchema; con él, Spark intenta detectar tipos."),
     ], "correcta": 0},

    {"tema": "Leer: PERMISSIVE",
     "pregunta": "Se lee un CSV con schema explícito donde edad es INT, y una fila tiene \"abc\" en edad. Con las opciones por defecto, ¿qué ocurre?",
     "opciones": [
         ("La fila se lee y edad queda en null (modo PERMISSIVE).", "PERMISSIVE es el modo por defecto: los valores corruptos se vuelven null."),
         ("La lectura falla inmediatamente.", "Eso ocurre con mode=FAILFAST."),
         ("La fila se descarta.", "Eso ocurre con mode=DROPMALFORMED."),
         ("edad se convierte en string para todas las filas.", "El schema explícito no cambia."),
     ], "correcta": 0},

    {"tema": "Explorar: acciones y transformaciones",
     "pregunta": "¿Cuál de estas operaciones es una <b>transformación</b>?",
     "opciones": [
         ("limit(10)", "limit devuelve un DataFrame nuevo: es perezosa."),
         ("take(10)", "take devuelve una lista de Row: es acción."),
         ("head(10)", "head devuelve filas: es acción."),
         ("show(10)", "show imprime: es acción."),
     ], "correcta": 0},

    {"tema": "Explorar: describe",
     "pregunta": "¿Qué tipo tienen las columnas del DataFrame que devuelve <i>df.describe()</i>?",
     "opciones": [
         ("string", "describe y summary devuelven estadísticas como texto."),
         ("double", "Aunque sean números, se devuelven como string."),
         ("El mismo tipo que la columna original.", "No: todo el resultado es string."),
         ("decimal", "No se usa decimal."),
     ], "correcta": 0},

    {"tema": "Explorar: summary",
     "pregunta": "¿Qué ofrece <i>summary()</i> que <i>describe()</i> no ofrece por defecto?",
     "opciones": [
         ("Los percentiles 25 %, 50 % y 75 %.", "summary añade percentiles aproximados."),
         ("La media.", "describe también da la media (mean)."),
         ("El conteo de no nulos.", "describe también da count."),
         ("El tipo de cada columna.", "Ninguno de los dos muestra tipos."),
     ], "correcta": 0},

    {"tema": "Complejos: struct",
     "pregunta": "La columna proveedor es un struct con los campos nombre y pais. ¿Cómo se selecciona solo el país?",
     "opciones": [
         ("df.select(\"proveedor.pais\")", "La notación con punto accede a un campo del struct."),
         ("df.select(\"proveedor[pais]\")", "Los corchetes en una cadena no acceden a campos."),
         ("df.select(F.explode(\"proveedor\"))", "explode es para arrays y maps."),
         ("df.select(\"pais\")", "pais no es una columna de primer nivel."),
     ], "correcta": 0},

    {"tema": "Complejos: explode",
     "pregunta": "Un DataFrame tiene 3 filas cuyas columnas etiquetas contienen [\"a\", \"b\"], [\"c\"] y [] (vacío). ¿Cuántas filas devuelve <i>df.select(F.explode(\"etiquetas\"))</i>?",
     "fijar_orden": True,
     "opciones": [
         ("2", "Faltaría contar el elemento del segundo array."),
         ("3", "explode genera una fila por elemento: 2 + 1 + 0 = 3. El array vacío no produce filas."),
         ("4", "El array vacío no genera una fila con explode (sí con explode_outer, que daría 4)."),
         ("6", "No se multiplica."),
     ], "correcta": 1},

    {"tema": "Complejos: map",
     "pregunta": "¿Cómo se obtiene el valor de la clave \"color\" de una columna atributos de tipo MAP&lt;STRING,STRING&gt;?",
     "opciones": [
         ("F.col(\"atributos\")[\"color\"]", "Los maps se indexan por clave."),
         ("F.col(\"atributos.color\")", "La notación con punto es para structs."),
         ("F.col(\"atributos\")[0]", "Un índice numérico es para arrays."),
         ("F.map_keys(\"atributos\")", "map_keys devuelve todas las claves, no el valor."),
     ], "correcta": 0},

    {"tema": "Complejos: ANSI",
     "pregunta": "En Spark 4 (modo ANSI activo por defecto), ¿qué ocurre con <i>F.col(\"arr\")[5]</i> si el array tiene 2 elementos?",
     "opciones": [
         ("Se lanza un error INVALID_ARRAY_INDEX.", "Con ANSI, el acceso fuera de rango falla; try_element_at devuelve null."),
         ("Devuelve null.", "Ese era el comportamiento sin ANSI, o con try_element_at."),
         ("Devuelve el último elemento.", "No hay ajuste automático."),
         ("Devuelve una cadena vacía.", "No."),
     ], "correcta": 0},

    {"tema": "Buenas prácticas",
     "pregunta": "¿Cuál es la forma más segura de ver algunas filas de un DataFrame de mil millones de registros?",
     "opciones": [
         ("df.show(20) o display(df.limit(20))", "Solo traen unas pocas filas al driver."),
         ("df.collect()", "Trae todas las filas al driver: puede agotar su memoria."),
         ("df.toPandas()", "También trae todo al driver."),
         ("print(df)", "Solo imprime el schema, no las filas."),
     ], "correcta": 0},
]

PREGUNTAS = balancear(PREGUNTAS, semilla=4)

if __name__ == "__main__":
    construir_evaluacion(
        PREGUNTAS, DESTINO,
        titulo="Bloque 4", subtitulo="DataFrames y datos distribuidos",
        encabezado="Bloque 4",
        nota_origen="Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen "
                    "(agosto 2026) y el estilo de los simuladores públicos. En el examen real las preguntas "
                    "están en inglés; por eso conservamos los términos técnicos en inglés.")
