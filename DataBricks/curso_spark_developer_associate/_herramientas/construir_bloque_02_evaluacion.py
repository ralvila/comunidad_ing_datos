"""Construye la evaluación del Bloque 2 (Arquitectura de Apache Spark) y su solucionario (dos PDF)."""
from pathlib import Path

from evaluacion import balancear, construir_evaluacion

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_arquitectura_spark" / "B02_evaluacion"

# La opción correcta se escribe siempre primero (correcta=0); balancear() la reubica,
# salvo en preguntas con opciones numéricas (fijar_orden=True).
PREGUNTAS = [
    {"tema": "Arquitectura: el driver",
     "pregunta": "¿Cuál de las siguientes es una responsabilidad del <b>driver</b> en una aplicación Spark?",
     "opciones": [
         ("Convertir el código del usuario en un plan y dividirlo en jobs, stages y tasks.",
          "El driver aloja la SparkSession, el DAG Scheduler y el Task Scheduler: planifica y coordina."),
         ("Ejecutar las tareas sobre las particiones de datos.",
          "Eso lo hacen los executors. El driver no procesa particiones en un cluster."),
         ("Asignar máquinas, CPU y memoria a las aplicaciones del cluster.",
          "Esa es la función del cluster manager (YARN, Kubernetes o Standalone)."),
         ("Almacenar de forma permanente los datos de la aplicación.",
          "Spark no es almacenamiento; los datos viven en HDFS, S3, ADLS o volúmenes."),
     ], "correcta": 0, "resumen": "Driver = cerebro: planifica, divide y coordina."},

    {"tema": "Arquitectura: los executors",
     "pregunta": "¿Dónde se guardan los datos de un DataFrame al que se le aplicó <i>cache()</i>?",
     "opciones": [
         ("En la memoria (y si no cabe, en el disco local) de los executors.",
          "La caché vive en los executors, cerca de las tareas que la usan. Por defecto cache() usa MEMORY_AND_DISK."),
         ("En la memoria del driver.",
          "El driver no guarda particiones en caché; traer todo al driver sería un cuello de botella."),
         ("En el cluster manager.",
          "El cluster manager solo asigna recursos; no conoce ni guarda datos de la aplicación."),
         ("En una tabla Delta del catálogo.",
          "La caché es temporal y vive en el cómputo; una tabla Delta es almacenamiento persistente."),
     ], "correcta": 0, "resumen": "Caché, shuffle files y tareas: todo ocurre en los executors."},

    {"tema": "Arquitectura: cluster manager",
     "pregunta": "¿Cuál de los siguientes <b>no</b> es un cluster manager soportado por Apache Spark 4.0?",
     "opciones": [
         ("Apache Mesos.",
          "Mesos fue deprecado en Spark 3.2 y eliminado en Spark 4.0."),
         ("Hadoop YARN.",
          "YARN sigue siendo soportado y es común en clusters on-premise."),
         ("Kubernetes.",
          "Kubernetes está soportado: driver y executors corren como pods."),
         ("Standalone.",
          "Standalone es el gestor sencillo incluido con Spark."),
     ], "correcta": 0, "resumen": "Spark 4: Standalone, YARN y Kubernetes (más local para pruebas)."},

    {"tema": "Arquitectura: cantidad de componentes",
     "pregunta": "¿Cuántos drivers tiene una aplicación Spark?",
     "opciones": [
         ("1", "Cada aplicación tiene exactamente un driver, que coordina a todos sus executors."),
         ("Uno por cada worker node", "Los worker nodes alojan executors, no drivers."),
         ("Uno por cada executor", "Los executors son controlados por un único driver."),
         ("Depende de spark.sql.shuffle.partitions", "Ese parámetro controla particiones tras un shuffle, no drivers."),
     ], "correcta": 0, "resumen": "1 aplicación = 1 driver + N executors."},

    {"tema": "Arquitectura: slots",
     "pregunta": "Un cluster tiene 5 executors con 4 cores cada uno. ¿Cuántas tareas puede ejecutar en paralelo como máximo?",
     "fijar_orden": True,
     "opciones": [
         ("4", "4 son los cores de un solo executor; hay 5 executors."),
         ("5", "5 es el número de executors; cada uno ejecuta varias tareas a la vez."),
         ("9", "Los recursos se multiplican, no se suman."),
         ("20", "Slots = executors × cores = 5 × 4 = 20 tareas simultáneas."),
     ], "correcta": 3, "resumen": "Paralelismo máximo = executors × cores por executor."},

    {"tema": "Arquitectura: rondas de tareas",
     "pregunta": "Un stage tiene 100 tareas y el cluster tiene 16 slots. Si todas las tareas duran lo mismo, ¿cuántas rondas (waves) se necesitan?",
     "fijar_orden": True,
     "opciones": [
         ("6", "6 × 16 = 96: quedan 4 tareas sin ejecutar."),
         ("7", "100 ÷ 16 = 6,25 y se redondea hacia arriba: 7 rondas (la última solo usa 4 slots)."),
         ("16", "16 es el número de slots, no de rondas."),
         ("100", "Eso ocurriría si solo hubiera un slot."),
     ], "correcta": 1, "resumen": "Rondas = ceil(tareas ÷ slots)."},

    {"tema": "Spark Connect: modos de despliegue",
     "pregunta": "En modo de despliegue <b>client</b>, ¿dónde se ejecuta el driver?",
     "opciones": [
         ("En la máquina desde donde se envía la aplicación.",
          "En modo client el driver corre fuera del cluster, en la máquina que lanza la aplicación (por ejemplo, un portátil o un edge node)."),
         ("En uno de los worker nodes del cluster.",
          "Eso describe el modo cluster."),
         ("Dentro de cada executor.",
          "El driver es un proceso separado; nunca corre dentro de los executors."),
         ("En el cluster manager.",
          "El cluster manager asigna recursos, no aloja al driver."),
     ], "correcta": 0, "resumen": "Client = driver fuera; cluster = driver dentro; local = todo en un proceso."},

    {"tema": "Spark Connect: modos de despliegue",
     "pregunta": "Un trabajo nocturno de producción debe seguir corriendo aunque se apague el portátil del ingeniero que lo lanzó. ¿Qué modo de despliegue es el adecuado?",
     "opciones": [
         ("Cluster, porque el driver corre dentro del cluster.",
          "Si el driver vive en el cluster, la aplicación no depende de la máquina que la envió."),
         ("Client, porque el driver corre en el portátil.",
          "Justamente por eso, si el portátil se apaga, la aplicación muere."),
         ("Local, porque no necesita red.",
          "Local corre todo en una sola máquina: no aprovecha el cluster."),
         ("Cualquiera, el modo no afecta dónde corre el driver.",
          "El modo de despliegue define precisamente dónde corre el driver."),
     ], "correcta": 0},

    {"tema": "Spark Connect: modo local",
     "pregunta": "¿Qué significa <i>master(\"local[*]\")</i> al crear una SparkSession?",
     "opciones": [
         ("Spark corre en un solo proceso usando tantos hilos como cores tenga la máquina.",
          "local[*] usa todos los cores disponibles; local[4] usaría 4 hilos."),
         ("Spark se conecta al primer cluster disponible en la red.",
          "local no se conecta a ningún cluster."),
         ("Spark corre en modo cluster con un solo executor.",
          "En modo local no hay cluster manager ni executors separados."),
         ("Spark solo puede leer archivos locales.",
          "local se refiere a dónde corre el cómputo, no a qué archivos puede leer."),
     ], "correcta": 0},

    {"tema": "Arquitectura: SparkSession",
     "pregunta": "¿Qué afirmación sobre SparkSession y SparkContext es correcta?",
     "opciones": [
         ("SparkSession es el punto de entrada unificado; SparkContext es la API de bajo nivel y no está disponible en Spark Connect.",
          "Desde Spark 2.0 se usa SparkSession. En Spark Connect y en serverless no existe spark.sparkContext."),
         ("SparkContext reemplazó a SparkSession en Spark 4.0.",
          "Es al revés: SparkSession es la entrada moderna."),
         ("Se necesita una SparkSession por cada DataFrame.",
          "Una aplicación suele usar una única SparkSession para todos sus DataFrames."),
         ("SparkSession solo sirve para SQL; para DataFrames se necesita SparkContext.",
          "SparkSession sirve para DataFrames, SQL, lectura, escritura y configuración."),
     ], "correcta": 0},

    {"tema": "Arquitectura: jobs",
     "pregunta": "¿Qué provoca la creación de un <b>job</b> en Spark?",
     "opciones": [
         ("Una acción, como count(), show(), collect() o write.",
          "Cada acción genera al menos un job; las transformaciones solo agregan pasos al plan."),
         ("Cada transformación, como filter() o select().",
          "Las transformaciones son perezosas: no lanzan jobs."),
         ("Cada nueva columna creada con withColumn().",
          "withColumn es una transformación narrow y perezosa."),
         ("La creación de la SparkSession.",
          "Crear la sesión no ejecuta ningún job."),
     ], "correcta": 0},

    {"tema": "Arquitectura: stages",
     "pregunta": "¿Qué determina el límite entre dos <b>stages</b> de un job?",
     "opciones": [
         ("Un shuffle, causado por una transformación wide.",
          "El DAG Scheduler corta el job en cada dependencia amplia, porque hay que redistribuir datos antes de seguir."),
         ("Cada transformación narrow.",
          "Las transformaciones narrow se encadenan en el mismo stage (pipelining)."),
         ("El número de executors disponibles.",
          "Los executors determinan cuántas tareas corren a la vez, no cómo se divide el job."),
         ("Cada partición del DataFrame.",
          "Cada partición genera una tarea, no un stage."),
     ], "correcta": 0, "resumen": "Stages ≈ shuffles + 1."},

    {"tema": "Arquitectura: tasks",
     "pregunta": "Un stage procesa un DataFrame con 64 particiones. ¿Cuántas tareas tiene ese stage?",
     "fijar_orden": True,
     "opciones": [
         ("1", "Un stage tiene una tarea por partición, no una sola."),
         ("8", "No depende de los cores disponibles."),
         ("64", "Una tarea por partición: 64 particiones, 64 tareas."),
         ("200", "200 es el valor por defecto de spark.sql.shuffle.partitions, que aplica a stages posteriores a un shuffle."),
     ], "correcta": 2},

    {"tema": "Arquitectura: contar stages",
     "pregunta": "¿Cuántos stages tendrá el job que ejecuta la siguiente consulta (sin broadcast ni AQE)?",
     "codigo": 'df.filter("cantidad > 1").groupBy("canal").count().orderBy("count").show()',
     "fijar_orden": True,
     "opciones": [
         ("1", "Hay operaciones wide; no todo cabe en un stage."),
         ("2", "Faltaría contar el shuffle de orderBy."),
         ("3", "groupBy y orderBy provocan dos shuffles: 2 + 1 = 3 stages. filter va en el primer stage."),
         ("4", "filter es narrow y no crea un stage propio."),
     ], "correcta": 2},

    {"tema": "Arquitectura: narrow vs wide",
     "pregunta": "¿Cuál de las siguientes transformaciones es <b>narrow</b>?",
     "opciones": [
         ("union()", "union solo concatena las particiones de ambos DataFrames: no mueve datos."),
         ("distinct()", "Para eliminar duplicados hay que juntar filas iguales: shuffle."),
         ("groupBy().agg()", "Agrupar exige reunir cada clave en una partición: shuffle."),
         ("orderBy()", "El orden global necesita redistribuir los datos por rangos: shuffle."),
     ], "correcta": 0},

    {"tema": "Arquitectura: coalesce vs repartition",
     "pregunta": "Necesitas reducir un DataFrame de 200 a 10 particiones con el menor costo posible. ¿Qué usas?",
     "opciones": [
         ("coalesce(10), porque une particiones existentes sin hacer un shuffle completo.",
          "coalesce es narrow: combina particiones vecinas y evita redistribuir todos los datos."),
         ("repartition(10), porque nunca hace shuffle.",
          "repartition siempre hace un shuffle completo."),
         ("orderBy() seguido de limit(10).",
          "Eso cambia el resultado y además hace un shuffle."),
         ("spark.conf.set(\"spark.sql.shuffle.partitions\", 10).",
          "Ese parámetro solo afecta a los shuffles futuros, no a un DataFrame ya particionado."),
     ], "correcta": 0},

    {"tema": "Arquitectura: shuffle",
     "pregunta": "¿Por qué el shuffle es una de las operaciones más costosas de Spark?",
     "opciones": [
         ("Porque serializa los datos, los escribe en disco local y los transfiere por la red entre executors.",
          "Shuffle write + red + shuffle read: CPU, disco y red al mismo tiempo."),
         ("Porque obliga a reiniciar la SparkSession.",
          "El shuffle no reinicia nada; es parte normal de la ejecución."),
         ("Porque solo puede ejecutarse en el driver.",
          "El shuffle ocurre entre executors."),
         ("Porque desactiva la evaluación perezosa.",
          "La evaluación perezosa no se ve afectada por un shuffle."),
     ], "correcta": 0},

    {"tema": "Troubleshooting y tuning: particiones de shuffle",
     "pregunta": "¿Cuál es el valor por defecto de <i>spark.sql.shuffle.partitions</i>?",
     "fijar_orden": True,
     "opciones": [
         ("8", "No depende del número de cores; ese es solo un valor típico en ejemplos locales."),
         ("64", "No es el valor por defecto."),
         ("128", "128 MB es el tamaño por defecto de partición al leer archivos (maxPartitionBytes), no el número de particiones."),
         ("200", "El valor por defecto es 200. Con AQE, Spark puede combinar particiones pequeñas en ejecución."),
     ], "correcta": 3},

    {"tema": "Troubleshooting y tuning: AQE",
     "pregunta": "¿Qué hace Adaptive Query Execution (AQE) cuando, tras un shuffle, quedan muchas particiones muy pequeñas?",
     "opciones": [
         ("Las combina en menos particiones de tamaño razonable.",
          "Es la función coalescePartitions de AQE, activa por defecto."),
         ("Cancela el job y pide más memoria.",
          "AQE reoptimiza el plan, no cancela jobs."),
         ("Las elimina porque contienen pocos datos.",
          "AQE nunca descarta datos."),
         ("Aumenta spark.sql.shuffle.partitions a 1000.",
          "AQE reduce particiones pequeñas; no sube el parámetro."),
     ], "correcta": 0},

    {"tema": "Arquitectura: lazy evaluation",
     "pregunta": "¿Qué beneficio aporta la evaluación perezosa (lazy evaluation)?",
     "opciones": [
         ("Permite que Catalyst optimice el plan completo antes de ejecutarlo, por ejemplo moviendo filtros cerca de la lectura.",
          "Al ver el plan entero, Spark puede reordenar, combinar y podar operaciones."),
         ("Garantiza que cada transformación se ejecute inmediatamente para detectar errores.",
          "Es justo lo contrario: las transformaciones esperan a una acción."),
         ("Hace que los datos se guarden automáticamente en caché.",
          "La caché debe pedirse explícitamente."),
         ("Evita que se produzcan shuffles.",
          "Los shuffles siguen ocurriendo si la consulta los necesita."),
     ], "correcta": 0},

    {"tema": "Arquitectura: optimizaciones",
     "pregunta": "¿Cuántos shuffles produce el siguiente código, teniendo en cuenta el optimizador?",
     "codigo": "df.repartition(12).repartition(2).count()",
     "fijar_orden": True,
     "opciones": [
         ("0", "repartition siempre implica al menos un shuffle."),
         ("1", "Catalyst aplica CollapseRepartition: el primer repartition es inútil y se elimina."),
         ("2", "Sería así sin optimizador, pero Catalyst colapsa los repartition consecutivos."),
         ("3", "count no añade un shuffle de repartición."),
     ], "correcta": 1},

    {"tema": "Troubleshooting y tuning: Spark UI",
     "pregunta": "En la Spark UI, ¿qué pestaña revisarías para detectar que una tarea tarda mucho más que las demás del mismo stage (data skew)?",
     "opciones": [
         ("Stages, mirando la distribución de duración y datos de las tareas (mediana frente a máximo).",
          "La pestaña Stages muestra métricas por tarea; un máximo muy superior a la mediana indica skew."),
         ("Environment.", "Environment solo lista configuraciones."),
         ("Storage.", "Storage muestra DataFrames en caché."),
         ("Jobs, que muestra el código fuente de cada tarea.", "Jobs resume jobs y no muestra código ni métricas por tarea."),
     ], "correcta": 0},

    {"tema": "Troubleshooting y tuning: Spark UI",
     "pregunta": "¿En qué pestaña de la Spark UI verificas si un DataFrame quedó en caché y cuánta memoria ocupa?",
     "opciones": [
         ("Storage", "Storage lista los datos persistidos, su nivel de almacenamiento y su tamaño."),
         ("SQL / DataFrame", "Muestra planes de consulta, no el estado de la caché."),
         ("Executors", "Muestra memoria total usada por executor, pero no qué DataFrame está en caché."),
         ("Environment", "Solo muestra configuraciones."),
     ], "correcta": 0},

    {"tema": "Troubleshooting y tuning: logs",
     "pregunta": "Un executor se perdió por falta de memoria. ¿Dónde encuentras sus logs (stdout y stderr) en la Spark UI?",
     "opciones": [
         ("En la pestaña Executors.", "Executors tiene enlaces a stdout y stderr de cada executor, además de métricas de memoria y GC."),
         ("En la pestaña Storage.", "Storage solo muestra caché."),
         ("En la pestaña Environment.", "Environment solo muestra configuraciones."),
         ("La Spark UI no muestra logs.", "Sí los muestra, en la pestaña Executors."),
     ], "correcta": 0},

    {"tema": "Arquitectura: joins y shuffle",
     "pregunta": "Se une una tabla de ventas de 50 GB con una tabla de tiendas de 2 KB. ¿Qué es lo más probable que haga Spark?",
     "opciones": [
         ("Un broadcast hash join: copia la tabla pequeña a cada executor y evita el shuffle de la tabla grande.",
          "La tabla de 2 KB está muy por debajo de autoBroadcastJoinThreshold (10 MB por defecto)."),
         ("Un sort-merge join con shuffle de ambas tablas.",
          "Es la estrategia para dos tablas grandes; aquí sería un desperdicio."),
         ("Traer las dos tablas al driver y unirlas allí.",
          "Spark nunca une datos en el driver de esa forma."),
         ("Lanzar un error porque los tamaños son muy distintos.",
          "Unir tablas de tamaños distintos es lo normal."),
     ], "correcta": 0},
]

PREGUNTAS = balancear(PREGUNTAS, semilla=2)

if __name__ == "__main__":
    construir_evaluacion(
        PREGUNTAS, DESTINO,
        titulo="Bloque 2", subtitulo="Arquitectura de Apache Spark",
        encabezado="Bloque 2",
        nota_origen="Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen "
                    "(agosto 2026) y el estilo de los simuladores públicos. En el examen real las preguntas "
                    "están en inglés; por eso conservamos los términos técnicos en inglés.")
