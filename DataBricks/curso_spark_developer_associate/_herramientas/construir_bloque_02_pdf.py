"""Construye la guía teórica en PDF del Bloque 2."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_02 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_arquitectura_spark" / "B02_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 2<br/>Arquitectura de Apache Spark", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Esta guía acompaña al notebook <b>B02_teoria_arquitectura</b>. Léela después de ejecutar el "
            "notebook o en paralelo. Los números azules en superíndice remiten a las <b>notas al pie</b> con "
            "enlaces para profundizar."))
el += tabla(["Tema", "Sección del examen", "Peso"], [
    ["Driver, executors, cluster manager", "Apache Spark Architecture and Components", "20 %"],
    ["Jobs, stages, tasks, DAG, lazy evaluation", "Apache Spark Architecture and Components", "20 %"],
    ["Narrow/wide, shuffle", "Architecture + Troubleshooting and Tuning", "20 % + 10 %"],
    ["Modos de despliegue client, cluster y local", "Using Spark Connect to Deploy Applications", "5 %"],
    ["Spark UI, logs", "Troubleshooting and Tuning", "10 %"],
], anchos=[2.2, 2.6, 0.9])

# 1
el.append(P("1. Componentes de una aplicación Spark", "h1"))
el.append(P("Una <b>aplicación Spark</b> es un programa que usa Spark: un notebook, un script de Python o un "
            "job programado. Cuando corre en un cluster participan cuatro piezas" +
            L("Apache Spark: Cluster Mode Overview", "https://spark.apache.org/docs/latest/cluster-overview.html") + "."))
el.append(figura(fig["arquitectura"], "Figura 1. Arquitectura de una aplicación Spark en un cluster.", 16))
el += tabla(["Componente", "Cantidad", "Responsabilidades"], [
    ["<b>Driver</b>", "Uno por aplicación", "Ejecuta tu programa, crea la SparkSession, construye el DAG, lo divide en "
     "jobs, stages y tasks (DAG Scheduler y Task Scheduler), envía tareas y recibe resultados."],
    ["<b>Executor</b>", "Varios por aplicación", "Proceso JVM en un worker node. Ejecuta tareas, guarda datos en caché, "
     "escribe y lee datos de shuffle, reporta su estado al driver."],
    ["<b>Cluster manager</b>", "Uno por cluster", "Asigna recursos (máquinas, cores, memoria) y lanza executors. "
     "No conoce la lógica de la aplicación."],
    ["<b>Worker node</b>", "Varios", "Máquina física o virtual que aloja executors."],
], anchos=[1.2, 1.1, 3.7])
el.append(P("1.1 Cores, slots y paralelismo", "h2"))
el.append(P("Cada executor tiene varios <b>cores</b>. Cada core ejecuta una tarea a la vez, por eso se le llama "
            "<b>slot</b>. El paralelismo máximo es <b>executors × cores por executor</b>. Con 5 executors de 4 cores "
            "se ejecutan 20 tareas simultáneas; un stage de 100 tareas necesita 5 rondas."))
el.append(P("1.2 SparkSession y SparkContext", "h2"))
el.append(P("<b>SparkSession</b> es el punto de entrada unificado desde Spark 2.0: lectura y escritura de datos, "
            "SQL, configuración y catálogo. <b>SparkContext</b> es la entrada de bajo nivel (RDDs, variables "
            "broadcast, accumulators) y se obtiene con <i>spark.sparkContext</i>. En <b>Spark Connect</b> y en el "
            "cómputo <b>serverless</b> de Databricks, el SparkContext no está disponible" +
            L("Databricks: limitaciones del cómputo serverless", "https://docs.databricks.com/aws/en/compute/serverless/limitations") + "."))
el.append(caja("examen", "¿Quién divide el job en stages? El <b>driver</b> (DAG Scheduler). ¿Quién asigna recursos? "
                         "El <b>cluster manager</b>. ¿Dónde vive la caché? En la memoria de los <b>executors</b>. "
                         "¿Cuántos drivers tiene una aplicación? <b>Uno</b>."))

el.append(SALTO())
el.append(P("2. Cluster managers y modos de despliegue", "h1"))
el += tabla(["Cluster manager", "Descripción"], [
    ["Standalone", "Gestor simple incluido con Spark."],
    ["Hadoop YARN", "Gestor de recursos del ecosistema Hadoop, común en clusters propios (on-premise)."],
    ["Kubernetes", "Driver y executors corren como pods de contenedores."],
    ["Local (no es un cluster)", "Todo en un proceso: <i>master(\"local[*]\")</i>. Para aprender y probar."],
], anchos=[1.6, 4])
el.append(P("Apache Mesos fue deprecado en Spark 3.2 y eliminado en Spark 4.0" +
            L("Notas de la versión Spark 4.0.0", "https://spark.apache.org/releases/spark-release-4-0-0.html") +
            ". En Databricks no eliges cluster manager: la plataforma lo administra."))
el.append(figura(fig["modos"], "Figura 2. Modos de despliegue: dónde corre el driver.", 16))
el.append(P("El <b>modo de despliegue</b> (deploy mode) indica dónde corre el driver" +
            L("Apache Spark: Submitting Applications", "https://spark.apache.org/docs/latest/submitting-applications.html") +
            ". En modo <b>client</b>, el driver corre en la máquina que lanza la aplicación: ideal para trabajo "
            "interactivo, pero si esa máquina se apaga, la aplicación muere. En modo <b>cluster</b>, el driver corre "
            "dentro del cluster: ideal para producción. En modo <b>local</b>, todo corre en un solo proceso."))
el.append(codigo('''
spark-submit --master yarn --deploy-mode client  mi_app.py   # driver en tu máquina
spark-submit --master yarn --deploy-mode cluster mi_app.py   # driver en el cluster
spark-submit --master "local[4]" mi_app.py                   # 4 hilos, una máquina
'''))
el.append(caja("examen", "La sección <b>Using Spark Connect to Deploy Applications</b> (5 %) pide distinguir los "
                         "modos <b>client</b>, <b>cluster</b> y <b>local</b>. Recuerda: la diferencia es la "
                         "<b>ubicación del driver</b>."))

el.append(SALTO())
el.append(P("3. Ciclo de vida de una aplicación", "h1"))
el += lista([
    "Arranca el <b>driver</b> y crea la SparkSession.",
    "El driver pide recursos al <b>cluster manager</b>, que lanza los <b>executors</b>.",
    "El código se ejecuta: cada <b>transformación</b> solo agrega pasos al plan.",
    "Una <b>acción</b> crea un <b>job</b>: Catalyst optimiza el plan, el DAG Scheduler lo divide en "
    "<b>stages</b> y el Task Scheduler envía las <b>tasks</b> a los executors.",
    "Los executors procesan sus particiones y devuelven resultados o escriben datos.",
    "Al terminar (<i>spark.stop()</i>) se liberan los recursos. En Databricks no se llama a <i>spark.stop()</i>.",
], numerada=True)

el.append(SALTO())
el.append(P("4. Jobs, stages, tasks y el DAG", "h1"))
el.append(figura(fig["jerarquia"], "Figura 3. Una acción genera un job; el shuffle divide el job en stages; "
                 "cada stage tiene una tarea por partición.", 16))
el += tabla(["Concepto", "Definición", "Origen"], [
    ["<b>Job</b>", "Todo el trabajo para responder una acción.", "Cada acción (count, show, collect, write). "
     "Algunas operaciones lanzan jobs extra, como inferSchema."],
    ["<b>Stage</b>", "Conjunto de tareas que se ejecutan sin mover datos entre particiones.", "Se corta en cada shuffle."],
    ["<b>Task</b>", "Unidad mínima: aplica las operaciones del stage a una partición.", "Una por partición del stage."],
], anchos=[0.9, 2.5, 2.6])
el.append(P("El <b>DAG</b> (Directed Acyclic Graph) es el grafo de dependencias entre operaciones: <i>dirigido</i> "
            "porque fluye en un sentido y <i>acíclico</i> porque nunca vuelve atrás. El DAG Scheduler lo recorre y "
            "lo corta en stages en cada dependencia amplia (shuffle). Regla práctica: <b>stages ≈ shuffles + 1</b>" +
            L("Apache Spark: Web UI (Jobs y Stages)", "https://spark.apache.org/docs/latest/web-ui.html") + "."))
el.append(codigo('''
== Physical Plan ==                          (se lee de abajo hacia arriba)
HashAggregate(keys=[metodo_pago], functions=[sum(cantidad)])          Stage 1
+- Exchange hashpartitioning(metodo_pago, 200)    <-- SHUFFLE: fin del Stage 0
   +- HashAggregate(keys=[metodo_pago], functions=[partial_sum(cantidad)])
      +- Project [metodo_pago, cantidad]                               Stage 0
         +- Filter (canal = web)
            +- FileScan csv ... PushedFilters: [EqualTo(canal,web)]
'''))
el.append(caja("tip", "Spark hace una <b>agregación parcial</b> en cada partición antes del shuffle "
                      "(<i>partial_sum</i>). Así viajan muchos menos datos por la red."))

el.append(SALTO())
el.append(P("5. Evaluación perezosa en profundidad", "h1"))
el.append(P("Las transformaciones construyen un plan lógico. Al llegar una acción, el optimizador <b>Catalyst</b>" +
            L("Databricks Blog: Deep Dive into Spark SQL's Catalyst Optimizer",
              "https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html") +
            " lo lleva por cuatro fases: plan lógico sin resolver, plan analizado (valida columnas y tipos), plan "
            "optimizado (aplica reglas como <i>predicate pushdown</i>, poda de columnas o eliminación de "
            "<i>repartition</i> redundantes) y plan físico (elige algoritmos de join y agregación)."))
el += tabla(["Beneficio", "Ejemplo"], [
    ["Optimizar el plan completo", "Un filter escrito al final se aplica antes, cerca de la lectura."],
    ["Evitar trabajo innecesario", "Con limit(10) Spark no procesa todo el archivo."],
    ["Pipelining", "filter, select y withColumn se ejecutan en una sola pasada por partición."],
    ["Eliminar redundancias", "repartition(12).repartition(2) se reduce a un solo repartition(2)."],
], anchos=[1.6, 4])
el.append(P("<b>¿Cuándo aparecen los errores?</b> En Spark clásico, el análisis es inmediato: una columna "
            "inexistente falla al definir la transformación. En Spark Connect (y serverless) el análisis es "
            "perezoso y el error aparece en la primera acción" +
            L("Spark Connect Overview", "https://spark.apache.org/docs/latest/spark-connect-overview.html") +
            ". Los errores de datos (por ejemplo, conversiones inválidas en modo ANSI) siempre aparecen al ejecutar."))

el.append(SALTO())
el.append(P("6. Transformaciones narrow y wide", "h1"))
el.append(figura(fig["narrow_wide"], "Figura 4. Dependencias estrechas frente a dependencias amplias.", 16))
el += tabla(["Narrow (sin shuffle)", "Wide (con shuffle)"], [
    ["select, selectExpr, filter / where", "groupBy().agg(), groupBy().count()"],
    ["withColumn, withColumnRenamed, drop, cast", "join sin broadcast (SortMergeJoin)"],
    ["union, unionByName", "orderBy / sort"],
    ["coalesce (solo reduce particiones)", "distinct, dropDuplicates"],
    ["explode, sample, limit local", "repartition, funciones de ventana con partitionBy"],
], anchos=[1, 1])
el.append(caja("examen", "Trampas frecuentes: <b>union</b> es narrow; <b>coalesce</b> es narrow y solo reduce; "
                         "<b>repartition</b> siempre hace shuffle; un <b>join con una tabla pequeña</b> puede no tener "
                         "shuffle porque Spark usa <b>broadcast</b>."))

el.append(SALTO())
el.append(P("7. El shuffle", "h1"))
el.append(figura(fig["shuffle"], "Figura 5. En un shuffle, cada partición de salida recibe datos de todas las de entrada.", 16))
el.append(P("El shuffle redistribuye los datos para que las filas con la misma clave queden juntas. Es la operación "
            "más costosa porque combina <b>serialización</b>, <b>escritura en disco local</b> (shuffle write), "
            "<b>transferencia por red</b> y <b>lectura</b> (shuffle read)" +
            L("RDD Programming Guide: Shuffle operations", "https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations") + "."))
el += tabla(["Parámetro / mecanismo", "Detalle"], [
    ["spark.sql.shuffle.partitions", "Número de particiones tras un shuffle de DataFrames/SQL. Por defecto <b>200</b>."],
    ["Adaptive Query Execution (AQE)", "Activo por defecto desde Spark 3.2. Combina particiones pequeñas tras el shuffle, "
     "cambia a broadcast join en ejecución y divide particiones sesgadas" +
     L("Performance Tuning: Adaptive Query Execution", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution") + "."],
    ["Spill", "Si una partición no cabe en memoria durante el shuffle, se derrama a disco y la tarea se vuelve más lenta."],
], anchos=[1.8, 4])
el.append(P("Cómo reducir su costo", "h2"))
el += lista([
    "Filtrar y seleccionar columnas antes de agrupar o unir.",
    "Usar broadcast join cuando una tabla es pequeña.",
    "Evitar repartition innecesarios; para reducir particiones, coalesce.",
    "Ajustar spark.sql.shuffle.partitions o dejar que AQE lo haga.",
    "Vigilar el data skew: una clave enorme concentra el trabajo en una tarea.",
])

el.append(SALTO())
el.append(P("8. Introducción a la Spark UI", "h1"))
el.append(figura(fig["spark_ui"], "Figura 6. Pestañas principales de la Spark UI.", 16))
el += tabla(["Pregunta", "Pestaña"], [
    ["¿Qué acción tardó más?", "Jobs"],
    ["¿Hay una tarea mucho más lenta (skew)? ¿Cuánto shuffle hubo?", "Stages"],
    ["¿Se guardó el DataFrame en caché? ¿Cuánto ocupa?", "Storage"],
    ["¿Qué valor tiene spark.sql.shuffle.partitions?", "Environment"],
    ["¿Hay problemas de memoria, GC o executors perdidos? ¿Dónde están los logs?", "Executors"],
    ["¿Cómo se ejecutó cada operador de la consulta?", "SQL / DataFrame"],
], anchos=[4, 1.4])
el.append(P("En Spark local la UI está en <i>http://localhost:4040</i>. En Databricks con cluster clásico se abre "
            "desde <b>Spark Jobs → View</b> debajo de la celda, o desde <b>Compute → cluster → Spark UI</b>. En "
            "serverless se usa <b>Query profile</b>" +
            L("Databricks: Query profile", "https://docs.databricks.com/aws/en/sql/user/queries/query-profile") + "."))

el.append(SALTO())
el.append(P("9. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Revisa <i>explain()</i> y cuenta los <i>Exchange</i> antes de ejecutar consultas pesadas."))
el.append(caja("bien", "Ajusta el número de particiones a un múltiplo de los cores disponibles."))
el.append(caja("bien", "Usa modo cluster para producción y modo client para trabajo interactivo."))
el.append(caja("mal", "Encadenar repartition() por si acaso: cada uno es un shuffle completo."))
el.append(caja("mal", "Ordenar grandes volúmenes sin necesidad: orderBy es wide."))
el.append(caja("mal", "Llamar spark.stop() dentro de un notebook de Databricks."))
el.append(P("Resumen", "h2"))
el += lista([
    "Driver = planifica; executors = ejecutan y cachean; cluster manager = asigna recursos.",
    "Client: driver fuera del cluster; cluster: driver dentro; local: todo en un proceso.",
    "Acción → job → stages (cortados por shuffles) → tasks (una por partición).",
    "Narrow: mismo stage. Wide: shuffle y nuevo stage.",
    "spark.sql.shuffle.partitions = 200 por defecto; AQE combina particiones pequeñas.",
    "Spark UI: Stages para skew y shuffle, Executors para memoria y logs, Storage para caché.",
])

el.append(PageBreak())
el.append(P("10. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Controlador", "Driver", "Proceso que planifica y coordina la aplicación."],
    ["Ejecutor", "Executor", "Proceso que ejecuta tareas en un worker node."],
    ["Gestor del cluster", "Cluster manager", "Servicio que asigna recursos (YARN, Kubernetes, Standalone)."],
    ["Modo de despliegue", "Deploy mode", "Dónde corre el driver: client, cluster o local."],
    ["Trabajo", "Job", "Trabajo generado por una acción."],
    ["Etapa", "Stage", "Grupo de tareas sin shuffle intermedio."],
    ["Tarea", "Task", "Procesamiento de una partición."],
    ["Grafo acíclico dirigido", "DAG", "Grafo de dependencias entre operaciones."],
    ["Dependencia estrecha / amplia", "Narrow / wide dependency", "Sin shuffle / con shuffle."],
    ["Barajado", "Shuffle", "Redistribución de datos entre particiones por la red."],
    ["Derrame", "Spill", "Escritura temporal en disco por falta de memoria."],
    ["Ejecución adaptativa", "AQE", "Reoptimización del plan durante la ejecución."],
], anchos=[1.5, 1.5, 3])

el.append(P("11. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Cluster Mode Overview</i>. "
    "<link href='https://spark.apache.org/docs/latest/cluster-overview.html' color='#257de0'>spark.apache.org/docs/latest/cluster-overview.html</link>",
    "Apache Spark. <i>Submitting Applications</i>. "
    "<link href='https://spark.apache.org/docs/latest/submitting-applications.html' color='#257de0'>spark.apache.org/docs/latest/submitting-applications.html</link>",
    "Apache Spark. <i>Web UI</i>. <link href='https://spark.apache.org/docs/latest/web-ui.html' color='#257de0'>spark.apache.org/docs/latest/web-ui.html</link>",
    "Apache Spark. <i>Performance Tuning</i>. "
    "<link href='https://spark.apache.org/docs/latest/sql-performance-tuning.html' color='#257de0'>spark.apache.org/docs/latest/sql-performance-tuning.html</link>",
    "Damji, J. et al. (2020). <i>Learning Spark</i> (2.ª ed.). O'Reilly. Capítulos 1, 2 y 7.",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulos 2, 15 y 18.",
    "Zaharia, M. et al. (2012). <i>Resilient Distributed Datasets</i>. NSDI.",
])

construir(DESTINO, el, "Bloque 2 - Arquitectura de Apache Spark", "Bloque 2 · Arquitectura de Apache Spark")
