"""Construye la guía teórica en PDF del Bloque 24 (seguridad fina, ABAC, linaje, auditoría y Delta Sharing)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_24 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_24_seguridad_fina" / "B24_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
FM = DBX + "tables/row-and-column-filters"
ABAC = DBX + "data-governance/unity-catalog/abac/"

el = []
el += portada("Bloque 24<br/>Seguridad fina, ABAC, linaje,<br/>auditoría y Delta Sharing",
              "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B24_teoria_seguridad_fina</b>, que usa un simulador que acepta el SQL real de "
            "filtros, máscaras, etiquetas y políticas ABAC y muestra qué ve cada usuario. Objetivos del examen 7.3 y "
            "7.4, más linaje, auditoría y Delta Sharing."))

el.append(P("1. Cuatro herramientas", "h1"))
el += tabla(["Herramienta", "Cómo", "Cuándo"], [
    ["Vista dinámica", "Vista con CASE/WHERE y funciones de identidad", "Clásico; acceso a la vista, no a la tabla"],
    ["Filtro de filas", "Función booleana: SET ROW FILTER", "Ocultar filas en toda consulta"],
    ["Máscara de columna", "Función de transformación: SET MASK", "Ocultar o anonimizar valores"],
    ["ABAC", "Políticas por etiquetas en catálogo/esquema", "Gobierno a escala"],
], anchos=[1.6, 2.4, 2.0])
el.append(P("Funciones de identidad: <b>current_user()</b>, <b>is_account_group_member('g')</b> (grupos de la "
            "cuenta) e <b>is_member('g')</b> (grupos del workspace)" + L("Dynamic views", DBX + "views/dynamic") + "."))
el.append(figura(fig["filtro_mascara"], "Figura 1. Una consulta, tres resultados según quién la ejecuta.", 16))

el.append(SALTO())
el.append(P("2. Filtros de filas y máscaras", "h1"))
el.append(codigo('''
CREATE FUNCTION crm.solo_colombia(p STRING) RETURNS BOOLEAN
RETURN is_account_group_member('admins') OR p = 'CO';
ALTER TABLE crm.clientes SET ROW FILTER crm.solo_colombia ON (pais);
ALTER TABLE crm.clientes DROP ROW FILTER;

CREATE FUNCTION crm.enmascarar_email(e STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('soporte') THEN e
            ELSE concat('***@', split(e, '@')[1]) END;
ALTER TABLE crm.clientes ALTER COLUMN email SET MASK crm.enmascarar_email;
ALTER TABLE crm.clientes ALTER COLUMN telefono
  SET MASK crm.ultimos_4 USING COLUMNS (pais);
ALTER TABLE crm.clientes ALTER COLUMN email DROP MASK;
'''))
el += lista([
    "Un filtro por tabla; la máscara recibe el valor como primer parámetro y devuelve el mismo tipo" +
    L("Row filters and column masks", FM) + ".",
    "Se aplican a todas las consultas; quien los asigna necesita ser dueño o MANAGE en la tabla y EXECUTE en la función.",
    "Filtro y máscara se combinan: primero se filtran filas y luego se enmascaran valores.",
])

el.append(SALTO())
el.append(P("3. ABAC: etiquetas y políticas", "h1"))
el.append(figura(fig["abac"], "Figura 2. Clasificar con etiquetas y proteger con políticas.", 16))
el.append(codigo('''
ALTER TABLE crm.clientes ALTER COLUMN email SET TAGS ('pii' = 'email');

CREATE POLICY ocultar_pii ON SCHEMA crm
COLUMN MASK crm.ocultar
TO `analistas` EXCEPT `soporte`
FOR TABLES
MATCH COLUMNS has_tag('pii') AS c
ON COLUMN c;

CREATE POLICY solo_co ON SCHEMA crm
ROW FILTER crm.pais_permitido
TO `analistas_co`
FOR TABLES
WHEN has_tag_value('sensibilidad', 'alta')
MATCH COLUMNS has_tag_value('geo', 'pais') AS r
USING COLUMNS (r, 'CO');
'''))
el += lista([
    "Etiquetas gobernadas: claves y valores permitidos definidos en la cuenta" + L("ABAC", ABAC) + ".",
    "TO / EXCEPT: a quién; WHEN: qué tablas; MATCH COLUMNS: qué columnas; USING COLUMNS: argumentos (también constantes).",
    "Las tablas nuevas con las mismas etiquetas quedan protegidas sin cambios.",
    "Requiere serverless o Databricks Runtime 16.4+, MANAGE en el objeto y EXECUTE en la función.",
])

el.append(SALTO())
el.append(P("4. Linaje y auditoría", "h1"))
el += lista([
    "El linaje se captura automáticamente para consultas ejecutadas en Databricks: pestaña Lineage de Catalog Explorer "
    "y tablas system.access.table_lineage y column_lineage" +
    L("Data lineage", DBX + "data-governance/unity-catalog/data-lineage") + ".",
    "Sirve para análisis de impacto, depuración y cumplimiento.",
    "system.access.audit registra quién hizo qué: event_time, user_identity.email, service_name, action_name, "
    "request_params, response.status_code" + L("Audit logs", DBX + "admin/system-tables/audit-logs") + ".",
])
el.append(codigo('''
SELECT user_identity.email, COUNT(*) AS denegados
FROM system.access.audit
WHERE service_name = 'unityCatalog' AND response.status_code = 403
GROUP BY 1 ORDER BY denegados DESC;
'''))

el.append(SALTO())
el.append(P("5. Delta Sharing y Lakehouse Federation", "h1"))
el.append(figura(fig["sharing"], "Figura 3. Compartir sin copiar.", 16))
el.append(codigo('''
CREATE SHARE ventas_socios;
ALTER SHARE ventas_socios ADD TABLE ventas.oro.ventas_diarias WITH HISTORY;
CREATE RECIPIENT socio_x USING ID 'aws:us-west-2:<metastore-id>';
GRANT SELECT ON SHARE ventas_socios TO RECIPIENT socio_x;
-- En el destinatario:
CREATE CATALOG socio_ventas USING SHARE proveedor_y.ventas_socios;
'''))
el += lista([
    "Databricks-to-Databricks (el destinatario tiene Unity Catalog) u open sharing (token o OIDC)" +
    L("Delta Sharing", DBX + "delta-sharing/") + ".",
    "El destinatario solo lee; ve los cambios sin copias; entre regiones o nubes hay costos de salida.",
    "Lakehouse Federation: consultar bases externas (PostgreSQL, MySQL, Snowflake...) con una conexión y un catálogo "
    "foráneo, sin moverlas" + L("Lakehouse Federation", DBX + "query-federation/") + ".",
])

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Etiquetar PII y proteger con ABAC · funciones simples en un esquema de gobierno · revisar "
                       "linaje antes de cambios · Delta Sharing en lugar de exportar archivos."))
el.append(caja("mal", "Vistas dinámicas dejando acceso a la tabla base · copias anonimizadas por equipo · máscaras "
                      "que cambian el tipo · enviar extractos por correo."))
el.append(caja("examen", "SET ROW FILTER f ON (cols) · SET MASK f [USING COLUMNS] · is_account_group_member · "
                         "CREATE POLICY ... TO ... EXCEPT ... FOR TABLES WHEN ... MATCH COLUMNS · "
                         "system.access.table_lineage / audit · share, recipient, GRANT SELECT ON SHARE."))

el.append(CondPageBreak(6 * cm))
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Filtro de filas", "Row filter", "Oculta filas según quién consulta"],
    ["Máscara de columna", "Column mask", "Transforma valores según quién consulta"],
    ["Etiqueta gobernada", "Governed tag", "Etiqueta con valores controlados"],
    ["Control por atributos", "ABAC", "Políticas basadas en etiquetas"],
    ["Linaje", "Lineage", "De dónde vienen y a dónde van los datos"],
    ["Destinatario", "Recipient", "Quien recibe un share"],
], anchos=[2.0, 1.9, 2.1])
el.append(CondPageBreak(4 * cm))
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Row filters and column masks</i>. " + LK("docs.databricks.com", FM),
    "Databricks. <i>Unity Catalog attribute-based access control (ABAC)</i>. " + LK("docs.databricks.com", ABAC),
    "Databricks. <i>View data lineage using Unity Catalog</i>. " +
    LK("docs.databricks.com", DBX + "data-governance/unity-catalog/data-lineage"),
    "Databricks. <i>Audit log system table reference</i>. " +
    LK("docs.databricks.com", DBX + "admin/system-tables/audit-logs"),
    "Databricks. <i>What is Delta Sharing?</i> " + LK("docs.databricks.com", DBX + "delta-sharing/"),
])

construir(DESTINO, el, "Bloque 24 - Seguridad fina", "Bloque 24 · Seguridad fina, ABAC y Delta Sharing")
