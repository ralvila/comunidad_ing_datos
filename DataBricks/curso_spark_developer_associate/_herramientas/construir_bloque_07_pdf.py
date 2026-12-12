"""Construye la guía teórica en PDF del Bloque 7 (joins)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_07 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_joins" / "B07_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 7<br/>Joins", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B07_teoria_joins</b>. Un join combina las columnas de dos DataFrames "
            "emparejando filas por una condición. Es la operación más frecuente en el examen después de las "
            "agregaciones y una de las que más problemas de rendimiento causa."))

el.append(P("1. Sintaxis", "h1"))
el.append(codigo('''
izquierda.join(derecha, on=None, how="inner")
# Clave por nombre: aparece una sola vez
ventas.join(tiendas, "id_tienda")
# Varias claves por nombre
clientes.join(tiendas, ["pais", "ciudad"], "left")
# Expresión: la clave aparece dos veces
ventas.join(tiendas, ventas.id_tienda == tiendas.id_tienda)
'''))
el.append(P("Valores válidos de <i>how</i>" + L("DataFrame.join", API + "DataFrame.join.html") +
            ": inner, cross, outer/full/fullouter/full_outer, left/leftouter/left_outer, right/rightouter/"
            "right_outer, semi/leftsemi/left_semi, anti/leftanti/left_anti."))
el.append(caja("examen", "Sin <i>how</i>, el join es <b>inner</b>. Con <i>on</i> por nombre, la clave aparece una "
                         "sola vez en el resultado; en un full outer join esa columna es el coalesce de ambas."))

el.append(SALTO())
el.append(P("2. Tipos de join", "h1"))
el.append(figura(fig["tipos"], "Figura 1. Filas que conserva cada tipo de join (A = izquierda, B = derecha).", 15))
el += tabla(["how", "Devuelve", "Columnas"], [
    ["inner", "Filas con pareja en ambos lados", "A + B"],
    ["left", "Todas las de A; B nulo si no hay pareja", "A + B"],
    ["right", "Todas las de B; A nulo si no hay pareja", "A + B"],
    ["full / outer", "Todas las de A y de B", "A + B"],
    ["left_semi", "Filas de A con pareja (sin duplicar)", "Solo A"],
    ["left_anti", "Filas de A sin pareja", "Solo A"],
    ["cross", "Cada fila de A con cada fila de B (n × m)", "A + B"],
], anchos=[1.4, 3.4, 1.2])
el.append(caja("alerta", "Si la clave de la derecha no es única, un inner o left join <b>multiplica</b> filas. "
                         "Compara siempre los conteos antes y después del join."))

el.append(SALTO())
el.append(P("3. Ambigüedad, nulos y NOT IN", "h1"))
el.append(P("Si los dos DataFrames tienen una columna con el mismo nombre y no es la clave por nombre, "
            "<i>select(\"pais\")</i> falla con <b>AMBIGUOUS_REFERENCE</b>. Soluciones: unir por nombre, "
            "<i>df[\"col\"]</i>, alias de DataFrame" + L("DataFrame.alias", API + "DataFrame.alias.html") +
            " o renombrar antes del join."))
el.append(codigo('''
c, t = clientes.alias("c"), tiendas.alias("t")
(c.join(t, F.col("c.ciudad") == F.col("t.ciudad"))
  .select("c.id_cliente", "t.nombre_tienda"))
a.join(b, a.k.eqNullSafe(b.k))   # null empareja con null (<=>)
'''))
el += tabla(["Situación", "Resultado"], [
    ["Clave nula con igualdad (==)", "Nunca empareja"],
    ["Clave nula con eqNullSafe (<=>)", "Empareja con otra clave nula"],
    ["x NOT IN (subconsulta con un null)", "Ninguna fila (la condición es null)"],
    ["NOT EXISTS / left_anti", "Funciona como se espera con nulos"],
], anchos=[3.2, 2.8])
el.append(P("La lógica de tres valores de SQL explica estos resultados" +
            L("NULL semantics", "https://spark.apache.org/docs/latest/sql-ref-null-semantics.html") + "."))

el.append(SALTO())
el.append(P("4. Varias claves, joins no equi y self joins", "h1"))
el.append(codigo('''
rangos = spark.createDataFrame(
    [(0.0, 50.0, "económico"), (50.0, 200.0, "medio")],
    "desde DOUBLE, hasta DOUBLE, gama STRING")
cond = ((ventas.precio_unitario >= rangos.desde)
        & (ventas.precio_unitario < rangos.hasta))
ventas.join(F.broadcast(rangos), cond)          # non-equi join

a, b = clientes.alias("a"), clientes.alias("b")
a.join(b, (F.col("a.ciudad") == F.col("b.ciudad"))
          & (F.col("a.id_cliente") < F.col("b.id_cliente")))   # self join
'''))
el.append(caja("tip", "En un self join, la condición <i>a.id &lt; b.id</i> evita emparejar una fila consigo misma "
                      "y cuenta cada pareja una sola vez."))

el.append(SALTO())
el.append(P("5. Estrategias de join", "h1"))
el.append(figura(fig["estrategias"], "Figura 2. Broadcast hash join frente a sort-merge join.", 15))
el += tabla(["Estrategia", "Se usa cuando", "Shuffle"], [
    ["Broadcast hash join", "Un lado ≤ autoBroadcastJoinThreshold (10 MB) o con hint", "No (lado grande)"],
    ["Sort-merge join", "Igualdad entre dos tablas grandes (por defecto)", "Ambos lados"],
    ["Shuffled hash join", "Igualdad; un lado cabe en memoria por partición", "Ambos lados"],
    ["Broadcast nested loop", "Condiciones no equi, cross join con lado pequeño", "No"],
    ["Cartesian product", "Cross join sin lado pequeño", "Sí"],
], anchos=[1.9, 3.0, 1.1])
el.append(P("Hints: <i>F.broadcast(df)</i>, <i>df.hint(\"broadcast\")</i>, <i>\"merge\"</i>, <i>\"shuffle_hash\"</i>, "
            "<i>\"shuffle_replicate_nl\"</i>" +
            L("Join strategy hints", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-hints.html") +
            ". AQE puede cambiar a broadcast en tiempo de ejecución."))
el.append(caja("examen", "Left join: solo se puede hacer broadcast de la derecha. Right join: de la izquierda. "
                         "Full outer: no admite broadcast hash join."))
el.append(caja("alerta", "Hacer broadcast de una tabla grande puede agotar la memoria del driver (que la recoge) "
                         "y de cada executor (que recibe una copia)."))

el.append(SALTO())
el.append(P("6. Sesgo de datos (skew)", "h1"))
el.append(P("Cuando pocas claves concentran muchas filas, una tarea tarda mucho más que el resto. Remedios: "
            "<b>AQE skew join</b> (spark.sql.adaptive.skewJoin.enabled)" +
            L("Adaptive Query Execution", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution") +
            ", broadcast de la tabla pequeña, filtrar las claves problemáticas (como los nulos) y <b>salting</b>."))

el.append(SALTO())
el.append(P("7. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Seleccionar solo las columnas necesarias antes del join."))
el.append(caja("bien", "left_semi / left_anti para preguntas de existencia."))
el.append(caja("bien", "Broadcast de tablas de dimensión pequeñas."))
el.append(caja("mal", "Unir sin comprobar que la clave de la tabla de dimensión es única."))
el.append(caja("mal", "NOT IN con subconsultas que pueden contener nulos."))
el.append(P("Resumen", "h2"))
el += lista([
    "how por defecto: inner. Nombre de clave → una columna; expresión → dos.",
    "left_semi y left_anti devuelven solo columnas de la izquierda.",
    "Las claves nulas no emparejan; eqNullSafe sí.",
    "Broadcast hash join evita el shuffle de la tabla grande; sort-merge es el predeterminado.",
    "El sesgo se mitiga con AQE, broadcast o salting.",
])

el.append(PageBreak())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Combinación", "Join", "Unir columnas de dos tablas por una condición"],
    ["Clave", "Key", "Columna(s) usadas para emparejar"],
    ["Semi join", "Semi join", "Filtro: filas con pareja"],
    ["Anti join", "Anti join", "Filtro: filas sin pareja"],
    ["Producto cartesiano", "Cross join", "Todas las combinaciones"],
    ["Difusión", "Broadcast", "Copiar una tabla pequeña a todos los executors"],
    ["Sesgo", "Skew", "Distribución desigual de filas por clave"],
    ["Sal", "Salt", "Sufijo aleatorio para repartir una clave sesgada"],
], anchos=[1.7, 1.7, 2.6])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>DataFrame.join</i>. <link href='" + API + "DataFrame.join.html' color='#257de0'>spark.apache.org (PySpark API)</link>",
    "Apache Spark. <i>JOIN clause</i>. <link href='https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-join.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref-syntax-qry-select-join.html</link>",
    "Apache Spark. <i>Performance Tuning</i>. <link href='https://spark.apache.org/docs/latest/sql-performance-tuning.html' color='#257de0'>spark.apache.org/docs/latest/sql-performance-tuning.html</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 8.",
    "Damji, J. et al. (2020). <i>Learning Spark</i>, 2.ª ed. O'Reilly. Capítulo 7.",
])

construir(DESTINO, el, "Bloque 7 - Joins", "Bloque 7 · Joins")
