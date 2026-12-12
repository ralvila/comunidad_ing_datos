"""Construye la guía del Bloque 22: cómo usar los simulacros y prepararse para el día del examen."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_22 import generar_todas
from pdf_estilos import P, caja, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_22_simulacros" / "B22_guia_examen.pdf"
CERT = "https://www.databricks.com/learn/certification/apache-spark-developer-associate"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 22<br/>Simulacros adicionales<br/>y estrategia de examen", "Guía para la recta final",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar este bloque", "h1"))
el.append(P("Este bloque no trae teoría nueva: sirve para <b>medir</b> lo aprendido y <b>cerrar huecos</b> antes del "
            "examen. Contiene tres simulacros completos (A, B y C; el C es el examen final del curso) de 45 preguntas en inglés con traducción, sus "
            "solucionarios explicados, un notebook que ejecuta en Spark el código de las preguntas y esta guía."))
el.append(figura(fig["ciclo"], "Figura 1. Ciclo de estudio con cada simulacro.", 16))
el += lista([
    "<b>Semana 1:</b> presenta el Simulacro A en 90 minutos, sin material. Corrige con el solucionario.",
    "Ejecuta el notebook <i>B22_verificacion_simulacros</i> para las preguntas de código que fallaste.",
    "Anota tus aciertos por sección en la tabla de la sección 6 y repasa los bloques indicados.",
    "<b>Semana 2:</b> repite el ciclo con el Simulacro B.",
    "<b>Semana 3:</b> presenta el Simulacro C, el examen final del curso. Si superas el 80 % en los tres, "
    "estás listo para programar el examen real.",
], numerada=True)
el.append(caja("alerta", "No memorices las respuestas. Las preguntas reales serán distintas: lo que se evalúa es "
                         "entender por qué cada opción es correcta o incorrecta."))

el.append(SALTO())
el.append(P("1. El examen en cifras", "h1"))
el.append(P("Datos publicados por Databricks en la página oficial de la certificación" +
            L("Databricks Certified Associate Developer for Apache Spark", CERT) + " (consultada en diciembre de 2026):"))
el += tabla(["Aspecto", "Detalle"], [
    ["Preguntas", "45 de opción múltiple puntuadas (puede haber preguntas sin puntuar, con tiempo extra)"],
    ["Tiempo", "90 minutos: unos 2 minutos por pregunta"],
    ["Costo", "200 USD por intento (más impuestos locales)"],
    ["Idioma y código", "Inglés; todo el código está en Python"],
    ["Modalidad", "En línea o en un centro de pruebas, siempre supervisado (proctored)"],
    ["Ayudas", "Ninguna: sin documentación ni Spark para probar"],
    ["Nota mínima", "No se publica; Databricks la fija con métodos estadísticos y puede cambiar"],
    ["Reintento", "Esperar 14 días y pagar de nuevo"],
    ["Validez", "2 años; para renovar se presenta la versión vigente del examen"],
    ["Inscripción", "webassessor.com/databricks (cuenta de Kryterion)"],
], anchos=[1.6, 4.4])
el.append(caja("tip", "Revisa la página oficial antes de inscribirte: costo, guía y condiciones pueden cambiar. "
                      "Descarga la guía del examen vigente y compara sus objetivos con el índice del curso."))

el.append(SALTO())
el.append(P("2. Qué se evalúa", "h1"))
el.append(figura(fig["distribucion"], "Figura 2. Preguntas por sección según la guía oficial (agosto 2026).", 16))
el.append(P("Casi un tercio del examen es la API de DataFrames. Sumada a Spark SQL y arquitectura, cubre el 71 %. "
            "Prioriza esas tres secciones, pero no ignores streaming: 5 preguntas son mucho para dejarlas al azar."))
el += tabla(["Sección del examen", "Bloques del curso para repasar"], [
    ["Architecture and Components", "1, 2, 13 y 14"],
    ["Using Spark SQL", "8 y 11"],
    ["DataFrame/Dataset API", "4, 5, 6, 7, 9, 10 y 12"],
    ["Troubleshooting and Tuning", "15 y 16"],
    ["Structured Streaming", "17"],
    ["Spark Connect", "18"],
    ["Pandas API on Spark", "19 (y Pandas UDF en el 12)"],
], anchos=[2.6, 3.4])

el.append(SALTO())
el.append(P("3. Estrategia de tiempo", "h1"))
el += lista([
    "<b>Primera pasada (unos 60 minutos):</b> responde todo lo que sepas. Si una pregunta te toma más de 2 minutos, "
    "elige tu mejor opción, márcala para revisión y sigue.",
    "<b>Segunda pasada (unos 20 minutos):</b> vuelve a las marcadas con la cabeza fresca.",
    "<b>Últimos 10 minutos:</b> comprueba que no quede ninguna sin responder. Una respuesta en blanco siempre es un "
    "error; una elegida al azar tiene un 25 % de acierto.",
    "Lee la <b>última frase</b> de la pregunta primero: dice qué se pide (\"Which code...\", \"What is the output...\", "
    "\"Which statement is NOT...\").",
])

el.append(SALTO())
el.append(P("4. Cómo leer una pregunta de código", "h1"))
el.append(P("Las opciones incorrectas suelen fallar por un detalle. Recorre esta lista antes de elegir:"))
el += tabla(["Revisa", "Ejemplo de trampa"], [
    ["¿Existe el método?", "df.addColumn, F.distinct, spark.listTables, DataFrame.fill"],
    ["¿Tipo de argumento correcto?", "withColumn(\"x\", \"a * 2\") recibe un string en lugar de un Column"],
    ["¿Orden de los argumentos?", "withColumn(F.lit(\"web\"), \"source\")"],
    ["¿Transformación o acción?", "limit(3) devuelve un DataFrame; take(3) devuelve una lista"],
    ["¿Qué pasa con los nulos?", "col == None no filtra; concat da NULL; count(col) los ignora; desc los pone al final"],
    ["¿Posición o nombre?", "union e insertInto emparejan por posición; unionByName por nombre"],
    ["¿Operadores de Python?", "and/or/not no funcionan con columnas: se usan &amp;, |, ~ con paréntesis"],
    ["¿Se ejecuta en el driver?", "collect, toPandas y to_pandas traen todos los datos al driver"],
    ["¿Hay shuffle?", "groupBy, join, distinct, orderBy y repartition sí; filter, select y coalesce no"],
], anchos=[2.0, 4.0])
el.append(caja("examen", "Las palabras NOT, EXCEPT, FALSE o INCORRECT invierten la pregunta. Subráyalas mentalmente: "
                         "son una causa frecuente de errores por lectura rápida."))

el.append(SALTO())
el.append(P("5. Plan de las últimas dos semanas", "h1"))
el += tabla(["Días", "Actividad"], [
    ["1", "Simulacro A con cronómetro. Corrección y verificación en Spark"],
    ["2-5", "Repaso de las dos secciones más débiles: teoría y notebook de ejercicios del bloque"],
    ["6", "Repaso rápido de las guías PDF (tablas y cajas EXAMEN de cada bloque)"],
    ["7", "Simulacro B con cronómetro. Corrección y verificación"],
    ["8-11", "Repaso de las secciones débiles del Simulacro B; repite las evaluaciones de bloque falladas"],
    ["12", "Simulacro C (examen final del curso)"],
    ["13", "Repaso ligero de errores anotados. Nada de material nuevo"],
    ["14", "Descanso. Prueba técnica del equipo si el examen es en línea"],
], anchos=[0.8, 5.2])

el.append(SALTO())
el.append(P("6. Registro de resultados", "h1"))
el.append(P("Copia esta tabla en tu cuaderno y anota los aciertos de cada intento. Repasa cualquier sección por "
            "debajo del 70 %."))
el += tabla(["Sección (preguntas)", "Simulacro A", "Simulacro B", "Simulacro C", "Meta"], [
    ["Architecture (9)", "", "", "", "7"],
    ["Spark SQL (9)", "", "", "", "7"],
    ["DataFrame API (14)", "", "", "", "11"],
    ["Troubleshooting (4)", "", "", "", "3"],
    ["Streaming (5)", "", "", "", "4"],
    ["Spark Connect (2)", "", "", "", "2"],
    ["Pandas API (2)", "", "", "", "2"],
    ["Total (45)", "", "", "", "36 (80 %)"],
], anchos=[2.0, 1.0, 1.0, 1.0, 1.0])
el.append(P("Cada solucionario muestra la sección de cada pregunta, así que el conteo es directo."))

el.append(SALTO())
el.append(P("7. El día del examen", "h1"))
el += lista([
    "Documento de identidad vigente con foto, con el mismo nombre de la inscripción.",
    "En línea: cámara web, micrófono, conexión estable, una sola pantalla y escritorio despejado. Haz la "
    "comprobación del sistema de Kryterion con antelación.",
    "Conéctate 15 minutos antes. No se permiten papeles, teléfonos ni otras personas en la sala.",
    "Al terminar verás si aprobaste; el certificado digital llega por correo días después.",
])
el.append(caja("nota", "Si no apruebas, el informe muestra el desempeño por sección. Úsalo con la tabla de la "
                       "sección 2 para saber qué bloques repasar antes de los 14 días de espera."))

el.append(PageBreak())
el.append(P("8. Vocabulario del examen en inglés", "h1"))
el += tabla(["Inglés", "Español", "Para qué fijarse"], [
    ["Which of the following", "¿Cuál de las siguientes...?", "Una sola respuesta correcta"],
    ["NOT / EXCEPT", "NO / EXCEPTO", "Invierte la pregunta"],
    ["most efficient", "más eficiente", "Busca la que evita shuffles, UDF o collect"],
    ["returns / output", "devuelve / salida", "Predice el resultado exacto"],
    ["raises an error", "lanza un error", "Busca métodos inexistentes o tipos incorrectos"],
    ["lazily evaluated", "evaluado de forma perezosa", "No se ejecuta hasta una acción"],
    ["wide / narrow", "amplia / estrecha", "Con o sin shuffle"],
    ["skew", "sesgo de datos", "Una partición mucho más grande"],
    ["spill", "derrame a disco", "No cabe en la memoria de ejecución"],
    ["late data / watermark", "datos tardíos / marca de agua", "Streaming por tiempo de evento"],
    ["sink", "destino", "Dónde escribe una consulta de streaming"],
    ["deploy mode", "modo de despliegue", "client o cluster"],
], anchos=[1.8, 2.0, 2.2])

el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Databricks Certified Associate Developer for Apache Spark</i>. "
    f"<link href='{CERT}' color='#257de0'>databricks.com</link>",
    "Databricks. <i>Exam guide</i> (agosto 2026), enlazada desde la página anterior.",
    "Apache Spark. <i>PySpark documentation</i>. "
    "<link href='https://spark.apache.org/docs/latest/api/python/' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Structured Streaming Programming Guide</i>. "
    "<link href='https://spark.apache.org/docs/latest/streaming/index.html' color='#257de0'>spark.apache.org</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly.",
    "Damji, J. S. et al. (2020). <i>Learning Spark</i>, 2.ª ed. O'Reilly.",
])

construir(DESTINO, el, "Bloque 22 - Simulacros adicionales", "Bloque 22 · Simulacros adicionales")
