"""Construye la guía teórica en PDF del Bloque 14 (arquitectura de ejecución)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_14 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_arquitectura_ejecucion" / "B14_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
DOCS = "https://spark.apache.org/docs/latest/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 14<br/>Arquitectura de ejecución", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B14_teoria_arquitectura_ejecucion</b>. Aquí aprenderás qué hace Spark con tu "
            "consulta antes de ejecutarla y cómo leer sus planes, la herramienta principal para optimizar y "
            "diagnosticar."))

el.append(P("1. Catalyst", "h1"))
el.append(figura(fig["catalyst"], "Figura 1. Fases del optimizador Catalyst.", 15))
el += tabla(["Fase", "Qué ocurre"], [
    ["Análisis", "Resuelve columnas y tablas con el catálogo; aquí nacen los AnalysisException"],
    ["Optimización lógica", "Reglas: combinar filtros, plegar constantes, podar columnas, empujar predicados"],
    ["Planificación física", "Elige algoritmos (tipo de join, agregación) con estadísticas"],
    ["Generación de código", "Whole-stage codegen (Tungsten); en Databricks, Photon"],
], anchos=[1.8, 4.2])
el.append(P("SQL y DataFrames comparten este camino" + L("Catalyst",
            "https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html") +
            ", por eso rinden igual."))

el.append(SALTO())
el.append(P("2. Leer un plan físico", "h1"))
el.append(codigo('''
AdaptiveSparkPlan isFinalPlan=false
+- Sort [unidades DESC]
   +- Exchange rangepartitioning(unidades DESC, 200)      <- shuffle (orderBy)
      +- HashAggregate(keys=[canal], functions=[sum(cantidad)])
         +- Exchange hashpartitioning(canal, 200)         <- shuffle (groupBy)
            +- HashAggregate(keys=[canal], functions=[partial_sum(cantidad)])
               +- Filter (cantidad > 1)
                  +- FileScan parquet [canal,cantidad] PushedFilters: [...]
'''))
el.append(P("Se lee de abajo hacia arriba. Cada Exchange es un shuffle y una frontera de stage. La agregación "
            "parcial antes del shuffle reduce los datos que viajan por la red" + L("EXPLAIN", DOCS + "sql-ref-syntax-qry-explain.html") + "."))
el += tabla(["Modo de explain", "Muestra"], [
    ["simple (por defecto)", "Plan físico"],
    ["extended / explain(True)", "Los cuatro planes"],
    ["formatted", "Plan físico resumido y detalle por operador"],
    ["cost", "Plan optimizado con estadísticas"],
    ["codegen", "Código Java generado"],
], anchos=[2.4, 3.6])
el.append(caja("examen", "Transformaciones anchas (Exchange): groupBy, join sin broadcast, orderBy, distinct, "
                         "repartition. Estrechas: select, filter, withColumn, union, coalesce."))

el.append(SALTO())
el.append(P("3. Particiones", "h1"))
el += tabla(["Momento", "Configuración", "Por defecto"], [
    ["Lectura de archivos", "spark.sql.files.maxPartitionBytes", "128 MB"],
    ["Tras un shuffle", "spark.sql.shuffle.partitions", "200"],
    ["Tamaño objetivo AQE", "spark.sql.adaptive.advisoryPartitionSizeInBytes", "64 MB"],
], anchos=[1.8, 3.0, 1.2])
el.append(figura(fig["particiones"], "Figura 2. repartition reparte de nuevo con shuffle; coalesce une particiones "
                                     "vecinas sin shuffle.", 15))
el += tabla(["Método", "Shuffle", "¿Aumenta?", "Reparto"], [
    ["repartition(n)", "Sí", "Sí", "Uniforme (round-robin)"],
    ["repartition(n, col)", "Sí", "Sí", "Hash de la columna"],
    ["coalesce(n)", "No", "No", "Puede quedar desigual"],
    ["repartitionByRange(n, col)", "Sí", "Sí", "Rangos ordenados (muestreo)"],
], anchos=[2.2, 0.9, 1.0, 1.9])
el.append(caja("alerta", "coalesce(1) produce un solo archivo, pero una sola tarea hace todo el trabajo final" +
               L("DataFrame.coalesce", API + "DataFrame.coalesce.html") + "."))

el.append(SALTO())
el.append(P("4. Adaptive Query Execution", "h1"))
el.append(P("AQE (activo por defecto desde Spark 3.2) reoptimiza durante la ejecución con estadísticas reales" +
            L("AQE", DOCS + "sql-performance-tuning.html#adaptive-query-execution") + ":"))
el += lista([
    "<b>Fusionar particiones</b> pequeñas tras un shuffle (AQEShuffleRead coalesced).",
    "<b>Cambiar a broadcast join</b> si un lado resulta pequeño.",
    "<b>Dividir particiones sesgadas</b>: mayores que skewedPartitionFactor (5) × la mediana y que "
    "skewedPartitionThresholdInBytes (256 MB).",
])
el.append(caja("examen", "spark.sql.adaptive.enabled = true por defecto. Antes de ejecutar, la raíz es "
                         "AdaptiveSparkPlan isFinalPlan=false; después, isFinalPlan=true."))
el.append(P("El optimizador basado en costes (CBO) usa estadísticas de ANALYZE TABLE ... COMPUTE STATISTICS" +
            L("ANALYZE TABLE", DOCS + "sql-ref-syntax-aux-analyze-table.html") + " para ordenar joins y elegir "
            "estrategias."))

el.append(SALTO())
el.append(P("5. Buenas prácticas y resumen", "h1"))
el.append(caja("bien", "Lee el plan (explain formatted) antes de optimizar; cuenta los Exchange."))
el.append(caja("bien", "coalesce para reducir particiones; repartition para aumentar o equilibrar."))
el.append(caja("mal", "repartition por costumbre antes de cada operación, o coalesce(1) con datos grandes."))
el += lista([
    "Catalyst: sin resolver → analizado → optimizado → físico → codegen.",
    "Exchange = shuffle = frontera de stage.",
    "128 MB por partición al leer; 200 particiones tras un shuffle.",
    "AQE: fusiona particiones, cambia a broadcast, divide sesgo.",
])

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Plan lógico", "Logical plan", "Qué hay que calcular"],
    ["Plan físico", "Physical plan", "Cómo se calcula (operadores concretos)"],
    ["Barajado", "Shuffle / Exchange", "Redistribución de datos entre ejecutores"],
    ["Poda de columnas", "Column pruning", "Leer solo las columnas necesarias"],
    ["Empuje de predicados", "Predicate pushdown", "Filtrar en la fuente de datos"],
    ["Plegado de constantes", "Constant folding", "Calcular expresiones constantes al planificar"],
    ["Ejecución adaptativa", "Adaptive Query Execution", "Reoptimizar durante la ejecución"],
    ["Sesgo", "Skew", "Particiones mucho mayores que el resto"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Performance Tuning</i>. <link href='" + DOCS + "sql-performance-tuning.html' color='#257de0'>spark.apache.org</link>",
    "Armbrust, M. et al. (2015). <i>Spark SQL: Relational Data Processing in Spark</i>. SIGMOD.",
    "Databricks. <i>Adaptive query execution</i>. <link href='https://docs.databricks.com/aws/en/optimizations/aqe' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>What is Photon?</i> <link href='https://docs.databricks.com/aws/en/compute/photon' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 4, 15 y 19.",
])

construir(DESTINO, el, "Bloque 14 - Arquitectura de ejecución", "Bloque 14 · Arquitectura de ejecución")
