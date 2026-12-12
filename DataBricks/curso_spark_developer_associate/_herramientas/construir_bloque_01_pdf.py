"""Construye la guía teórica en PDF del Bloque 1."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak, Spacer

from figuras_bloque_01 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_fundamentos_big_data_spark" / "B01_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))

el = []
el += portada("Bloque 1<br/>Fundamentos de Big Data y Apache Spark",
              "Guía teórica para principiantes",
              "Versión 1.1 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

# ---------------------------------------------------------------- Cómo usar
el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Esta guía acompaña al notebook <b>B01_teoria_fundamentos</b>. El notebook es para "
            "<i>practicar</i> (ejecutar código); esta guía es para <i>leer y repasar</i>. "
            "Ambos cubren los mismos temas, pero aquí encontrarás más diagramas, tablas de repaso "
            "y la bibliografía para profundizar."))
el += lista([
    "<b>Lee</b> la guía completa (aprox. 1 hora).",
    "<b>Practica</b> con el notebook en Databricks y resuelve los ejercicios.",
    "<b>Evalúate</b> con <b>B01_evaluacion.pdf</b>, cronometrándote: el examen real da unos "
    "2 minutos por pregunta.",
    "<b>Profundiza</b> con la bibliografía de la última sección.",
], numerada=True)
el.append(caja("nota", "Los <b>números azules en superíndice</b> remiten a las <b>notas al pie</b> de cada página, con enlaces para profundizar en los temas más complejos. Las cajas <b>EXAMEN</b> resumen lo que más se pregunta en la certificación. "
                       "Las cajas <b>TIP</b> son consejos prácticos y las de <b>CUIDADO</b> señalan "
                       "errores frecuentes."))

el.append(P("Sobre el examen", "h2"))
el += tabla(["Característica", "Detalle"], [
    ["Nombre", "Databricks Certified Associate Developer for Apache Spark"],
    ["Preguntas", "45 puntuadas, de opción múltiple (puede haber hasta 10 adicionales sin puntaje)"],
    ["Duración", "90 minutos"],
    ["Idioma", "Inglés. Todo el código del examen está en <b>Python</b>"],
    ["Costo", "200 USD (más impuestos)"],
    ["Modalidad", "En línea con supervisión, o en centro de evaluación. Sin material de apoyo"],
    ["Vigencia", "2 años"],
    ["Experiencia sugerida", "6 meses o más usando Spark (este curso busca acelerar ese camino)"],
], anchos=[1, 3])
el.append(figura(fig["pesos_examen"], "Figura 1. Distribución de preguntas por sección. "
                 "Fuente: guía oficial del examen, agosto de 2026.", 15))
el.append(caja("tip", "Más del 70 % del examen trata sobre <b>arquitectura, Spark SQL y la API de "
                      "DataFrames</b>. Este bloque construye el vocabulario que necesitarás para "
                      "todas esas secciones."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 1
el.append(P("1. El ecosistema moderno de datos", "h1"))
el.append(P("Las empresas generan datos en todas partes: ventas, aplicaciones móviles, sensores, "
            "redes sociales, sistemas contables. El <b>ecosistema de datos</b> es el conjunto de "
            "personas, procesos y herramientas que transforman esos datos crudos en "
            "información útil para tomar decisiones."))
el.append(P("1.1 Roles", "h2"))
el += tabla(["Rol", "Responsabilidad", "Herramientas"], [
    ["Ingeniero/a de datos", "Construir pipelines que extraen, limpian, transforman y cargan datos.",
     "Spark, SQL, Python, Databricks"],
    ["Analista de datos", "Responder preguntas de negocio y crear reportes.", "SQL, Power BI, Tableau"],
    ["Científico/a de datos", "Crear modelos estadísticos y de machine learning.", "Python, MLlib, scikit-learn"],
    ["Ingeniero/a de ML", "Desplegar y monitorear modelos en producción.", "MLflow, Model Serving"],
], anchos=[1.2, 2.6, 1.6])
el.append(P("1.2 OLTP vs OLAP", "h2"))
el.append(P("<b>OLTP</b> (procesamiento transaccional) atiende muchas operaciones pequeñas y "
            "rápidas: registrar una compra, actualizar un saldo. <b>OLAP</b> (procesamiento "
            "analítico) ejecuta pocas consultas, pero cada una recorre millones de filas: "
            "<i>ventas por país en los últimos tres años</i>. <b>Spark es un motor analítico (OLAP)</b>; "
            "no reemplaza a la base de datos de una aplicación."))
el.append(P("1.3 Warehouse, Lake y Lakehouse", "h2"))
el.append(figura(fig["arquitecturas"], "Figura 2. Evolución de las arquitecturas analíticas.", 16))
el.append(P("El <b>Lakehouse</b>" + L("Armbrust et al. (2021), Lakehouse: A New Generation of Open Platforms (CIDR)", "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf") + " combina el bajo costo y la flexibilidad del Data Lake con la "
            "confiabilidad del Data Warehouse. La pieza clave es un formato de tabla abierto con "
            "transacciones <b>ACID</b>: en Databricks es <b>Delta Lake</b>" + L("Documentación de Delta Lake en Databricks", "https://docs.databricks.com/aws/en/delta/") + " (también existe Apache "
            "Iceberg). ACID significa: <b>A</b>tomicidad (todo o nada), <b>C</b>onsistencia (los "
            "datos respetan las reglas), a<b>I</b>slamiento (las operaciones concurrentes no se "
            "estorban) y <b>D</b>urabilidad (lo confirmado no se pierde)."))
el.append(P("1.4 ETL vs ELT", "h2"))
el += lista([
    "<b>ETL</b> (Extract, Transform, Load): se transforma en un servidor intermedio y luego se carga. "
    "Enfoque tradicional.",
    "<b>ELT</b> (Extract, Load, Transform): se carga el dato crudo en la plataforma y se transforma "
    "allí aprovechando el cómputo distribuido. Enfoque típico del Lakehouse con Spark." + L("Glosario de Databricks: ETL", "https://www.databricks.com/glossary/extract-transform-load"),
])
el.append(P("1.5 Batch vs Streaming", "h2"))
el.append(P("El procesamiento <b>batch</b> trabaja con bloques de datos acumulados (por ejemplo, cada "
            "noche). El <b>streaming</b> procesa los datos a medida que llegan. En Spark, ambos se "
            "escriben con la <b>misma API de DataFrames</b>; Structured Streaming trata un flujo como "
            "una tabla que crece sin fin." + L("Structured Streaming Programming Guide", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html")))
el.append(P("1.6 Arquitectura Medallion" + L("Databricks: arquitectura medallion", "https://docs.databricks.com/aws/en/lakehouse/medallion"), "h2"))
el += tabla(["Capa", "Contenido", "Ejemplo"], [
    ["Bronce", "Datos crudos tal como llegan de la fuente.", "JSON de ventas sin modificar"],
    ["Plata", "Datos limpios, validados, sin duplicados y con tipos correctos.", "Tabla de ventas depurada"],
    ["Oro", "Agregados listos para el negocio.", "Ventas diarias por país y categoría"],
], anchos=[0.8, 2.6, 2])
el.append(caja("examen", "El examen no profundiza en arquitectura Medallion, pero sí espera que sepas "
                         "que Spark es un motor <b>analítico</b>, que procesa <b>batch y streaming con "
                         "la misma API</b> y que en Databricks las tablas son <b>Delta</b> por defecto."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 2
el.append(P("2. ¿Qué es Big Data?", "h1"))
el.append(P("<b>Big Data</b> describe conjuntos de datos tan grandes, rápidos o variados que no se "
            "pueden almacenar ni procesar de forma eficiente en una sola máquina con herramientas "
            "tradicionales. Se resume con las <b>5 V</b>" + L("Glosario de Databricks: Big Data", "https://www.databricks.com/glossary/big-data-analytics") + ":"))
el += tabla(["V", "Pregunta que responde", "Ejemplo"], [
    ["Volumen", "¿Cuántos datos hay?", "Petabytes de registros de navegación"],
    ["Velocidad", "¿A qué ritmo llegan?", "Miles de pagos con tarjeta por segundo"],
    ["Variedad", "¿Qué formatos tienen?", "Tablas, JSON, imágenes, audio, logs"],
    ["Veracidad", "¿Qué tan confiables son?", "Duplicados, nulos, errores de captura"],
    ["Valor", "¿Qué beneficio aportan?", "Detección de fraude, recomendaciones"],
], anchos=[0.9, 1.6, 2.4])
el.append(P("2.1 Estructura de los datos", "h2"))
el += lista([
    "<b>Estructurados:</b> esquema fijo de filas y columnas (CSV, tablas). Spark los maneja de forma nativa.",
    "<b>Semiestructurados:</b> estructura flexible y anidada (JSON, XML, Avro). Spark los lee y los "
    "convierte en DataFrames con columnas tipo <i>struct</i>, <i>array</i> y <i>map</i>.",
    "<b>No estructurados:</b> sin esquema (texto libre, imágenes, audio). Spark puede leerlos como "
    "texto o binarios.",
])
el.append(P("2.2 Los límites de una sola máquina", "h2"))
el.append(P("Supón que debes procesar un archivo de 2 TB en un portátil de 16 GB de RAM. El archivo "
            "no cabe en memoria, la lectura secuencial tarda más de una hora y, si el equipo falla a "
            "mitad del proceso, se pierde todo. Hay dos caminos para crecer:"))
el.append(figura(fig["escalado"], "Figura 3. Escalado vertical frente a escalado horizontal.", 16))
el.append(caja("examen", "Spark está diseñado para <b>escalar horizontalmente</b>: agregar nodos al "
                         "cluster. Una pregunta típica pide identificar esto como una de sus ventajas."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 3
el.append(P("3. Computación distribuida", "h1"))
el.append(P("La <b>computación distribuida</b> reparte un trabajo entre varias máquinas conectadas "
            "en red que colaboran como si fueran una sola. Spark sigue siempre el mismo patrón: "
            "<b>dividir</b> los datos en particiones, <b>procesar</b> cada partición en paralelo y "
            "<b>combinar</b> los resultados" + L("Apache Spark: Cluster Mode Overview", "https://spark.apache.org/docs/latest/cluster-overview.html") + "."))
el.append(figura(fig["particiones"], "Figura 4. Una tarea procesa una partición; el driver coordina y "
                 "recibe los resultados.", 16))
el += tabla(["Término (inglés)", "Significado"], [
    ["Cluster", "Conjunto de máquinas que trabajan juntas."],
    ["Node (nodo)", "Cada máquina del cluster."],
    ["Driver", "Proceso que coordina: crea el plan y reparte las tareas (Bloque 2)."],
    ["Executor", "Proceso en los nodos de trabajo que ejecuta las tareas y guarda datos (Bloque 2)."],
    ["Partition (partición)", "Fragmento de los datos. Es la unidad de paralelismo."],
    ["Task (tarea)", "Unidad mínima de trabajo: procesa <b>una</b> partición en <b>un</b> core (slot)."],
    ["Core / slot", "Hilo de ejecución disponible en un executor. Cuántos hay = cuántas tareas a la vez."],
    ["Shuffle", "Redistribución de datos entre particiones y nodos a través de la red. Es costosa." + L("RDD Programming Guide: Shuffle operations", "https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations")],
    ["Lineage (linaje)", "Registro de las transformaciones que generan un dato; permite recalcularlo."],
    ["Fault tolerance", "Capacidad de recuperarse de fallos recalculando solo lo perdido."],
], anchos=[1.3, 3.7])
el.append(P("3.1 Ejemplo numérico de paralelismo", "h2"))
el.append(P("Un DataFrame tiene <b>200 particiones</b> y el cluster tiene <b>2 executors con 4 cores "
            "cada uno</b> (8 slots). Spark ejecuta 8 tareas a la vez, por lo que necesita "
            "200 / 8 = <b>25 rondas</b> (<i>waves</i>). Si hubiera solo 4 particiones, 4 cores quedarían "
            "ociosos: <b>muy pocas particiones desperdician el cluster; demasiadas generan sobrecarga</b> "
            "de planificación. Lo estudiaremos a fondo en los Bloques 14 y 15." + L("Apache Spark: Tuning Spark, nivel de paralelismo", "https://spark.apache.org/docs/latest/tuning.html#level-of-parallelism")))
el.append(P("3.2 De MapReduce a Spark", "h2"))
el.append(figura(fig["linea_tiempo"], "Figura 5. Línea de tiempo del procesamiento distribuido.", 16))
el.append(P("<b>MapReduce</b>" + L("Dean y Ghemawat (2004), MapReduce: Simplified Data Processing on Large Clusters", "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/") + " (Google, 2004; Hadoop, 2006) divide el cálculo en una fase <i>map</i> "
            "y una fase <i>reduce</i>, y <b>escribe en disco</b> los resultados intermedios. Esto lo hace "
            "robusto pero lento para algoritmos iterativos y consultas interactivas. <b>Spark</b> "
            "(Berkeley, 2009) introdujo los RDDs" + L("Zaharia et al. (2012), Resilient Distributed Datasets (NSDI)", "https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia") + ", que mantienen los datos intermedios <b>en memoria</b> "
            "y recuerdan su linaje para tolerar fallos sin replicar todo en disco."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 4
el.append(P("4. ¿Por qué Apache Spark?", "h1"))
el.append(P("<b>Apache Spark</b> es un motor unificado de análisis, de código abierto, para procesar "
            "datos a gran escala de forma distribuida" + L("Apache Spark: página oficial", "https://spark.apache.org/") + ". La guía oficial del examen pide conocer "
            "<b>sus ventajas y sus retos</b>."))
el.append(P("4.1 Ventajas", "h2"))
el += tabla(["Ventaja", "Explicación"], [
    ["Velocidad", "Procesamiento en memoria, optimizador <b>Catalyst</b>" + L("Databricks Blog: Deep Dive into Spark SQL's Catalyst Optimizer", "https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html") + ", motor de ejecución "
                  "<b>Tungsten</b>" + L("Databricks Blog: Project Tungsten", "https://www.databricks.com/blog/2015/04/28/project-tungsten-bringing-spark-closer-to-bare-metal.html") + " y <b>Adaptive Query Execution</b>" + L("Apache Spark: Performance Tuning, Adaptive Query Execution", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution") + "."],
    ["Motor unificado", "SQL, batch, streaming, machine learning y grafos con un mismo motor y API."],
    ["Facilidad de uso", "APIs de alto nivel (DataFrames y SQL) en Python, Scala, Java, R y SQL."],
    ["Escalabilidad", "De un portátil (<i>local[*]</i>) a miles de nodos, sin cambiar el código."],
    ["Tolerancia a fallos", "Recalcula particiones perdidas usando el linaje."],
    ["Evaluación perezosa", "Acumula transformaciones y optimiza el plan completo antes de ejecutarlo."],
    ["Conectividad", "CSV, JSON, Parquet, ORC, Avro, Delta, JDBC, Kafka y muchas más fuentes."],
    ["Comunidad", "Proyecto Apache muy activo, disponible en todas las nubes."],
], anchos=[1.3, 3.7])
el.append(P("4.2 Retos", "h2"))
el += tabla(["Reto", "Explicación", "Dónde se estudia"], [
    ["Memoria", "Datos que no caben generan <i>spill</i> a disco u OutOfMemoryError.", "Bloques 13 y 16"],
    ["Shuffle", "Mover datos por la red (joins, agregaciones) es lo más costoso.", "Bloques 2 y 15"],
    ["Data skew", "Claves con muchos más datos producen tareas lentas que frenan el job." + L("AQE: optimización de skew joins", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#optimizing-skew-join"), "Bloque 15"],
    ["Small files", "Miles de archivos pequeños hacen lenta la lectura y el listado.", "Bloque 15"],
    ["Tuning", "Particiones, memoria y tamaño del cluster requieren criterio.", "Bloques 14 y 15"],
    ["Depuración", "Los errores ocurren en máquinas remotas; hay que leer la Spark UI y los logs.", "Bloque 16"],
    ["No transaccional", "No es para miles de actualizaciones puntuales por segundo (OLTP).", "Bloque 1"],
], anchos=[1.1, 3, 1.2])
el.append(caja("examen", "Ejemplo de pregunta: <i>Which of the following is a challenge of using Apache "
                         "Spark?</i> Respuestas correctas típicas: el costo del <b>shuffle</b>, el "
                         "<b>data skew</b>, la gestión de <b>memoria</b>. Trampas típicas: <i>\"Spark "
                         "cannot process streaming data\"</i> o <i>\"Spark only supports Scala\"</i> (falsas)."))
el.append(P("4.3 Comparación", "h2"))
el += tabla(["", "pandas", "Hadoop MapReduce", "Apache Spark"], [
    ["Ejecución", "Una máquina", "Distribuida", "Distribuida"],
    ["Datos intermedios", "Memoria", "Disco", "Memoria (y disco si hace falta)"],
    ["Lenguajes", "Python", "Java principalmente", "Python, SQL, Scala, Java, R"],
    ["Streaming", "No", "No", "Sí (Structured Streaming)"],
    ["Escala ideal", "MB a pocos GB", "TB a PB", "GB a PB"],
], anchos=[1.2, 1, 1.3, 1.7])
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 5
el.append(P("5. El ecosistema de Apache Spark", "h1"))
el.append(figura(fig["ecosistema"], "Figura 6. Módulos de Apache Spark.", 16))
el += tabla(["Módulo", "Descripción", "Importancia en el examen"], [
    ["Spark Core", "Motor base: planificación, memoria, tolerancia a fallos, API RDD.", "Arquitectura (20 %)"],
    ["Spark SQL y DataFrames", "Datos estructurados con SQL o con la API de DataFrames. Optimizado por Catalyst.",
     "SQL (20 %) y API (30 %)"],
    ["Structured Streaming", "Procesamiento de flujos con la API de DataFrames, en micro-lotes.", "10 %"],
    ["MLlib", "Machine learning distribuido (clasificación, regresión, clustering...)." + L("MLlib: Machine Learning Library Guide", "https://spark.apache.org/docs/latest/ml-guide.html"), "Conceptual"],
    ["GraphX", "Grafos; API basada en RDD, principalmente Scala.", "Conceptual"],
    ["Pandas API on Spark", "Sintaxis de pandas sobre datos distribuidos: <i>import pyspark.pandas as ps</i>." + L("Guía de usuario de Pandas API on Spark", "https://spark.apache.org/docs/latest/api/python/user_guide/pandas_on_spark/index.html"), "5 %"],
    ["Spark Connect", "Arquitectura cliente-servidor desacoplada; el cliente envía planes por gRPC." + L("Spark Connect Overview", "https://spark.apache.org/docs/latest/spark-connect-overview.html"), "5 %"],
], anchos=[1.4, 3, 1.3])
el.append(P("5.1 RDD, DataFrame y Dataset", "h2"))
el += tabla(["API", "Qué es", "Lenguajes", "¿Optimizada por Catalyst?"], [
    ["RDD", "Colección distribuida de objetos, de bajo nivel.", "Scala, Java, Python", "No"],
    ["DataFrame", "Datos en filas con columnas con nombre y tipo (como una tabla).", "Python, Scala, Java, R, SQL", "Sí"],
    ["Dataset", "DataFrame fuertemente tipado (objetos de una clase).", "<b>Solo Scala y Java</b>", "Sí"],
], anchos=[0.9, 2.4, 1.6, 1.1])
el.append(caja("examen", "En PySpark <b>no existe la API Dataset tipada</b>" + L("Spark SQL Guide: Datasets and DataFrames", "https://spark.apache.org/docs/latest/sql-programming-guide.html#datasets-and-dataframes") + "; solo DataFrames. En Scala, "
                         "<i>DataFrame</i> es un alias de <i>Dataset[Row]</i>."))
el.append(P("5.2 Lenguajes", "h2"))
el.append(P("Spark está escrito en <b>Scala</b> y corre sobre la JVM. Se puede usar desde Python "
            "(<b>PySpark</b>), Scala, Java, SQL y R (SparkR está deprecado desde Spark 4.0" + L("Notas de la versión Spark 4.0.0", "https://spark.apache.org/releases/spark-release-4-0-0.html") + "). "
            "Con la API de DataFrames, Python y Scala tienen prácticamente el mismo rendimiento, "
            "porque ambos generan el mismo plan que se ejecuta en la JVM. La excepción son las UDF "
            "de Python, que estudiaremos en el Bloque 12."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 6
el.append(P("6. Introducción a Databricks", "h1"))
el.append(P("<b>Databricks</b>" + L("Documentación de Databricks: introducción", "https://docs.databricks.com/aws/en/introduction/") + " es una plataforma de datos e inteligencia artificial en la nube, "
            "fundada en 2013 por los creadores de Apache Spark. Funciona sobre AWS, Microsoft Azure "
            "(Azure Databricks) y Google Cloud. Si Spark es el motor, Databricks es el vehículo "
            "completo: interfaz web, gestión de clusters, seguridad, gobierno de datos, orquestación "
            "y herramientas de IA."))
el += tabla(["Componente", "Descripción"], [
    ["Workspace", "Entorno web donde se organizan carpetas, notebooks, archivos y Git folders."],
    ["Notebooks", "Documentos interactivos con celdas de Python, SQL, Scala, R y Markdown."],
    ["Compute", "Clusters clásicos (eliges tamaño y tipo de máquinas) o serverless (gestionado por Databricks)."],
    ["Databricks Runtime", "Spark optimizado por Databricks junto con librerías preinstaladas."],
    ["Delta Lake", "Formato de tabla por defecto: ACID, historial de versiones (time travel), MERGE."],
    ["Unity Catalog", "Gobierno de datos con nombres de tres niveles: <i>catalogo.esquema.tabla</i>; "
                      "también gestiona volúmenes de archivos y permisos." + L("Documentación de Unity Catalog", "https://docs.databricks.com/aws/en/data-governance/unity-catalog/")],
    ["Lakeflow Jobs", "Programación y orquestación de procesos."],
    ["Git folders", "Integración con repositorios Git (GitHub, Azure DevOps, GitLab...)."],
    ["Databricks SQL", "SQL warehouses, consultas y dashboards."],
], anchos=[1.3, 3.7])
el.append(P("6.1 Opciones para practicar", "h2"))
el += lista([
    "<b>Databricks Free Edition</b>: gratuita, pensada para aprender. Reemplazó a la antigua "
    "Community Edition. Usa cómputo <b>serverless</b> y <b>Unity Catalog</b>." + L("Limitaciones de Databricks Free Edition", "https://docs.databricks.com/aws/en/getting-started/free-edition-limitations"),
    "<b>Prueba gratuita</b> en AWS, Azure o Google Cloud, con créditos por tiempo limitado.",
    "<b>Spark local</b>: <i>pip install pyspark</i> y Java 17 o superior. Es útil para practicar sin internet.",
])
el.append(caja("alerta", "El cómputo <b>serverless</b> usa <b>Spark Connect</b>. Por eso algunas APIs "
                         "de bajo nivel, como <i>spark.sparkContext</i> o los RDDs, no están disponibles" + L("Limitaciones del cómputo serverless", "https://docs.databricks.com/aws/en/compute/serverless/limitations") + ". "
                         "El examen sí puede preguntar por ellas, así que el curso las explica e indica "
                         "cuándo necesitas un cluster clásico o Spark local para probarlas."))
el.append(P("6.2 display() frente a show()", "h2"))
el.append(P("<b>df.show(n)</b> pertenece a Spark: imprime las primeras n filas como texto y funciona "
            "en cualquier entorno. <b>display(df)</b> es exclusivo de Databricks: muestra una tabla "
            "interactiva con opciones de gráficos. En el examen verás <i>show()</i>, nunca <i>display()</i>."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 7
el.append(P("7. Primeros pasos con PySpark", "h1"))
el.append(P("En Databricks ya existe un objeto <b>spark</b> (la <b>SparkSession</b>), que es el "
            "punto de entrada para leer datos, crear DataFrames y ejecutar SQL."))
el.append(codigo('''
from pyspark.sql import functions as F

ventas = (spark.read
          .option("header", True)
          .option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))

resumen = (ventas
    .filter(F.col("cantidad") >= 2)                                     # transformación
    .withColumn("total", F.col("cantidad") * F.col("precio_unitario"))  # transformación
    .groupBy("canal")                                                   # transformación
    .agg(F.round(F.sum("total"), 2).alias("ventas_totales")))           # transformación

resumen.show()                                                          # ACCIÓN
'''))
el.append(P("7.1 Transformaciones y acciones", "h2"))
el += tabla(["Transformaciones (perezosas, devuelven un DataFrame)", "Acciones (ejecutan un job)"], [
    ["select, selectExpr, filter / where", "show, display (Databricks)"],
    ["withColumn, withColumnRenamed, drop", "count, collect, take(n), first, head"],
    ["groupBy().agg(), join, union", "toPandas, foreach, foreachPartition"],
    ["orderBy / sort, distinct, dropDuplicates", "write...save / saveAsTable"],
    ["repartition, coalesce, limit", "reduce (en RDDs)"],
], anchos=[1, 1])
el.append(caja("examen", "Si un fragmento de código solo contiene transformaciones, <b>Spark no ejecuta "
                         "nada</b>. Las transformaciones construyen un plan; la primera acción lo "
                         "optimiza y lo ejecuta. Esto se llama <b>lazy evaluation</b>." + L("RDD Programming Guide: RDD Operations", "https://spark.apache.org/docs/latest/rdd-programming-guide.html#rdd-operations")))
el.append(P("7.2 Leer el plan con explain()", "h2"))
el.append(P("<i>df.explain()</i> imprime el <b>plan físico</b>. Se lee de abajo hacia arriba. Un nodo "
            "<b>Exchange</b> indica un shuffle; <b>BroadcastExchange</b> indica que una tabla pequeña "
            "se copia a todos los executors."))
el.append(codigo('''
== Physical Plan ==
AdaptiveSparkPlan isFinalPlan=false
+- HashAggregate(keys=[canal], functions=[sum(total)])
   +- Exchange hashpartitioning(canal, 8)            <-- shuffle por el groupBy
      +- HashAggregate(keys=[canal], functions=[partial_sum(total)])
         +- Project [canal, (cantidad * precio_unitario) AS total]
            +- Filter (isnotnull(cantidad) AND (cantidad >= 2))
               +- FileScan csv [canal,cantidad,precio_unitario] PushedFilters: [...]
'''))
el.append(P("Observa dos optimizaciones automáticas: Spark solo lee las 3 columnas necesarias "
            "(<b>column pruning</b>) y envía el filtro al lector de archivos (<b>predicate pushdown</b>, "
            "en <i>PushedFilters</i>)" + L("Armbrust et al. (2015), Spark SQL: Relational Data Processing in Spark (SIGMOD)", "https://people.csail.mit.edu/matei/papers/2015/sigmod_spark_sql.pdf") + ". Además, la agregación se hace en dos pasos: una suma parcial en "
            "cada partición y la suma final después del shuffle."))
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Capítulo 8
el.append(P("8. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Usa la API de DataFrames o SQL en lugar de RDDs: así aprovechas el optimizador Catalyst."))
el.append(caja("bien", "Importa las funciones con alias: <i>from pyspark.sql import functions as F</i>. "
                       "Con <i>import *</i> se ocultan funciones de Python como <i>sum</i>, <i>max</i> o <i>round</i>."))
el.append(caja("bien", "Trae al driver solo resultados pequeños: agregados, <i>limit</i>, <i>take</i>."))
el.append(caja("bien", "Revisa el plan con <i>explain()</i> cuando quieras entender qué hará Spark."))
el.append(caja("mal", "Usar <i>collect()</i> o <i>toPandas()</i> sobre millones de filas: todo viaja al "
                      "driver y puede causar un OutOfMemoryError."))
el.append(caja("mal", "Recorrer filas con bucles <i>for</i> de Python: se pierde el paralelismo."))
el.append(caja("mal", "Lanzar acciones innecesarias (<i>count()</i> \"para ver cómo va\"): cada acción "
                      "ejecuta un job completo."))
el.append(caja("mal", "Usar Spark como base de datos transaccional o para pocos MB que pandas maneja sin problema."))
el.append(P("Consejos para el examen", "h2"))
el += lista([
    "Aprende el vocabulario en inglés: <i>driver, executor, partition, task, stage, job, shuffle, "
    "lazy evaluation, transformation, action, lineage, fault tolerance, wide/narrow</i>.",
    "Lee <b>todas</b> las opciones: muchas preguntas tienen dos respuestas casi correctas.",
    "Desconfía de afirmaciones absolutas como <i>always</i>, <i>never</i> u <i>only</i>.",
    "Marca las preguntas dudosas y vuelve al final; no dejes ninguna sin responder (no se penalizan los errores).",
])
el.append(P("Resumen del bloque", "h2"))
el += lista([
    "Big Data se resume en las 5 V; la solución es escalar horizontalmente.",
    "Spark divide los datos en particiones; cada tarea procesa una partición en un core.",
    "Ventajas: velocidad, motor unificado, APIs sencillas, escalabilidad, tolerancia a fallos.",
    "Retos: memoria, shuffle, skew, archivos pequeños, tuning y depuración.",
    "Módulos: Spark SQL/DataFrames, Structured Streaming, MLlib, GraphX, Pandas API on Spark y Spark Connect, sobre Spark Core.",
    "En Python solo hay DataFrames; la API Dataset es de Scala y Java.",
    "Las transformaciones son perezosas; las acciones ejecutan jobs.",
    "Databricks es la plataforma gestionada creada por los autores de Spark.",
])
el.append(PageBreak())

# ---------------------------------------------------------------- Glosario
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés (como aparece en el examen)", "Definición breve"], [
    ["Acción", "Action", "Operación que dispara la ejecución y devuelve un resultado o escribe datos."],
    ["Transformación", "Transformation", "Operación perezosa que define un nuevo DataFrame."],
    ["Evaluación perezosa", "Lazy evaluation", "Spark espera a una acción para ejecutar el plan."],
    ["Partición", "Partition", "Fragmento de los datos procesado por una tarea."],
    ["Tarea", "Task", "Unidad de trabajo sobre una partición."],
    ["Etapa", "Stage", "Grupo de tareas que se ejecutan sin shuffle entre ellas."],
    ["Trabajo", "Job", "Conjunto de stages generado por una acción."],
    ["Barajado", "Shuffle", "Redistribución de datos entre particiones por la red."],
    ["Linaje", "Lineage", "Historial de transformaciones de un dato."],
    ["Tolerancia a fallos", "Fault tolerance", "Capacidad de recuperarse recalculando."],
    ["Sesgo de datos", "Data skew", "Distribución desigual de datos entre particiones."],
    ["Derrame a disco", "Spill", "Escritura temporal a disco cuando falta memoria."],
    ["Difusión", "Broadcast", "Envío de una copia de datos pequeños a todos los executors."],
], anchos=[1.2, 1.5, 3])
el.append(CondPageBreak(9 * cm))

# ---------------------------------------------------------------- Bibliografía
el.append(P("10. Bibliografía y recursos para profundizar", "h1"))
el.append(P("Documentación oficial", "h2"))
el += lista([
    "Databricks. <i>Databricks Certified Associate Developer for Apache Spark - Exam Guide</i> (agosto 2026). "
    "<link href='https://www.databricks.com/sites/default/files/2026-10/databricks-certified-associate-developer-apache-spark-exam-guide-august-2026.pdf' color='#257de0'>databricks.com (PDF)</link>",
    "Databricks. Página oficial de la certificación. "
    "<link href='https://www.databricks.com/learn/certification/apache-spark-developer-associate' color='#257de0'>databricks.com/learn/certification</link>",
    "Apache Spark. Documentación oficial. "
    "<link href='https://spark.apache.org/docs/latest/' color='#257de0'>spark.apache.org/docs/latest</link>",
    "Apache Spark. <i>Cluster Mode Overview</i>. "
    "<link href='https://spark.apache.org/docs/latest/cluster-overview.html' color='#257de0'>spark.apache.org/docs/latest/cluster-overview.html</link>",
    "Apache Spark. Documentación de PySpark. "
    "<link href='https://spark.apache.org/docs/latest/api/python/index.html' color='#257de0'>spark.apache.org/docs/latest/api/python</link>",
    "Databricks. Documentación general y Free Edition. "
    "<link href='https://docs.databricks.com/' color='#257de0'>docs.databricks.com</link>",
    "Databricks Academy (cursos gratuitos y pagos). "
    "<link href='https://www.databricks.com/learn/training' color='#257de0'>databricks.com/learn/training</link>",
])
el.append(P("Libros", "h2"))
el += lista([
    "Damji, J., Wenig, B., Das, T. y Lee, D. (2020). <i>Learning Spark: Lightning-Fast Data Analytics</i> "
    "(2.ª ed.). O'Reilly. Capítulos 1 y 2. Databricks ofrece una copia digital gratuita.",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Parte I.",
    "Shah, S. (2024). <i>Databricks Certified Associate Developer for Apache Spark Using Python</i>. Packt.",
])
el.append(P("Artículos académicos (para quien quiera ir a la fuente)", "h2"))
el += lista([
    "Dean, J. y Ghemawat, S. (2004). <i>MapReduce: Simplified Data Processing on Large Clusters</i>. OSDI.",
    "Zaharia, M. et al. (2010). <i>Spark: Cluster Computing with Working Sets</i>. HotCloud.",
    "Zaharia, M. et al. (2012). <i>Resilient Distributed Datasets: A Fault-Tolerant Abstraction for "
    "In-Memory Cluster Computing</i>. NSDI.",
    "Armbrust, M. et al. (2015). <i>Spark SQL: Relational Data Processing in Spark</i>. SIGMOD.",
    "Armbrust, M. et al. (2021). <i>Lakehouse: A New Generation of Open Platforms that Unify Data "
    "Warehousing and Advanced Analytics</i>. CIDR.",
])
el.append(P("Simuladores y práctica", "h2"))
el += lista([
    "Exámenes de práctica en Udemy (busca \"Databricks Certified Associate Developer for Apache Spark "
    "practice exams\"; revisa que estén actualizados a la guía de 2026, con Spark Connect y Structured Streaming).",
    "CertSafari: preguntas de práctica gratuitas. "
    "<link href='https://www.certsafari.com/databricks/developer-for-apache-spark-associate' color='#257de0'>certsafari.com</link>",
    "Este curso incluye una evaluación por bloque y un simulacro final con el formato del examen.",
])
el.append(Spacer(1, 10))
el.append(caja("nota", "Las preguntas de las evaluaciones de este curso son <b>originales</b>, escritas "
                       "siguiendo los objetivos de la guía oficial y el estilo de los simuladores públicos. "
                       "No reproducen preguntas reales del examen, lo que estaría prohibido por el acuerdo "
                       "de confidencialidad de Databricks."))

construir(DESTINO, el, "Bloque 1 - Fundamentos de Big Data y Apache Spark",
          "Bloque 1 · Fundamentos de Big Data y Apache Spark")
