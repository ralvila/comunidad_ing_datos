"""Construye la guía teórica en PDF del Bloque 18 (Spark Connect y modos de despliegue)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_18 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_spark_connect_despliegue" / "B18_guia_teorica.pdf"
DOCS = "https://spark.apache.org/docs/latest/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 18<br/>Spark Connect y<br/>modos de despliegue", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B18_teoria_spark_connect_despliegue</b>. Aprenderás dónde corre cada pieza de "
            "una aplicación Spark, cómo se lanza y cómo funciona Spark Connect" +
            L("Cluster Mode Overview", DOCS + "cluster-overview.html") + "."))

el.append(P("1. Modos de despliegue", "h1"))
el.append(figura(fig["modos"], "Figura 1. En client el driver corre donde lanzas; en cluster, dentro del clúster.", 15))
el += tabla(["Modo", "Driver", "Ejecutores", "Uso"], [
    ["local[*]", "Tu máquina", "Hilos del mismo proceso", "Aprender, pruebas"],
    ["client (por defecto)", "Máquina que lanza", "Clúster", "Notebooks, exploración"],
    ["cluster", "Un nodo del clúster", "Clúster", "Producción"],
], anchos=[1.5, 1.5, 1.6, 1.4])
el.append(caja("examen", "local = 1 hilo; local[4] = 4 hilos; local[*] = un hilo por núcleo. En client, si se cae la "
                         "máquina que lanzó la aplicación, la aplicación muere."))

el.append(SALTO())
el.append(P("2. spark-submit y gestores de clúster", "h1"))
el.append(codigo('''
spark-submit --master yarn --deploy-mode cluster \\
  --num-executors 10 --executor-cores 4 --executor-memory 8g \\
  --driver-memory 4g --conf spark.sql.shuffle.partitions=200 \\
  --py-files utilidades.zip mi_trabajo.py 2026-12-01
'''))
el += tabla(["--master", "Gestor"], [
    ["local, local[n], local[*]", "Ninguno (un proceso)"],
    ["spark://host:7077", "Standalone (incluido en Spark)"],
    ["yarn", "Hadoop YARN"],
    ["k8s://https://host:443", "Kubernetes (ejecutores en pods)"],
], anchos=[2.6, 3.4])
el.append(P("Mesos se eliminó en Spark 4" + L("Submitting Applications", DOCS + "submitting-applications.html") +
            ". En Databricks el gestor es de la plataforma y los trabajos se lanzan con Jobs."))

el.append(SALTO())
el.append(P("3. Recursos y configuración", "h1"))
el += lista([
    "<b>Ranuras de tareas</b> = ejecutores × núcleos por ejecutor. Tareas en paralelo como máximo.",
    "<b>Oleadas</b> = ceil(tareas / ranuras). La última oleada puede dejar ranuras ociosas.",
    "<b>Memoria pedida por ejecutor</b> = spark.executor.memory + overhead; overhead = máx(384 MB, 10 %).",
])
el += tabla(["Prioridad", "Origen de la configuración"], [
    ["1 (más alta)", "Código: SparkSession.builder.config(...), spark.conf.set(...)"],
    ["2", "spark-submit: --conf, --executor-memory..."],
    ["3", "spark-defaults.conf"],
    ["4", "Valor por defecto de Spark"],
], anchos=[1.4, 4.6])
el.append(caja("nota", "Las propiedades de arranque (spark.executor.memory, spark.executor.instances) no se pueden "
                       "cambiar con la aplicación en marcha: CANNOT_MODIFY_CONFIG. Las de Spark SQL sí" +
               L("Spark Configuration", DOCS + "configuration.html") + "."))

el.append(SALTO())
el.append(P("4. Spark Connect", "h1"))
el.append(figura(fig["connect"], "Figura 2. El cliente envía planes sin resolver por gRPC y recibe resultados en Arrow.", 15))
el.append(codigo('''
from pyspark.sql import SparkSession
spark = SparkSession.builder.remote("sc://servidor:15002").getOrCreate()
# Databricks Connect (desde tu IDE):
from databricks.connect import DatabricksSession
spark = DatabricksSession.builder.serverless().getOrCreate()
'''))
el += tabla(["Aspecto", "Spark clásico", "Spark Connect"], [
    ["Proceso de tu código", "El mismo del driver", "Cliente separado"],
    ["sparkContext / RDD", "Sí", "No"],
    ["Error por columna inexistente", "Al definir", "Al ejecutar o pedir el esquema"],
    ["df.columns / df.schema", "Local", "Llamada al servidor"],
    ["Dependencias Python", "sc.addPyFile, --py-files", "spark.addArtifacts(pyfile=True)"],
], anchos=[2.0, 2.0, 2.0])
el.append(P("Spark Connect existe desde Spark 3.4; el puerto por defecto es 15002" +
            L("Spark Connect Overview", DOCS + "spark-connect-overview.html") + "."))

el.append(SALTO())
el.append(P("5. Migrar código a Spark Connect", "h1"))
el += tabla(["Clásico", "Compatible"], [
    ["sc.parallelize(datos)", "spark.createDataFrame(datos, esquema)"],
    ["rdd.map / flatMap", "select, withColumn, F.explode(F.split(...))"],
    ["rdd.mapPartitions", "df.mapInPandas / mapInArrow"],
    ["rdd.reduceByKey", "groupBy().agg()"],
    ["sc.textFile", "spark.read.text"],
    ["sc.broadcast", "F.broadcast(df) en un join"],
    ["Acumuladores", "Agregaciones"],
], anchos=[2.4, 3.6])
el.append(caja("bien", "El código escrito solo con DataFrames funciona igual en local, en clústeres clásicos y en "
                       "Spark Connect" + L("App development with Spark Connect", DOCS + "app-dev-spark-connect.html") + "."))
el.append(caja("mal", "Pedir df.columns dentro de un bucle grande en Spark Connect: cada llamada va al servidor."))

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Modo de despliegue", "Deploy mode", "Dónde corre el driver: client o cluster"],
    ["Gestor de clúster", "Cluster manager", "Asigna recursos: Standalone, YARN, Kubernetes"],
    ["Ejecutor", "Executor", "Proceso que ejecuta tareas"],
    ["Ranura de tarea", "Task slot", "Núcleo disponible para una tarea"],
    ["Sobrecarga de memoria", "Memory overhead", "Memoria extra fuera del heap de la JVM"],
    ["Plan sin resolver", "Unresolved plan", "Plan lógico antes del análisis"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Cluster Mode Overview</i>. <link href='" + DOCS + "cluster-overview.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Submitting Applications</i>. <link href='" + DOCS + "submitting-applications.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Spark Connect Overview</i>. <link href='" + DOCS + "spark-connect-overview.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>Databricks Connect</i>. <link href='https://docs.databricks.com/aws/en/dev-tools/databricks-connect/' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 15 y 16.",
])

construir(DESTINO, el, "Bloque 18 - Spark Connect y despliegue", "Bloque 18 · Spark Connect y modos de despliegue")
