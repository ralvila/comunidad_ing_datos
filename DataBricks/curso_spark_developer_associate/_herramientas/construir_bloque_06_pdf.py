"""Construye la guía teórica en PDF del Bloque 6 (transformaciones avanzadas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_06 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_transformaciones_avanzadas" / "B06_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 6<br/>Transformaciones avanzadas", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B06_teoria_transformaciones_avanzadas</b>: agrupaciones, agregaciones, "
            "pivot, subtotales, uniones de DataFrames, distintos, estadísticas y expresiones. Sección: "
            "<b>DataFrame/DataSet API Applications (30 %)</b>."))

el.append(P("1. groupBy y agg", "h1"))
el.append(P("<i>groupBy</i> devuelve <b>GroupedData</b>; una agregación lo convierte en DataFrame" +
            L("PySpark API: GroupedData", API + "GroupedData.html") + ". Es una transformación wide (shuffle)."))
el.append(codigo('''
(ventas.groupBy("canal", "metodo_pago")
       .agg(F.count("*").alias("ventas"),
            F.sum("neto").alias("total"),
            F.avg("neto").alias("ticket")))
ventas.groupBy("canal").agg({"neto": "sum", "cantidad": "max"})   # sin alias posibles
'''))
el.append(caja("examen", "Con la forma de diccionario no se pueden poner alias ni usar dos funciones sobre la "
                         "misma columna. Los atajos <i>count()</i>, <i>sum()</i>... generan nombres como "
                         "<i>sum(neto)</i>."))

el.append(SALTO())
el.append(P("2. Funciones de agregación", "h1"))
el += tabla(["Función", "Calcula", "Nulos"], [
    ["count(\"*\")", "Filas", "Las cuenta"],
    ["count(col)", "Valores no nulos", "Los ignora"],
    ["countDistinct / approx_count_distinct", "Distintos exacto / aproximado (HLL++)", "Los ignora"],
    ["sum, avg, min, max", "Lo habitual", "Los ignoran"],
    ["first, last", "Según orden de llegada (no determinista)", "ignorenulls=False"],
    ["collect_list / collect_set", "Lista / conjunto de valores", "Los ignoran"],
    ["max_by(x, y) / min_by", "x de la fila con y máximo / mínimo", "-"],
    ["percentile_approx, median", "Percentiles", "Los ignoran"],
    ["count_if(cond)", "Filas que cumplen", "-"],
], anchos=[2.4, 2.6, 1.2])
el.append(caja("alerta", "avg([10, null, 20]) = 15, no 10. Para tratar nulos como cero: "
                         "<i>F.avg(F.coalesce(col, F.lit(0)))</i>" +
               L("Spark SQL built-in functions", "https://spark.apache.org/docs/latest/api/sql/index.html") + "."))
el.append(P("Agregaciones condicionales", "h2"))
el.append(codigo('''
ventas.groupBy("canal").agg(
    F.sum(F.when(F.col("metodo_pago") == "efectivo", F.col("neto")).otherwise(0)).alias("neto_efectivo"),
    F.count(F.when(F.col("descuento") > 0, 1)).alias("con_descuento"))
'''))

el.append(SALTO())
el.append(P("3. pivot, rollup y cube", "h1"))
el.append(P("<i>pivot</i> convierte valores en columnas; con la lista de valores evita un job extra" +
            L("GroupedData.pivot", API + "GroupedData.pivot.html") + "."))
el.append(codigo('''
ventas.groupBy("canal").pivot("metodo_pago", ["efectivo", "transferencia"]).agg(F.sum("neto"))
'''))
el.append(figura(fig["rollup"], "Figura 1. Grupos que calcula cada método.", 14))
el.append(P("En las filas de subtotal, las columnas agregadas valen null; <i>F.grouping(col)</i> vale 1 en esas "
            "filas y permite distinguirlas de un null real."))

el.append(SALTO())
el.append(P("4. Combinar DataFrames", "h1"))
el.append(figura(fig["union"], "Figura 2. union empareja por posición; unionByName, por nombre.", 16))
el += tabla(["Método", "Duplicados", "Empareja por"], [
    ["union / unionAll", "Conserva", "Posición"],
    ["unionByName(allowMissingColumns=...)", "Conserva", "Nombre" + L("DataFrame.unionByName", API + "DataFrame.unionByName.html")],
    ["intersect / intersectAll", "Elimina / conserva", "Posición"],
    ["subtract / exceptAll", "Elimina / conserva", "Posición"],
], anchos=[2.8, 1.6, 1.6])
el.append(caja("examen", "Si los tipos son compatibles, <i>union</i> con columnas en otro orden <b>no falla</b>: "
                         "mezcla los datos en silencio. Con tipos incompatibles, en modo ANSI la consulta falla."))

el.append(SALTO())
el.append(P("5. Distintos y estadísticas", "h1"))
el += tabla(["Necesidad", "Opción"], [
    ["Filas únicas", "distinct()"],
    ["Distintos exactos", "F.countDistinct(col)"],
    ["Distintos aproximados", "F.approx_count_distinct(col, rsd=0.05)"],
    ["Desviación / varianza", "stddev (muestral), stddev_pop, variance, var_pop"],
    ["Correlación / covarianza", "corr, covar_samp, covar_pop"],
    ["Forma de la distribución", "skewness, kurtosis"],
], anchos=[2.2, 3.8])

el.append(SALTO())
el.append(P("6. Expresiones y transformaciones reutilizables", "h1"))
el.append(codigo('''
F.when(F.col("cantidad") >= 5, "grande").when(F.col("cantidad") >= 2, "mediana").otherwise("pequeña")
F.expr("CASE WHEN descuento > 0 THEN 'con descuento' ELSE 'precio lleno' END")
F.greatest("a", "b"); F.least("a", "b"); F.try_divide("a", "b")
'''))
el.append(caja("alerta", "Sin <i>otherwise</i>, las filas que no cumplen ninguna condición quedan en null" +
               L("functions.when", API + "functions.when.html") + "."))
el.append(codigo('''
def con_categoria(df):
    return df.join(productos.select("id_producto", "categoria"), "id_producto")
ventas.transform(con_categoria).transform(resumen_por("categoria"))
'''))
el.append(P("<i>DataFrame.transform</i> encadena funciones que reciben y devuelven un DataFrame" +
            L("DataFrame.transform", API + "DataFrame.transform.html") + ": código legible y fácil de probar."))

el.append(SALTO())
el.append(P("7. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Todas las métricas de un grupo en un único agg, con alias."))
el.append(caja("bien", "unionByName para combinar DataFrames; lista de valores en pivot."))
el.append(caja("bien", "sum(when(...)) en lugar de filtrar y agrupar varias veces."))
el.append(caja("mal", "union entre DataFrames con columnas en distinto orden."))
el.append(caja("mal", "collect_list sobre grupos gigantes; first() esperando un valor concreto."))
el.append(P("Resumen", "h2"))
el += lista([
    "groupBy → GroupedData → agg. count(col), avg y sum ignoran nulos.",
    "pivot (con lista), rollup (jerárquico), cube (todas las combinaciones), grouping.",
    "union = UNION ALL por posición; unionByName por nombre; .distinct() para UNION.",
    "countDistinct exacto; approx_count_distinct aproximado y barato.",
    "when/otherwise, expr, greatest, least, try_divide; transform para pipelines.",
])

el.append(PageBreak())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Agrupar", "Group by", "Formar grupos por valores de columnas"],
    ["Agregación", "Aggregation", "Cálculo que resume varias filas en una"],
    ["Tabla dinámica", "Pivot", "Convertir valores en columnas"],
    ["Subtotal", "Rollup / cube", "Agregados en niveles superiores"],
    ["Unión", "Union", "Apilar filas de dos DataFrames"],
    ["Intersección", "Intersect", "Filas comunes"],
    ["Diferencia", "Except / subtract", "Filas de uno que no están en otro"],
    ["Asimetría", "Skewness", "Medida de la forma de la distribución"],
], anchos=[1.7, 1.7, 2.6])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>PySpark: GroupedData</i>. <link href='https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/grouping.html' color='#257de0'>spark.apache.org/docs/latest/api/python/reference/pyspark.sql/grouping.html</link>",
    "Apache Spark. <i>Built-in functions</i>. <link href='https://spark.apache.org/docs/latest/api/sql/index.html' color='#257de0'>spark.apache.org/docs/latest/api/sql/index.html</link>",
    "Apache Spark. <i>GROUP BY clause</i> (ROLLUP, CUBE). <link href='https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-groupby.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-syntax-qry-select-groupby.html</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 7.",
    "Heule, S. et al. (2013). <i>HyperLogLog in Practice</i>. EDBT.",
])

construir(DESTINO, el, "Bloque 6 - Transformaciones avanzadas", "Bloque 6 · Transformaciones avanzadas")
