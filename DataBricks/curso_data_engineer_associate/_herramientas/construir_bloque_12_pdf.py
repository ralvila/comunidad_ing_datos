"""Construye la guía teórica en PDF del Bloque 12 (Databricks SQL)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_12 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_databricks_sql" / "B12_guia_teorica.pdf"
SQLREF = DBX + "sql/language-manual/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 12<br/>Databricks SQL", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B12_teoria_databricks_sql</b>. Cubre la elección de cómputo SQL (objetivo 1.2) "
            "y cómo servir la capa oro a los usuarios (3.6) con consultas, dashboards y alertas."))

el.append(P("1. Piezas de Databricks SQL", "h1"))
el += tabla(["Pieza", "Para qué"], [
    ["SQL warehouse", "Cómputo para SQL con Photon"],
    ["SQL editor", "Escribir, guardar y compartir consultas"],
    ["Query history / profile", "Qué se ejecutó, cuánto tardó y por qué"],
    ["Dashboards (AI/BI)", "Visualizaciones con filtros, publicables y programables"],
    ["Alerts", "Consulta + condición + horario + destino"],
    ["Genie", "Preguntas en lenguaje natural sobre tablas elegidas"],
], anchos=[2.0, 4.0])
el.append(P("Más información en la documentación de Databricks SQL" + L("Databricks SQL", DBX + "sql/") + "."))

el.append(SALTO())
el.append(P("2. SQL warehouses", "h1"))
el.append(figura(fig["escalado"], "Figura 1. Tamaño frente a número de clústeres.", 15))
el += tabla(["Tipo", "Arranque", "Notas"], [
    ["Serverless", "Segundos", "Recomendado; Photon, Predictive I/O, IWM"],
    ["Pro", "Minutos", "En tu cuenta cloud; Photon y Predictive I/O"],
    ["Classic", "Minutos", "Básico, sin Predictive I/O"],
], anchos=[1.4, 1.3, 3.3])
el += tabla(["Síntoma", "Ajuste"], [
    ["Una consulta grande es lenta", "Aumentar el tamaño"],
    ["Colas en horas pico (muchos usuarios)", "Aumentar el máximo de clústeres"],
    ["Mucho tiempo ocioso facturado", "Reducir el auto stop"],
], anchos=[3.2, 2.8])
el.append(P("En Free Edition hay un solo SQL warehouse serverless 2X-Small" +
            L("Warehouse sizing", DBX + "compute/sql-warehouse/warehouse-behavior") + "."))

el.append(SALTO())
el.append(P("3. Parámetros, variables y SQL dinámico", "h1"))
el.append(codigo('''
SELECT canal, count(*) FROM pedidos
WHERE fecha >= :desde AND canal = :canal GROUP BY ALL;        -- parámetros
SELECT count(*) FROM IDENTIFIER(:tabla);                      -- nombre parametrizado

DECLARE OR REPLACE VARIABLE umbral DOUBLE DEFAULT 1000;       -- variables de sesión
SET VAR umbral = 2000;
SELECT count(*) FROM pedidos WHERE total > umbral;

DECLARE OR REPLACE VARIABLE filas BIGINT;
EXECUTE IMMEDIATE 'SELECT count(*) FROM clientes' INTO filas; -- SQL dinámico
'''))
el.append(codigo('''
spark.sql("SELECT * FROM pedidos WHERE canal = :canal", args={"canal": "web"})
'''))
el.append(caja("alerta", "Concatenar texto del usuario en el SQL permite inyección (x' OR '1'='1). Los parámetros "
                         "viajan como datos." + L("Parameter markers", SQLREF + "sql-ref-parameter-marker")))
el.append(P("SQL scripting (BEGIN ... END) añade variables locales, IF, CASE, bucles y manejo de errores; "
            "CREATE PROCEDURE y CALL permiten procedimientos almacenados."))

el.append(P("4. Cachés e historial", "h1"))
el += lista([
    "<b>Caché de resultados</b>: misma consulta y datos sin cambios = respuesta inmediata "
    "(SET use_cached_result = false para medir).",
    "<b>Caché de disco</b>: copias locales de los Parquet en los SSD de los nodos.",
    "<b>Query history</b> y <b>query profile</b>: duración, warehouse, plan y métricas por operador; también en "
    "system.query.history" + L("Query history", DBX + "sql/user/queries/query-history") + ".",
])

el.append(SALTO())
el.append(P("5. Dashboards, alertas y Genie", "h1"))
el.append(figura(fig["alerta"], "Figura 2. Cómo funciona una alerta.", 15))
el += lista([
    "<b>Dashboards de AI/BI</b>: datasets (SQL o tablas) + visualizaciones + filtros; se publican, se programan "
    "envíos y se versionan como .lvdash.json" + L("AI/BI dashboards", DBX + "dashboards/") + ".",
    "<b>Alertas</b>: estados OK, TRIGGERED y UNKNOWN; notifican a destinos (email, Slack, Teams, webhook)" +
    L("Alerts", DBX + "sql/user/alerts/") + ".",
    "<b>Genie</b>: preguntas en lenguaje natural con instrucciones y ejemplos curados.",
])

el.append(P("6. Acceso programático", "h1"))
el += tabla(["Vía", "Para qué"], [
    ["JDBC / ODBC", "BI (Power BI, Tableau, Excel) y aplicaciones"],
    ["Statement Execution API", "SQL por REST desde cualquier lenguaje"],
    ["SDK / CLI", "w.statement_execution, databricks warehouses list"],
    ["Partner Connect", "Herramientas de terceros con pocos clics"],
], anchos=[2.2, 3.8])
el.append(P("Se necesitan el server hostname, el HTTP path del warehouse y una credencial" +
            L("Statement Execution API", DBX + "dev-tools/sql-execution-tutorial") + "."))

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Serverless con auto stop corto · tamaño según la consulta más pesada y clústeres según la "
                       "concurrencia · parámetros · dashboards sobre oro · destinos de notificación compartidos."))
el.append(caja("mal", "Warehouses grandes siempre encendidos · subir el tamaño para resolver colas · medir sin "
                      "tener en cuenta la caché."))
el.append(caja("examen", "Tamaño = velocidad; clústeres = concurrencia; auto stop = coste. :param e IDENTIFIER. "
                         "Alerta = consulta + condición + horario + destino."))

el.append(SALTO())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Almacén SQL", "SQL warehouse", "Cómputo para consultas SQL"],
    ["Concurrencia", "Concurrency", "Consultas que se ejecutan a la vez"],
    ["Parada automática", "Auto stop", "Apagado tras minutos sin uso"],
    ["Marcador de parámetro", "Parameter marker", ":nombre en una consulta"],
    ["Alerta", "Alert", "Notificación cuando se cumple una condición"],
    ["Destino de notificación", "Notification destination", "Email, Slack, Teams, webhook"],
], anchos=[2.0, 2.2, 1.8])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>SQL warehouse sizing, scaling, and queuing behavior</i>. " +
    LK("docs.databricks.com", DBX + "compute/sql-warehouse/warehouse-behavior"),
    "Databricks. <i>Parameter markers</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-parameter-marker"),
    "Databricks. <i>AI/BI dashboards</i>. " + LK("docs.databricks.com", DBX + "dashboards/"),
    "Databricks. <i>Databricks SQL alerts</i>. " + LK("docs.databricks.com", DBX + "sql/user/alerts/"),
])

construir(DESTINO, el, "Bloque 12 - Databricks SQL", "Bloque 12 · Databricks SQL")
