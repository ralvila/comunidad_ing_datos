"""Construye la guía teórica en PDF del Bloque 13 (caché, persistencia y variables compartidas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_13 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_cache_persistencia" / "B13_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/"
DOCS = "https://spark.apache.org/docs/latest/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 13<br/>Caché, persistencia y<br/>variables compartidas", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B13_teoria_cache_persistencia</b>. Un DataFrame es una receta: cada acción la "
            "ejecuta desde el principio. Cachear guarda el resultado para reutilizarlo" +
            L("RDD persistence", DOCS + "rdd-programming-guide.html#rdd-persistence") + "."))
el.append(caja("alerta", "Databricks Free Edition (serverless) no permite cache(), persist(), checkpoint() ni "
                         "SparkContext. La plataforma gestiona la caché. El examen sí pregunta estos conceptos: "
                         "practícalos en local o en un clúster clásico."))

el.append(P("1. cache() y persist()", "h1"))
el.append(codigo('''
from pyspark import StorageLevel
df.cache()                              # = persist() con el nivel por defecto (perezoso)
df.persist(StorageLevel.DISK_ONLY)      # nivel a elección
df.count()                              # la primera acción llena la caché
df.storageLevel, df.is_cached
df.unpersist()                          # liberar
'''))
el += tabla(["Nivel", "Memoria", "Disco", "Réplicas"], [
    ["MEMORY_ONLY (RDD por defecto)", "Sí", "No", "1"],
    ["MEMORY_AND_DISK (DataFrame por defecto)", "Sí", "Sí", "1"],
    ["DISK_ONLY", "No", "Sí", "1"],
    ["MEMORY_AND_DISK_2", "Sí", "Sí", "2"],
    ["OFF_HEAP", "Fuera de la JVM", "Sí", "1"],
], anchos=[3.0, 1.2, 0.9, 0.9])
el.append(caja("examen", "cache() y persist() son perezosos. show() o first() solo cachean las particiones que leen; "
                         "count() las recorre todas" + L("DataFrame.persist", API + "pyspark.sql/api/pyspark.sql.DataFrame.persist.html") + "."))

el.append(SALTO())
el.append(P("2. Caché en SQL", "h1"))
el += tabla(["SQL", "API", "Modo"], [
    ["CACHE TABLE t", "spark.catalog.cacheTable(\"t\")", "SQL impaciente; API perezosa"],
    ["CACHE LAZY TABLE t", "", "Perezoso"],
    ["UNCACHE TABLE t", "spark.catalog.uncacheTable(\"t\")", "Libera"],
    ["CLEAR CACHE", "spark.catalog.clearCache()", "Libera todo"],
], anchos=[1.8, 2.6, 1.6])
el.append(P("Ver CACHE TABLE" + L("CACHE TABLE", DOCS + "sql-ref-syntax-aux-cache-cache-table.html") +
            ". En Databricks, la caché de disco guarda automáticamente copias de Parquet y Delta en los SSD de los "
            "nodos" + L("Disk cache", "https://docs.databricks.com/aws/en/optimizations/disk-cache") + "."))
el.append(caja("bien", "Cachea lo que reutilizas en varias acciones y es caro de calcular; unpersist() al terminar."))
el.append(caja("mal", "Cachear todo por si acaso, o datos que solo usas una vez."))

el.append(SALTO())
el.append(P("3. Checkpoint", "h1"))
el.append(figura(fig["linaje"], "Figura 1. La caché conserva el linaje; el checkpoint lo corta.", 15))
el.append(P("checkpoint() guarda en el directorio de sc.setCheckpointDir() y es fiable; localCheckpoint() usa el "
            "almacenamiento de los ejecutores, más rápido pero no tolera fallos" +
            L("DataFrame.checkpoint", API + "pyspark.sql/api/pyspark.sql.DataFrame.checkpoint.html") +
            ". Úsalo cuando el plan crece demasiado (bucles largos)."))

el.append(SALTO())
el.append(P("4. Variables compartidas", "h1"))
el.append(codigo('''
iva = sc.broadcast({"Libros": 0.0, "Ropa": 0.12})   # solo lectura, una copia por ejecutor
iva.value["Ropa"]; iva.unpersist(); iva.destroy()

malos = sc.accumulator(0)                           # las tareas suman, el driver lee
df.foreach(lambda r: malos.add(1) if r.cantidad <= 0 else None)
malos.value
'''))
el.append(P("Variables broadcast" + L("Broadcast variables", DOCS + "rdd-programming-guide.html#broadcast-variables") +
            " y acumuladores" + L("Accumulators", DOCS + "rdd-programming-guide.html#accumulators") +
            " pertenecen al SparkContext. En DataFrames, prefiere el broadcast join (F.broadcast) o F.create_map, "
            "y agregaciones condicionales en lugar de acumuladores."))
el.append(caja("examen", "Un acumulador actualizado en una acción (foreach) suma una vez por tarea. En una "
                         "transformación puede sumar de más si la tarea se reintenta o se recalcula."))

el.append(SALTO())
el.append(P("5. Memoria del ejecutor y GC", "h1"))
el.append(figura(fig["memoria"], "Figura 2. Modelo de memoria unificado con un ejecutor de 10 GB.", 15))
el += tabla(["Configuración", "Por defecto", "Significado"], [
    ["spark.memory.fraction", "0.6", "Parte del heap (menos 300 MB) para Spark"],
    ["spark.memory.storageFraction", "0.5", "Zona de almacenamiento protegida del desalojo"],
    ["spark.executor.memoryOverhead", "máx(384 MB, 10 %)", "Memoria fuera del heap"],
], anchos=[2.4, 1.4, 2.2])
el.append(P("La ejecución puede desalojar bloques de caché hasta la zona protegida; el almacenamiento no desaloja a la "
            "ejecución" + L("Memory management", DOCS + "tuning.html#memory-management-overview") + ". Un GC Time "
            "alto en la Spark UI indica presión de memoria: más memoria o más particiones, menos caché, menos "
            "objetos (funciones nativas), G1GC" + L("GC tuning", DOCS + "tuning.html#garbage-collection-tuning") + "."))

el.append(SALTO())
el.append(P("6. Resumen", "h1"))
el += lista([
    "cache() = persist() con nivel por defecto; ambos perezosos; unpersist() libera.",
    "DataFrame: MEMORY_AND_DISK. RDD: MEMORY_ONLY. _2 = dos réplicas.",
    "CACHE TABLE impaciente, CACHE LAZY TABLE perezoso.",
    "Checkpoint corta el linaje; la caché lo conserva.",
    "Broadcast: solo lectura. Acumulador: las tareas suman y el driver lee.",
    "300 MB reservados, 60 % Spark (50 % almacenamiento protegido), 40 % usuario.",
])

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Caché / persistencia", "Cache / persist", "Guardar el resultado para reutilizarlo"],
    ["Nivel de almacenamiento", "Storage level", "Dónde y cómo se guarda la caché"],
    ["Linaje", "Lineage", "Receta de transformaciones de un DataFrame"],
    ["Punto de control", "Checkpoint", "Guardar datos y olvidar el linaje"],
    ["Variable difundida", "Broadcast variable", "Valor de solo lectura copiado a cada ejecutor"],
    ["Acumulador", "Accumulator", "Contador al que las tareas suman"],
    ["Desalojo", "Eviction", "Expulsar bloques de caché para liberar memoria"],
    ["Recolector de basura", "Garbage collector (GC)", "Libera objetos sin uso en la JVM"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Tuning Spark</i>. <link href='" + DOCS + "tuning.html' color='#257de0'>spark.apache.org/docs/latest/tuning.html</link>",
    "Apache Spark. <i>RDD Programming Guide</i>. <link href='" + DOCS + "rdd-programming-guide.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>SQL Performance Tuning: Caching Data</i>. <link href='" + DOCS + "sql-performance-tuning.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>Optimize performance with caching</i>. <link href='https://docs.databricks.com/aws/en/optimizations/disk-cache' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 14 y 19.",
])

construir(DESTINO, el, "Bloque 13 - Caché y persistencia", "Bloque 13 · Caché, persistencia y variables compartidas")
