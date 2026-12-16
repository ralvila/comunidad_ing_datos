"""Construye la guía del Bloque 25: cómo usar los simulacros y prepararse para el día del examen."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_25 import generar_todas
from pdf_estilos import P, caja, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_25_simulacros" / "B25_guia_examen.pdf"
CERT = "https://www.databricks.com/learn/certification/data-engineer-associate"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 25<br/>Simulacros y<br/>estrategia de examen", "Guía para la recta final",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar este bloque", "h1"))
el.append(P("Este bloque no trae teoría nueva: sirve para <b>medir</b> lo aprendido y <b>cerrar huecos</b> antes del "
            "examen. Contiene tres simulacros completos (A, B y C; el C es el examen final del curso) de 45 preguntas "
            "en inglés con traducción, sus solucionarios explicados, un notebook que ejecuta el código de las "
            "preguntas de los simulacros A y B, y esta guía."))
el.append(figura(fig["ciclo"], "Figura 1. Ciclo de estudio con cada simulacro.", 16))
el += lista([
    "<b>Semana 1:</b> presenta el Simulacro A en 90 minutos, sin material. Corrige con el solucionario.",
    "Ejecuta el notebook <i>B25_verificacion_simulacros</i> para las preguntas de código que fallaste.",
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
            L("Databricks Certified Data Engineer Associate", CERT) + " (consultada en diciembre de 2026):"))
el += tabla(["Aspecto", "Detalle"], [
    ["Preguntas", "45 de opción múltiple puntuadas (puede haber preguntas sin puntuar, con tiempo extra)"],
    ["Tiempo", "90 minutos: unos 2 minutos por pregunta"],
    ["Costo", "200 USD por intento (más impuestos locales)"],
    ["Idioma y código", "Inglés; el código aparece en SQL y Python"],
    ["Modalidad", "En línea o en un centro de pruebas, siempre supervisado (proctored)"],
    ["Ayudas", "Ninguna: sin documentación ni Databricks para probar"],
    ["Experiencia sugerida", "6 meses o más de práctica con Databricks"],
    ["Validez", "2 años; para renovar se presenta la versión vigente del examen"],
], anchos=[1.6, 4.4])
el.append(caja("tip", "Revisa la página oficial antes de inscribirte: costo, guía y condiciones pueden cambiar. "
                      "Descarga la guía del examen vigente y compara sus objetivos con el índice del curso."))

el.append(SALTO())
el.append(P("2. Qué se evalúa", "h1"))
el.append(figura(fig["distribucion"], "Figura 2. Preguntas por sección en cada simulacro, según los pesos oficiales.", 16))
el.append(P("Ingesta y transformación suman el 43 % del examen. Con Jobs y gobierno pasan del 70 %. Prioriza esas "
            "cuatro secciones, pero no ignores CI/CD ni troubleshooting: juntos son una de cada cinco preguntas."))
el.append(CondPageBreak(6 * cm))
el += tabla(["Sección del examen", "Bloques del curso para repasar"], [
    ["1. Databricks Intelligence Platform", "1, 2 y 3"],
    ["2. Data Ingestion and Loading", "5, 6, 7, 8 y 9"],
    ["3. Data Transformation and Modeling", "4, 9, 10, 11, 12, 13, 14, 15 y 21"],
    ["4. Working with Lakeflow Jobs", "16 y 17"],
    ["5. Implementing CI/CD", "18 y 19"],
    ["6. Troubleshooting, Monitoring and Optimization", "2, 20 y 21"],
    ["7. Data Governance and Security", "22, 23 y 24"],
], anchos=[3.2, 2.8])

el.append(SALTO())
el.append(P("3. Estrategia de tiempo", "h1"))
el += lista([
    "<b>Primera pasada (unos 60 minutos):</b> responde todo lo que sepas. Si una pregunta te toma más de 2 minutos, "
    "elige tu mejor opción, márcala para revisión y sigue.",
    "<b>Segunda pasada (unos 20 minutos):</b> vuelve a las marcadas con la cabeza fresca.",
    "<b>Últimos 10 minutos:</b> comprueba que no quede ninguna sin responder. Una respuesta en blanco siempre es un "
    "error; una elegida al azar tiene un 25 % de acierto.",
    "Lee la <b>última frase</b> de la pregunta primero: dice qué se pide (\"Which statement...\", \"What is the "
    "result...\", \"Which is NOT...\").",
])

el.append(SALTO())
el.append(P("4. Trampas frecuentes", "h1"))
el.append(P("Las opciones incorrectas suelen fallar por un detalle. Recorre esta lista antes de elegir:"))
el += tabla(["Revisa", "Ejemplo de trampa"], [
    ["¿Existe la sintaxis?", "CREATE UDF, ROLLBACK, WHEN NOT MATCHED THEN DELETE, GRANT ... ON ALL TABLES"],
    ["¿Gestionada o externa?", "DROP borra los datos de una gestionada, no los de una externa"],
    ["¿Streaming table o vista materializada?", "Streaming = solo anexos e incremental; MV = refleja updates y deletes"],
    ["¿Qué hace la expectation?", "EXPECT conserva · DROP ROW descarta · FAIL UPDATE detiene"],
    ["¿Qué modo de Auto Loader?", "addNewColumns falla y evoluciona; rescue usa _rescued_data"],
    ["¿Qué condición Run if?", "All succeeded (defecto), All done, At least one succeeded..."],
    ["¿{{ }} o ${ }?", "{{job.parameters.x}} en jobs; ${var.x} en bundles"],
    ["¿Hereda el permiso?", "REVOKE en la tabla no quita lo concedido en el esquema"],
    ["¿Unity Catalog o hive_metastore?", "DENY solo en hive_metastore; filtros, máscaras y ABAC en UC"],
    ["¿Qué pasa con los nulos?", "= no empareja nulos (<=> sí); COUNT(col) los ignora"],
], anchos=[2.2, 3.8])
el.append(caja("examen", "Las palabras NOT, EXCEPT, FALSE o INCORRECT invierten la pregunta. Subráyalas mentalmente: "
                         "son una causa frecuente de errores por lectura rápida."))

el.append(SALTO())
el.append(P("5. Plan de las últimas dos semanas", "h1"))
el += tabla(["Días", "Actividad"], [
    ["1", "Simulacro A con cronómetro. Corrección y verificación en Databricks"],
    ["2-5", "Repaso de las dos secciones más débiles: teoría y cuaderno de ejercicios del bloque"],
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
    ["Plataforma (3)", "", "", "", "2"],
    ["Ingesta (9)", "", "", "", "7"],
    ["Transformación (10)", "", "", "", "8"],
    ["Lakeflow Jobs (7)", "", "", "", "6"],
    ["CI/CD (5)", "", "", "", "4"],
    ["Troubleshooting (4)", "", "", "", "3"],
    ["Gobierno (7)", "", "", "", "6"],
    ["Total (45)", "", "", "", "36 (80 %)"],
], anchos=[2.0, 1.0, 1.0, 1.0, 1.0])
el.append(P("Cada solucionario muestra la sección de cada pregunta, así que el conteo es directo."))

el.append(SALTO())
el.append(P("7. El día del examen", "h1"))
el += lista([
    "Documento de identidad vigente con foto, con el mismo nombre de la inscripción.",
    "En línea: cámara web, micrófono, conexión estable, una sola pantalla y escritorio despejado. Haz la "
    "comprobación del sistema del proveedor con antelación.",
    "Conéctate 15 minutos antes. No se permiten papeles, teléfonos ni otras personas en la sala.",
    "Al terminar verás si aprobaste; el certificado digital llega por correo días después.",
])
el.append(caja("nota", "Si no apruebas, el informe muestra el desempeño por sección. Úsalo con la tabla de la "
                       "sección 2 para saber qué bloques repasar antes del siguiente intento."))

el.append(PageBreak())
el.append(P("8. Vocabulario del examen en inglés", "h1"))
el += tabla(["Inglés", "Español", "Para qué fijarse"], [
    ["Which of the following", "¿Cuál de las siguientes...?", "Una sola respuesta correcta"],
    ["NOT / EXCEPT", "NO / EXCEPTO", "Invierte la pregunta"],
    ["most efficient / least effort", "más eficiente / menor esfuerzo", "Busca la opción gestionada o incremental"],
    ["incrementally", "de forma incremental", "Procesar solo lo nuevo (Auto Loader, streaming tables)"],
    ["idempotent", "idempotente", "Repetir no duplica (COPY INTO)"],
    ["upstream / downstream", "aguas arriba / aguas abajo", "Dependencias de tareas y linaje"],
    ["managed / external", "gestionada / externa", "Quién controla los archivos"],
    ["grant / revoke / owner", "conceder / revocar / dueño", "Permisos de Unity Catalog"],
    ["row filter / column mask", "filtro de filas / máscara de columna", "Seguridad fina"],
    ["skew / spill", "sesgo / derrame a disco", "Diagnóstico de rendimiento"],
    ["target / deploy", "target / desplegar", "Bundles"],
    ["repair run", "reparar ejecución", "Repetir solo lo fallido"],
], anchos=[1.9, 2.0, 2.1])

el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Databricks Certified Data Engineer Associate</i>. "
    f"<link href='{CERT}' color='#257de0'>databricks.com</link>",
    "Databricks. <i>Exam guide</i> (agosto 2026), enlazada desde la página anterior.",
    "Databricks. <i>Documentation</i>. "
    "<link href='https://docs.databricks.com/aws/en/' color='#257de0'>docs.databricks.com</link>",
    "Databricks Academy. <i>Data Engineering with Databricks</i> (curso de preparación recomendado por Databricks).",
])

construir(DESTINO, el, "Bloque 25 - Simulacros", "Bloque 25 · Simulacros")
