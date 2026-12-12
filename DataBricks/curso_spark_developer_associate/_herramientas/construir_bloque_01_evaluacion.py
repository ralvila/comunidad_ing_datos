"""Construye la evaluación del Bloque 1 y su solucionario (dos PDF)."""
from pathlib import Path

from evaluacion import balancear, construir_evaluacion

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_fundamentos_big_data_spark" / "B01_evaluacion"

# La opción correcta se escribe siempre primero (correcta=0); balancear() la reubica.
PREGUNTAS = [
    {"tema": "Arquitectura: qué es Spark",
     "pregunta": "¿Cuál de las siguientes afirmaciones describe mejor a Apache Spark?",
     "opciones": [
         ("Un motor unificado de análisis para procesamiento distribuido de datos a gran escala.",
          "Es la definición oficial: Spark es un motor de cómputo que reparte el trabajo en un cluster y sirve para SQL, batch, streaming y ML."),
         ("Una base de datos relacional optimizada para transacciones (OLTP).",
          "Spark no almacena datos ni gestiona transacciones fila a fila; es un motor analítico (OLAP)."),
         ("Un sistema de archivos distribuido que reemplaza a HDFS.",
          "Spark no es almacenamiento: lee y escribe en HDFS, S3, ADLS, GCS o volúmenes, pero no los reemplaza."),
         ("Una herramienta de visualización de datos para tableros de negocio.",
          "Eso describe a Power BI o Tableau. Spark puede alimentar esas herramientas, pero no es una herramienta de BI."),
     ], "correcta": 0, "resumen": "Spark = motor de cómputo distribuido y unificado, no almacenamiento ni base de datos."},

    {"tema": "Arquitectura: ventajas de Spark",
     "pregunta": "¿Cuál es la principal razón por la que Spark suele ser más rápido que Hadoop MapReduce?",
     "opciones": [
         ("Mantiene los resultados intermedios en memoria siempre que puede, en vez de escribirlos en disco entre cada paso.",
          "MapReduce escribe a disco entre map y reduce; Spark encadena operaciones en memoria y además optimiza el plan completo."),
         ("Spark está escrito en Python, que es más rápido que Java.",
          "Falso dos veces: Spark está escrito en Scala (JVM), y Python no es más rápido que Java."),
         ("Spark no necesita un cluster: siempre corre en una sola máquina.",
          "Spark puede correr en local, pero su propósito es distribuir el trabajo en un cluster."),
         ("Spark replica tres veces cada dato para leerlo en paralelo.",
          "La replicación triple es una característica de HDFS (almacenamiento), no la causa de la velocidad de Spark."),
     ], "correcta": 0, "resumen": "Memoria + optimización del plan = velocidad."},

    {"tema": "Arquitectura: retos de Spark",
     "pregunta": "¿Cuál de las siguientes opciones es un <b>reto</b> (challenge) conocido al trabajar con Apache Spark?",
     "opciones": [
         ("Las operaciones que provocan shuffle pueden ser costosas porque mueven datos por la red.",
          "El shuffle serializa datos, los escribe a disco y los envía entre executors: es la operación más cara de Spark."),
         ("Spark no puede leer archivos Parquet.",
          "Parquet es uno de los formatos nativos de Spark y el más recomendado para análisis."),
         ("Spark solo admite el lenguaje Scala.",
          "Spark ofrece APIs en Python, SQL, Scala, Java y R. El examen es completamente en Python."),
         ("Spark no puede procesar datos en streaming.",
          "Structured Streaming es un módulo oficial de Spark y vale el 10 % del examen."),
     ], "correcta": 0, "resumen": "Retos reales: shuffle, memoria, skew, archivos pequeños, tuning, depuración."},

    {"tema": "Troubleshooting y tuning: data skew",
     "pregunta": "En un DataFrame, el 40 % de las filas tiene el mismo valor de <i>id_cliente</i>. Al agrupar por <i>id_cliente</i>, una tarea tarda mucho más que el resto. ¿Cómo se llama este problema?",
     "opciones": [
         ("Data skew (sesgo de datos).",
          "Una clave concentra muchos más datos, su partición queda enorme y su tarea se vuelve el cuello de botella."),
         ("Lazy evaluation.",
          "La evaluación perezosa es la forma en que Spark difiere la ejecución hasta una acción; no causa tareas desbalanceadas."),
         ("Predicate pushdown.",
          "Es una optimización que envía los filtros al lector de datos para leer menos; no es un problema."),
         ("Column pruning.",
          "Es una optimización que lee solo las columnas necesarias; no es un problema."),
     ], "correcta": 0, "resumen": "Tarea mucho más lenta que las demás en la misma etapa = sospecha de skew."},

    {"tema": "Arquitectura: escalabilidad",
     "pregunta": "¿Qué significa que Spark escale <b>horizontalmente</b>?",
     "opciones": [
         ("Que se puede aumentar la capacidad agregando más nodos al cluster.",
          "Escalar horizontalmente (scale out) es sumar máquinas que trabajan en paralelo: la filosofía de Spark."),
         ("Que solo puede crecer comprando una máquina con más memoria.",
          "Eso es escalar verticalmente (scale up), que tiene un límite físico y un costo creciente."),
         ("Que las tablas solo pueden crecer en número de columnas.",
          "El término no se refiere a la forma de las tablas sino a la infraestructura de cómputo."),
         ("Que procesa los datos fila por fila de izquierda a derecha.",
          "No tiene relación con el escalado; además Spark procesa particiones en paralelo, no fila por fila en orden."),
     ], "correcta": 0},

    {"tema": "Arquitectura: jerarquía de ejecución",
     "pregunta": "En Spark, ¿cuál es la relación entre una <b>tarea (task)</b> y una <b>partición</b>?",
     "opciones": [
         ("Una tarea procesa exactamente una partición.",
          "La tarea es la unidad mínima de trabajo: aplica las operaciones de una etapa a una partición, en un core."),
         ("Una tarea procesa todas las particiones de un DataFrame.",
          "Si fuera así no habría paralelismo. Hay tantas tareas como particiones en cada etapa."),
         ("Una partición se divide entre todas las tareas disponibles.",
          "Es al revés: la partición es indivisible para una tarea; cada tarea toma una partición completa."),
         ("No hay relación: las tareas solo se usan en streaming.",
          "Las tareas existen en todo procesamiento de Spark, batch o streaming."),
     ], "correcta": 0, "resumen": "1 tarea = 1 partición = 1 core (slot) durante su ejecución."},

    {"tema": "Arquitectura: particionamiento",
     "pregunta": "Un DataFrame tiene 12 particiones. El cluster tiene 2 executors con 3 cores cada uno. Suponiendo tareas de igual duración, ¿cuántas rondas (waves) de tareas se necesitan en esa etapa?",
     "opciones": [
         ("1", "Solo habría 1 ronda si hubiera al menos 12 slots; aquí hay 6."),
         ("2", "2 executors × 3 cores = 6 slots; 12 tareas / 6 slots = 2 rondas."),
         ("4", "Saldría si hubiera 3 slots; aquí hay 6."),
         ("12", "Saldría si se ejecutara una tarea a la vez, pero hay 6 slots en paralelo."),
     ], "correcta": 1, "fijar_orden": True,
     "resumen": "Rondas = particiones / (executors × cores por executor), redondeando hacia arriba."},

    {"tema": "Arquitectura: DataFrames y Datasets",
     "pregunta": "¿Cuál de las siguientes afirmaciones sobre la API <b>Dataset</b> es correcta?",
     "opciones": [
         ("Es una API fuertemente tipada disponible en Scala y Java, pero no en Python.",
          "Python es de tipado dinámico, por eso PySpark solo ofrece DataFrames. En Scala, DataFrame = Dataset[Row]."),
         ("Está disponible en Python y es la forma recomendada de trabajar en PySpark.",
          "En PySpark no existe la API Dataset tipada; lo recomendado es la API de DataFrames."),
         ("Es la API de más bajo nivel de Spark, anterior a los RDDs.",
          "La API de más bajo nivel es RDD. Datasets llegaron después (Spark 1.6/2.0) y se optimizan con Catalyst."),
         ("Solo puede usarse con Structured Streaming.",
          "Datasets se usan en batch y en streaming, en Scala y Java."),
     ], "correcta": 0},

    {"tema": "Arquitectura: módulos de Spark",
     "pregunta": "¿Qué módulo de Spark procesa flujos de datos continuos usando la misma API de DataFrames?",
     "opciones": [
         ("Structured Streaming", "Trata un flujo como una tabla que crece sin fin y reutiliza la API de DataFrames y SQL."),
         ("MLlib", "Es la librería de machine learning; no está diseñada para ingerir flujos."),
         ("GraphX", "Es para procesamiento de grafos, basado en RDDs."),
         ("Spark Core", "Es el motor base sobre el que corren todos los módulos, pero no es la API de streaming."),
     ], "correcta": 0},

    {"tema": "Pandas API on Spark: ventajas",
     "pregunta": "Un analista acostumbrado a pandas quiere escalar su código a datos distribuidos cambiando lo menos posible su sintaxis. ¿Qué módulo es el más adecuado?",
     "opciones": [
         ("Pandas API on Spark (pyspark.pandas)", "Ofrece una API casi igual a pandas (import pyspark.pandas as ps) pero ejecuta de forma distribuida."),
         ("GraphX", "Sirve para grafos y no se usa desde Python."),
         ("Spark Connect", "Es una arquitectura cliente-servidor; no cambia la sintaxis que se usa para manipular datos."),
         ("MLlib", "Es para machine learning, no para reemplazar código de pandas."),
     ], "correcta": 0},

    {"tema": "Arquitectura: transformaciones vs acciones",
     "pregunta": "¿Cuál de las siguientes es una <b>acción</b> en Spark?",
     "opciones": [
         ("count()", "Devuelve un número al driver, por lo que obliga a ejecutar el plan: lanza un job."),
         ("filter()", "Es una transformación: devuelve un nuevo DataFrame sin procesar datos."),
         ("withColumn()", "Es una transformación: agrega o reemplaza una columna en el plan."),
         ("groupBy()", "Devuelve un GroupedData; junto con agg() o count() sigue siendo una transformación."),
     ], "correcta": 0},

    {"tema": "Arquitectura: lazy evaluation",
     "pregunta": "Observa el siguiente código. ¿Cuántos jobs de Spark se ejecutan?",
     "codigo": 'df = spark.read.schema("id INT, pais STRING, total DOUBLE").csv("/datos/ventas.csv")\n'
               'df2 = df.filter(df.total > 100)\ndf3 = df2.select("pais", "total")',
     "opciones": [
         ("Ninguno.", "Solo hay transformaciones y el esquema es explícito, así que Spark no necesita leer datos todavía."),
         ("Uno.", "Habría un job si se llamara una acción (show, count...) o si se usara inferSchema, que lee datos para adivinar tipos."),
         ("Dos.", "No hay ninguna acción que dispare jobs."),
         ("Tres.", "Contar una línea = un job es un error común: las transformaciones no generan jobs."),
     ], "correcta": 0, "fijar_orden": True,
     "resumen": "Sin acción no hay ejecución. Ojo: inferSchema=True sí puede lanzar un job al leer."},

    {"tema": "Arquitectura: lazy evaluation",
     "pregunta": "¿Qué beneficio principal aporta la <b>evaluación perezosa</b> (lazy evaluation)?",
     "opciones": [
         ("Permite a Spark ver el plan completo y optimizarlo antes de ejecutarlo.",
          "Con todas las transformaciones a la vista, Catalyst reordena filtros, poda columnas y elige estrategias de join."),
         ("Garantiza que los datos se guarden siempre en disco.",
          "La evaluación perezosa no decide dónde se guardan los datos."),
         ("Hace que cada transformación se ejecute inmediatamente para detectar errores antes.",
          "Es lo contrario: las transformaciones no se ejecutan de inmediato (por eso algunos errores aparecen recién en la acción)."),
         ("Elimina la necesidad de particionar los datos.",
          "Spark siempre trabaja con particiones, con o sin evaluación perezosa."),
     ], "correcta": 0},

    {"tema": "Arquitectura: tolerancia a fallos",
     "pregunta": "¿Cómo logra Spark la tolerancia a fallos cuando se pierde una partición por la caída de un executor?",
     "opciones": [
         ("Recalcula la partición perdida usando su linaje (lineage) de transformaciones.",
          "Spark guarda la receta de cada partición y solo vuelve a ejecutar las tareas necesarias."),
         ("Restaura la partición desde una copia de seguridad diaria.",
          "Spark no depende de copias de seguridad para recuperarse de fallos de tareas."),
         ("Cancela la aplicación y pide al usuario volver a ejecutarla.",
          "Spark reintenta automáticamente las tareas fallidas (por defecto hasta 4 intentos)."),
         ("Cada partición se replica en todos los nodos del cluster.",
          "Replicar todo en todos los nodos sería carísimo; Spark usa el linaje en su lugar."),
     ], "correcta": 0},

    {"tema": "Arquitectura: driver",
     "pregunta": "¿Cuál es el riesgo de ejecutar <i>df.collect()</i> sobre un DataFrame con miles de millones de filas?",
     "opciones": [
         ("Puede agotar la memoria del driver, porque todas las filas se envían a ese único proceso.",
          "collect() trae todo el resultado al driver como lista de Python: con datos grandes produce OutOfMemoryError."),
         ("Ninguno: collect() solo devuelve el esquema.",
          "El esquema se obtiene con df.schema o printSchema(); collect() devuelve todas las filas."),
         ("Borra el DataFrame de la memoria de los executors.",
          "collect() no borra nada; solo copia los datos al driver."),
         ("Convierte el DataFrame en una tabla Delta.",
          "Para eso se usa df.write.format('delta') o saveAsTable."),
     ], "correcta": 0, "resumen": "Para inspeccionar usa show(), take(n) o limit(n); para resultados, agrega antes."},

    {"tema": "Troubleshooting y tuning: shuffles",
     "pregunta": "¿Qué indica un nodo <b>Exchange</b> en el plan físico que muestra <i>explain()</i>?",
     "opciones": [
         ("Que hay un shuffle: los datos se redistribuyen entre particiones.",
          "Exchange aparece en groupBy, joins sin broadcast, orderBy, repartition y distinct."),
         ("Que se está leyendo un archivo CSV.",
          "La lectura aparece como FileScan (por ejemplo, FileScan csv)."),
         ("Que la consulta fue cancelada.",
          "explain() describe el plan; no informa cancelaciones."),
         ("Que se ha creado una vista temporal.",
          "Las vistas temporales no aparecen como nodos Exchange en el plan."),
     ], "correcta": 0},

    {"tema": "Arquitectura: componentes",
     "pregunta": "¿En qué lenguaje está escrito principalmente el núcleo de Apache Spark?",
     "opciones": [
         ("Scala", "Spark está escrito en Scala y corre en la JVM; PySpark se comunica con ella."),
         ("Python", "Python es una de las APIs (PySpark), pero el motor no está escrito en Python."),
         ("C++", "Algunos motores alternativos (como Photon de Databricks) usan C++, pero Apache Spark está en Scala."),
         ("Go", "Spark no está escrito en Go."),
     ], "correcta": 0},

    {"tema": "Desarrollo en Databricks",
     "pregunta": "¿Cuál de las siguientes afirmaciones sobre <i>display(df)</i> es correcta?",
     "opciones": [
         ("Es una función de Databricks que muestra un DataFrame como tabla interactiva.",
          "display() es exclusiva de los notebooks de Databricks (tabla ordenable con gráficos)."),
         ("Es parte de la API estándar de Apache Spark y funciona en cualquier entorno.",
          "En Spark estándar se usa df.show(); display() no existe fuera de Databricks."),
         ("Es una transformación perezosa.",
          "display() muestra resultados, así que dispara la ejecución como una acción."),
         ("Es equivalente a df.write.save().",
          "display() no escribe datos en ningún almacenamiento."),
     ], "correcta": 0},

    {"tema": "Contexto Databricks: Lakehouse",
     "pregunta": "¿Qué característica distingue a un <b>Lakehouse</b> de un Data Lake tradicional?",
     "opciones": [
         ("Agrega una capa de tablas con transacciones ACID y gobierno sobre los archivos del lago.",
          "Con formatos como Delta Lake se obtiene confiabilidad de warehouse sobre almacenamiento barato."),
         ("El Lakehouse no usa almacenamiento en la nube.",
          "El Lakehouse se construye justamente sobre almacenamiento de objetos en la nube."),
         ("El Lakehouse solo almacena datos no estructurados.",
          "Almacena datos estructurados, semiestructurados y no estructurados."),
         ("El Lakehouse no se puede consultar con SQL.",
          "SQL es una de sus formas principales de consulta (Spark SQL, Databricks SQL)."),
     ], "correcta": 0},

    {"tema": "Desarrollo en Databricks: Unity Catalog",
     "pregunta": "En Databricks con Unity Catalog, ¿cómo se identifica completamente una tabla?",
     "opciones": [
         ("catalogo.esquema.tabla", "Unity Catalog usa un espacio de nombres de tres niveles."),
         ("tabla", "Funciona solo si el catálogo y el esquema actuales ya apuntan al lugar correcto; no es el nombre completo."),
         ("esquema.tabla", "Era el modelo de dos niveles del antiguo Hive metastore; le falta el catálogo."),
         ("workspace/carpeta/tabla", "Eso parece una ruta de archivos del workspace, no un nombre de tabla."),
     ], "correcta": 0},

    {"tema": "Spark Connect",
     "pregunta": "Un compañero ejecuta su notebook en cómputo <b>serverless</b> de Databricks y obtiene un error al usar <i>spark.sparkContext</i>. ¿Cuál es la explicación más probable?",
     "opciones": [
         ("Serverless usa Spark Connect, donde el cliente no tiene acceso directo al SparkContext de la JVM.",
          "Con Spark Connect el cliente envía planes por gRPC; APIs de bajo nivel como sparkContext y RDDs no están disponibles."),
         ("Serverless no soporta Python.",
          "Serverless soporta Python y SQL; de hecho es el cómputo de Free Edition."),
         ("El SparkContext solo existe en Spark 1.x.",
          "SparkContext existe en todas las versiones; desde 2.0 se accede a través de SparkSession."),
         ("Debe reiniciar el cluster para que aparezca el SparkContext.",
          "Reiniciar no cambia la arquitectura de Spark Connect."),
     ], "correcta": 0},

    {"tema": "Arquitectura: ventajas y retos",
     "pregunta": "¿Cuál de las siguientes afirmaciones sobre la elección entre pandas y Spark es <b>más</b> acertada?",
     "opciones": [
         ("pandas puede ser más simple y rápido para datos que caben en una máquina; Spark destaca cuando los datos o el cómputo deben distribuirse.",
          "Spark tiene un costo de coordinación que solo compensa con volúmenes grandes."),
         ("Spark siempre es más rápido que pandas, sin importar el tamaño de los datos.",
          "Con pocos MB, el sobrecosto de planificar y distribuir hace que pandas suela ganar. Desconfía de 'siempre'."),
         ("pandas es distribuido y Spark no.",
          "Es al revés: pandas corre en una sola máquina."),
         ("Spark no puede convertir sus resultados a pandas.",
          "Existe df.toPandas() (con cuidado, porque trae todo al driver)."),
     ], "correcta": 0},

    {"tema": "Arquitectura: transformaciones vs acciones",
     "pregunta": "¿Cuál de los siguientes pares <b>transformación / acción</b> está correctamente clasificado?",
     "opciones": [
         ("select() es una transformación; take(5) es una acción.",
          "select devuelve un nuevo DataFrame sin ejecutar nada; take(5) devuelve filas al driver y lanza un job."),
         ("orderBy() es una acción; show() es una transformación.",
          "Están invertidos: orderBy es transformación y show es acción."),
         ("join() es una acción; collect() es una transformación.",
          "Están invertidos: join es transformación y collect es acción."),
         ("count() es una transformación; filter() es una acción.",
          "Están invertidos: count es acción y filter es transformación."),
     ], "correcta": 0},

    {"tema": "Troubleshooting y tuning: particionamiento",
     "pregunta": "¿Qué consecuencia tiene usar <b>muy pocas</b> particiones en un cluster grande?",
     "opciones": [
         ("Muchos cores quedan ociosos y se desaprovecha el paralelismo; además, cada partición es grande y puede no caber en memoria.",
          "Si hay menos particiones que cores, sobran cores sin trabajo, y particiones grandes pueden causar spill."),
         ("Se generan demasiadas tareas pequeñas y aumenta la sobrecarga de planificación.",
          "Ese es el problema contrario: demasiadas particiones."),
         ("Spark deja de ser tolerante a fallos.",
          "La tolerancia a fallos no depende del número de particiones."),
         ("No es posible ejecutar acciones.",
          "Las acciones funcionan con cualquier número de particiones (incluso una)."),
     ], "correcta": 0},

    {"tema": "API DataFrame: agregaciones",
     "pregunta": "¿Qué describe correctamente el resultado del siguiente código?",
     "codigo": 'ventas.groupBy("canal").count().show()',
     "opciones": [
         ("Imprime una tabla con las columnas canal y count: el número de filas de cada canal.",
          "groupBy().count() crea las columnas canal y count; show() es la acción que imprime el resultado."),
         ("Imprime siempre 2 filas, una por cada valor distinto de canal.",
          "El número de filas depende de cuántos canales distintos haya (en nuestros datos son 3)."),
         ("Lanza un error porque groupBy requiere una agregación explícita como agg().",
          "count() es un atajo válido de GroupedData; agg() no es obligatorio."),
         ("No imprime nada porque no hay acciones.",
          "show() es una acción."),
     ], "correcta": 0},
]

PREGUNTAS = balancear(PREGUNTAS, semilla=1)

if __name__ == "__main__":
    construir_evaluacion(
        PREGUNTAS, DESTINO,
        titulo="Bloque 1", subtitulo="Fundamentos de Big Data y Apache Spark",
        encabezado="Bloque 1",
        nota_origen="Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen "
                    "(agosto 2026) y el estilo de los simuladores públicos. En el examen real las preguntas "
                    "están en inglés; por eso conservamos los términos técnicos en inglés. El examen final "
                    "del curso está en inglés con traducción.")
