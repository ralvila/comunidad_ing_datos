"""Construye la evaluación en PDF del Bloque 1 (preguntas tipo examen + solucionario)."""
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer

from pdf_estilos import E, P, caja, construir, esc, lista, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_fundamentos_big_data_spark" / "B01_evaluacion.pdf"

# Cada pregunta: (enunciado, [opciones], índice_correcto, explicación, tema_guía_oficial, [código opcional])
PREGUNTAS = [
    ("¿Cuál de las siguientes afirmaciones describe mejor a Apache Spark?",
     ["Una base de datos relacional optimizada para transacciones (OLTP).",
      "Un motor unificado de análisis para procesamiento distribuido de datos a gran escala.",
      "Un sistema de archivos distribuido que reemplaza a HDFS.",
      "Una herramienta de visualización de datos para tableros de negocio."],
     1, "Spark es un <b>motor de cómputo</b> analítico y distribuido. No almacena datos por sí mismo "
        "(no es un sistema de archivos), no es una base de datos OLTP ni una herramienta de BI.",
     "Arquitectura: ventajas de Spark"),
    ("¿Cuál es la principal razón por la que Spark suele ser más rápido que Hadoop MapReduce?",
     ["Spark está escrito en Python, que es más rápido que Java.",
      "Spark mantiene los resultados intermedios en memoria siempre que puede, en vez de escribirlos en disco entre cada paso.",
      "Spark no necesita un cluster: siempre corre en una sola máquina.",
      "Spark replica tres veces cada dato para leerlo en paralelo."],
     1, "MapReduce escribe en disco entre las fases map y reduce. Spark mantiene datos en memoria y "
        "optimiza el plan completo. Spark está escrito en <b>Scala</b>, no en Python.",
     "Arquitectura: ventajas de Spark"),
    ("¿Cuál de las siguientes opciones es un <b>reto</b> (challenge) conocido al trabajar con Apache Spark?",
     ["Spark no puede leer archivos Parquet.",
      "Spark solo admite el lenguaje Scala.",
      "Las operaciones que provocan shuffle pueden ser costosas porque mueven datos por la red.",
      "Spark no puede procesar datos en streaming."],
     2, "El <b>shuffle</b> implica serializar, escribir a disco y transferir datos por red entre "
        "executors: es la operación más cara. Las demás opciones son falsas: Spark lee Parquet, "
        "tiene APIs en Python/SQL/Java/R y ofrece Structured Streaming.",
     "Arquitectura: retos de Spark"),
    ("Un equipo tiene un DataFrame en el que el 40 % de las filas pertenecen a un mismo valor de "
     "<i>id_cliente</i>. Al agrupar por <i>id_cliente</i>, una tarea tarda mucho más que el resto. ¿Cómo se llama este problema?",
     ["Data skew (sesgo de datos).", "Lazy evaluation.", "Predicate pushdown.", "Column pruning."],
     0, "Cuando una clave concentra muchos más datos, la partición correspondiente es enorme y su "
        "tarea se convierte en el cuello de botella: es <b>data skew</b>. <i>Predicate pushdown</i> y "
        "<i>column pruning</i> son optimizaciones, no problemas.",
     "Troubleshooting y tuning: data skew"),
    ("¿Qué significa que Spark escale <b>horizontalmente</b>?",
     ["Que se puede aumentar la capacidad agregando más nodos al cluster.",
      "Que solo puede crecer comprando una máquina con más memoria.",
      "Que las tablas solo pueden crecer en número de columnas.",
      "Que procesa los datos fila por fila de izquierda a derecha."],
     0, "Escalar horizontalmente (<i>scale out</i>) es agregar máquinas. Comprar una máquina más grande "
        "es escalar verticalmente (<i>scale up</i>).",
     "Arquitectura: ventajas de Spark"),
    ("En Spark, ¿cuál es la relación entre una <b>tarea (task)</b> y una <b>partición</b>?",
     ["Una tarea procesa todas las particiones de un DataFrame.",
      "Una tarea procesa exactamente una partición.",
      "Una partición se divide entre todas las tareas disponibles.",
      "No hay relación: las tareas solo se usan en streaming."],
     1, "La tarea es la unidad mínima de trabajo y opera sobre <b>una</b> partición, usando <b>un</b> "
        "core (slot) de un executor.",
     "Arquitectura: jerarquía de ejecución"),
    ("Un DataFrame tiene 12 particiones. El cluster tiene 2 executors con 3 cores cada uno. "
     "Suponiendo tareas de igual duración, ¿cuántas rondas (waves) de tareas se necesitan en esa etapa?",
     ["1", "2", "4", "12"],
     1, "Hay 2 × 3 = 6 slots. Se ejecutan 6 tareas a la vez, así que 12 / 6 = <b>2 rondas</b>.",
     "Arquitectura: particionamiento"),
    ("¿Cuál de las siguientes afirmaciones sobre la API <b>Dataset</b> es correcta?",
     ["Está disponible en Python y es la forma recomendada de trabajar en PySpark.",
      "Es una API fuertemente tipada disponible en Scala y Java, pero no en Python.",
      "Es la API de más bajo nivel de Spark, anterior a los RDDs.",
      "Solo puede usarse con Structured Streaming."],
     1, "En PySpark solo existen DataFrames. La API Dataset tipada es de Scala y Java; en Scala, "
        "<i>DataFrame = Dataset[Row]</i>.",
     "Arquitectura: DataFrames y Datasets"),
    ("¿Cuál de los siguientes módulos de Spark permite procesar flujos de datos continuos usando la misma API de DataFrames?",
     ["MLlib", "GraphX", "Structured Streaming", "Spark Core"],
     2, "<b>Structured Streaming</b> trata un flujo como una tabla que crece sin fin y usa la API de DataFrames.",
     "Arquitectura: módulos de Spark"),
    ("Un analista acostumbrado a pandas quiere escalar su código a datos distribuidos cambiando lo "
     "menos posible su sintaxis. ¿Qué módulo de Spark es el más adecuado?",
     ["Pandas API on Spark (pyspark.pandas)", "GraphX", "Spark Connect", "MLlib"],
     0, "La <b>Pandas API on Spark</b> (<i>import pyspark.pandas as ps</i>) ofrece una sintaxis "
        "similar a pandas, pero ejecuta en Spark.",
     "Pandas API on Spark: ventajas"),
    ("¿Cuál de las siguientes es una <b>acción</b> en Spark?",
     ["filter()", "withColumn()", "count()", "groupBy()"],
     2, "<i>count()</i> devuelve un número al driver y dispara un job. <i>filter</i>, <i>withColumn</i> "
        "y <i>groupBy</i> son transformaciones (perezosas).",
     "Arquitectura: transformaciones vs acciones"),
    ("Observa el siguiente código. ¿Cuántos jobs de Spark se ejecutan?",
     ["Ninguno.", "Uno.", "Dos.", "Tres."],
     0, "Solo hay transformaciones (<i>read</i> con esquema dado, <i>filter</i>, <i>select</i>). "
        "Sin una acción, Spark no ejecuta nada: <b>lazy evaluation</b>. (Nota: si se usara "
        "<i>inferSchema=True</i>, la lectura podría lanzar un job para inferir tipos; aquí el esquema es explícito.)",
     "Arquitectura: lazy evaluation",
     '''df = spark.read.schema("id INT, pais STRING, total DOUBLE").csv("/datos/ventas.csv")
df2 = df.filter(df.total > 100)
df3 = df2.select("pais", "total")'''),
    ("¿Qué beneficio principal aporta la <b>evaluación perezosa</b> (lazy evaluation)?",
     ["Garantiza que los datos se guarden siempre en disco.",
      "Permite a Spark ver el plan completo y optimizarlo antes de ejecutarlo.",
      "Hace que cada transformación se ejecute inmediatamente para detectar errores antes.",
      "Elimina la necesidad de particionar los datos."],
     1, "Al esperar una acción, el optimizador <b>Catalyst</b> puede reordenar filtros, eliminar "
        "columnas innecesarias y elegir la mejor estrategia de join.",
     "Arquitectura: lazy evaluation"),
    ("¿Cómo logra Spark la tolerancia a fallos cuando se pierde una partición por la caída de un executor?",
     ["Restaura la partición desde una copia de seguridad diaria.",
      "Recalcula la partición perdida usando su linaje (lineage) de transformaciones.",
      "Cancela la aplicación y pide al usuario volver a ejecutarla.",
      "Cada partición se replica en todos los nodos del cluster."],
     1, "Spark recuerda la secuencia de transformaciones que produjo cada partición (el <b>linaje</b>) "
        "y vuelve a ejecutar solo lo necesario.",
     "Arquitectura: componentes de Spark"),
    ("¿Cuál es el riesgo de ejecutar <i>df.collect()</i> sobre un DataFrame con miles de millones de filas?",
     ["Ninguno: collect() solo devuelve el esquema.",
      "Puede agotar la memoria del driver, porque todas las filas se envían a ese único proceso.",
      "Borra el DataFrame de la memoria de los executors.",
      "Convierte el DataFrame en una tabla Delta."],
     1, "<i>collect()</i> trae <b>todas</b> las filas al driver. Con datos grandes provoca "
        "<i>OutOfMemoryError</i>. Usa <i>take(n)</i>, <i>limit(n)</i> o agrega antes.",
     "Arquitectura: driver"),
    ("¿Qué indica un nodo <b>Exchange</b> en el plan físico que muestra <i>explain()</i>?",
     ["Que se está leyendo un archivo CSV.",
      "Que hay un shuffle: los datos se redistribuyen entre particiones.",
      "Que la consulta fue cancelada.",
      "Que se ha creado una vista temporal."],
     1, "<b>Exchange</b> = intercambio de datos entre particiones (shuffle). Aparece en "
        "<i>groupBy</i>, joins sin broadcast, <i>orderBy</i>, <i>repartition</i>, <i>distinct</i>, etc.",
     "Troubleshooting y tuning: shuffles"),
    ("¿En qué lenguaje está escrito principalmente el núcleo de Apache Spark?",
     ["Python", "Scala", "C++", "Go"],
     1, "Spark está escrito en <b>Scala</b> y se ejecuta sobre la JVM. PySpark es una API de Python "
        "que se comunica con la JVM.",
     "Arquitectura: componentes de Spark"),
    ("¿Cuál de las siguientes afirmaciones sobre <i>display(df)</i> es correcta?",
     ["Es parte de la API estándar de Apache Spark y funciona en cualquier entorno.",
      "Es una función de Databricks que muestra un DataFrame como tabla interactiva.",
      "Es una transformación perezosa.",
      "Es equivalente a df.write.save()."],
     1, "<i>display()</i> es exclusiva de los notebooks de Databricks. En Spark estándar se usa "
        "<i>df.show()</i>. El examen usa la API estándar.",
     "Desarrollo en Databricks"),
    ("¿Qué característica distingue a un <b>Lakehouse</b> de un Data Lake tradicional?",
     ["El Lakehouse no usa almacenamiento en la nube.",
      "El Lakehouse agrega una capa de tablas con transacciones ACID y gobierno sobre los archivos del lago.",
      "El Lakehouse solo almacena datos no estructurados.",
      "El Lakehouse no se puede consultar con SQL."],
     1, "Un Lakehouse (por ejemplo con <b>Delta Lake</b>) mantiene los archivos en almacenamiento barato "
        "pero añade transacciones ACID, esquema y gobierno.",
     "Contexto Databricks"),
    ("En Databricks con Unity Catalog, ¿cómo se identifica completamente una tabla?",
     ["tabla", "esquema.tabla", "catalogo.esquema.tabla", "workspace/carpeta/tabla"],
     2, "Unity Catalog usa un espacio de nombres de <b>tres niveles</b>: <i>catalogo.esquema.tabla</i>.",
     "Desarrollo en Databricks"),
    ("Un compañero ejecuta su notebook en cómputo <b>serverless</b> de Databricks y obtiene un error al usar "
     "<i>spark.sparkContext</i>. ¿Cuál es la explicación más probable?",
     ["Serverless no soporta Python.",
      "Serverless usa Spark Connect, donde el cliente no tiene acceso directo al SparkContext de la JVM.",
      "El SparkContext solo existe en Spark 1.x.",
      "Debe reiniciar el cluster para que aparezca el SparkContext."],
     1, "Con <b>Spark Connect</b> el cliente envía planes lógicos al servidor por gRPC; APIs de bajo nivel "
        "como <i>sparkContext</i> y los RDDs no están disponibles desde el cliente.",
     "Spark Connect"),
    ("¿Cuál de las siguientes afirmaciones sobre la elección entre pandas y Spark es <b>más</b> acertada?",
     ["Spark siempre es más rápido que pandas, sin importar el tamaño de los datos.",
      "pandas puede ser más simple y rápido para datos que caben en la memoria de una máquina; Spark destaca cuando los datos o el cómputo deben distribuirse.",
      "pandas es distribuido y Spark no.",
      "Spark no puede convertir sus resultados a pandas."],
     1, "Spark tiene sobrecosto de coordinación. Para pocos MB, pandas suele ganar. Desconfía de "
        "opciones con <i>siempre</i> o <i>nunca</i>.",
     "Arquitectura: ventajas y retos"),
    ("¿Cuál de los siguientes pares <b>transformación / acción</b> está correctamente clasificado?",
     ["orderBy() es una acción; show() es una transformación.",
      "select() es una transformación; take(5) es una acción.",
      "join() es una acción; collect() es una transformación.",
      "count() es una transformación; filter() es una acción."],
     1, "<i>select</i> devuelve un nuevo DataFrame sin ejecutar nada; <i>take(5)</i> devuelve una lista "
        "de filas al driver y dispara un job.",
     "Arquitectura: transformaciones vs acciones"),
    ("¿Cuál de estos fenómenos es una consecuencia de tener <b>muy pocas</b> particiones en un cluster grande?",
     ["Se generan demasiadas tareas pequeñas y aumenta la sobrecarga de planificación.",
      "Muchos cores quedan ociosos y se desaprovecha el paralelismo; además, cada partición es grande y puede no caber en memoria.",
      "Spark deja de ser tolerante a fallos.",
      "No es posible ejecutar acciones."],
     1, "Si hay menos particiones que cores, algunos cores no reciben trabajo. Particiones muy grandes "
        "también pueden causar <i>spill</i> a disco. El extremo opuesto (demasiadas particiones) genera sobrecarga.",
     "Troubleshooting y tuning: particionamiento"),
    ("¿Qué opción describe correctamente el resultado del siguiente código?",
     ["Imprime 2 filas, una por cada valor distinto de canal.",
      "Lanza un error porque groupBy requiere una agregación explícita como agg().",
      "Imprime el número de filas de cada canal: es una tabla con columnas canal y count.",
      "No imprime nada porque no hay acciones."],
     2, "<i>groupBy(...).count()</i> es una transformación que crea las columnas <i>canal</i> y "
        "<i>count</i>; <i>show()</i> es la acción que la imprime. El número de filas depende de cuántos "
        "canales distintos existan (en nuestros datos hay 3: tienda, web y app).",
     "API DataFrame: agregaciones",
     '''ventas.groupBy("canal").count().show()'''),
]


# Las respuestas correctas se redistribuyen entre A, B, C y D de forma determinista,
# para que no se concentren en una misma letra. Las preguntas con opciones numéricas
# ordenadas (7 y 12) conservan su orden natural.
_NO_REORDENAR = {7, 12}


def _balancear(preguntas):
    import random
    rnd = random.Random(1)
    objetivos = [i % 4 for i in range(len(preguntas))]
    rnd.shuffle(objetivos)
    salida = []
    for n, (preg, destino) in enumerate(zip(preguntas, objetivos), 1):
        enunciado, opciones, correcta, *resto = preg
        if n not in _NO_REORDENAR:
            buena = opciones[correcta]
            otras = [o for i, o in enumerate(opciones) if i != correcta]
            opciones = otras[:destino] + [buena] + otras[destino:]
            correcta = destino
        salida.append((enunciado, opciones, correcta, *resto))
    return salida


PREGUNTAS = _balancear(PREGUNTAS)


def bloque_pregunta(n, preg):
    enunciado, opciones, _, _, tema, *codigo = preg
    partes = [Paragraph(f"Pregunta {n}. {enunciado}", E["pregunta"])]
    if codigo:
        from pdf_estilos import codigo as caja_codigo
        partes.append(caja_codigo(codigo[0]))
    for letra, op in zip("ABCD", opciones):
        partes.append(Paragraph(f"<b>{letra}.</b> {op}", E["opcion"]))
    partes.append(Spacer(1, 6))
    return KeepTogether(partes)


el = []
el += portada("Bloque 1<br/>Evaluación de conocimientos",
              "Fundamentos de Big Data y Apache Spark",
              f"{len(PREGUNTAS)} preguntas de opción múltiple · Tiempo sugerido: {len(PREGUNTAS) * 2} minutos · "
              "Aprobación sugerida: 80 %")
el.append(P("Instrucciones", "h1"))
el += lista([
    "Responde sin consultar el notebook ni la guía. Simula las condiciones del examen.",
    "Cada pregunta tiene <b>una sola respuesta correcta</b>.",
    f"Cronométrate: el examen real da unos 2 minutos por pregunta ({len(PREGUNTAS) * 2} minutos aquí).",
    "Anota tus respuestas en la hoja de respuestas de la siguiente página y luego compáralas con "
    "el solucionario del final.",
    "Lee cada explicación, incluso de las preguntas que acertaste: ahí está el aprendizaje.",
], numerada=True)
el.append(caja("nota", "Preguntas originales, escritas siguiendo los objetivos de la guía oficial del "
                       "examen (agosto 2026) y el estilo de los simuladores públicos. En el examen real "
                       "las preguntas están en inglés; por eso conservamos los términos técnicos en inglés."))
el.append(caja("tip", "En el examen, elimina primero las opciones claramente falsas (afirmaciones absolutas, "
                      "funciones que no existen) y luego decide entre las restantes."))
el.append(Spacer(1, 0.4 * cm))
el.append(P("Hoja de respuestas", "h2"))
filas = []
for i in range(0, len(PREGUNTAS), 5):
    filas.append([f"{j + 1}. ____" for j in range(i, min(i + 5, len(PREGUNTAS)))] +
                 [""] * (5 - min(5, len(PREGUNTAS) - i)))
el += tabla(["", "", "", "", ""], filas)
el.append(PageBreak())

el.append(P("Preguntas", "h1"))
for n, preg in enumerate(PREGUNTAS, 1):
    el.append(bloque_pregunta(n, preg))

el.append(PageBreak())
el.append(P("Solucionario explicado", "h1"))
for n, (enunciado, opciones, correcta, explicacion, tema, *_) in enumerate(PREGUNTAS, 1):
    letra = "ABCD"[correcta]
    el.append(KeepTogether([
        Paragraph(f"Pregunta {n}: <font color='#00b894'><b>{letra}</b></font> "
                  f"<font size='8.5' color='#666666'>· Tema: {esc(tema)}</font>", E["pregunta"]),
        Paragraph(f"<i>{opciones[correcta]}</i>", E["opcion"]),
        Paragraph(explicacion, E["p"]),
    ]))

el.append(Spacer(1, 0.5 * cm))
el.append(P("¿Cómo te fue?", "h2"))
total = len(PREGUNTAS)
el += tabla(["Aciertos", "Interpretación", "Siguiente paso"], [
    [f"{round(total * 0.9)} a {total}", "Excelente dominio del bloque.", "Continúa con el Bloque 2."],
    [f"{round(total * 0.8)} a {round(total * 0.9) - 1}", "Buen nivel (aprobado).", "Repasa las explicaciones de tus errores y continúa."],
    [f"{round(total * 0.6)} a {round(total * 0.8) - 1}", "Base parcial.", "Vuelve a leer las secciones de la guía relacionadas con tus errores."],
    [f"0 a {round(total * 0.6) - 1}", "Hace falta repasar.", "Repite el notebook completo y los ejercicios antes de seguir."],
], anchos=[1, 2, 3])

construir(DESTINO, el, "Bloque 1 - Evaluación", "Bloque 1 · Evaluación de conocimientos")
