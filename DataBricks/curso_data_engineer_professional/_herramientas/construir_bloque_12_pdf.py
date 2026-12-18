"""Construye la guía teórica en PDF del Bloque 12 (Lakeflow Connect y Lakehouse Federation)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_12 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(12) / "B12_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 12<br/>Lakeflow Connect y Federation", "Traer datos de bases relacionales o consultarlos donde están",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B12_teoria_connect_federation</b>, que simula con una base SQLite un conector CDC "
            "(gateway, staging y pipeline de ingesta), un conector por cursor y una consulta federada con pushdown. "
            "Cubre los objetivos 2.3 y 2.5."))

el.append(P("1. Copiar o consultar", "h1"))
el += tabla(["", "Lakeflow Connect", "Lakehouse Federation"], [
    ["Qué hace", "Copia a streaming tables", "Consulta el origen en vivo"],
    ["Carga en el origen", "Baja (lee el log)", "En cada consulta"],
    ["Historia", "SCD 1 o 2", "Solo el estado actual"],
    ["Escritura", "—", "Solo lectura"],
    ["Ideal para", "Datos muy consultados, historia", "Exploración, consultas puntuales"],
], anchos=[1.6, 2.4, 2.6])
el.append(P("Intermedio recomendado: una vista materializada sobre una tabla foránea, refrescada por un job" +
            L("Federation", DBX + "query-federation/") + "."))

el.append(SALTO())
el.append(P("2. Conectores CDC de bases de datos", "h1"))
el.append(figura(fig["conector"], "Figura 1. Piezas de un conector CDC.", 16))
el += lista([
    "Gateway: pipeline en cómputo clásico, siempre encendido, dentro de tu red; foto inicial y log de cambios.",
    "Staging: volumen de Unity Catalog; se purga a los 30 días.",
    "Pipeline de ingesta: serverless, programado o continuo; aplica a streaming tables en SCD 1 o 2" +
    L("CDC overview", DBX + "ingestion/lakeflow-connect/cdc-overview") + ".",
    "Si el log se trunca antes de leerlo, hay que repetir la foto completa (full refresh).",
])
el += tabla(["Base", "Mecanismo", "Qué activar"], [
    ["SQL Server", "Change tracking o CDC", "CHANGE_TRACKING a nivel de base y tabla (con PK) o sp_cdc_enable_*"],
    ["MySQL", "Binlog", "binlog_format = ROW, binlog_row_image = FULL, retención, REPLICATION SLAVE/CLIENT"],
    ["PostgreSQL", "Replicación lógica", "wal_level = logical, publicación, slot, REPLICA IDENTITY"],
    ["Oracle", "LogMiner", "Supplemental logging y redo logs archivados"],
], anchos=[1.3, 1.7, 3.6])

el.append(P("3. Conectores basados en consultas", "h1"))
el += lista([
    "Leen la tabla con una columna cursor (entero o marca de tiempo creciente) y guardan la marca de agua.",
    "Sin gateway ni staging; conexión de Federation; programados; SCD_TYPE_1, SCD_TYPE_2 o APPEND_ONLY" +
    L("Query-based", DBX + "ingestion/lakeflow-connect/query-based-overview") + ".",
    "No ven estados intermedios entre ejecuciones ni borrados físicos (los lógicos sí, con una condición).",
])

el.append(SALTO())
el.append(P("4. Lakehouse Federation", "h1"))
el.append(figura(fig["federacion"], "Figura 2. El pushdown reduce lo que viaja.", 15))
el.append(codigo('''
CREATE CONNECTION pg_finanzas TYPE postgresql
OPTIONS (host 'pg.empresa.com', port '5432',
         user secret('finanzas', 'usuario'),
         password secret('finanzas', 'clave'));
CREATE FOREIGN CATALOG finanzas_pg
  USING CONNECTION pg_finanzas OPTIONS (database 'contabilidad');
SELECT * FROM finanzas_pg.public.facturas WHERE fecha >= '2026-01-01';
'''))
el += lista([
    "Federación de consultas (JDBC al motor externo) frente a federación de catálogos (Hive metastore, Glue: lee el "
    "almacenamiento directamente)" + L("Query federation", DBX + "query-federation/database-federation") + ".",
    "Pushdown de filtros, proyecciones y agregaciones; se ve en EXPLAIN FORMATTED / Query Profile.",
    "UDF de Python o funciones no traducibles cortan el pushdown. remote_query envía SQL literal.",
    "DBR 13.3 LTS+ o SQL warehouse Pro/serverless; sin caché de resultados; nombres en minúsculas.",
])

el.append(P("5. Permisos", "h1"))
el += tabla(["Para…", "Hace falta"], [
    ["Crear una conexión", "CREATE CONNECTION sobre el metastore"],
    ["Crear un catálogo foráneo", "CREATE CATALOG + dueño de la conexión o CREATE FOREIGN CATALOG sobre ella"],
    ["Usar la conexión en ingesta / remote_query", "USE CONNECTION"],
    ["Consultar el catálogo foráneo", "USE CATALOG, USE SCHEMA, SELECT"],
], anchos=[2.4, 4.2])
el.append(caja("examen", "Gateway clásico y continuo, pipeline de ingesta serverless, staging en volumen. SQL Server CT/CDC, "
                         "MySQL binlog, PostgreSQL wal_level = logical. Federation de solo lectura con pushdown."))
el.append(caja("bien", "Federation para explorar · CDC para tablas grandes con borrados · retención del log holgada · "
                       "credenciales en secretos."))
el.append(caja("mal", "Tableros pesados sobre la base de producción · cursor con borrados físicos · parar el gateway sin "
                      "mirar la retención · contraseñas en OPTIONS."))
el += seccion_casos_pdf(12, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Pasarela de ingesta", "Ingestion gateway", "Extrae la foto y el log de cambios del origen"],
    ["Área de preparación", "Staging", "Volumen donde se deja lo extraído"],
    ["Columna cursor", "Cursor column", "Columna creciente para cargas incrementales"],
    ["Catálogo foráneo", "Foreign catalog", "Base externa registrada en Unity Catalog"],
    ["Empuje de consultas", "Pushdown", "Ejecutar filtros y agregaciones en el origen"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Managed connectors in Lakeflow Connect</i>. " + LK("docs.databricks.com", DBX + "ingestion/lakeflow-connect/"),
    "Databricks. <i>Database connectors: CDC overview</i>. " +
    LK("docs.databricks.com", DBX + "ingestion/lakeflow-connect/cdc-overview"),
    "Databricks. <i>Query-based connectors</i>. " +
    LK("docs.databricks.com", DBX + "ingestion/lakeflow-connect/query-based-overview"),
    "Databricks. <i>What is query federation?</i> " + LK("docs.databricks.com", DBX + "query-federation/database-federation"),
])

construir(DESTINO, el, "Bloque 12 - Lakeflow Connect y Federation", "Bloque 12 · Lakeflow Connect y Lakehouse Federation")
