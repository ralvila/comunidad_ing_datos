"""Construye la guía teórica en PDF del Bloque 16 (depuración y resolución de problemas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_16 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_depuracion" / "B16_guia_teorica.pdf"
DOCS = "https://spark.apache.org/docs/latest/"
PYAPI = "https://spark.apache.org/docs/latest/api/python/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 16<br/>Depuración y resolución<br/>de problemas", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B16_teoria_depuracion</b>. Aprenderás a leer errores, reconocer los más "
            "frecuentes y aislar la causa de un problema" + L("Debugging PySpark", PYAPI + "development/debugging.html") + "."))

el.append(P("1. Anatomía de un error", "h1"))
el.append(figura(fig["anatomia"], "Figura 1. Las tres partes de un error de PySpark.", 15))
el += tabla(["SQLSTATE", "Familia", "Ejemplos"], [
    ["42xxx", "Sintaxis o análisis", "UNRESOLVED_COLUMN, TABLE_OR_VIEW_NOT_FOUND"],
    ["22xxx", "Datos", "DIVIDE_BY_ZERO, CAST_INVALID_INPUT, ARITHMETIC_OVERFLOW"],
    ["0Axxx", "No soportado", "Operación no permitida en el entorno"],
    ["XXxxx", "Error interno", "Fallo de Spark"],
], anchos=[1.2, 1.8, 3.0])
el.append(codigo('''
from pyspark.errors import PySparkException
try:
    df.select("monto").collect()
except PySparkException as e:
    e.getErrorClass()        # 'UNRESOLVED_COLUMN.WITH_SUGGESTION'
    e.getCondition()         # lo mismo, nombre nuevo en Spark 4
    e.getSqlState()          # '42703'
    e.getMessageParameters() # {'objectName': '`monto`', 'proposal': ...}
'''))
el.append(caja("examen", "Los errores de análisis aparecen al definir la transformación; los de datos, al ejecutar "
                         "una acción" + L("Error conditions", DOCS + "sql-error-conditions.html") + "."))

el.append(SALTO())
el.append(P("2. Errores frecuentes", "h1"))
el += tabla(["Clase", "Causa", "Solución"], [
    ["UNRESOLVED_COLUMN", "Columna inexistente", "printSchema; sugerencia Did you mean"],
    ["AMBIGUOUS_REFERENCE", "Columna repetida tras un join", "Alias o seleccionar antes"],
    ["PATH_NOT_FOUND", "Ruta inexistente", "Revisar la ruta"],
    ["NUM_COLUMNS_MISMATCH", "union con columnas distintas", "unionByName(allowMissingColumns=True)"],
    ["DIVIDE_BY_ZERO", "División por cero (ANSI)", "try_divide"],
    ["CAST_INVALID_INPUT", "Conversión inválida (ANSI)", "try_cast, try_to_timestamp"],
    ["PythonException", "Fallo dentro de una UDF", "Leer el traceback de Python interno"],
], anchos=[2.0, 2.0, 2.0])

el.append(SALTO())
el.append(P("3. Modo ANSI y try_*", "h1"))
el += tabla(["Operación", "Spark 3 (sin ANSI)", "Spark 4 (ANSI)"], [
    ["1 / 0", "null", "DIVIDE_BY_ZERO"],
    ["cast('abc' as int)", "null", "CAST_INVALID_INPUT"],
    ["2147483647 + 1 (int)", "-2147483648", "ARITHMETIC_OVERFLOW"],
], anchos=[2.2, 1.9, 1.9])
el.append(P("Funciones tolerantes: try_cast, try_divide, try_add, try_subtract, try_multiply, try_to_timestamp, "
            "try_to_number, try_element_at, try_sum, try_avg" + L("ANSI compliance", DOCS + "sql-ref-ansi-compliance.html") + "."))
el.append(caja("mal", "Desactivar ANSI para que \"no falle\": los datos inválidos se convierten en null sin aviso."))

el.append(SALTO())
el.append(P("4. Memoria y serialización", "h1"))
el += tabla(["Síntoma", "Causa probable", "Remedio"], [
    ["OOM en el driver / maxResultSize", "collect, toPandas, broadcast grande", "Agregar, limit, escribir a tabla"],
    ["OOM o ejecutores perdidos", "Particiones enormes, sesgo", "Más particiones, corregir sesgo, memoryOverhead"],
    ["PicklingError / Task not serializable", "UDF que captura conexiones o la SparkSession", "Crear el objeto dentro de la función"],
], anchos=[2.0, 2.1, 1.9])
el.append(P("spark.driver.maxResultSize limita a 1 GB por defecto lo que se puede traer al driver" +
            L("Configuration", DOCS + "configuration.html#application-properties") + "."))

el.append(SALTO())
el.append(P("5. Herramientas y técnicas", "h1"))
el += tabla(["Pestaña de la Spark UI", "Para qué"], [
    ["Jobs / Stages", "Fallos, reintentos, duración por tarea (sesgo), spill, GC"],
    ["SQL / DataFrame", "Plan ejecutado con métricas por operador"],
    ["Storage / Executors", "Caché, memoria, logs stdout/stderr"],
    ["Environment", "Configuración efectiva"],
], anchos=[2.2, 3.8])
el.append(figura(fig["biseccion"], "Figura 2. Dividir el pipeline para encontrar el primer paso que falla.", 15))
el += lista([
    "Reproduce en pequeño: limit o sample con semilla.",
    "Comprueba supuestos: conteos antes y después de un join, nulos en las claves.",
    "Usa logging (niveles, marcas de tiempo) en lugar de print; un print en una UDF va al stderr del ejecutor" +
    L("Web UI", DOCS + "web-ui.html") + ".",
    "Pruebas: assertDataFrameEqual y assertSchemaEqual (pyspark.testing, Spark 3.5+)" +
    L("Testing PySpark", PYAPI + "getting_started/testing_pyspark.html") + ".",
])

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Clase de error", "Error class / condition", "Identificador estable de un tipo de error"],
    ["Traza de pila", "Stack trace / traceback", "Cadena de llamadas hasta el error"],
    ["Modo ANSI", "ANSI mode", "Errores ante datos inválidos en lugar de null"],
    ["Falta de memoria", "Out of memory (OOM)", "Un proceso agota su memoria"],
    ["Registro", "Logging", "Mensajes con nivel y marca de tiempo"],
    ["Prueba unitaria", "Unit test", "Comprobación automática de una función"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Error Conditions</i>. <link href='" + DOCS + "sql-error-conditions.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Debugging PySpark</i>. <link href='" + PYAPI + "development/debugging.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Testing PySpark</i>. <link href='" + PYAPI + "getting_started/testing_pyspark.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Web UI</i>. <link href='" + DOCS + "web-ui.html' color='#257de0'>spark.apache.org</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 18.",
])

construir(DESTINO, el, "Bloque 16 - Depuración", "Bloque 16 · Depuración y resolución de problemas")
