"""Construye la guía teórica en PDF del Bloque 8 (UDF: Python, Pandas y Unity Catalog)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_08 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(8) / "B08_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 8<br/>UDF: Python, Pandas y Unity Catalog", "Cuándo escribir una UDF y cómo hacerla eficiente",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B08_teoria_udf</b>, que compara funciones nativas, UDF de Python, Arrow, Pandas "
            "UDF y funciones de Unity Catalog sobre 200.000 transacciones. Cubre el objetivo 1.3 de la guía."))

el.append(P("1. Por qué una UDF de Python es lenta", "h1"))
el.append(figura(fig["viaje"], "Figura 1. El viaje de los datos entre la JVM y Python.", 16))
el.append(figura(fig["escalera"], "Figura 2. Orden de preferencia.", 15))
el.append(P("Referencia: UDF en Databricks" + L("UDFs", DBX + "udf/") + "."))

el.append(SALTO())
el.append(P("2. UDF de Python, Arrow y Pandas UDF", "h1"))
el.append(codigo('''
@udf("double", useArrow=True)          # escalar, serialización por lotes
def iva(m): return round(m * 1.19, 2)

@pandas_udf("double")                  # Series -> Series
def iva_v(m: pd.Series) -> pd.Series: return (m * 1.19).round(2)

@pandas_udf("double")                  # Iterator: carga cara una vez por partición
def puntuar(lotes: Iterator[pd.Series]) -> Iterator[pd.Series]:
    modelo = cargar_modelo()
    for s in lotes: yield pd.Series(modelo.predict(s))

@pandas_udf("double")                  # Series -> escalar (agregación)
def iqr(x: pd.Series) -> float: return x.quantile(.75) - x.quantile(.25)
'''))
el += lista([
    "Una Pandas UDF de agregación no se mezcla con agregados nativos en el mismo agg()" +
    L("Pandas UDF", DBX + "udf/pandas") + ".",
    "spark.udf.register('nombre', f) la hace visible en SQL, solo en la sesión.",
])

el.append(P("3. applyInPandas y mapInPandas", "h1"))
el += tabla(["API", "Unidad", "Uso"], [
    ["groupBy(...).applyInPandas(f, esquema)", "Un DataFrame por grupo", "Lógica por cliente o dispositivo"],
    ["mapInPandas(f, esquema)", "Iterador por partición", "Filtrar, expandir, inferencia"],
], anchos=[2.6, 1.7, 1.7])
el.append(caja("alerta", "Con applyInPandas cada grupo debe caber en la memoria de un ejecutor: los grupos desbalanceados "
                         "provocan errores de memoria" + L("Pandas function APIs", DBX + "pandas/pandas-function-apis") + "."))

el.append(SALTO())
el.append(P("4. Funciones en Unity Catalog", "h1"))
el.append(codigo('''
CREATE OR REPLACE FUNCTION main.fin.a_usd(monto DOUBLE, moneda STRING)
  RETURNS DOUBLE COMMENT 'Convierte a USD'
  RETURN monto * CASE moneda WHEN 'COP' THEN 0.00025 ELSE 1 END;

CREATE FUNCTION main.fin.top(m STRING, n INT)
  RETURNS TABLE (id_cliente INT, total DOUBLE) RETURN SELECT ...;

CREATE FUNCTION main.fin.norm(s STRING) RETURNS STRING
  LANGUAGE PYTHON AS $$ return s.lower() $$;

GRANT EXECUTE ON FUNCTION main.fin.a_usd TO `analistas`;
'''))
el += lista([
    "Las funciones SQL se expanden en línea: tan rápidas como la expresión" +
    L("CREATE FUNCTION", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-sql-function") + ".",
    "Para usarlas hacen falta USE CATALOG, USE SCHEMA y EXECUTE.",
    "Son la base de filtros de filas y máscaras de columnas (Bloque 22).",
])
el.append(caja("examen", "UDF de Python = caja negra (sin pushdown ni Photon). Pandas UDF = lotes de pd.Series. "
                         "applyInPandas = grupo; mapInPandas = partición. UDF SQL de UC = reutilizable con EXECUTE."))

el.append(P("5. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Nativas primero · Arrow o Pandas cuando haga falta Python · iterador para recursos caros · "
                       "funciones compartidas en Unity Catalog con COMMENT."))
el.append(caja("mal", "UDF para lo que hace una función nativa · applyInPandas con grupos gigantes · collect() + bucle · "
                      "lógica compartida solo en spark.udf.register."))
el += seccion_casos_pdf(8, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Función definida por el usuario", "User-defined function (UDF)", "Código propio llamado desde Spark"],
    ["Vectorizada", "Vectorized", "Procesa lotes en lugar de valores sueltos"],
    ["Serialización", "Serialization", "Convertir datos para enviarlos entre procesos"],
    ["Función de tabla", "Table function (UDTF)", "Función que devuelve filas"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>User-defined functions</i>. " + LK("docs.databricks.com", DBX + "udf/"),
    "Databricks. <i>pandas user-defined functions</i>. " + LK("docs.databricks.com", DBX + "udf/pandas"),
    "Databricks. <i>CREATE FUNCTION (SQL and Python)</i>. " +
    LK("docs.databricks.com", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-sql-function"),
    "Apache Spark. <i>Arrow in PySpark</i>. " +
    LK("spark.apache.org", "https://spark.apache.org/docs/latest/api/python/user_guide/sql/arrow_pandas.html"),
])

construir(DESTINO, el, "Bloque 8 - UDF", "Bloque 8 · UDF: Python, Pandas y Unity Catalog")
