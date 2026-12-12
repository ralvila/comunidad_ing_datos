"""Construye la guía teórica en PDF del Bloque 3 (entorno de desarrollo)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_03 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_entorno_desarrollo" / "B03_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 3<br/>Entorno de desarrollo", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Esta guía acompaña al notebook <b>B03_teoria_entorno</b>. Explica dónde y cómo practicar Spark, "
            "cómo funciona la SparkSession y cómo se configura el entorno. Los números azules en superíndice "
            "remiten a las <b>notas al pie</b>."))
el += tabla(["Tema", "Sección del examen", "Peso"], [
    ["SparkSession, configuración", "Apache Spark Architecture and Components", "20 %"],
    ["Spark clásico frente a Spark Connect", "Using Spark Connect to Deploy Applications", "5 %"],
    ["Modo local, master(), deploy modes", "Using Spark Connect to Deploy Applications", "5 %"],
    ["Notebooks, Free Edition, datasets", "Base práctica para todas las secciones", "-"],
], anchos=[2.4, 2.6, 0.8])

el.append(P("1. ¿Dónde practicar Spark?", "h1"))
el.append(figura(fig["opciones"], "Figura 1. Las tres opciones de entorno del curso.", 16))
el += tabla(["Opción", "Ventajas", "Limitaciones"], [
    ["Spark local", "Gratis, control total, Spark UI completa, sparkContext y RDDs disponibles",
     "Una sola máquina; hay que instalar Java y Python"],
    ["Databricks Free Edition", "Gratis, sin instalación, Unity Catalog, igual a la plataforma real",
     "Solo serverless, cuotas de uso justo, uso no comercial, sin R ni Scala" +
     L("Databricks: Free Edition limitations", "https://docs.databricks.com/aws/en/getting-started/free-edition-limitations")],
    ["Azure Databricks", "Clusters configurables, seguridad y gobierno empresarial", "De pago; requiere suscripción"],
], anchos=[1.4, 2.6, 2.6])
el.append(caja("alerta", "<b>Community Edition ya no existe.</b> Fue reemplazada por Free Edition en 2025. Si un "
                         "tutorial antiguo la menciona, sigue el tutorial del curso "
                         "(<i>00_inicio/Tutorial_Databricks_Free_Edition.pdf</i>)."))

el.append(SALTO())
el.append(P("2. Instalación local", "h1"))
el.append(P("Spark corre sobre la JVM; PySpark es la API de Python que se comunica con ella. Por eso necesitas "
            "Java y Python" + L("PySpark: Installation", "https://spark.apache.org/docs/latest/api/python/getting_started/install.html") + "."))
el += tabla(["Componente", "Versión (diciembre 2026)", "Verificación"], [
    ["Java (JDK)", "17 o 21 (Spark 4.2+ también admite 25)", "java -version"],
    ["Python", "3.11 o superior (PySpark 4.3 lo exige)", "python --version"],
    ["PySpark", "Última 4.x", "import pyspark; pyspark.__version__"],
], anchos=[1.3, 2.6, 2.3])
el.append(codigo('''
python -m venv .venv-spark
source .venv-spark/bin/activate        # Windows: .venv-spark\\Scripts\\activate
pip install "pyspark[sql,pandas_on_spark]" jupyterlab openpyxl
python -c "import pyspark; print(pyspark.__version__)"
'''))
el.append(P("<i>pip install pyspark</i> incluye los binarios de Spark. Solo necesitas descargar Spark completo si "
            "vas a usar <i>spark-submit</i>, <i>spark-shell</i> o montar un cluster Standalone."))
el += tabla(["Error", "Causa", "Solución"], [
    ["JAVA_GATEWAY_EXITED", "Java ausente o JAVA_HOME incorrecto", "Instalar JDK 17/21, definir JAVA_HOME"],
    ["UnsupportedClassVersionError", "Java 8 u 11", "Actualizar a JDK 17 o 21"],
    ["Python worker failed to connect back", "Pythons distintos en driver y workers", "Definir PYSPARK_PYTHON"],
    ["Avisos de winutils.exe (Windows)", "Spark busca utilidades de Hadoop", "Usar WSL2 o instalar winutils"],
], anchos=[2.0, 2.0, 2.2])

el.append(SALTO())
el.append(P("3. Spark clásico y Spark Connect", "h1"))
el.append(figura(fig["connect"], "Figura 2. En Spark clásico Python y la JVM del driver conviven; en Spark Connect "
                 "un cliente ligero envía planes al servidor.", 16))
el.append(P("Desde Spark 3.4 existe <b>Spark Connect</b>, una arquitectura cliente-servidor: el cliente construye "
            "<b>planes lógicos no resueltos</b>, los envía por <b>gRPC</b> y recibe los resultados en formato "
            "<b>Apache Arrow</b>" + L("Spark Connect Overview", "https://spark.apache.org/docs/latest/spark-connect-overview.html") +
            ". El servidor aloja al driver. Consecuencias: no hay <i>sparkContext</i> ni RDDs, el cliente puede "
            "actualizarse sin tocar el cluster y una caída del cliente no tumba al driver."))
el.append(codigo('''
from pyspark.sql import SparkSession
spark = SparkSession.builder.remote("sc://mi-servidor:15002").getOrCreate()
'''))
el.append(caja("examen", "Databricks <b>serverless</b> y <b>Databricks Connect</b> usan Spark Connect. Pregunta típica: "
                         "¿por qué falla <i>spark.sparkContext</i>? Porque en Spark Connect el driver está en el "
                         "servidor y el cliente solo envía planes."))

el.append(SALTO())
el.append(P("4. Databricks Free Edition y Azure Databricks", "h1"))
el += tabla(["Concepto de Spark", "En Free Edition (serverless)", "En Azure Databricks (cluster clásico)"], [
    ["Cluster manager, executors", "Invisibles", "Eliges tipo y número de máquinas"],
    ["Spark UI", "Query profile por celda", "Spark UI completa"],
    ["sparkContext / RDD", "No disponibles", "Disponibles (modo de acceso dedicado)"],
    ["spark.conf.set", "Solo propiedades permitidas", "Cualquier propiedad SQL"],
    ["Archivos", "Volumes de Unity Catalog", "Volumes, ubicaciones externas"],
], anchos=[1.6, 2.2, 2.4])
el.append(P("<b>Azure Databricks</b> es un servicio de primera parte de Microsoft Azure" +
            L("Microsoft Learn: ¿Qué es Azure Databricks?", "https://learn.microsoft.com/es-es/azure/databricks/introduction/") +
            ". Se crea un recurso desde el portal de Azure y se abre con <i>Launch Workspace</i>. El <b>plano de "
            "control</b> (interfaz, notebooks, jobs) lo administra Databricks; el <b>plano de cómputo</b> corre en "
            "serverless o en máquinas de tu suscripción."))
el.append(caja("tip", "En clusters clásicos activa siempre <b>auto-termination</b> para no pagar por máquinas "
                      "encendidas sin uso."))

el.append(SALTO())
el.append(P("5. La SparkSession", "h1"))
el.append(codigo('''
from pyspark.sql import SparkSession
spark = (SparkSession.builder
         .appName("MiAplicacion")
         .master("local[4]")
         .config("spark.sql.shuffle.partitions", "8")
         .getOrCreate())
'''))
el += tabla(["Elemento", "Descripción"], [
    ["builder", "Configura la sesión antes de crearla"],
    ["appName()", "Nombre visible en la Spark UI"],
    ["master()", "local, local[N], local[*], spark://host:7077, yarn, k8s://..."],
    ["remote()", "URL sc:// de un servidor Spark Connect (no se combina con master)"],
    ["config()", "Define una propiedad"],
    ["getOrCreate()", "Devuelve la sesión activa o crea una nueva" +
     L("PySpark API: SparkSession", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/spark_session.html")],
    ["spark.conf", "get, set, unset, isModifiable"],
    ["spark.catalog", "currentCatalog, currentDatabase, listTables, cacheTable..."],
    ["spark.stop()", "Detiene la sesión; nunca en Databricks"],
], anchos=[1.5, 4.5])
el.append(caja("examen", "<i>getOrCreate()</i> no crea una segunda sesión si ya hay una activa. Las propiedades "
                         "<b>estáticas</b> pasadas a un builder cuando la sesión ya existe se ignoran."))

el.append(SALTO())
el.append(P("6. Configuración del entorno", "h1"))
el.append(figura(fig["prioridad"], "Figura 3. Prioridad de las fuentes de configuración.", 14))
el.append(P("Spark tiene cientos de propiedades" +
            L("Apache Spark: Configuration", "https://spark.apache.org/docs/latest/configuration.html") +
            ". Las <b>estáticas</b> (<i>spark.executor.memory</i>, <i>spark.executor.cores</i>, "
            "<i>spark.driver.memory</i>) se fijan al arrancar la aplicación. Las <b>de tiempo de ejecución</b> "
            "(<i>spark.sql.shuffle.partitions</i>, <i>spark.sql.autoBroadcastJoinThreshold</i>, "
            "<i>spark.sql.session.timeZone</i>) se cambian con <i>spark.conf.set</i>. "
            "<i>spark.conf.isModifiable(clave)</i> indica a qué grupo pertenece."))
el.append(caja("alerta", "En serverless solo un subconjunto de propiedades se puede leer o cambiar; las demás "
                         "devuelven <i>CONFIG_NOT_AVAILABLE</i>" +
               L("Databricks: Spark properties on serverless", "https://docs.databricks.com/aws/en/spark/conf#serverless") + "."))

el.append(SALTO())
el.append(P("7. Notebooks de Databricks", "h1"))
el += tabla(["Comando", "Uso"], [
    ["%python / %sql", "Lenguaje de la celda (Scala y R no están en Free Edition)"],
    ["%md", "Texto en Markdown"],
    ["%run ./notebook", "Ejecuta otro notebook en el mismo contexto (comparte variables)"],
    ["%pip install paquete", "Instala librerías (al inicio: reinicia Python)"],
    ["%sh", "Shell en el driver (limitado en serverless)"],
    ["%fs", "Atajo de dbutils.fs"],
], anchos=[1.8, 4.2])
el.append(P("<b>display(df)</b> muestra tablas interactivas y gráficos. <b>dbutils</b> ofrece utilidades de archivos, "
            "secretos, widgets y orquestación de notebooks" +
            L("Databricks: notebooks", "https://docs.databricks.com/aws/en/notebooks/notebooks-code") +
            ". Ninguno de los dos existe en Spark local."))

el.append(SALTO())
el.append(P("8. Datasets del curso", "h1"))
el += tabla(["Archivo", "Formato", "Filas", "Notas"], [
    ["csv/clientes.csv", "CSV", "500", "Nulos en email y edad"],
    ["csv/tiendas.csv", "CSV", "20", "Tabla pequeña"],
    ["csv/ventas.csv", "CSV", "20 000", "id_tienda nulo en web/app; skew en un cliente"],
    ["json/productos.json", "JSON Lines", "60", "struct proveedor, array etiquetas"],
    ["parquet/ventas.parquet", "Parquet", "20 000", "fecha_hora guardada como string"],
    ["excel/tiendas.xlsx", "Excel", "20", "Leer con pandas + openpyxl"],
    ["texto/spark_frases.txt", "Texto", "25", "Para word count"],
], anchos=[2.0, 1.1, 0.8, 2.6])
el.append(codigo('''
spark.read.option("header", True).option("inferSchema", True).csv(ruta_csv)
spark.read.json(ruta_json)
spark.read.parquet(ruta_parquet)
spark.read.text(ruta_txt)
spark.createDataFrame(pandas.read_excel(ruta_xlsx))
'''))

el.append(SALTO())
el.append(P("9. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Un entorno virtual por proyecto y la versión de PySpark fijada."))
el.append(caja("bien", "Usar getOrCreate(): el mismo código sirve en local y en Databricks."))
el.append(caja("bien", "Devolver las configuraciones a su valor original después de un experimento."))
el.append(caja("mal", "Llamar spark.stop() en un notebook de Databricks."))
el.append(caja("mal", "Escribir código nuevo con sparkContext o RDDs: no funciona en Spark Connect."))
el.append(caja("mal", "Ejecutar %pip a mitad del notebook: reinicia Python y borra variables."))
el.append(P("Resumen", "h2"))
el += lista([
    "Local (Java 17/21 + Python 3.11+), Free Edition (gratis, serverless) o Azure Databricks (empresarial).",
    "SparkSession.builder...getOrCreate() reutiliza la sesión activa.",
    "Spark Connect: cliente ligero, planes por gRPC, sin sparkContext.",
    "Prioridad: código > spark-submit --conf > spark-defaults.conf > defecto.",
    "Estáticas al arrancar; SQL con spark.conf.set.",
])

el.append(PageBreak())
el.append(P("10. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Sesión de Spark", "SparkSession", "Punto de entrada a DataFrames y SQL"],
    ["Constructor", "Builder", "Objeto que configura la sesión antes de crearla"],
    ["Entorno virtual", "Virtual environment", "Instalación aislada de Python"],
    ["Cómputo sin servidor", "Serverless compute", "Cómputo administrado que arranca en segundos"],
    ["Comando mágico", "Magic command", "Instrucción %... de un notebook"],
    ["Volumen", "Volume", "Espacio de archivos gobernado por Unity Catalog"],
    ["Configuración estática", "Static configuration", "Se fija al arrancar la aplicación"],
    ["Configuración de ejecución", "Runtime configuration", "Se cambia con spark.conf.set"],
    ["Apagado automático", "Auto-termination", "Detiene un cluster inactivo"],
], anchos=[1.7, 1.7, 2.6])

el.append(P("11. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Installation</i>. <link href='https://spark.apache.org/docs/latest/api/python/getting_started/install.html' color='#257de0'>spark.apache.org/docs/latest/api/python/getting_started/install.html</link>",
    "Apache Spark. <i>Spark Connect Overview</i>. <link href='https://spark.apache.org/docs/latest/spark-connect-overview.html' color='#257de0'>spark.apache.org/docs/latest/spark-connect-overview.html</link>",
    "Apache Spark. <i>Configuration</i>. <link href='https://spark.apache.org/docs/latest/configuration.html' color='#257de0'>spark.apache.org/docs/latest/configuration.html</link>",
    "Databricks. <i>Free Edition</i>. <link href='https://docs.databricks.com/aws/en/getting-started/free-edition' color='#257de0'>docs.databricks.com/aws/en/getting-started/free-edition</link>",
    "Microsoft. <i>Documentación de Azure Databricks</i>. <link href='https://learn.microsoft.com/es-es/azure/databricks/' color='#257de0'>learn.microsoft.com/es-es/azure/databricks</link>",
    "Damji, J. et al. (2020). <i>Learning Spark</i> (2.ª ed.). O'Reilly. Capítulos 1 y 2.",
])

construir(DESTINO, el, "Bloque 3 - Entorno de desarrollo", "Bloque 3 · Entorno de desarrollo")
