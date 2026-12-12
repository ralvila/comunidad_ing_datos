"""Construye la guía teórica en PDF del Bloque 21 (buenas prácticas de desarrollo)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_21 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_buenas_practicas" / "B21_guia_teorica.pdf"
PYAPI = "https://spark.apache.org/docs/latest/api/python/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 21<br/>Buenas prácticas<br/>de desarrollo", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B21_teoria_buenas_practicas</b>. Reúne las prácticas que distinguen un código "
            "PySpark profesional: limpio, modular, registrado, probado y documentado" +
            L("PySpark style guide", "https://github.com/palantir/pyspark-style-guide") + "."))

el.append(P("1. Código limpio", "h1"))
el += tabla(["Regla", "Ejemplo"], [
    ["Alias para functions", "from pyspark.sql import functions as F (nunca import *)"],
    ["Nombres que explican", "ventas_web_grandes en lugar de df2"],
    ["Constantes", "IMPORTE_MINIMO = 500"],
    ["Estilo encadenado", "(df.filter(...)  .withColumn(...)  .groupBy(...))"],
    ["Columnas explícitas", "select(\"id_venta\", \"canal\") en lugar de select(\"*\")"],
], anchos=[2.0, 4.0])
el.append(codigo('''
IMPORTE_MINIMO = 500
importe = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))
resultado = (
    ventas
    .filter(F.col("canal") == "web")
    .withColumn("importe", importe)
    .filter(F.col("importe") > IMPORTE_MINIMO)
    .groupBy(F.substring("fecha_hora", 1, 7).alias("mes"))
    .agg(F.round(F.sum("importe"), 2).alias("importe_total"))
)
'''))
el.append(caja("mal", "from pyspark.sql.functions import * sustituye sum, max, min, round... de Python por los de "
                      "Spark: errores difíciles de ver."))

el.append(SALTO())
el.append(P("2. Organización y modularidad", "h1"))
el.append(figura(fig["capas"], "Figura 1. Lectura, transformación y escritura separadas; configuración y pruebas aparte.", 15))
el.append(figura(fig["transform"], "Figura 2. Funciones DataFrame → DataFrame encadenadas con transform.", 15))
el += lista([
    "Funciones puras: no leen ni escriben, no usan variables globales; fáciles de probar.",
    "Fábricas de transformaciones: solo_canal(\"web\") devuelve una función configurada.",
    "DataFrame.transform(f, *args) encadena pasos propios" +
    L("DataFrame.transform", PYAPI + "reference/pyspark.sql/api/pyspark.sql.DataFrame.transform.html") + ".",
    "withColumns({...}) en lugar de un bucle de withColumn.",
])

el.append(SALTO())
el.append(P("3. Logging", "h1"))
el.append(codigo('''
import logging
log = logging.getLogger("ventas.job_diario")
log.setLevel(logging.INFO)
log.info("Inicio | canal=%s", canal)           # formato perezoso
if log.isEnabledFor(logging.DEBUG):
    log.debug("Filas: %d", df.count())        # el count solo se ejecuta en DEBUG
'''))
el.append(caja("nota", "Cada count() dentro de un mensaje lanza un job completo. Registra conteos solo en puntos "
                       "clave" + L("Logging HOWTO", "https://docs.python.org/3/howto/logging.html") + "."))

el.append(SALTO())
el.append(P("4. Pruebas y documentación", "h1"))
el.append(codigo('''
from pyspark.testing import assertDataFrameEqual

ESQUEMA = "cantidad int, precio_unitario double, descuento double"

def test_con_importe(spark):
    entrada = spark.createDataFrame([(2, 10.0, 0.5)], ESQUEMA)
    esperado = spark.createDataFrame([(2, 10.0, 0.5, 10.0)], ESQUEMA + ", importe double")
    assertDataFrameEqual(con_importe(entrada), esperado)
'''))
el += lista([
    "Datos pequeños creados a mano y casos límite: nulos, vacíos, duplicados, claves repetidas en joins" +
    L("Testing PySpark", PYAPI + "getting_started/testing_pyspark.html") + ".",
    "Un fixture de pytest crea la SparkSession una vez.",
    "Docstrings (qué hace, parámetros, columnas que espera y añade), anotaciones de tipo, comentarios del porqué, README.",
])

el.append(SALTO())
el.append(P("5. Convenciones y antipatrones", "h1"))
el += tabla(["Ámbito", "Convención"], [
    ["Python", "PEP 8; ruff o black automáticos"],
    ["Columnas y tablas", "snake_case sin tildes; capas bronce / plata / oro"],
    ["Funciones y constantes", "verbo_objeto(); MAYUSCULAS"],
    ["Git", "Ramas, commits pequeños, pull requests con revisión"],
    ["Configuración y secretos", "Fuera del código; dbutils.secrets"],
], anchos=[2.0, 4.0])
el += tabla(["Antipatrón", "Alternativa"], [
    ["for fila in df.collect()", "Transformaciones de DataFrame"],
    ["Bucle de withColumn", "withColumns o un select"],
    ["UDF para algo que existe en F", "Función integrada"],
    ["count() en cada paso", "Contar solo en puntos clave"],
    ["except: pass", "Excepciones concretas + log"],
    ["toPandas() de tablas grandes", "Agregar antes o escribir a tabla"],
], anchos=[2.6, 3.4])

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Código limpio", "Clean code", "Código fácil de leer y cambiar"],
    ["Función pura", "Pure function", "Mismo resultado para la misma entrada, sin efectos secundarios"],
    ["Prueba unitaria", "Unit test", "Comprueba una pieza aislada"],
    ["Registro", "Logging", "Mensajes con nivel y marca de tiempo"],
    ["Revisión de código", "Code review", "Otra persona revisa el cambio antes de integrarlo"],
    ["Linter", "Linter", "Herramienta que detecta errores de estilo y bugs"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Palantir. <i>PySpark Style Guide</i>. <link href='https://github.com/palantir/pyspark-style-guide' color='#257de0'>github.com</link>",
    "Databricks. <i>Software engineering best practices for notebooks</i>. <link href='https://docs.databricks.com/aws/en/notebooks/best-practices' color='#257de0'>docs.databricks.com</link>",
    "Apache Spark. <i>Testing PySpark</i>. <link href='" + PYAPI + "getting_started/testing_pyspark.html' color='#257de0'>spark.apache.org</link>",
    "Python. <i>PEP 8</i>. <link href='https://peps.python.org/pep-0008/' color='#257de0'>peps.python.org</link>",
    "Martin, R. C. (2008). <i>Clean Code</i>. Prentice Hall.",
])

construir(DESTINO, el, "Bloque 21 - Buenas prácticas", "Bloque 21 · Buenas prácticas de desarrollo")
