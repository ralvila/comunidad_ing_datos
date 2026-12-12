"""Construye la guía teórica en PDF del Bloque 5 (transformaciones básicas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_05 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_transformaciones_basicas" / "B05_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame."
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 5<br/>Transformaciones básicas", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B05_teoria_transformaciones_basicas</b>. Resume las operaciones del día a día "
            "con DataFrames y las trampas que más aparecen en el examen. Sección: <b>DataFrame/DataSet API "
            "Applications (30 %)</b>."))
el.append(figura(fig["mapa"], "Figura 1. Mapa de las transformaciones básicas.", 16))

el.append(P("1. Seleccionar y renombrar", "h1"))
el += tabla(["Operación", "Ejemplo", "Nota"], [
    ["select", "select(\"a\", F.col(\"b\") * 2)", "Columnas o expresiones" + L("DataFrame.select", API + "select.html")],
    ["selectExpr", "selectExpr(\"a * 2 AS doble\")", "Expresiones SQL en texto"],
    ["alias", "(F.col(\"a\") * 2).alias(\"doble\")", "Sin alias: nombre \"(a * 2)\""],
    ["withColumnRenamed", "withColumnRenamed(\"a\", \"x\")", "Sin error si a no existe"],
    ["withColumnsRenamed", "withColumnsRenamed({\"a\": \"x\"})", "Varias (Spark 3.4+)"],
    ["toDF", "toDF(\"c1\", \"c2\")", "Renombra todas, en orden"],
], anchos=[1.6, 2.6, 2.0])
el.append(caja("examen", "<i>withColumnRenamed</i> y <i>drop</i> con columnas inexistentes <b>no lanzan error</b>: "
                         "devuelven el DataFrame sin cambios" +
               L("DataFrame.withColumnRenamed", API + "withColumnRenamed.html") + "."))

el.append(SALTO())
el.append(P("2. Convertir tipos y el modo ANSI", "h1"))
el += tabla(["Expresión", "Sin ANSI (Spark 3)", "ANSI (Spark 4, por defecto)"], [
    ["cast('abc' AS INT)", "null", "Error CAST_INVALID_INPUT"],
    ["try_cast('abc' AS INT)", "-", "null"],
    ["cast('12' AS INT)", "12", "12"],
    ["cast(3.9 AS INT)", "3", "3"],
    ["try_cast('7.5' AS INT)", "-", "null (no es entero)"],
], anchos=[2.0, 1.8, 2.4])
el.append(P("Spark 4 activa el modo ANSI por defecto" +
            L("Spark SQL: ANSI compliance", "https://spark.apache.org/docs/latest/sql-ref-ansi-compliance.html") +
            ": las conversiones inválidas, los desbordamientos y los índices fuera de rango lanzan error. Usa "
            "<i>try_cast</i>, <i>try_divide</i> o <i>try_element_at</i> cuando los datos pueden ser inválidos."))

el.append(SALTO())
el.append(P("3. Agregar y eliminar columnas", "h1"))
el.append(codigo('''
df = (df.withColumn("bruto", F.col("cantidad") * F.col("precio_unitario"))   # nueva
        .withColumn("cantidad", F.col("cantidad").cast("long"))            # reemplaza
        .withColumns({"moneda": F.lit("USD"), "es_web": F.col("canal") == "web"})
        .drop("descuento"))
'''))
el.append(caja("alerta", "Decenas de <i>withColumn</i> encadenados generan planes enormes y lentos de analizar. "
                         "Usa <i>withColumns</i> o un único <i>select</i>" +
               L("DataFrame.withColumn", API + "withColumn.html") + "."))

el.append(SALTO())
el.append(P("4. Filtrar", "h1"))
el += tabla(["Herramienta", "Ejemplo"], [
    ["Comparación", "F.col(\"cantidad\") >= 3"],
    ["Y, O, NO", "(c1) &amp; (c2), (c1) | (c2), ~c1"],
    ["Lista", "F.col(\"canal\").isin(\"web\", \"app\")"],
    ["Rango inclusivo", "F.col(\"cantidad\").between(2, 4)"],
    ["Patrones", "like(\"%@x.com\"), rlike(\"^a.*\"), contains, startswith"],
    ["Nulos", "isNull(), isNotNull()"],
    ["Texto SQL", "filter(\"cantidad >= 3 AND canal = 'web'\")"],
], anchos=[1.6, 4.4])
el.append(caja("mal", "<i>F.col(\"email\") == None</i> no encuentra nulos: una comparación con null da null. "
                      "Usa <i>isNull()</i>. Y nunca uses <i>and/or/not</i> de Python entre columnas."))
el.append(P("<i>filter</i> y <i>where</i> son sinónimos" + L("DataFrame.filter", API + "filter.html") + "."))

el.append(SALTO())
el.append(P("5. Ordenar y eliminar duplicados", "h1"))
el += tabla(["Operación", "Detalle"], [
    ["orderBy = sort", "Wide (shuffle). F.desc(), .asc_nulls_last(), ascending=False" + L("DataFrame.orderBy", API + "orderBy.html")],
    ["Nulos por defecto", "Ascendente: primero. Descendente: al final"],
    ["sortWithinPartitions", "Ordena dentro de cada partición, sin shuffle"],
    ["distinct()", "Filas únicas comparando todas las columnas"],
    ["dropDuplicates(subset)", "Una fila cualquiera por combinación de subset"],
], anchos=[2.0, 4.0])

el.append(SALTO())
el.append(P("6. Valores nulos", "h1"))
el.append(P("null es <b>desconocido</b>: null + 1 = null, null = null es null y las agregaciones ignoran nulos" +
            L("Spark SQL: NULL semantics", "https://spark.apache.org/docs/latest/sql-ref-null-semantics.html") + "."))
el += tabla(["A", "B", "A AND B", "A OR B", "A = B", "A <=> B"], [
    ["true", "null", "null", "true", "null", "false"],
    ["false", "null", "false", "null", "null", "false"],
    ["null", "null", "null", "null", "null", "true"],
], anchos=[0.9, 0.9, 1.0, 1.0, 1.0, 1.0])
el += tabla(["Herramienta", "Comportamiento"], [
    ["dropna(how=\"any\")", "Elimina filas con algún nulo (por defecto)"],
    ["dropna(how=\"all\")", "Solo filas con todos los valores nulos"],
    ["dropna(thresh=n)", "Conserva filas con al menos n valores no nulos"],
    ["dropna(subset=[...])", "Solo mira esas columnas"],
    ["fillna(0) / fillna(\"x\")", "Solo columnas del tipo del valor"],
    ["fillna({\"a\": 0, \"b\": \"x\"})", "Valor por columna"],
    ["na.replace(viejo, nuevo, subset)", "Reemplaza valores no nulos"],
    ["F.coalesce(a, b)", "Primer valor no nulo"],
], anchos=[2.4, 3.6])

el.append(SALTO())
el.append(P("7. Estadísticas básicas", "h1"))
el += tabla(["Método", "Devuelve"], [
    ["describe / summary", "DataFrame de strings"],
    ["approxQuantile(col, probs, error)", "Lista de Python (error=0 exacto)" + L("DataFrame.approxQuantile", API + "approxQuantile.html")],
    ["stat.corr / stat.cov", "float"],
    ["stat.crosstab(a, b)", "Tabla de contingencia"],
    ["sample(fraction, seed)", "Transformación: muestra aproximada"],
], anchos=[2.6, 3.4])

el.append(SALTO())
el.append(P("8. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Seleccionar solo las columnas necesarias, lo antes posible."))
el.append(caja("bien", "try_cast cuando el origen puede traer valores inválidos."))
el.append(caja("bien", "Decidir y documentar qué hacer con los nulos."))
el.append(caja("mal", "fillna(0) esperando que rellene columnas de texto."))
el.append(caja("mal", "orderBy en mitad del pipeline sin necesidad."))
el.append(caja("mal", "dropDuplicates(subset) esperando una fila concreta."))
el.append(P("Resumen", "h2"))
el += lista([
    "filter = where; orderBy = sort; dropDuplicates() = distinct().",
    "withColumnRenamed y drop no fallan con columnas inexistentes.",
    "cast falla con datos inválidos en ANSI; try_cast devuelve null.",
    "between es inclusivo; isin acepta varios valores.",
    "Nulos: ascendente primero, descendente al final; fillna respeta el tipo.",
])

el.append(PageBreak())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Seleccionar", "Select", "Elegir columnas o expresiones"],
    ["Filtrar", "Filter / where", "Conservar filas que cumplen una condición"],
    ["Conversión de tipo", "Cast", "Cambiar el tipo de una columna"],
    ["Valor nulo", "Null", "Valor desconocido o ausente"],
    ["Rellenar", "Fill", "Sustituir nulos por un valor"],
    ["Duplicado", "Duplicate", "Fila repetida"],
    ["Umbral", "Threshold", "Mínimo de valores no nulos en dropna"],
    ["Cuantil", "Quantile", "Valor que deja una proporción de datos por debajo"],
], anchos=[1.7, 1.7, 2.6])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>PySpark DataFrame API</i>. <link href='https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/dataframe.html' color='#257de0'>spark.apache.org/docs/latest/api/python/reference/pyspark.sql/dataframe.html</link>",
    "Apache Spark. <i>NULL semantics</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-null-semantics.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-null-semantics.html</link>",
    "Apache Spark. <i>ANSI compliance</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-ansi-compliance.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-ansi-compliance.html</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 5 y 6.",
    "Damji, J. et al. (2020). <i>Learning Spark</i> (2.ª ed.). O'Reilly. Capítulo 3.",
])

construir(DESTINO, el, "Bloque 5 - Transformaciones básicas", "Bloque 5 · Transformaciones básicas")
