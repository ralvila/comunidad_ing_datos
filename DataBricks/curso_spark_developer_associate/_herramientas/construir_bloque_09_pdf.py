"""Construye la guía teórica en PDF del Bloque 9 (funciones de Spark SQL)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_09 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_funciones_sql" / "B09_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.functions."
SQLREF = "https://spark.apache.org/docs/latest/api/sql/index.html"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 9<br/>Funciones de Spark SQL", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B09_teoria_funciones_sql</b>. Es una guía de consulta rápida: las funciones "
            "integradas resuelven casi todo y son mucho más rápidas que una UDF" + L("Built-in functions", SQLREF) + "."))
el.append(codigo('''
from pyspark.sql import functions as F
df.select(F.upper("nombre"))          # API de Python
df.selectExpr("upper(nombre)")        # expresión SQL
F.expr("try_to_timestamp(s, 'dd/MM/yyyy')")   # funciones solo SQL
'''))

el.append(P("1. Texto", "h1"))
el += tabla(["Función", "Ejemplo → resultado", "Nota"], [
    ["concat", "concat('a', null) → null", "Un nulo anula todo"],
    ["concat_ws", "concat_ws('-', 'a', null, 'b') → a-b", "Ignora nulos"],
    ["substring", "substring('Spark', 2, 3) → par", "Posición desde 1"],
    ["split", "split('a,b', ',') → [a, b]", "Devuelve array; patrón regex"],
    ["lpad / rpad", "lpad('7', 3, '0') → 007", "Relleno"],
    ["instr", "instr('Spark', 'a') → 3", "0 si no aparece"],
    ["translate", "translate('abc', 'ab', 'xy') → xyc", "Carácter a carácter"],
    ["initcap", "initcap('hola MUNDO') → Hola Mundo", ""],
    ["regexp_extract", "regexp_extract(s, '(\\\\d+)', 1)", "Sin coincidencia → ''"],
    ["regexp_replace", "regexp_replace(s, '\\\\d', '#')", "Reemplaza todas"],
], anchos=[1.5, 3.1, 1.6])
el.append(caja("tip", "Spark usa expresiones regulares de Java" +
               L("Java Pattern", "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/regex/Pattern.html") +
               ". En Python escribe los patrones como cadenas raw: r\"\\d+\"."))

el.append(SALTO())
el.append(P("2. Fechas y horas", "h1"))
el.append(figura(fig["fechas"], "Figura 1. Conversiones entre texto, TIMESTAMP y DATE.", 15))
el += tabla(["Función", "Ejemplo → resultado"], [
    ["dayofweek / weekday", "miércoles → 4 (1 = domingo) / 2 (0 = lunes)"],
    ["datediff(fin, inicio)", "datediff('2025-03-01', '2025-02-01') → 28"],
    ["add_months", "add_months('2025-01-31', 1) → 2025-02-28"],
    ["months_between(fin, inicio)", "('2025-03-31', '2025-01-31') → 2.0"],
    ["trunc(fecha, fmt) / date_trunc(fmt, ts)", "DATE / TIMESTAMP al inicio del periodo"],
    ["last_day", "last_day('2024-02-10') → 2024-02-29"],
    ["from_utc_timestamp(ts, zona)", "12:00 UTC → 07:00 en America/Bogota"],
], anchos=[2.8, 3.2])
el.append(caja("alerta", "En modo ANSI (Spark 4) to_date('2025-13-01') lanza un error. Usa try_to_timestamp o "
                         "try_cast con datos sucios" +
               L("Datetime patterns", "https://spark.apache.org/docs/latest/sql-ref-datetime-pattern.html") + "."))
el.append(caja("examen", "MM = mes, mm = minutos. Orden de argumentos: datediff(fin, inicio), trunc(fecha, fmt), "
                         "date_trunc(fmt, ts)."))

el.append(SALTO())
el.append(P("3. Matemáticas y nulos", "h1"))
el += tabla(["Función", "Ejemplo → resultado"], [
    ["round", "round(2.5) → 3 (HALF_UP)"],
    ["bround", "bround(2.5) → 2 (HALF_EVEN, del banquero)"],
    ["ceil / floor", "ceil(2.1) → 3 / floor(2.9) → 2"],
    ["greatest / least", "greatest(1, null, 3) → 3 (ignora nulos)"],
    ["coalesce / nvl / ifnull", "Primer valor no nulo"],
    ["nullif(a, b)", "null si a = b"],
    ["try_divide", "try_divide(1, 0) → null"],
], anchos=[2.4, 3.6])
el.append(P("Ver bround" + L("functions.bround", API + "bround.html") + "."))

el.append(SALTO())
el.append(P("4. Arrays y funciones de orden superior", "h1"))
el.append(figura(fig["orden_superior"], "Figura 2. Funciones de orden superior sobre un array.", 14))
el += tabla(["Función", "Uso"], [
    ["size / array_contains", "Tamaño / pertenencia (size(null) → null en Spark 4)"],
    ["element_at / slice", "Posición desde 1; negativa cuenta desde el final"],
    ["array_distinct / sort_array / array_join", "Quitar duplicados / ordenar / unir en texto"],
    ["array_union / array_intersect / array_except", "Operaciones de conjunto"],
    ["flatten / arrays_zip / sequence", "Aplanar / emparejar / generar"],
    ["transform / filter / exists / forall / aggregate", "Lambdas sobre los elementos" +
     L("functions.transform", API + "transform.html")],
], anchos=[3.0, 3.0])

el.append(SALTO())
el.append(P("5. Maps, structs y JSON", "h1"))
el.append(codigo('''
F.create_map(F.lit("web"), "u_web")
F.map_keys("m");  F.element_at("m", "web")
F.map_from_entries(F.collect_list(F.struct("k", "v")))
F.col("proveedor.pais")
F.col("proveedor").withField("pais", F.upper("proveedor.pais"))
F.from_json("json", "a STRING, b STRUCT<c: INT>")
F.to_json("st");  F.get_json_object("json", "$.b.c")
F.schema_of_json(F.lit('{"a": 1}'))
'''))
el.append(caja("alerta", "from_json con un JSON inválido (modo PERMISSIVE) devuelve un struct con todos los campos "
                         "nulos, no null. Filtra por un campo obligatorio" + L("functions.from_json", API + "from_json.html") + "."))

el.append(SALTO())
el.append(P("6. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Función integrada antes que UDF; F.expr para funciones que solo existen en SQL."))
el.append(caja("bien", "Convertir fechas al principio del pipeline con formato explícito."))
el.append(caja("bien", "Funciones de orden superior en lugar de explode + groupBy."))
el.append(caja("mal", "Comparar fechas como texto en formatos no ISO; parsear JSON con regex."))
el.append(P("Resumen", "h2"))
el += lista([
    "Posiciones desde 1: substring, instr, element_at, slice.",
    "concat contagia nulos; concat_ws los ignora.",
    "dayofweek: 1 = domingo; weekday: 0 = lunes.",
    "round HALF_UP; bround HALF_EVEN.",
    "regexp_extract sin coincidencia → cadena vacía; get_json_object devuelve texto.",
])

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Función integrada", "Built-in function", "Función incluida en Spark"],
    ["Expresión regular", "Regular expression", "Patrón para buscar texto"],
    ["Marca de tiempo", "Timestamp", "Fecha y hora"],
    ["Zona horaria", "Time zone", "Desfase respecto de UTC"],
    ["Función de orden superior", "Higher-order function", "Recibe una lambda"],
    ["Mapa", "Map", "Pares clave-valor"],
    ["Estructura", "Struct", "Registro con campos con nombre"],
    ["Redondeo del banquero", "Banker's rounding", "HALF_EVEN: al par más cercano"],
], anchos=[1.9, 1.8, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Built-in Functions</i>. <link href='" + SQLREF + "' color='#257de0'>spark.apache.org/docs/latest/api/sql</link>",
    "Apache Spark. <i>PySpark functions</i>. <link href='https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html' color='#257de0'>spark.apache.org (PySpark API)</link>",
    "Apache Spark. <i>Datetime Patterns</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-datetime-pattern.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-datetime-pattern.html</link>",
    "Apache Spark. <i>ANSI Compliance</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-ansi-compliance.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-ansi-compliance.html</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 6.",
])

construir(DESTINO, el, "Bloque 9 - Funciones de Spark SQL", "Bloque 9 · Funciones de Spark SQL")
