"""Construye la guía teórica en PDF del Bloque 11 (capa oro)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_11 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_capa_oro" / "B11_guia_teorica.pdf"
SQLREF = DBX + "sql/language-manual/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 11<br/>Capa oro: agregaciones, ventanas<br/>y vistas materializadas",
              "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B11_teoria_capa_oro</b>. Cubre los objetos oro del objetivo 3.6 (vistas "
            "materializadas, vistas y streaming tables) y las agregaciones del 3.4."))

el.append(P("1. La capa oro", "h1"))
el += tabla(["Modelo", "Qué es"], [
    ["Esquema en estrella", "Hechos (eventos medibles: claves + métricas) + dimensiones (contexto)"],
    ["Agregados / data marts", "Tablas resumidas para un uso concreto (ventas diarias por canal)"],
], anchos=[1.8, 4.2])
el.append(P("Define la granularidad (¿una fila por qué?), usa nombres de negocio y documenta con COMMENT" +
            L("Medallion architecture", DBX + "lakehouse/medallion") + "."))

el.append(P("2. Agregaciones", "h1"))
el.append(codigo('''
SELECT canal,
       count(*)                                      AS pedidos,
       count(*) FILTER (WHERE estado = 'cancelado')  AS cancelados,
       sum(total) FILTER (WHERE estado = 'completado') AS ventas,
       percentile_approx(total, 0.5)                 AS mediana,
       max_by(id_cliente, total)                     AS cliente_mayor_ticket
FROM pedidos
GROUP BY ALL
HAVING count(*) > 100;
'''))
el += lista([
    "<b>GROUP BY ALL</b> agrupa por todas las columnas no agregadas.",
    "<b>HAVING</b> filtra después de agregar; <b>WHERE</b>, antes.",
    "count(DISTINCT x) es exacto; approx_count_distinct(x) es aproximado y más barato" +
    L("Aggregate functions", SQLREF + "sql-ref-functions-builtin#aggregate-functions") + ".",
])

el.append(SALTO())
el.append(P("3. Subtotales y PIVOT", "h1"))
el += tabla(["Cláusula", "Niveles para (a, b)"], [
    ["ROLLUP(a, b)", "(a, b), (a), total: jerárquico"],
    ["CUBE(a, b)", "(a, b), (a), (b), total: todas las combinaciones"],
    ["GROUPING SETS ((a), (b))", "Exactamente los niveles pedidos"],
], anchos=[2.4, 3.6])
el.append(P("En los subtotales la columna vale NULL; grouping(col) = 1 los distingue de un NULL real" +
            L("GROUP BY", SQLREF + "sql-ref-syntax-qry-select-groupby") + "."))
el.append(codigo('''
SELECT * FROM (SELECT fecha, canal, total FROM pedidos)
PIVOT (sum(total) FOR canal IN ('app' AS app, 'tienda' AS tienda, 'web' AS web));

SELECT * FROM ventas_ancho UNPIVOT (ventas FOR canal IN (app, tienda, web));
'''))

el.append(SALTO())
el.append(P("4. Funciones de ventana", "h1"))
el.append(figura(fig["ventana"], "Figura 1. Partición, orden y marco de una función de ventana.", 15))
el += tabla(["Tipo", "Funciones"], [
    ["Ranking", "row_number (1,2,3) · rank (1,1,3) · dense_rank (1,1,2) · ntile(n)"],
    ["Desplazamiento", "lag (anterior) · lead (siguiente) · first_value · last_value"],
    ["Agregados", "sum / avg / count OVER (...): acumulados, medias móviles, % del total"],
], anchos=[1.6, 4.4])
el.append(codigo('''
SELECT fecha, ventas,
       ventas - lag(ventas) OVER (ORDER BY fecha)                          AS variacion,
       sum(ventas) OVER (ORDER BY fecha)                                   AS acumulado,
       avg(ventas) OVER (ORDER BY fecha
                         ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)         AS media_7d
FROM ventas_diarias;
'''))
el.append(P("Una ventana no colapsa filas, a diferencia de GROUP BY" +
            L("Window functions", SQLREF + "sql-ref-window-functions") + ". Sin PARTITION BY, todas las filas "
            "van a una sola tarea: cuidado con tablas grandes."))

el.append(SALTO())
el.append(P("5. Objetos oro", "h1"))
el.append(figura(fig["objetos"], "Figura 2. Vista, vista materializada y streaming table.", 15))
el += tabla(["Objeto", "¿Guarda datos?", "Actualización"], [
    ["Vista", "No", "Siempre al día (se calcula al consultar)"],
    ["Tabla (CTAS / MERGE)", "Sí", "La programas tú"],
    ["Vista materializada", "Sí", "REFRESH manual, SCHEDULE o TRIGGER ON UPDATE; incremental"],
    ["Streaming table", "Sí", "Procesa solo lo nuevo (append)"],
], anchos=[1.8, 1.2, 3.0])
el.append(codigo('''
CREATE OR REPLACE MATERIALIZED VIEW ventas_diarias
  SCHEDULE EVERY 1 HOUR
AS SELECT fecha, canal, sum(total) AS ventas FROM pedidos GROUP BY ALL;
REFRESH MATERIALIZED VIEW ventas_diarias;
'''))
el.append(P("Se crean desde Databricks SQL, un notebook serverless o un pipeline declarativo; el refresco "
            "incremental requiere row tracking en las tablas de origen" +
            L("Materialized views", DBX + "ldp/dbsql/materialized") + "."))

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Granularidad documentada · vistas materializadas para agregados costosos · FILTER y "
                       "GROUP BY ALL · lista de valores en PIVOT · PARTITION BY en las ventanas."))
el.append(caja("mal", "Dashboards que agregan plata en cada consulta · ventanas sin partición en tablas grandes · "
                      "confundir rank y dense_rank · ROLLUP sin grouping()."))
el.append(caja("examen", "rank vs dense_rank vs row_number · lag/lead · ROLLUP/CUBE · vista (sin datos) vs vista "
                         "materializada (REFRESH) vs streaming table (incremental)."))

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tabla de hechos", "Fact table", "Eventos medibles con claves y métricas"],
    ["Dimensión", "Dimension", "Contexto descriptivo (cliente, producto)"],
    ["Granularidad", "Grain", "Qué representa una fila"],
    ["Función de ventana", "Window function", "Cálculo sobre filas relacionadas sin agrupar"],
    ["Marco", "Frame", "Filas de la ventana para la fila actual"],
    ["Vista materializada", "Materialized view", "Resultado de una consulta guardado y refrescable"],
], anchos=[2.0, 2.0, 2.0])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Window functions</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-window-functions"),
    "Databricks. <i>GROUP BY clause</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-syntax-qry-select-groupby"),
    "Databricks. <i>Use materialized views in Databricks SQL</i>. " + LK("docs.databricks.com", DBX + "ldp/dbsql/materialized"),
    "Kimball, R. y Ross, M. <i>The Data Warehouse Toolkit</i> (3.ª ed.). Wiley, 2013.",
])

construir(DESTINO, el, "Bloque 11 - Capa oro", "Bloque 11 · Capa oro")
