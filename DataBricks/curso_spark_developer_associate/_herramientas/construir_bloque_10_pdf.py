"""Construye la guía teórica en PDF del Bloque 10 (window functions)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_10 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_window_functions" / "B10_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 10<br/>Window functions", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B10_teoria_window_functions</b>. Las funciones de ventana calculan un valor "
            "por fila usando un grupo de filas relacionadas, sin colapsarlas como hace groupBy" +
            L("Window", API + "Window.html") + "."))
el.append(figura(fig["ventana"], "Figura 1. groupBy colapsa; una ventana conserva todas las filas.", 15))

el.append(P("1. Definir una ventana", "h1"))
el.append(codigo('''
from pyspark.sql.window import Window
w = (Window.partitionBy("grupo")
           .orderBy(F.desc("nota"))
           .rowsBetween(Window.unboundedPreceding, Window.currentRow))
df.withColumn("acumulado", F.sum("nota").over(w))
'''))
el.append(caja("alerta", "Sin partitionBy, todas las filas van a una sola partición (aviso \"No Partition Defined "
                         "for Window operation!\"): lento o fallo de memoria con datos grandes."))

el.append(SALTO())
el.append(P("2. Ranking", "h1"))
el += tabla(["Función", "Notas 90, 85, 85, 70", "Empates"], [
    ["row_number()", "1, 2, 3, 4", "Números distintos (desempate arbitrario)"],
    ["rank()", "1, 2, 2, 4", "Mismo puesto, deja huecos"],
    ["dense_rank()", "1, 2, 2, 3", "Mismo puesto, sin huecos"],
    ["percent_rank()", "0, 0.33, 0.33, 1", "(rank - 1) / (n - 1)"],
    ["cume_dist()", "0.25, 0.75, 0.75, 1", "Fracción de filas ≤ actual"],
    ["ntile(n)", "", "Reparte en n cubetas"],
], anchos=[1.6, 1.9, 2.5])
el.append(caja("examen", "rank deja huecos tras un empate; dense_rank no. row_number nunca repite números" +
               L("functions.rank", API + "functions.rank.html") + "."))
el.append(codigo('''
w = Window.partitionBy("categoria").orderBy(F.desc("unidades"), "id_producto")
top3 = df.withColumn("rn", F.row_number().over(w)).filter("rn <= 3")
ultimo = df.withColumn("rn", F.row_number().over(
    Window.partitionBy("id_cliente").orderBy(F.desc("ts")))).filter("rn = 1")
'''))

el.append(SALTO())
el.append(P("3. lag, lead y compañía", "h1"))
el += tabla(["Función", "Devuelve"], [
    ["lag(col, n=1, defecto)", "Valor n filas antes (null en la primera fila)"],
    ["lead(col, n=1, defecto)", "Valor n filas después"],
    ["first / last(col, ignorenulls)", "Primer / último valor del marco"],
    ["nth_value(col, n)", "Valor de la fila n del marco"],
], anchos=[2.5, 3.5])
el.append(P("Ver lag" + L("functions.lag", API + "functions.lag.html") +
            ". Uso típico: crecimiento respecto al periodo anterior y tiempo entre eventos."))

el.append(SALTO())
el.append(P("4. Marcos", "h1"))
el.append(figura(fig["marcos"], "Figura 2. Filas que entran en el cálculo según el marco.", 15))
el += tabla(["Marco", "Significado"], [
    ["rowsBetween(a, b)", "Filas físicas relativas a la actual"],
    ["rangeBetween(a, b)", "Valores de la columna de orden (empates juntos)"],
    ["Sin orderBy, sin marco", "Toda la partición"],
    ["Con orderBy, sin marco", "RANGE UNBOUNDED PRECEDING AND CURRENT ROW (acumulado)"],
], anchos=[2.2, 3.8])
el.append(caja("alerta", "F.last(col).over(Window.partitionBy(g).orderBy(f)) devuelve la fila actual (marco por "
                         "defecto), no la última del grupo. Amplía el marco a unboundedFollowing" +
               L("WindowSpec.rowsBetween", API + "WindowSpec.rowsBetween.html") + "."))

el.append(SALTO())
el.append(P("5. SQL y rendimiento", "h1"))
el.append(codigo('''
SELECT grupo, alumno,
       RANK() OVER (PARTITION BY grupo ORDER BY nota DESC) AS puesto,
       SUM(nota) OVER (PARTITION BY grupo ORDER BY nota
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado
FROM notas
'''))
el.append(P("Databricks añade QUALIFY para filtrar por una ventana sin subconsulta; Apache Spark de código abierto "
            "no la incluye" + L("Window functions (SQL)", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html") +
            ". En el plan físico, una ventana aparece como Exchange + Sort + Window."))

el.append(SALTO())
el.append(P("6. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Definir la ventana una vez y reutilizarla; añadir desempates para resultados deterministas."))
el.append(caja("bien", "row_number + filtro para top-N y último registro por clave."))
el.append(caja("mal", "Ventanas sin partitionBy sobre tablas grandes."))
el.append(caja("mal", "last() con el marco por defecto esperando el último del grupo."))
el.append(P("Resumen", "h2"))
el += lista([
    "F.funcion().over(w); la ventana no colapsa filas.",
    "rank (huecos), dense_rank (sin huecos), row_number (único).",
    "lag atrás, lead adelante; la primera fila de lag es null.",
    "rowsBetween cuenta filas; rangeBetween cuenta valores.",
    "Con orderBy y sin marco, los agregados son acumulados.",
])

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Función de ventana", "Window function", "Calcula por fila sobre un grupo de filas"],
    ["Partición de ventana", "Window partition", "Grupo independiente de filas"],
    ["Marco", "Frame", "Filas relativas a la actual que entran en el cálculo"],
    ["Total acumulado", "Running total", "Suma desde el inicio hasta la fila actual"],
    ["Media móvil", "Moving average", "Promedio de las últimas n filas"],
    ["Islas y huecos", "Gaps and islands", "Detectar rachas consecutivas"],
], anchos=[1.8, 1.8, 2.4])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>PySpark Window</i>. <link href='" + API + "Window.html' color='#257de0'>spark.apache.org (PySpark API)</link>",
    "Apache Spark. <i>Window Functions (SQL)</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html</link>",
    "Databricks. <i>QUALIFY clause</i>. <link href='https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-qualify' color='#257de0'>docs.databricks.com</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 7.",
])

construir(DESTINO, el, "Bloque 10 - Window functions", "Bloque 10 · Window functions")
