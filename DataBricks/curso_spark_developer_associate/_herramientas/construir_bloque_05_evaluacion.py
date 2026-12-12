"""Construye la evaluación del Bloque 5 (transformaciones básicas) y su solucionario."""
from pathlib import Path

from evaluacion import balancear, construir_evaluacion

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_transformaciones_basicas" / "B05_evaluacion"

PREGUNTAS = [
    {"tema": "Renombrar: columna inexistente",
     "pregunta": "¿Qué ocurre al ejecutar <i>df.withColumnRenamed(\"no_existe\", \"nuevo\")</i>?",
     "opciones": [
         ("Devuelve el DataFrame sin cambios, sin error.", "withColumnRenamed ignora columnas que no existen."),
         ("Lanza AnalysisException.", "No se lanza error en este caso."),
         ("Crea una columna nueva llamada nuevo con nulos.", "No crea columnas."),
         ("Renombra la primera columna.", "No hay renombrado por posición."),
     ], "correcta": 0},

    {"tema": "Eliminar columnas",
     "pregunta": "¿Qué devuelve <i>df.drop(\"a\", \"no_existe\")</i> si df tiene las columnas a, b, c?",
     "opciones": [
         ("Un DataFrame con las columnas b y c.", "drop elimina las existentes e ignora las que no existen."),
         ("Un error porque no_existe no existe.", "drop no falla con nombres inexistentes."),
         ("Un DataFrame con a, b y c.", "a sí se elimina."),
         ("Un DataFrame vacío.", "Solo elimina columnas, no filas."),
     ], "correcta": 0},

    {"tema": "withColumn: reemplazo",
     "pregunta": "df tiene una columna cantidad de tipo int. ¿Qué hace <i>df.withColumn(\"cantidad\", F.col(\"cantidad\") * 2)</i>?",
     "opciones": [
         ("Reemplaza la columna cantidad por su doble, en la misma posición.", "withColumn con un nombre existente reemplaza la columna."),
         ("Agrega una segunda columna llamada cantidad.", "No se duplican nombres con withColumn."),
         ("Lanza un error por nombre duplicado.", "No hay error."),
         ("Modifica el DataFrame original df.", "Los DataFrames son inmutables: devuelve uno nuevo."),
     ], "correcta": 0},

    {"tema": "Constantes",
     "pregunta": "¿Cómo se agrega una columna moneda con el valor fijo \"USD\" en todas las filas?",
     "opciones": [
         ("df.withColumn(\"moneda\", F.lit(\"USD\"))", "lit crea una columna literal (constante)."),
         ("df.withColumn(\"moneda\", \"USD\")", "withColumn exige una Column; un string suelto lanza error de tipo."),
         ("df.withColumn(\"moneda\", F.col(\"USD\"))", "Buscaría una columna llamada USD."),
         ("df[\"moneda\"] = \"USD\"", "Los DataFrames de Spark no admiten asignación como pandas."),
     ], "correcta": 0},

    {"tema": "select y alias",
     "pregunta": "¿Cuál es el nombre de la columna resultante de <i>df.select(F.col(\"cantidad\") * 2)</i>?",
     "opciones": [
         ("(cantidad * 2)", "Sin alias, Spark usa la expresión como nombre."),
         ("cantidad", "El nombre cambia porque es una expresión nueva."),
         ("col_0", "Spark no usa nombres posicionales así."),
         ("doble", "Solo con .alias(\"doble\")."),
     ], "correcta": 0},

    {"tema": "selectExpr",
     "pregunta": "¿Qué expresión es equivalente a <i>df.selectExpr(\"cantidad * precio AS bruto\")</i>?",
     "opciones": [
         ("df.select((F.col(\"cantidad\") * F.col(\"precio\")).alias(\"bruto\"))", "Misma expresión con la API de columnas."),
         ("df.select(\"cantidad * precio AS bruto\")", "select con un string busca una columna con ese nombre literal."),
         ("df.withColumnRenamed(\"cantidad\", \"bruto\")", "Solo renombra, no multiplica."),
         ("df.agg(F.sum(\"cantidad\") * F.sum(\"precio\"))", "Agrega, no calcula por fila."),
     ], "correcta": 0},

    {"tema": "cast en ANSI",
     "pregunta": "En Spark 4 con la configuración por defecto, ¿qué ocurre con <i>F.col(\"v\").cast(\"int\")</i> si v contiene \"abc\"?",
     "opciones": [
         ("La consulta falla con CAST_INVALID_INPUT al ejecutarse.", "El modo ANSI está activo por defecto en Spark 4."),
         ("Devuelve null para esa fila.", "Ese era el comportamiento sin ANSI; ahora se usa try_cast para eso."),
         ("Devuelve 0.", "Spark no convierte texto inválido en 0."),
         ("Falla al definir la transformación, antes de cualquier acción.", "El error es de datos: aparece al ejecutar."),
     ], "correcta": 0},

    {"tema": "try_cast",
     "pregunta": "¿Qué devuelve <i>try_cast('3.5' AS INT)</i>?",
     "opciones": [
         ("null", "\"3.5\" no es un entero válido; try_cast devuelve null en vez de fallar."),
         ("3", "Truncaría un DOUBLE, pero el texto \"3.5\" no es un INT válido."),
         ("4", "No redondea."),
         ("Un error", "try_cast nunca falla por valores inválidos."),
     ], "correcta": 0},

    {"tema": "filter = where",
     "pregunta": "¿Qué afirmación sobre filter y where es correcta?",
     "opciones": [
         ("Son sinónimos: hacen exactamente lo mismo.", "where es un alias de filter."),
         ("where solo acepta texto SQL.", "Ambos aceptan expresiones de columna y texto SQL."),
         ("filter es una acción y where una transformación.", "Ambos son transformaciones."),
         ("where se ejecuta antes que filter.", "No hay diferencia de ejecución."),
     ], "correcta": 0},

    {"tema": "Operadores lógicos",
     "pregunta": "¿Cuál es la forma correcta de filtrar ventas web con cantidad mayor que 2?",
     "opciones": [
         ("df.filter((F.col(\"canal\") == \"web\") & (F.col(\"cantidad\") > 2))", "& con cada condición entre paréntesis."),
         ("df.filter(F.col(\"canal\") == \"web\" and F.col(\"cantidad\") > 2)", "and de Python no funciona con columnas de Spark."),
         ("df.filter(F.col(\"canal\") == \"web\" & F.col(\"cantidad\") > 2)", "Sin paréntesis, & se evalúa antes que == y >: error."),
         ("df.filter(\"canal\" == \"web\", \"cantidad\" > 2)", "Compara strings de Python, no columnas."),
     ], "correcta": 0},

    {"tema": "Nulos en filtros",
     "pregunta": "¿Cuántas filas devuelve <i>clientes.filter(F.col(\"email\") == None)</i> si hay 22 emails nulos?",
     "fijar_orden": True,
     "opciones": [
         ("0", "Comparar con null da null, que filter trata como falso. Se debe usar isNull()."),
         ("22", "Eso daría isNull()."),
         ("478", "Esos son los no nulos."),
         ("Error", "La expresión es válida, aunque inútil."),
     ], "correcta": 0},

    {"tema": "between",
     "pregunta": "¿Qué filas conserva <i>F.col(\"cantidad\").between(2, 4)</i>?",
     "opciones": [
         ("Las de cantidad 2, 3 y 4.", "between incluye ambos extremos."),
         ("Las de cantidad 3.", "Los extremos también se incluyen."),
         ("Las de cantidad 2 y 3.", "El extremo superior también se incluye."),
         ("Las de cantidad 3 y 4.", "El extremo inferior también se incluye."),
     ], "correcta": 0},

    {"tema": "isin",
     "pregunta": "¿Qué hace <i>~F.col(\"canal\").isin(\"web\", \"app\")</i>?",
     "opciones": [
         ("Selecciona las filas cuyo canal no es web ni app (y no es null).", "~ niega la condición; con canal nulo el resultado es null y la fila se descarta."),
         ("Selecciona web y app.", "Sin ~ sería así."),
         ("Lanza error porque ~ no se puede usar con isin.", "~ funciona con cualquier columna booleana."),
         ("Convierte el canal en booleano.", "Es un filtro, no una conversión."),
     ], "correcta": 0},

    {"tema": "Orden y nulos",
     "pregunta": "Al ordenar con <i>df.orderBy(F.desc(\"edad\"))</i>, ¿dónde quedan las filas con edad nula?",
     "opciones": [
         ("Al final.", "En orden descendente los nulos van al final por defecto."),
         ("Al principio.", "Eso ocurre en orden ascendente."),
         ("Se eliminan.", "orderBy nunca elimina filas."),
         ("En una posición aleatoria.", "La posición está definida."),
     ], "correcta": 0},

    {"tema": "Orden: sinónimos",
     "pregunta": "¿Qué método es equivalente a <i>orderBy</i>?",
     "opciones": [
         ("sort", "sort y orderBy son sinónimos."),
         ("sortWithinPartitions", "Solo ordena dentro de cada partición, sin shuffle."),
         ("groupBy", "groupBy agrupa, no ordena."),
         ("rank", "rank es una función de ventana."),
     ], "correcta": 0},

    {"tema": "Duplicados",
     "pregunta": "¿Qué diferencia hay entre <i>distinct()</i> y <i>dropDuplicates([\"pais\"])</i>?",
     "opciones": [
         ("distinct compara todas las columnas; dropDuplicates([\"pais\"]) conserva una fila cualquiera por país.",
          "Con subset, solo se comparan esas columnas."),
         ("Son idénticos.", "Solo dropDuplicates() sin argumentos es idéntico a distinct()."),
         ("distinct elimina nulos.", "distinct no elimina nulos."),
         ("dropDuplicates ordena el resultado.", "No garantiza orden."),
     ], "correcta": 0},

    {"tema": "dropna",
     "pregunta": "¿Qué hace <i>df.dropna(how=\"all\")</i>?",
     "opciones": [
         ("Elimina solo las filas en las que todas las columnas son nulas.", "how=\"all\" exige que todo sea null."),
         ("Elimina las filas con algún nulo.", "Eso es how=\"any\", el valor por defecto."),
         ("Elimina todas las columnas con nulos.", "dropna elimina filas, no columnas."),
         ("Reemplaza los nulos por 0.", "Eso sería fillna(0)."),
     ], "correcta": 0},

    {"tema": "dropna thresh",
     "pregunta": "Un DataFrame tiene 5 columnas. ¿Qué filas conserva <i>dropna(thresh=4)</i>?",
     "opciones": [
         ("Las que tienen al menos 4 valores no nulos.", "thresh es el mínimo de valores no nulos."),
         ("Las que tienen como máximo 4 nulos.", "thresh cuenta valores no nulos, no nulos."),
         ("Las primeras 4 filas.", "No limita filas por posición."),
         ("Las que tienen exactamente 4 nulos.", "No es una igualdad."),
     ], "correcta": 0},

    {"tema": "fillna y tipos",
     "pregunta": "df tiene columnas edad (int) y email (string) con nulos. ¿Qué hace <i>df.fillna(0)</i>?",
     "opciones": [
         ("Rellena con 0 los nulos de edad; los de email quedan nulos.", "fillna con un número solo afecta columnas numéricas."),
         ("Rellena ambas columnas, con 0 y \"0\".", "No convierte el valor al tipo texto."),
         ("Lanza un error de tipo por la columna email.", "Simplemente la ignora."),
         ("Elimina las filas con nulos.", "Eso sería dropna."),
     ], "correcta": 0},

    {"tema": "coalesce (función)",
     "pregunta": "¿Qué devuelve <i>F.coalesce(F.col(\"email\"), F.lit(\"sin_email\"))</i>?",
     "opciones": [
         ("El email si no es nulo; si es nulo, \"sin_email\".", "coalesce devuelve el primer valor no nulo."),
         ("Reduce el número de particiones.", "Eso es el método DataFrame.coalesce(n), no la función F.coalesce."),
         ("Concatena ambos valores.", "Eso sería concat."),
         ("Siempre \"sin_email\".", "Solo cuando email es nulo."),
     ], "correcta": 0},

    {"tema": "Igualdad con nulos",
     "pregunta": "¿Cuál es el resultado de <i>SELECT NULL &lt;=&gt; NULL</i>?",
     "opciones": [
         ("true", "<=> (eqNullSafe) trata dos nulos como iguales."),
         ("null", "Ese es el resultado de NULL = NULL."),
         ("false", "<=> devuelve false solo si un lado es null y el otro no, o si son distintos."),
         ("Error", "Es una expresión válida."),
     ], "correcta": 0},

    {"tema": "Estadísticas",
     "pregunta": "¿Qué devuelve <i>df.approxQuantile(\"precio\", [0.5], 0.0)</i>?",
     "opciones": [
         ("Una lista de Python con la mediana exacta de precio.", "Con error relativo 0.0 el cálculo es exacto; devuelve una lista."),
         ("Un DataFrame con la mediana.", "approxQuantile devuelve una lista de Python, no un DataFrame."),
         ("El percentil 50 % redondeado a entero.", "No redondea."),
         ("Un error, porque 0.0 no es un error válido.", "0.0 es válido y significa exacto."),
     ], "correcta": 0},

    {"tema": "Estadísticas: sample",
     "pregunta": "¿Qué se puede afirmar de <i>df.sample(fraction=0.1, seed=42)</i>?",
     "opciones": [
         ("Devuelve aproximadamente el 10 % de las filas; con la misma semilla y datos el resultado es reproducible.",
          "sample es probabilístico: el tamaño no es exacto."),
         ("Devuelve exactamente el 10 % de las filas.", "La fracción es una probabilidad por fila, no un tamaño exacto."),
         ("Es una acción.", "Es una transformación."),
         ("Devuelve las primeras filas del DataFrame.", "Eso sería limit."),
     ], "correcta": 0},
]

PREGUNTAS = balancear(PREGUNTAS, semilla=5)

if __name__ == "__main__":
    construir_evaluacion(
        PREGUNTAS, DESTINO,
        titulo="Bloque 5", subtitulo="Transformaciones básicas de DataFrames",
        encabezado="Bloque 5",
        nota_origen="Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen "
                    "(agosto 2026) y el estilo de los simuladores públicos. En el examen real las preguntas "
                    "están en inglés; por eso conservamos los términos técnicos en inglés.")
