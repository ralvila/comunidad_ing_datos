"""Construye la guía teórica en PDF del Bloque 8 (Lakeflow Connect, JDBC y APIs REST)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_08 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lakeflow_connect" / "B08_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 8<br/>Lakeflow Connect, JDBC y APIs REST", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B08_teoria_lakeflow_connect</b>. Cubre los objetivos 2.1, 2.4, 2.5 y 2.6 del "
            "examen: conectores de Lakeflow Connect, clientes JDBC/ODBC y REST en notebooks orquestados por Jobs, y "
            "cómo elegir el método de ingesta adecuado."))

el.append(P("1. ¿Qué método de ingesta uso?", "h1"))
el.append(figura(fig["decision"], "Figura 1. Elegir el método según la fuente.", 16))
el.append(P("Regla práctica: primero un conector gestionado; para archivos, Auto Loader; código propio (JDBC o REST) "
            "solo si no hay alternativa, orquestado con Lakeflow Jobs" +
            L("Ingestion overview", DBX + "ingestion/overview") + ". Partner Connect añade herramientas de terceros "
            "(Fivetran, Qlik...). Zerobus Ingest permite que las aplicaciones empujen registros directamente a "
            "tablas Delta."))

el.append(SALTO())
el.append(P("2. Lakeflow Connect", "h1"))
el.append(figura(fig["conectores"], "Figura 2. Conectores gestionados para SaaS y bases de datos.", 16))
el += tabla(["Pieza", "Qué es"], [
    ["Conexión", "Objeto de Unity Catalog con las credenciales (permiso USE CONNECTION)"],
    ["Gateway de ingesta", "Solo bases de datos: captura cambios (CDC) en cómputo clásico y los deja en staging"],
    ["Pipeline de ingesta", "Pipeline declarativo serverless que escribe streaming tables"],
    ["Destino", "Catálogo y esquema de Unity Catalog; una tabla por objeto"],
], anchos=[1.6, 4.4])
el += lista([
    "Carga inicial completa y después incremental.",
    "SCD tipo 1 (último valor) o tipo 2 (historial con fechas de vigencia).",
    "Evolución automática del esquema; se programa y monitorea como un pipeline" +
    L("Lakeflow Connect", DBX + "ingestion/lakeflow-connect/") + ".",
    "Conectores estándar: Auto Loader, COPY INTO, read_files, Kafka y la subida de archivos locales (Add data).",
])

el.append(SALTO())
el.append(P("3. JDBC y ODBC", "h1"))
el.append(codigo('''
clave = dbutils.secrets.get(scope="erp", key="clave")
df = (spark.read.format("jdbc")
      .option("url", "jdbc:postgresql://erp.miempresa.com:5432/ventas")
      .option("dbtable", "public.facturas")        # o .option("query", "SELECT ...")
      .option("user", "lector").option("password", clave)
      .option("partitionColumn", "id").option("lowerBound", 1)
      .option("upperBound", 1000001).option("numPartitions", 8)
      .load())
'''))
el += lista([
    "Sin opciones de partición, una sola conexión lee toda la tabla.",
    "lowerBound y upperBound no filtran: deciden los cortes; lo que queda fuera cae en la primera o la última "
    "partición. Límites irreales provocan skew" +
    L("JDBC (Spark)", "https://spark.apache.org/docs/latest/sql-data-sources-jdbc.html") + ".",
    "JDBC no es incremental por sí solo: filtra por una columna creciente o usa un conector con CDC.",
    "ODBC: el equivalente para aplicaciones no Java (BI) que se conectan a Databricks.",
    "Credenciales en secrets (valores ocultos como [REDACTED]) o en conexiones de Unity Catalog" +
    L("Secrets", DBX + "security/secrets/") + ".",
])

el.append(SALTO())
el.append(P("4. APIs REST", "h1"))
el.append(codigo('''
import requests, time
token = dbutils.secrets.get("crm", "token")
pagina, espera = 1, 1
while pagina:
    r = requests.get(URL, headers={"Authorization": f"Bearer {token}"},
                     params={"page": pagina}, timeout=30)
    if r.status_code in (429, 503):             # transitorio: reintentar
        time.sleep(espera); espera *= 2; continue
    r.raise_for_status()                        # permanente: fallar
    guardar_crudo(r.json()["data"], pagina)     # bronce: JSON crudo
    pagina = r.json()["next_page"]
'''))
el += tabla(["Técnica", "Para qué"], [
    ["Paginación por página u offset", "page=N, offset=M"],
    ["Paginación por cursor", "since_id o un token de la respuesta"],
    ["Reintentos con espera exponencial", "Errores transitorios (429, 503, red)"],
    ["Marca de agua (high-water mark)", "Traer solo lo nuevo; calcularla desde el destino (MAX(id))"],
    ["Respuesta cruda en bronce", "Auditar y reprocesar sin volver a llamar"],
], anchos=[2.4, 3.6])

el.append(SALTO())
el.append(P("5. Federación, Kafka y Zerobus", "h1"))
el.append(codigo('''
CREATE CONNECTION erp_pg TYPE postgresql
  OPTIONS (host 'erp.miempresa.com', port '5432',
           user secret('erp', 'usuario'), password secret('erp', 'clave'));
CREATE FOREIGN CATALOG erp USING CONNECTION erp_pg OPTIONS (database 'ventas');
SELECT * FROM erp.public.facturas;              -- se ejecuta en PostgreSQL, sin copiar
'''))
el += lista([
    "<b>Lakehouse Federation</b> consulta sin copiar: útil para exploración y migraciones, no para pipelines "
    "recurrentes" + L("Lakehouse Federation", DBX + "query-federation/") + ".",
    "<b>Kafka</b>: spark.readStream.format(\"kafka\"); key y value llegan en binario (CAST + from_json).",
    "<b>Zerobus Ingest</b>: push directo de registros a tablas Delta.",
])

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Conector gestionado primero · secrets o conexiones · respuesta cruda en bronce · reintentos "
                       "con espera exponencial · marca de agua desde el destino · límites JDBC realistas."))
el.append(caja("mal", "Credenciales en el código · descargas completas diarias · numPartitions enorme contra "
                      "producción · confundir federación con ingesta."))
el.append(caja("examen", "Bases de datos con CDC en Lakeflow Connect = gateway + pipeline de ingesta. JDBC y REST se "
                         "ejecutan en notebooks orquestados por Lakeflow Jobs."))

el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Conector gestionado", "Managed connector", "Ingesta mantenida por Databricks"],
    ["Pasarela de ingesta", "Ingestion gateway", "Captura de cambios de bases de datos"],
    ["Captura de datos de cambio", "Change data capture (CDC)", "Inserciones, cambios y borrados"],
    ["Secreto", "Secret", "Credencial guardada de forma segura"],
    ["Paginación", "Pagination", "Datos por páginas"],
    ["Espera exponencial", "Exponential backoff", "Esperas crecientes entre reintentos"],
    ["Federación", "Lakehouse Federation", "Consultar sin copiar"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Managed connectors in Lakeflow Connect</i>. " +
    LK("docs.databricks.com", DBX + "ingestion/lakeflow-connect/"),
    "Databricks. <i>Query databases using JDBC</i>. " + LK("docs.databricks.com", DBX + "connect/external-systems/jdbc"),
    "Databricks. <i>What is Lakehouse Federation?</i> " + LK("docs.databricks.com", DBX + "query-federation/"),
    "Databricks. <i>Secret management</i>. " + LK("docs.databricks.com", DBX + "security/secrets/"),
])

construir(DESTINO, el, "Bloque 8 - Lakeflow Connect, JDBC y APIs REST", "Bloque 8 · Lakeflow Connect, JDBC y APIs REST")
