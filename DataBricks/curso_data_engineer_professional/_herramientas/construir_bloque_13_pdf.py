"""Construye la guía teórica en PDF del Bloque 13 (OpenSharing y Clean Rooms)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_13 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(13) / "B13_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 13<br/>OpenSharing y Clean Rooms", "Compartir datos entre organizaciones sin copiarlos",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B13_teoria_sharing_clean_rooms</b>, que emula un proveedor con tres receptores "
            "(particiones, CURRENT_RECIPIENT, WITH HISTORY y CDF) y una clean room entre una tienda y un banco. Cubre "
            "el objetivo 2.4."))

el.append(P("1. Conceptos", "h1"))
el.append(figura(fig["sharing"], "Figura 1. Un share, tres receptores, cada uno con su región.", 16))
el += lista([
    "OpenSharing es la evolución de Delta Sharing (2026): mismo flujo y clientes compatibles" +
    L("OpenSharing", DBX + "opensharing/") + ".",
    "Share: objeto de solo lectura de Unity Catalog. Receptor: la organización que recibe. Zero-copy y auditado.",
    "Egress: gratis dentro de la región; entre regiones o nubes, lo cobra la nube.",
])
el += tabla(["", "Databricks-to-Databricks", "Databricks-to-Open"], [
    ["Receptor", "Workspace con Unity Catalog", "Spark, pandas, Power BI, Tableau…"],
    ["Autenticación", "Identificador de sharing; sin tokens", "OIDC federation o bearer token"],
    ["Activos", "Tablas, vistas, volúmenes, modelos, notebooks", "Tablas y vistas"],
], anchos=[1.4, 2.6, 2.6])

el.append(SALTO())
el.append(P("2. Proveedor", "h1"))
el.append(codigo('''
CREATE SHARE ventas_distribuidores;
ALTER SHARE ventas_distribuidores ADD TABLE main.comercial.ventas
  PARTITION (region = CURRENT_RECIPIENT().region)
  AS comercial.ventas_mi_region WITH HISTORY;
CREATE RECIPIENT distribuidor_norte USING ID 'aws:us-east-1:<uuid>'
  PROPERTIES ('region' = 'Norte');
GRANT SELECT ON SHARE ventas_distribuidores TO RECIPIENT distribuidor_norte;
'''))
el += lista([
    "Permisos: CREATE SHARE y CREATE RECIPIENT en el metastore; dueño del share con SELECT sobre la tabla" +
    L("Create shares", DBX + "opensharing/create-share") + ".",
    "WITH HISTORY (por defecto desde DBR 16.2): viaje en el tiempo, streaming y CDF para el receptor.",
    "Vistas (también dinámicas con CURRENT_RECIPIENT('prop')) para ocultar columnas o filas.",
    "No se comparten tablas con filtros de filas o máscaras de columnas: usa vistas.",
])

el.append(P("3. Receptor", "h1"))
el.append(codigo('''
-- Databricks-to-Databricks
CREATE CATALOG compartido USING SHARE empresa_proveedora.ventas_distribuidores;
-- Databricks-to-Open (Python)
url = "config.share#ventas_distribuidores.comercial.ventas_mi_region"
delta_sharing.load_as_pandas(url)
'''))
el += lista([
    "Para montar el share: admin del metastore, o CREATE CATALOG + USE PROVIDER" +
    L("Read data", DBX + "opensharing/read-data-databricks") + ".",
    "Streaming y CDF solo si se compartió con historia; las vistas compartidas admiten table_changes pero no streaming.",
    "Tokens con caducidad y rotación; mejor OIDC federation; listas de IP para limitar el uso.",
])

el.append(SALTO())
el.append(P("4. Clean Rooms", "h1"))
el.append(figura(fig["clean_room"], "Figura 2. Análisis conjunto sin ver los datos del otro.", 15))
el += lista([
    "Hasta 10 colaboradores, todos en Databricks con Unity Catalog, serverless y OpenSharing" +
    L("Clean Rooms", DBX + "clean-rooms/") + ".",
    "Se comparten tablas, vistas, volúmenes y notebooks; los demás ven el esquema, no los datos.",
    "Modelo no-trust: todos aprueban el notebook (ejecutarlo cuenta como aprobarlo); corre la última versión.",
    "Las tablas de salida van al metastore de quien ejecuta, de solo lectura, durante 30 días.",
])
el.append(caja("examen", "CREATE SHARE → ALTER SHARE ADD TABLE [PARTITION] [WITH HISTORY] → CREATE RECIPIENT → GRANT SELECT "
                         "ON SHARE. Receptor D2D: CREATE CATALOG USING SHARE. Clean rooms: ≤ 10, todos aprueban."))
el.append(caja("bien", "Un share con CURRENT_RECIPIENT · vistas para ocultar columnas · OIDC · salidas agregadas con "
                       "umbral mínimo."))
el.append(caja("mal", "Exportar CSV · tokens sin caducidad · tablas con máscaras en el share · notebooks que devuelven "
                      "filas individuales."))
el += seccion_casos_pdf(13, 5)

el.append(SALTO())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Recurso compartido", "Share", "Conjunto de activos de solo lectura"],
    ["Receptor", "Recipient", "Organización que recibe un share"],
    ["Sin copia", "Zero-copy", "Se leen los archivos del proveedor"],
    ["Sala limpia", "Clean room", "Entorno para analizar datos de varias partes sin verlos"],
    ["Colaborador", "Collaborator", "Organización que participa en una clean room"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What is OpenSharing?</i> " + LK("docs.databricks.com", DBX + "opensharing/"),
    "Databricks. <i>Create shares for OpenSharing</i>. " + LK("docs.databricks.com", DBX + "opensharing/create-share"),
    "Databricks. <i>Read data shared using Databricks-to-Databricks OpenSharing</i>. " +
    LK("docs.databricks.com", DBX + "opensharing/read-data-databricks"),
    "Databricks. <i>What is Databricks Clean Rooms?</i> " + LK("docs.databricks.com", DBX + "clean-rooms/"),
])

construir(DESTINO, el, "Bloque 13 - OpenSharing y Clean Rooms", "Bloque 13 · OpenSharing (Delta Sharing) y Clean Rooms")
