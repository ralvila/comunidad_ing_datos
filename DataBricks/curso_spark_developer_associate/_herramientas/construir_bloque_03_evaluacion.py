"""Construye la evaluación del Bloque 3 (Entorno de desarrollo) y su solucionario (dos PDF)."""
from pathlib import Path

from evaluacion import balancear, construir_evaluacion

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_entorno_desarrollo" / "B03_evaluacion"

PREGUNTAS = [
    {"tema": "SparkSession: getOrCreate",
     "pregunta": "Ya existe una SparkSession activa y se ejecuta <i>SparkSession.builder.appName(\"Otra\").getOrCreate()</i>. ¿Qué ocurre?",
     "opciones": [
         ("Se devuelve la sesión activa existente.",
          "getOrCreate() reutiliza la sesión activa; no crea una segunda."),
         ("Se crea una segunda SparkSession independiente.",
          "Eso no ocurre con getOrCreate(); para una sesión aislada existe newSession(), que comparte el mismo contexto."),
         ("Se lanza un error porque ya hay una sesión.",
          "No hay error: es el comportamiento esperado y es la forma recomendada de obtener la sesión."),
         ("La sesión anterior se detiene y se crea una nueva.",
          "getOrCreate() nunca detiene la sesión activa."),
     ], "correcta": 0, "resumen": "getOrCreate = reutilizar si existe, crear si no."},

    {"tema": "SparkSession: punto de entrada",
     "pregunta": "¿Cuál es el punto de entrada recomendado para trabajar con DataFrames y Spark SQL en PySpark?",
     "opciones": [
         ("SparkSession", "Desde Spark 2.0, SparkSession unifica SQLContext, HiveContext y el acceso a SparkContext."),
         ("SQLContext", "Es una API antigua, reemplazada por SparkSession."),
         ("SparkConf", "SparkConf solo guarda configuraciones; no ejecuta consultas."),
         ("RDD", "Un RDD es una estructura de datos, no un punto de entrada."),
     ], "correcta": 0},

    {"tema": "Modo local",
     "pregunta": "¿Cuántos hilos usa una aplicación creada con <i>master(\"local[3]\")</i>?",
     "fijar_orden": True,
     "opciones": [
         ("1", "Eso corresponde a master(\"local\")."),
         ("3", "local[N] usa N hilos en una sola máquina."),
         ("Todos los cores disponibles", "Eso corresponde a local[*]."),
         ("3 executors en un cluster", "El modo local no tiene cluster ni executors separados."),
     ], "correcta": 1},

    {"tema": "Configuración: prioridad",
     "pregunta": "<i>spark-defaults.conf</i> fija spark.sql.shuffle.partitions = 100, spark-submit usa --conf con 50 y el código hace <i>spark.conf.set(\"spark.sql.shuffle.partitions\", 10)</i>. ¿Qué valor usan las consultas siguientes?",
     "fijar_orden": True,
     "opciones": [
         ("10", "La configuración en el código tiene la mayor prioridad."),
         ("50", "spark-submit --conf queda por debajo de lo definido en el código."),
         ("100", "spark-defaults.conf tiene la prioridad más baja después del valor por defecto."),
         ("200", "200 es el valor por defecto, que solo se usa si nadie define la propiedad."),
     ], "correcta": 0},

    {"tema": "Configuración: estáticas",
     "pregunta": "¿Cuál de estas propiedades <b>no</b> se puede cambiar con <i>spark.conf.set</i> una vez iniciada la aplicación?",
     "opciones": [
         ("spark.executor.memory", "La memoria del executor se reserva cuando arranca el proceso: es estática."),
         ("spark.sql.shuffle.partitions", "Es una propiedad SQL de tiempo de ejecución."),
         ("spark.sql.autoBroadcastJoinThreshold", "Es una propiedad SQL de tiempo de ejecución."),
         ("spark.sql.session.timeZone", "Es una propiedad SQL de tiempo de ejecución."),
     ], "correcta": 0},

    {"tema": "Configuración: isModifiable",
     "pregunta": "¿Qué devuelve <i>spark.conf.isModifiable(\"spark.sql.shuffle.partitions\")</i>?",
     "opciones": [
         ("True, porque es una propiedad de tiempo de ejecución.",
          "isModifiable indica si la propiedad puede cambiarse en una sesión en marcha."),
         ("False, porque las particiones se fijan al arrancar.",
          "Las particiones de shuffle se pueden cambiar entre consultas."),
         ("El valor actual de la propiedad.", "Para el valor se usa spark.conf.get."),
         ("Un error, porque el método no existe.", "El método existe en RuntimeConfig."),
     ], "correcta": 0},

    {"tema": "Spark Connect: arquitectura",
     "pregunta": "En Spark Connect, ¿qué envía el cliente al servidor?",
     "opciones": [
         ("Planes lógicos no resueltos, serializados y enviados por gRPC.",
          "El cliente construye el plan y el servidor lo analiza, optimiza y ejecuta."),
         ("Bytecode de Java para que lo ejecuten los executors.",
          "El cliente es Python ligero; no genera bytecode de la JVM."),
         ("Los datos completos para que el servidor los procese.",
          "Los datos ya están en el almacenamiento; el cliente solo describe qué hacer."),
         ("Comandos SQL exclusivamente.",
          "También envía operaciones de la API de DataFrame, traducidas a un plan."),
     ], "correcta": 0},

    {"tema": "Spark Connect: limitaciones",
     "pregunta": "Un estudiante ejecuta <i>spark.sparkContext.parallelize([1, 2, 3])</i> en Databricks Free Edition y recibe un error. ¿Por qué?",
     "opciones": [
         ("Porque Free Edition usa cómputo serverless con Spark Connect, donde sparkContext y los RDD no están disponibles.",
          "En Spark Connect el driver está en el servidor; el cliente no tiene acceso al SparkContext."),
         ("Porque la lista tiene muy pocos elementos.", "El tamaño no tiene nada que ver."),
         ("Porque falta importar pyspark.", "spark ya existe en Databricks; el error es de arquitectura."),
         ("Porque parallelize solo acepta tuplas.", "parallelize acepta listas en Spark clásico."),
     ], "correcta": 0},

    {"tema": "Spark Connect: conexión",
     "pregunta": "¿Cómo se crea una SparkSession conectada a un servidor Spark Connect?",
     "opciones": [
         ("SparkSession.builder.remote(\"sc://host:15002\").getOrCreate()",
          "remote() recibe una URL con el esquema sc:// y el puerto (15002 por defecto)."),
         ("SparkSession.builder.master(\"connect://host\").getOrCreate()",
          "master() define el cluster manager en Spark clásico; Spark Connect usa remote()."),
         ("SparkContext(\"sc://host:15002\")", "SparkContext no existe en el cliente de Spark Connect."),
         ("spark.connect(\"host:15002\")", "Ese método no existe."),
     ], "correcta": 0},

    {"tema": "Spark Connect: ventajas",
     "pregunta": "¿Cuál es una ventaja de Spark Connect frente a Spark clásico?",
     "opciones": [
         ("El cliente puede actualizarse o fallar sin afectar al driver ni al cluster.",
          "Separar cliente y servidor aísla fallos y permite clientes ligeros en cualquier lugar."),
         ("Permite usar RDDs con mejor rendimiento.", "Spark Connect no expone la API de RDD."),
         ("Elimina la necesidad de executors.", "Los executors siguen ejecutando las tareas."),
         ("Ejecuta todas las consultas en el cliente.", "La ejecución ocurre en el servidor."),
     ], "correcta": 0},

    {"tema": "Instalación local",
     "pregunta": "Al ejecutar PySpark 4 en un computador aparece <i>UnsupportedClassVersionError</i>. ¿Cuál es la causa más probable?",
     "opciones": [
         ("Se está usando una versión de Java demasiado antigua (por ejemplo, Java 8 u 11).",
          "Spark 4 necesita Java 17 o superior."),
         ("Falta instalar pandas.", "pandas no afecta a la versión de clases de Java."),
         ("El archivo CSV está mal formado.", "Un CSV mal formado genera otro tipo de error, y al leer."),
         ("spark.sql.shuffle.partitions es demasiado alto.", "Una configuración no causa errores de versión de clases."),
     ], "correcta": 0},

    {"tema": "Instalación local",
     "pregunta": "¿Qué afirmación sobre <i>pip install pyspark</i> es correcta?",
     "opciones": [
         ("Instala la API de Python junto con los binarios de Spark necesarios para ejecutar en modo local.",
          "El paquete trae Spark; solo hace falta Java instalado."),
         ("Solo instala la API; siempre hay que descargar Spark aparte.",
          "No es necesario para practicar en local."),
         ("Instala también Java automáticamente.", "Java se instala por separado."),
         ("Solo funciona dentro de Databricks.", "Funciona en cualquier sistema con Java y Python."),
     ], "correcta": 0},

    {"tema": "Free Edition",
     "pregunta": "¿Qué tipo de cómputo ofrece Databricks Free Edition?",
     "opciones": [
         ("Solo cómputo serverless.", "Free Edition no permite clusters clásicos configurables."),
         ("Clusters clásicos con GPU.", "No hay clusters clásicos ni GPU para notebooks."),
         ("Un cluster clásico de un nodo, como Community Edition.", "Así funcionaba la antigua Community Edition, ya retirada."),
         ("Cualquier tipo de cluster, con límite de costo.", "Solo serverless, con cuotas de uso justo."),
     ], "correcta": 0},

    {"tema": "Free Edition",
     "pregunta": "¿Qué ocurre si se supera la cuota de uso justo en Databricks Free Edition?",
     "opciones": [
         ("El cómputo se apaga hasta el día siguiente, sin borrar datos ni configuraciones.",
          "La documentación indica que el cómputo se detiene por el resto del día (en casos extremos, del mes)."),
         ("Se borra el workspace.", "Los datos no se eliminan por superar la cuota."),
         ("Se cobra automáticamente a la tarjeta registrada.", "Free Edition no pide tarjeta ni cobra."),
         ("El notebook pasa a ejecutarse en modo local.", "No existe ese cambio automático."),
     ], "correcta": 0},

    {"tema": "Notebooks: comandos mágicos",
     "pregunta": "¿Qué hace <i>%run ./utilidades</i> en un notebook de Databricks?",
     "opciones": [
         ("Ejecuta el notebook utilidades en el mismo contexto: sus variables y funciones quedan disponibles.",
          "%run comparte el contexto; por eso se usa para cargar funciones comunes."),
         ("Ejecuta el notebook en un proceso aparte y solo devuelve un texto.",
          "Eso describe dbutils.notebook.run."),
         ("Instala el paquete utilidades desde PyPI.", "Eso sería %pip install."),
         ("Abre el notebook en otra pestaña.", "%run ejecuta, no abre."),
     ], "correcta": 0},

    {"tema": "Notebooks: comandos mágicos",
     "pregunta": "¿Por qué se recomienda ejecutar <i>%pip install</i> al inicio del notebook?",
     "opciones": [
         ("Porque reinicia el intérprete de Python y se pierden las variables definidas antes.",
          "Instalar al principio evita perder trabajo."),
         ("Porque solo funciona en la primera celda.", "Funciona en cualquier celda, pero reinicia Python."),
         ("Porque detiene la SparkSession para siempre.", "La sesión sigue disponible."),
         ("Porque borra los datos del Volume.", "No toca los datos."),
     ], "correcta": 0},

    {"tema": "Notebooks: display",
     "pregunta": "¿Qué afirmación sobre <i>display(df)</i> es correcta?",
     "opciones": [
         ("Es una función de los notebooks de Databricks que muestra una tabla interactiva; no existe en PySpark estándar.",
          "En Spark local se usa df.show()."),
         ("Es un método estándar de la API de DataFrame.", "El método estándar es show()."),
         ("Es una transformación perezosa.", "display ejecuta la consulta: actúa como una acción."),
         ("Guarda el DataFrame en un Volume.", "Solo lo muestra."),
     ], "correcta": 0},

    {"tema": "Datasets: formatos",
     "pregunta": "¿Cómo se lee un archivo Excel pequeño en PySpark sin librerías adicionales de Spark?",
     "opciones": [
         ("Con pandas.read_excel() y luego spark.createDataFrame().",
          "Spark no tiene un lector de Excel nativo; para archivos pequeños pandas es la vía simple."),
         ("Con spark.read.excel(ruta).", "Ese método no existe en Apache Spark."),
         ("Con spark.read.csv(ruta), porque Excel es un CSV.", "xlsx es un formato binario comprimido, no CSV."),
         ("Con spark.read.text(ruta).", "Leería bytes ilegibles línea por línea."),
     ], "correcta": 0},

    {"tema": "Datasets: CSV",
     "pregunta": "¿Qué ocurre si se lee un CSV con encabezado usando <i>spark.read.csv(ruta)</i> sin opciones?",
     "opciones": [
         ("La fila de encabezado se trata como datos y las columnas se llaman _c0, _c1, ... con tipo string.",
          "header e inferSchema son False por defecto."),
         ("Spark detecta el encabezado automáticamente.", "No: hay que indicar option(\"header\", True)."),
         ("Spark infiere los tipos numéricos.", "Sin inferSchema todo es string."),
         ("Se produce un error.", "La lectura funciona, pero con nombres y tipos genéricos."),
     ], "correcta": 0},

    {"tema": "Datasets: Parquet",
     "pregunta": "¿Por qué Parquet no necesita la opción inferSchema?",
     "opciones": [
         ("Porque el schema (nombres y tipos) se guarda dentro del archivo.",
          "Parquet es autodescriptivo: Spark lee el schema de los metadatos."),
         ("Porque todas las columnas son string.", "Parquet conserva los tipos con los que se escribió."),
         ("Porque Spark infiere los tipos leyendo todas las filas.", "No hace falta leer los datos para conocer el schema."),
         ("Porque Parquet es un formato de texto.", "Parquet es binario y columnar."),
     ], "correcta": 0},

    {"tema": "Configuración: zona horaria",
     "pregunta": "¿Qué efecto tiene <i>spark.conf.set(\"spark.sql.session.timeZone\", \"America/Bogota\")</i>?",
     "opciones": [
         ("Cambia la zona usada para interpretar cadenas sin zona y para mostrar timestamps en las consultas siguientes.",
          "Es una propiedad SQL de tiempo de ejecución que afecta la conversión de fechas."),
         ("Cambia la hora del sistema operativo del cluster.", "Solo afecta a la sesión de Spark."),
         ("Convierte los archivos guardados a la nueva zona.", "No modifica datos almacenados."),
         ("No tiene efecto hasta reiniciar el cluster.", "Se aplica de inmediato."),
     ], "correcta": 0},

    {"tema": "Buenas prácticas",
     "pregunta": "¿Cuál es una mala práctica en un notebook de Databricks?",
     "opciones": [
         ("Llamar spark.stop() al final del notebook.",
          "En Databricks la sesión la administra la plataforma; detenerla rompe el notebook."),
         ("Guardar rutas en variables al inicio.", "Es una buena práctica."),
         ("Usar getOrCreate() para obtener la sesión.", "Es portable y recomendado."),
         ("Devolver una configuración a su valor original después de un experimento.", "Es una buena práctica."),
     ], "correcta": 0},
]

PREGUNTAS = balancear(PREGUNTAS, semilla=3)

if __name__ == "__main__":
    construir_evaluacion(
        PREGUNTAS, DESTINO,
        titulo="Bloque 3", subtitulo="Entorno de desarrollo",
        encabezado="Bloque 3",
        nota_origen="Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen "
                    "(agosto 2026) y el estilo de los simuladores públicos. En el examen real las preguntas "
                    "están en inglés; por eso conservamos los términos técnicos en inglés.")
