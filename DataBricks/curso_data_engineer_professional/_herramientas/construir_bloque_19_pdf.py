"""Construye la guía teórica en PDF del Bloque 19 (pruebas de pipelines de datos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_19 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(19) / "B19_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
PYS = "https://spark.apache.org/docs/latest/api/python/reference/api/"

el = []
el += portada("Bloque 19<br/>Pruebas de pipelines de datos",
              "Código testeable, assertDataFrameEqual, assertSchemaEqual, pytest e integración",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B19_teoria_pruebas</b>, que crea un mini proyecto con transformaciones y pruebas, "
            "lo ejecuta con pytest, introduce un error y comprueba que las pruebas lo detectan. Cubre el objetivo 1.11."))

el.append(P("1. Tipos de prueba", "h1"))
el.append(figura(fig["tipos"], "Figura 1. Pruebas antes de desplegar; expectativas en producción.", 16))
el += tabla(["Tipo", "Qué comprueba", "Datos", "Cuándo"], [
    ["Unitaria", "Una función", "Inventados, pocas filas", "En cada cambio (CI)"],
    ["Integración", "Lectura + transformación + escritura", "Tablas pequeñas en esquema de pruebas", "Antes de desplegar"],
    ["Extremo a extremo", "El job completo", "Realistas", "Antes de producción"],
    ["Expectativas", "La calidad de los datos", "Los de producción", "En cada ejecución"],
], anchos=[1.5, 2.1, 2.2, 1.6])

el.append(P("2. Código testeable", "h1"))
el.append(codigo('''
def limpiar_pedidos(df: DataFrame) -> DataFrame:
    return (df.dropDuplicates(["id_pedido"]).filter(F.col("monto") > 0)
              .withColumn("email", F.lower(F.trim("email"))))

def con_impuesto(tasa):                    # fábrica de transformaciones
    return lambda df: df.withColumn("monto_con_impuesto", F.col("monto") * (1 + tasa))

resultado = crudos.transform(limpiar_pedidos).transform(con_impuesto(0.19))
'''))
el += lista([
    "Lógica en módulos .py; el notebook o la tarea solo orquesta (lee, llama, escribe).",
    "Parámetros como argumentos, no globales ni widgets dentro de la lógica.",
])

el.append(SALTO())
el.append(P("3. Comparar DataFrames y esquemas", "h1"))
el += tabla(["Parámetro de assertDataFrameEqual", "Por defecto", "Uso"], [
    ["checkRowOrder", "False", "True si el orden importa"],
    ["rtol / atol", "1e-5 / 1e-8", "Tolerancia en coma flotante"],
    ["ignoreNullable", "True", "Ignorar nulabilidad"],
    ["ignoreColumnOrder / Name / Type", "False", "Relajar el esquema (Spark 4.0+)"],
], anchos=[2.8, 1.4, 2.8])
el.append(codigo('''
from pyspark.testing import assertDataFrameEqual, assertSchemaEqual
assertDataFrameEqual(actual, esperado)             # DataFrame, lista de Row o pandas
assertSchemaEqual(actual.schema, contrato)         # StructType contra StructType
# Si no coinciden: PySparkAssertionError con las filas distintas
'''))
el.append(P("El esperado puede ser una lista de Row" +
            L("assertDataFrameEqual", PYS + "pyspark.testing.assertDataFrameEqual.html") +
            ". Comparar solo count() no detecta valores mal calculados."))

el.append(P("4. pytest", "h1"))
el.append(figura(fig["flujo"], "Figura 2. El código de salida de pytest decide si se despliega.", 16))
el.append(codigo('''
# tests/conftest.py
@pytest.fixture(scope="session")
def spark():
    # o DatabricksSession.builder.getOrCreate() (Databricks Connect)
    return SparkSession.builder.getOrCreate()

# tests/test_transformaciones.py
@pytest.mark.parametrize("email, esperado",
                         [(" A@X.COM ", "a@x.com"), ("b@x.com", "b@x.com")])
def test_normaliza_email(spark, email, esperado): ...

# En un notebook de Databricks
import pytest, sys
sys.dont_write_bytecode = True
pytest.main([".", "-v", "-p", "no:cacheprovider"])
'''))
el += lista([
    "Archivos test_*.py y funciones test_*; fixture de sesión para no crear Spark en cada prueba" +
    L("Unit testing", DBX + "notebooks/testing") + ".",
    "-k filtra por nombre; código de salida 0 = todo pasó, 1 = alguna prueba falló.",
])

el.append(SALTO())
el.append(P("5. Integración y depuración", "h1"))
el += lista([
    "Integración: datos en un esquema o catálogo de pruebas → ejecutar la tarea o pipeline → assertSchemaEqual y "
    "assertDataFrameEqual sobre la tabla → limpiar. En CI/CD con bundles (Bloque 21).",
    "Depuración: depurador interactivo de notebooks (puntos de interrupción, paso a paso)" +
    L("Debugger", DBX + "notebooks/debugger") + ", explorador de variables, display() sobre muestras, explain().",
    "Desde el IDE: Databricks Connect y el depurador de VS Code o PyCharm.",
])
el.append(caja("examen", "assertDataFrameEqual sin orden y con tolerancia · assertSchemaEqual con StructType · "
                         "DataFrame.transform · fixture scope='session' · parametrize · pytest.main en notebooks."))
el.append(caja("bien", "Funciones puras en .py · casos límite (nulos, duplicados, vacíos) · CI antes de desplegar."))
el.append(caja("mal", "Pruebas que leen producción · solo count() · una sesión por prueba · confundir pruebas con "
                      "expectativas."))
el += seccion_casos_pdf(19, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Prueba unitaria", "Unit test", "Prueba de una función aislada"],
    ["Prueba de integración", "Integration test", "Prueba de varias piezas juntas"],
    ["Accesorio", "Fixture", "Recurso que pytest prepara para las pruebas"],
    ["Parametrizar", "Parametrize", "Repetir una prueba con varios casos"],
    ["Contrato de esquema", "Schema contract", "Columnas y tipos que otros consumen"],
], anchos=[1.9, 1.8, 2.7])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Unit testing for notebooks</i>. " + LK("docs.databricks.com", DBX + "notebooks/testing"),
    "Apache Spark. <i>pyspark.testing</i>. " + LK("spark.apache.org", PYS + "pyspark.testing.assertDataFrameEqual.html"),
    "Databricks. <i>Debug notebooks</i>. " + LK("docs.databricks.com", DBX + "notebooks/debugger"),
    "pytest. <i>Fixtures y parametrize</i>. " + LK("docs.pytest.org", "https://docs.pytest.org/"),
])

construir(DESTINO, el, "Bloque 19 - Pruebas de pipelines de datos", "Bloque 19 · Pruebas de pipelines de datos")
