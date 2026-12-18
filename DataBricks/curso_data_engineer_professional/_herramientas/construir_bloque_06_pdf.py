"""Construye la guía teórica en PDF del Bloque 6 (ventanas, joins y agregaciones avanzadas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_06 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(6) / "B06_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
SQL = DBX + "sql/language-manual/"

el = []
el += portada("Bloque 6<br/>Ventanas, joins y agregaciones", "Manipulación de datos de nivel profesional",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B06_teoria_ventanas_joins</b>, que valora ventas con el precio vigente, calcula "
            "rankings, medias móviles y subtotales. Cubre el objetivo 3.1 de la guía (transformaciones complejas)."))

el.append(P("1. Tipos de join", "h1"))
el.append(figura(fig["joins"], "Figura 1. Qué filas devuelve cada join.", 16))
el += tabla(["Join", "Devuelve", "Uso"], [
    ["INNER", "Coincidencias", "Dimensión completa"],
    ["LEFT", "Toda la izquierda", "No perder hechos"],
    ["FULL", "Todo", "Reconciliar fuentes"],
    ["LEFT SEMI", "Izquierda con pareja (sin duplicar)", "Existencia"],
    ["LEFT ANTI", "Izquierda sin pareja", "Huérfanos, deltas"],
    ["CROSS", "Producto cartesiano", "Calendarios, combinaciones pequeñas"],
], anchos=[1.3, 2.6, 2.1])
el.append(caja("alerta", "NULL = NULL no es verdadero: las claves nulas nunca coinciden. Para comparar columnas que "
                         "pueden ser nulas usa &lt;=&gt; (eqNullSafe)" + L("JOIN", SQL + "sql-ref-syntax-qry-select-join") + "."))

el.append(P("2. Join as-of", "h1"))
el.append(codigo('''
# Precio vigente en la fecha de cada venta
w = Window.partitionBy("id_venta").orderBy(F.desc("desde"))
(ventas.join(precios, (ventas.id_producto == precios.id_producto)
                      & (precios.desde <= ventas.fecha))
       .withColumn("rn", F.row_number().over(w)).filter("rn = 1"))
# Vigencias materializadas
precios.withColumn("hasta", F.lead("desde").over(
    Window.partitionBy("id_producto").orderBy("desde")))
'''))
el.append(P("En Databricks, la pista /*+ RANGE_JOIN(t, bin) */ acelera los joins por rango" +
            L("Range join", DBX + "optimizations/range-join") + "."))

el.append(SALTO())
el.append(P("3. Funciones de ventana", "h1"))
el += tabla(["Función", "Con valores 100, 90, 90, 80"], [
    ["row_number()", "1, 2, 3, 4"], ["rank()", "1, 2, 2, 4"], ["dense_rank()", "1, 2, 2, 3"],
    ["lag / lead", "Valor de la fila anterior / siguiente"],
    ["sum(...) OVER (ORDER BY ...)", "Acumulado"],
], anchos=[2.4, 3.6])
el.append(codigo('''
-- Top 2 por tienda (Databricks SQL)
SELECT * FROM ventas
QUALIFY row_number() OVER (PARTITION BY id_tienda
                           ORDER BY monto DESC, id_venta) <= 2
'''))
el.append(P("QUALIFY filtra por funciones de ventana" + L("QUALIFY", SQL + "sql-ref-syntax-qry-select-qualify") +
            ". El orden de la ventana debe ser único para que el resultado sea determinista."))
el.append(figura(fig["marcos"], "Figura 2. ROWS cuenta filas; RANGE cuenta valores.", 15))
el += lista([
    "Con ORDER BY y sin marco, el marco por defecto es RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW" +
    L("Window functions", SQL + "sql-ref-window-functions") + ".",
    "Sin ORDER BY, la ventana abarca toda la partición (participación sobre el total).",
    "Patrón gaps and islands: lag + acumulado de rupturas como id de grupo.",
])

el.append(SALTO())
el.append(P("4. Agregaciones avanzadas", "h1"))
el += tabla(["Construcción", "Niveles o efecto"], [
    ["ROLLUP(a, b)", "(a, b), (a), ()"],
    ["CUBE(a, b)", "(a, b), (a), (b), ()"],
    ["GROUPING SETS", "Los niveles que indiques"],
    ["grouping_id() / grouping()", "Distingue subtotal de NULL real"],
    ["max_by(x, y)", "x de la fila con mayor y"],
    ["percentile / percentile_approx", "Exacto / aproximado y barato"],
    ["count_if, FILTER (WHERE ...)", "Agregados condicionales"],
    ["PIVOT / UNPIVOT", "Largo ↔ ancho"],
], anchos=[2.6, 3.4])
el.append(caja("examen", "SEMI = existe (columnas de la izquierda). ANTI = no existe. rank salta, dense_rank no. ROLLUP es "
                         "jerárquico, CUBE combina todo" + L("GROUP BY", SQL + "sql-ref-syntax-qry-select-groupby") + "."))

el.append(P("5. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "LEFT + LEFT ANTI para huérfanos · SEMI para existencia · orden único en rankings · marco explícito "
                       "en medias móviles · grouping_id con ROLLUP · lista de valores en PIVOT."))
el.append(caja("mal", "CROSS JOIN accidental · = con columnas nulas · ventana sin PARTITION BY sobre millones de filas · "
                      "PIVOT con miles de valores."))
el += seccion_casos_pdf(6, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Función de ventana", "Window function", "Cálculo por fila sobre filas relacionadas"],
    ["Marco", "Frame", "Filas de la partición que entran en el cálculo"],
    ["Join por rango", "Range join", "Join con condición de intervalo"],
    ["Valor vigente", "As-of value", "El último valor válido en un momento"],
    ["Subtotal", "Subtotal / grouping set", "Agregado a un nivel superior"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Window functions</i>. " + LK("docs.databricks.com", SQL + "sql-ref-window-functions"),
    "Databricks. <i>JOIN</i>. " + LK("docs.databricks.com", SQL + "sql-ref-syntax-qry-select-join"),
    "Databricks. <i>GROUP BY clause</i>. " + LK("docs.databricks.com", SQL + "sql-ref-syntax-qry-select-groupby"),
    "Databricks. <i>Range join optimization</i>. " + LK("docs.databricks.com", DBX + "optimizations/range-join"),
])

construir(DESTINO, el, "Bloque 6 - Ventanas, joins y agregaciones", "Bloque 6 · Ventanas, joins y agregaciones")
