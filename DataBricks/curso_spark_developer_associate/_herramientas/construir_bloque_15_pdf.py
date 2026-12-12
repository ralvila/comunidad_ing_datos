"""Construye la guía teórica en PDF del Bloque 15 (optimización de rendimiento)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_15 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_optimizacion" / "B15_guia_teorica.pdf"
DOCS = "https://spark.apache.org/docs/latest/"
DBX = "https://docs.databricks.com/aws/en/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 15<br/>Optimización de rendimiento", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B15_teoria_optimizacion</b>. Optimizar es medir, encontrar el cuello de botella, "
            "cambiar una cosa y volver a medir" + L("Optimization guide",
            "https://www.databricks.com/discover/pages/optimize-data-workloads-guide") + "."))

el.append(P("1. Las cinco S", "h1"))
el += tabla(["Problema", "Síntoma", "Remedio"], [
    ["Spill", "Spill (Memory/Disk) en la Spark UI", "Más particiones o memoria"],
    ["Skew", "Una tarea mucho más lenta que la mediana", "AQE, salting, filtrar nulos, broadcast"],
    ["Shuffle", "Mucho shuffle read/write, muchos Exchange", "Filtrar antes, broadcast, evitar repartition"],
    ["Storage", "Miles de tareas cortas de lectura", "Compactar, coalesce, OPTIMIZE"],
    ["Serialization", "BatchEvalPython, CPU en Python", "Funciones nativas, Pandas UDF"],
], anchos=[1.3, 2.5, 2.2])

el.append(SALTO())
el.append(P("2. Leer menos", "h1"))
el += tabla(["Técnica", "Dónde se ve en el plan"], [
    ["Poda de columnas (column pruning)", "ReadSchema"],
    ["Empuje de predicados (predicate pushdown)", "PushedFilters (Spark) / DataFilters (Photon)"],
    ["Poda de particiones (partition pruning)", "PartitionFilters"],
], anchos=[3.0, 3.0])
el.append(figura(fig["poda"], "Figura 1. Con datos escritos con partitionBy, un filtro por la columna de partición "
                              "solo abre su carpeta.", 15))
el.append(P("Los formatos columnares (Parquet, Delta) guardan mínimos y máximos por bloque para saltarse datos" +
            L("Parquet", DOCS + "sql-data-sources-parquet.html") + ". Con CSV o JSON hay que leer todo el texto."))
el.append(caja("alerta", "Una UDF o una conversión sobre la columna filtrada puede impedir el empuje del filtro."))

el.append(SALTO())
el.append(P("3. Barajar menos", "h1"))
el += lista([
    "Filtra y selecciona antes de joins y agregaciones.",
    "Broadcast join para tablas pequeñas (spark.sql.autoBroadcastJoinThreshold = 10 MB; -1 lo desactiva)" +
    L("Join hints", DOCS + "sql-performance-tuning.html#join-strategy-hints-for-sql-queries") + ".",
    "No uses repartition por costumbre: cada uno es un shuffle completo.",
    "Agrega antes de unir cuando el resultado final es una agregación.",
])

el.append(SALTO())
el.append(P("4. Sesgo (skew)", "h1"))
el.append(figura(fig["sesgo"], "Figura 2. Filas por tarea con y sin sal (valores ilustrativos basados en los datos "
                               "del curso, donde id_tienda es nulo en el 66,6 % de las ventas).", 15))
el.append(codigo('''
fase1 = df.withColumn("sal", F.col("id_venta") % 8) \\
          .groupBy("clave", "sal").agg(F.sum("x").alias("s"), F.count("*").alias("n"))
fase2 = fase1.groupBy("clave").agg((F.sum("s") / F.sum("n")).alias("media"))
'''))
el.append(caja("examen", "Para medias con salting combina sumas y conteos; la media de medias es incorrecta. AQE "
                         "divide particiones sesgadas en joins automáticamente (spark.sql.adaptive.skewJoin.enabled)."))
el.append(caja("bien", "En un inner join, filtra las claves nulas antes: nunca coinciden y solo añaden sesgo."))

el.append(SALTO())
el.append(P("5. Archivos pequeños y spill", "h1"))
el += tabla(["Causa", "Remedio"], [
    ["Escribir con 200 particiones de shuffle datos pequeños", "coalesce / repartition antes de escribir"],
    ["partitionBy sin repartir por la misma columna", "repartition(\"col\") antes de partitionBy(\"col\")"],
    ["Archivos demasiado grandes", "option(\"maxRecordsPerFile\", n)"],
    ["Cargas incrementales frecuentes (Delta)", "OPTIMIZE, compactación automática"],
], anchos=[3.2, 2.8])
el.append(P("Objetivo: archivos de 128 MB a 1 GB" + L("OPTIMIZE", DBX + "delta/optimize") + ". El spill aparece "
            "cuando una tarea no cabe en la memoria de ejecución: suele resolverse con más particiones o corrigiendo "
            "el sesgo" + L("Tuning", DOCS + "tuning.html#memory-usage-of-reduce-tasks") + "."))
el.append(P("En Databricks: data skipping de Delta, Z-ORDER, liquid clustering" + L("Liquid clustering", DBX + "delta/clustering") +
            ", Photon y optimización predictiva."))

el.append(SALTO())
el.append(P("6. Resumen", "h1"))
el.append(caja("mal", "partitionBy por columnas de alta cardinalidad, repartition innecesarios, joins con millones de "
                      "claves nulas, optimizar sin mirar la Spark UI."))
el += lista([
    "Método: medir, localizar, cambiar una cosa, medir.",
    "Leer menos: ReadSchema, PushedFilters, PartitionFilters.",
    "Barajar menos: filtrar antes, broadcast, menos repartition.",
    "Sesgo: AQE, salting, filtrar nulos, broadcast.",
    "Archivos: 128 MB-1 GB; coalesce, maxRecordsPerFile, OPTIMIZE.",
])

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Derrame a disco", "Spill", "Datos temporales escritos a disco por falta de memoria"],
    ["Sesgo", "Skew", "Pocas claves con muchas filas"],
    ["Sal", "Salt / salting", "Subclave para repartir una clave caliente"],
    ["Poda de particiones", "Partition pruning", "Saltar carpetas que no cumplen el filtro"],
    ["Archivos pequeños", "Small files problem", "Demasiados archivos diminutos"],
    ["Compactación", "Compaction / OPTIMIZE", "Unir archivos pequeños en grandes"],
    ["Omisión de datos", "Data skipping", "Saltar archivos por sus estadísticas"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Performance Tuning</i>. <link href='" + DOCS + "sql-performance-tuning.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Tuning Spark</i>. <link href='" + DOCS + "tuning.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>Comprehensive guide to optimize data workloads</i>. <link href='https://www.databricks.com/discover/pages/optimize-data-workloads-guide' color='#257de0'>databricks.com</link>",
    "Databricks. <i>Optimize data file layout</i>. <link href='" + DBX + "delta/optimize' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 19.",
])

construir(DESTINO, el, "Bloque 15 - Optimización de rendimiento", "Bloque 15 · Optimización de rendimiento")
