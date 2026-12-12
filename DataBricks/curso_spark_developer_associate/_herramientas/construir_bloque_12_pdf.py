"""Construye la guía teórica en PDF del Bloque 12 (UDF, Pandas UDF y Arrow)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_12 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_udf_pandas_udf" / "B12_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
DOCS = "https://spark.apache.org/docs/latest/"
ARROW = DOCS + "api/python/user_guide/sql/arrow_pandas.html"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 12<br/>UDF, Pandas UDF y Arrow", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B12_teoria_udf_pandas_udf</b>. Una UDF es una función tuya que Spark aplica a "
            "cada fila" + L("Scalar UDFs", DOCS + "sql-ref-functions-udf-scalar.html") + ". Es una herramienta "
            "poderosa, pero tiene un coste: conviene saber cuándo usarla y cuál elegir."))

el.append(P("1. ¿Cuánto cuesta una UDF?", "h1"))
el.append(figura(fig["viaje"], "Figura 1. Una UDF de Python envía las filas una a una; una Pandas UDF envía lotes "
                               "columnares con Apache Arrow.", 15))
el += lista([
    "<b>Serialización:</b> los datos salen de la JVM hacia un proceso de Python y vuelven.",
    "<b>Caja negra:</b> Catalyst no puede optimizar ni empujar filtros a través de la UDF.",
    "<b>Sin Photon:</b> en Databricks, la parte que corre en Python no se acelera.",
])
el.append(figura(fig["preferencia"], "Figura 2. Orden de preferencia: usa la opción más a la izquierda posible.", 14))

el.append(SALTO())
el.append(P("2. UDF de Python", "h1"))
el.append(codigo('''
from pyspark.sql import functions as F, types as T

@F.udf(returnType=T.StringType())
def tramo(edad):
    if edad is None:          # controla los nulos
        return None
    return "joven" if edad < 30 else "adulto"

clientes.select(tramo("edad"))
spark.udf.register("tramo", tramo)          # para usarla en SQL
'''))
el += tabla(["Situación", "Resultado"], [
    ["F.udf(f) sin tipo de retorno", "La columna es StringType"],
    ["Tipo declarado ≠ tipo devuelto", "null, sin error"],
    ["La función no controla None", "PythonException al ejecutar la acción"],
    ["useArrow=True (Spark 3.5+)", "Misma UDF, datos en lotes con Arrow"],
], anchos=[3.0, 3.0])
el.append(caja("examen", "Una UDF con un tipo de retorno equivocado no falla: devuelve null. Y F.udf sin tipo devuelve "
                         "texto" + L("functions.udf", API + "functions.udf.html") + "."))

el.append(SALTO())
el.append(P("3. Funciones SQL", "h1"))
el.append(codigo('''
CREATE OR REPLACE TEMPORARY FUNCTION neto(c INT, p DOUBLE, d DOUBLE)
RETURNS DOUBLE
RETURN c * p * (1 - d)
'''))
el.append(P("Catalyst sustituye la llamada por la expresión: no hay Python ni serialización. En Databricks, sin "
            "TEMPORARY y con nombre de tres niveles, la función se guarda en Unity Catalog" +
            L("CREATE FUNCTION", "https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-sql-function") + "."))

el.append(SALTO())
el.append(P("4. Apache Arrow", "h1"))
el.append(P("Formato columnar en memoria compartido por la JVM y Python" + L("Arrow in PySpark", ARROW) +
            ". Acelera toPandas(), createDataFrame(pandas_df) y las Pandas UDF."))
el += tabla(["Configuración", "Para qué sirve"], [
    ["spark.sql.execution.arrow.pyspark.enabled", "Arrow en toPandas / createDataFrame"],
    ["spark.sql.execution.arrow.pyspark.fallback.enabled", "Volver al método lento si un tipo no se soporta"],
    ["spark.sql.execution.arrow.maxRecordsPerBatch", "Filas por lote (10 000 por defecto)"],
    ["spark.sql.execution.pythonUDF.arrow.enabled", "Arrow en todas las UDF de Python"],
], anchos=[3.6, 2.4])
el.append(caja("alerta", "toPandas() trae todos los datos al driver, con Arrow o sin él. Agrega o filtra antes."))

el.append(SALTO())
el.append(P("5. Pandas UDF", "h1"))
el.append(codigo('''
import pandas as pd
from typing import Iterator

@F.pandas_udf("double")                       # Series -> Series
def neto(c: pd.Series, p: pd.Series, d: pd.Series) -> pd.Series:
    return c * p * (1 - d)

@F.pandas_udf("string")                       # Iterator -> Iterator
def corto(lotes: Iterator[pd.Series]) -> Iterator[pd.Series]:
    recurso = cargar_algo_caro()              # una vez por partición
    for s in lotes:
        yield s.str[:3]

@F.pandas_udf("double")                       # Series -> escalar (agregación)
def mediana(v: pd.Series) -> float:
    return float(v.median())
'''))
el.append(P("El tipo de Pandas UDF se deduce de las anotaciones de tipo" + L("pandas_udf", API + "functions.pandas_udf.html") +
            ". La versión escalar debe devolver una Series de la misma longitud que la entrada."))
el.append(caja("alerta", "Una Pandas UDF escalar ve un lote, no la columna completa: s.mean() es la media del lote."))
el.append(caja("examen", "Una Pandas UDF de agregación no se puede mezclar con agregaciones nativas en el mismo agg() "
                         "(INVALID_PANDAS_UDF_PLACEMENT)."))

el.append(SALTO())
el.append(P("6. applyInPandas y mapInPandas", "h1"))
el += tabla(["Método", "Recibe", "Uso"], [
    ["groupBy().applyInPandas(f, schema)", "pd.DataFrame de un grupo", "Lógica por grupo"],
    ["mapInPandas(f, schema)", "Iterador de pd.DataFrame", "Transformar lotes"],
    ["cogroup().applyInPandas(f, schema)", "Dos pd.DataFrame", "Combinar dos grupos"],
], anchos=[2.6, 1.9, 1.5])
el.append(P("Ambos exigen el esquema de salida" + L("Pandas Function APIs", ARROW + "#pandas-function-apis") +
            ". Con applyInPandas, todo el grupo debe caber en la memoria de un ejecutor."))
el.append(P("En el plan físico, las UDF de Python aparecen como BatchEvalPython y las Pandas UDF como "
            "ArrowEvalPython. Un filtro con UDF no llega a PushedFilters del lector de Parquet."))

el.append(SALTO())
el.append(P("7. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Busca primero en pyspark.sql.functions; después una función SQL; después una Pandas UDF."))
el.append(caja("bien", "Declara el tipo de retorno, controla los None y filtra con funciones nativas antes de la UDF."))
el.append(caja("mal", "Usar una UDF para upper, regexp_replace o when, que ya existen."))
el.append(caja("mal", "Capturar en la UDF objetos no serializables (conexiones, la SparkSession)."))
el.append(P("Resumen", "h2"))
el += lista([
    "UDF: serialización + caja negra + sin Photon.",
    "F.udf sin tipo → string; tipo incorrecto → null.",
    "spark.udf.register para SQL; CREATE FUNCTION ... RETURN para funciones SQL.",
    "Arrow: formato columnar para toPandas, createDataFrame(pandas) y Pandas UDF.",
    "Pandas UDF: Series→Series, Iterator, Series→escalar; applyInPandas, mapInPandas.",
])

el.append(PageBreak())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Función definida por el usuario", "UDF", "Tu función aplicada a cada fila"],
    ["UDF vectorizada", "Pandas UDF / vectorized UDF", "Procesa lotes como Series de pandas"],
    ["Formato columnar", "Columnar format", "Datos guardados por columnas (Arrow, Parquet)"],
    ["Serialización", "Serialization", "Convertir objetos en bytes para enviarlos"],
    ["Tipo de retorno", "Return type", "Tipo de Spark del resultado de la UDF"],
    ["Lote", "Batch", "Grupo de filas enviado de una vez a Python"],
    ["Función de tabla", "UDTF", "Función que devuelve varias filas"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Apache Arrow in PySpark</i>. <link href='" + ARROW + "' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Python User-defined Table Functions</i>. <link href='" + DOCS + "api/python/user_guide/sql/python_udtf.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>User-defined functions (UDFs)</i>. <link href='https://docs.databricks.com/aws/en/udf/' color='#257de0'>docs.databricks.com/aws/en/udf</link>",
    "Apache Arrow. <i>Columnar format</i>. <link href='https://arrow.apache.org/docs/format/Columnar.html' color='#257de0'>arrow.apache.org</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 6.",
])

construir(DESTINO, el, "Bloque 12 - UDF, Pandas UDF y Arrow", "Bloque 12 · UDF, Pandas UDF y Arrow")
