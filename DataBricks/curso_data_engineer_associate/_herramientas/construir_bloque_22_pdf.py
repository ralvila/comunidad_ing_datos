"""Construye la guía teórica en PDF del Bloque 22 (objetos de Unity Catalog)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_22 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_22_unity_catalog" / "B22_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 22<br/>Objetos de Unity Catalog", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B22_teoria_unity_catalog</b>, que crea un esquema de práctica con tablas, "
            "vistas y funciones. Objetivo del examen 7.1."))

el.append(P("1. Jerarquía", "h1"))
el.append(figura(fig["jerarquia"], "Figura 1. Jerarquía de objetos de Unity Catalog.", 15))
el += lista([
    "Nombres de tres niveles: catalogo.esquema.objeto" + L("Unity Catalog", DBX + "data-governance/unity-catalog/") + ".",
    "Storage credential (identidad de la nube) + external location (ruta) permiten tablas y volúmenes externos.",
    "Managed storage location: en metastore, catálogo o esquema.",
    "hive_metastore: el metastore antiguo de cada workspace, sin el gobierno de UC.",
])
el.append(codigo('''
CREATE CATALOG IF NOT EXISTS ventas;
CREATE SCHEMA IF NOT EXISTS ventas.plata COMMENT 'Datos limpios';
USE CATALOG ventas; USE SCHEMA plata;
DROP SCHEMA ventas.plata CASCADE;
'''))

el.append(SALTO())
el.append(P("2. Tablas gestionadas y externas", "h1"))
el.append(figura(fig["drop"], "Figura 2. Qué borra DROP TABLE en cada tipo de tabla.", 15))
el += tabla(["", "Gestionada", "Externa"], [
    ["Creación", "Sin LOCATION", "LOCATION 's3://...'"],
    ["DROP TABLE", "Borra datos (UNDROP 7 días)", "Solo metadatos"],
    ["Formatos", "Delta, Iceberg", "Delta, Parquet, CSV, JSON..."],
    ["Optimización predictiva", "Sí", "No"],
    ["Uso", "Por defecto", "Otros motores sobre la misma ruta"],
], anchos=[1.8, 2.1, 2.1])
el.append(P("Detalles" + L("Managed tables", DBX + "tables/managed") + L("External tables", DBX + "tables/external") +
            ": las tablas externas exigen una external location sobre la ruta."))

el.append(P("3. Conversión", "h1"))
el.append(codigo('''
ALTER TABLE ventas.bronce.eventos SET MANAGED;     -- externa → gestionada
ALTER TABLE ventas.bronce.eventos UNSET MANAGED;   -- deshacer (14 días)
'''))
el += lista([
    "Copia datos y log sin cortar lecturas; bloquea escrituras unos minutos al final" +
    L("Convert", DBX + "tables/convert-external-managed") + ".",
    "Conserva nombre, permisos, vistas e historial; requiere OWNER o MANAGE y serverless o DBR 17.3 LTS+.",
    "Alternativas clásicas: CTAS o DEEP CLONE hacia una tabla gestionada nueva.",
])

el.append(SALTO())
el.append(P("4. Volúmenes", "h1"))
el.append(codigo('''
CREATE VOLUME ventas.bronce.llegadas;
CREATE EXTERNAL VOLUME ventas.bronce.sftp LOCATION 's3://empresa-sftp/';
SELECT * FROM read_files('/Volumes/ventas/bronce/llegadas/pedidos/', format => 'json');
'''))
el.append(P("Para archivos no tabulares (CSV o JSON de entrada, imágenes, PDFs, librerías). Permisos READ VOLUME y "
            "WRITE VOLUME" + L("Volumes", DBX + "volumes/") + "."))

el.append(P("5. Vistas, funciones y documentación", "h1"))
el.append(codigo('''
CREATE FUNCTION ventas.plata.normalizar_ciudad(c STRING) RETURNS STRING
  RETURN initcap(trim(c));
CREATE VIEW ventas.oro.clientes_por_ciudad AS SELECT ...;
COMMENT ON TABLE ventas.plata.clientes IS 'Clientes limpios';
ALTER TABLE ventas.plata.clientes ALTER COLUMN email COMMENT 'Correo';
ALTER TABLE ventas.plata.clientes SET TAGS ('sensible' = 'si');
'''))

el.append(P("6. Descubrir objetos", "h1"))
el += tabla(["Comando", "Devuelve"], [
    ["SHOW CATALOGS / SCHEMAS / TABLES / VOLUMES", "Listas"],
    ["DESCRIBE TABLE EXTENDED", "Tipo, ubicación, dueño, comentario"],
    ["DESCRIBE DETAIL", "Formato, archivos, tamaño"],
    ["catalogo.information_schema.tables", "Vista SQL estándar (solo lo que puedes ver)"],
], anchos=[3.0, 3.0])

el.append(SALTO())
el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Gestionadas por defecto · catálogos por entorno o dominio · esquemas por capa · comentarios y "
                       "etiquetas · archivos en volúmenes · acceso por nombre, no por ruta."))
el.append(caja("mal", "Externas sin necesidad · DROP SCHEMA CASCADE sin revisar · tablas nuevas en hive_metastore."))
el.append(caja("examen", "Gestionada: DROP borra datos. Externa: LOCATION, DROP deja archivos, necesita external "
                         "location. SET MANAGED convierte; UNSET MANAGED revierte en 14 días."))

el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Tabla gestionada", "Managed table", "UC gestiona sus archivos"],
    ["Tabla externa", "External table", "Apunta a una ruta propia"],
    ["Ubicación externa", "External location", "Ruta + credencial"],
    ["Credencial de almacenamiento", "Storage credential", "Identidad de la nube"],
    ["Volumen", "Volume", "Objeto para archivos"],
    ["Esquema", "Schema (database)", "Agrupa objetos de un catálogo"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What is Unity Catalog?</i> " + LK("docs.databricks.com", DBX + "data-governance/unity-catalog/"),
    "Databricks. <i>Convert an external table to a managed table</i>. " +
    LK("docs.databricks.com", DBX + "tables/convert-external-managed"),
    "Databricks. <i>What are Unity Catalog volumes?</i> " + LK("docs.databricks.com", DBX + "volumes/"),
])

construir(DESTINO, el, "Bloque 22 - Objetos de Unity Catalog", "Bloque 22 · Unity Catalog")
