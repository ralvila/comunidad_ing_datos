"""Construye la guía teórica en PDF del Bloque 22 (seguridad: mínimo privilegio, ABAC y herencia)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_22 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(22) / "B22_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
UC = DBX + "data-governance/unity-catalog/"

el = []
el += portada("Bloque 22<br/>Seguridad: mínimo privilegio, ABAC y herencia",
              "Privilegios de Unity Catalog, ACL del workspace, filtros, máscaras, governed tags y políticas",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B22_teoria_seguridad_abac</b>, que emula privilegios con herencia, una vista "
            "dinámica real y políticas ABAC con las reglas de Unity Catalog. Cubre los objetivos 6.1, 6.2 y 7.2."))

el.append(P("1. Privilegios y herencia", "h1"))
el.append(figura(fig["herencia"], "Figura 1. Lo concedido en un contenedor baja a sus objetos, también a los futuros.", 16))
el += tabla(["Privilegio", "Permite"], [
    ["USE CATALOG / USE SCHEMA", "Entrar en el contenedor"], ["SELECT / MODIFY", "Leer / escribir tablas"],
    ["CREATE TABLE, CREATE SCHEMA…", "Crear objetos"], ["EXECUTE", "Funciones y modelos"],
    ["READ / WRITE VOLUME", "Archivos de volúmenes"], ["BROWSE", "Metadatos sin datos"],
    ["APPLY TAG", "Etiquetar"], ["MANAGE", "Gestionar permisos y objeto sin ser dueño"],
], anchos=[2.8, 3.8])
el.append(codigo('''
GRANT USE CATALOG ON CATALOG ventas TO `analistas`;
GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `analistas`;
ALTER SCHEMA ventas.oro OWNER TO `ingenieria-datos`;
SHOW GRANTS ON SCHEMA ventas.oro;
'''))
el.append(P("Dueño = todos los privilegios sobre el objeto; los admins del workspace no ven datos por serlo" +
            L("Privileges", UC + "manage-privileges/privileges") + "."))

el.append(SALTO())
el.append(P("2. ACL del workspace", "h1"))
el += tabla(["Objeto", "Niveles"], [
    ["Notebooks / carpetas", "CAN READ → CAN RUN → CAN EDIT → CAN MANAGE"],
    ["Jobs", "CAN VIEW → CAN MANAGE RUN → IS OWNER / CAN MANAGE"],
    ["Clusters", "CAN ATTACH TO → CAN RESTART → CAN MANAGE"],
    ["SQL warehouses", "CAN VIEW / CAN MONITOR → CAN USE → CAN MANAGE / IS OWNER"],
], anchos=[2.2, 4.6])
el.append(P("Consultar desde un warehouse exige CAN USE en el warehouse y privilegios de Unity Catalog: dos capas" +
            L("ACL", DBX + "security/auth/access-control/") + "."))

el.append(P("3. Vistas dinámicas, filtros y máscaras", "h1"))
el.append(codigo('''
CREATE VIEW crm.v_clientes AS SELECT id,
  CASE WHEN is_account_group_member('soporte') THEN email ELSE '***' END AS email
FROM crm.clientes WHERE is_account_group_member('admins') OR region = 'CO';

CREATE FUNCTION crm.solo_co(region STRING)
  RETURN is_account_group_member('admins') OR region = 'CO';
ALTER TABLE crm.clientes SET ROW FILTER crm.solo_co ON (region);
ALTER TABLE crm.clientes ALTER COLUMN email SET MASK crm.ocultar_email;
'''))
el.append(P("Con filtros y máscaras se consulta la tabla original" + L("Filters and masks", UC + "filters-and-masks/") + "."))

el.append(SALTO())
el.append(P("4. Governed tags y ABAC", "h1"))
el.append(figura(fig["abac"], "Figura 2. Etiquetas y una política protegen todas las tablas que coinciden.", 16))
el.append(codigo('''
CREATE POLICY ocultar_emails ON CATALOG ventas
COLUMN MASK seguridad.enmascarar_email
TO `account users` EXCEPT `cumplimiento`
FOR TABLES
MATCH COLUMNS has_tag_value('pii', 'email') AS c
ON COLUMN c;

CREATE POLICY solo_mi_region ON SCHEMA ventas.crm
ROW FILTER seguridad.solo_region TO `analistas_co`
FOR TABLES WHEN has_tag_value('sensibilidad', 'alta')
MATCH COLUMNS has_tag('geo_region') AS r
USING COLUMNS (r, 'CO');
'''))
el += lista([
    "Governed tags a nivel de cuenta; aplicarlas exige ASSIGN en la etiqueta y APPLY TAG en el objeto; catálogos, "
    "esquemas y tablas heredan etiquetas, las columnas no.",
    "Crear políticas: MANAGE (o dueño) + EXECUTE en la función; DBR 16.4+ o serverless" +
    L("ABAC policies", UC + "abac/policies") + ".",
    "WHEN mira etiquetas de tabla (con herencia); MATCH COLUMNS, de columna.",
    "Un filtro y una máscara distintos por usuario; si no, MULTIPLE_MASKS. Exención solo con EXCEPT; los filtros "
    "manuales chocan con ABAC" + L("Evaluation", UC + "abac/policy-evaluation") + ".",
])
el.append(caja("examen", "USE CATALOG + USE SCHEMA + SELECT · herencia a objetos futuros · BROWSE · MANAGE · SET ROW "
                         "FILTER / SET MASK · CREATE POLICY ... EXCEPT ... MATCH COLUMNS · una máscara por columna."))
el.append(caja("bien", "Grupos · nivel de esquema o catálogo · dueños grupo o SP · ABAC para PII a escala."))
el.append(caja("mal", "ALL PRIVILEGES para todos · copias por región · filtros manuales + ABAC en la misma tabla."))
el += seccion_casos_pdf(22, 5)

el.append(SALTO())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Mínimo privilegio", "Least privilege", "Conceder solo lo necesario"],
    ["Filtro de filas", "Row filter", "Función que decide qué filas ve cada usuario"],
    ["Máscara de columna", "Column mask", "Función que transforma el valor mostrado"],
    ["Etiqueta gobernada", "Governed tag", "Etiqueta con valores controlados a nivel de cuenta"],
    ["Control por atributos", "ABAC", "Permisos según etiquetas en lugar de objetos concretos"],
], anchos=[1.9, 1.8, 2.7])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Unity Catalog privileges</i>. " + LK("docs.databricks.com", UC + "manage-privileges/privileges"),
    "Databricks. <i>Row filters and column masks</i>. " + LK("docs.databricks.com", UC + "filters-and-masks/"),
    "Databricks. <i>Create and manage ABAC policies</i>. " + LK("docs.databricks.com", UC + "abac/policies"),
    "Databricks. <i>Access control lists</i>. " + LK("docs.databricks.com", DBX + "security/auth/access-control/"),
])

construir(DESTINO, el, "Bloque 22 - Seguridad: mínimo privilegio, ABAC y herencia", "Bloque 22 · Seguridad y ABAC")
