"""Construye la guía teórica en PDF del Bloque 23 (permisos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_23 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_23_permisos" / "B23_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
PRIV = DBX + "data-governance/unity-catalog/manage-privileges/"

el = []
el += portada("Bloque 23<br/>Permisos: GRANT, REVOKE y DENY", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B23_teoria_permisos</b>, que usa un simulador del modelo de permisos de Unity "
            "Catalog con varios usuarios y grupos, y aplica permisos reales en tu workspace. Objetivo del examen 7.2."))

el.append(P("1. Principales y privilegios", "h1"))
el += lista([
    "Principales: usuarios, service principals y <b>grupos</b> (recomendado); account users = todos" +
    L("Manage privileges", PRIV) + ".",
    "Los grupos se definen en la cuenta (o por SCIM) y pueden anidarse.",
])
el += tabla(["Privilegio", "Sobre", "Permite"], [
    ["USE CATALOG / USE SCHEMA", "Catálogo / esquema", "Entrar (no da datos)"],
    ["BROWSE", "Catálogo", "Ver metadatos sin datos"],
    ["SELECT / MODIFY", "Tabla (vista: SELECT)", "Leer / escribir"],
    ["CREATE SCHEMA / TABLE / VOLUME / FUNCTION", "Catálogo / esquema", "Crear"],
    ["READ VOLUME / WRITE VOLUME", "Volumen", "Archivos"],
    ["EXECUTE", "Función, modelo", "Ejecutar"],
    ["MANAGE", "Cualquiera", "Permisos, dueño, renombrar, borrar"],
    ["ALL PRIVILEGES", "Cualquiera", "Todo menos MANAGE"],
], anchos=[2.4, 1.7, 1.9])

el.append(SALTO())
el.append(P("2. Cadena de acceso y herencia", "h1"))
el.append(figura(fig["cadena"], "Figura 1. Lo necesario para leer una tabla.", 16))
el.append(figura(fig["herencia"], "Figura 2. Lo concedido en el esquema se hereda, también en tablas futuras.", 15))
el.append(P("Privilegios concedidos en catálogo o esquema aplican a los objetos actuales y futuros" +
            L("Privileges", PRIV + "privileges") + "."))

el.append(SALTO())
el.append(P("3. GRANT, REVOKE y SHOW GRANTS", "h1"))
el.append(codigo('''
GRANT USE CATALOG ON CATALOG ventas TO `analistas`;
GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `finanzas`;
GRANT READ VOLUME ON VOLUME ventas.bronce.llegadas TO `analistas`;
GRANT EXECUTE ON FUNCTION ventas.plata.normalizar_ciudad TO `analistas`;
REVOKE SELECT ON TABLE ventas.plata.pedidos FROM `analistas`;
SHOW GRANTS ON TABLE ventas.plata.pedidos;
SHOW GRANTS `finanzas` ON SCHEMA ventas.oro;
'''))
el += lista([
    "REVOKE quita solo lo concedido en ese objeto a ese principal: lo heredado o de otro grupo sigue" +
    L("GRANT", DBX + "sql/language-manual/security-grant") + ".",
    "Privilegios que no aplican al objeto dan error (MODIFY en una vista).",
])

el.append(P("4. Propiedad", "h1"))
el.append(codigo('''
ALTER TABLE ventas.plata.pedidos OWNER TO `ingenieria`;
GRANT MANAGE ON SCHEMA ventas.oro TO `lideres_bi`;
'''))
el.append(P("El dueño tiene todos los privilegios sobre el objeto y gestiona sus permisos; MANAGE permite hacerlo "
            "sin ser dueño. Dueños = grupos" + L("Ownership", PRIV + "ownership") + "."))

el.append(SALTO())
el.append(P("5. DENY", "h1"))
el.append(codigo('''
-- Solo hive_metastore (control de acceso heredado):
DENY SELECT ON TABLE hive_metastore.default.ventas_antiguas TO `becarios`;
REVOKE SELECT ON TABLE hive_metastore.default.ventas_antiguas FROM `becarios`;
-- Unity Catalog (Beta): solo MANAGE ACCESS CONTROL, por etiquetas
CREATE POLICY no_gestionar_sensibles ON CATALOG ventas TO `account users`
  EXCEPT `admins_datos` DENY MANAGE ACCESS CONTROL FOR TABLES WHEN has_tag('sensible');
'''))
el += lista([
    "DENY gana a cualquier GRANT y se hereda hacia abajo; se quita con REVOKE" +
    L("DENY", DBX + "sql/language-manual/security-deny") + ".",
    "Unity Catalog no admite la sentencia DENY: mínimo privilegio, máscaras, filtros y ABAC (Bloque 24)" +
    L("ABAC DENY", DBX + "data-governance/unity-catalog/abac/deny-policies") + ".",
])

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Conceder a grupos · en el esquema para heredar · mínimo privilegio · dueños grupos · "
                       "service principals para jobs."))
el.append(caja("mal", "ALL PRIVILEGES a todos · conceder tabla a tabla a personas · dueños individuales · creer que "
                      "REVOKE en la tabla quita lo heredado."))
el.append(caja("examen", "USE CATALOG + USE SCHEMA + SELECT. Herencia a objetos futuros. ALL PRIVILEGES sin MANAGE. "
                         "DENY solo hive_metastore. READ/WRITE VOLUME. EXECUTE en funciones."))

el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Principal", "Principal", "Usuario, grupo o service principal"],
    ["Objeto asegurable", "Securable", "Objeto con permisos"],
    ["Privilegio", "Privilege", "Acción permitida"],
    ["Conceder / revocar", "Grant / revoke", "Dar / quitar privilegios"],
    ["Denegar", "Deny", "Negar explícitamente (hive_metastore)"],
    ["Dueño", "Owner", "Responsable del objeto"],
], anchos=[2.0, 1.9, 2.1])
el.append(CondPageBreak(4 * cm))
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Manage privileges in Unity Catalog</i>. " + LK("docs.databricks.com", PRIV),
    "Databricks. <i>Unity Catalog privileges and securable objects</i>. " + LK("docs.databricks.com", PRIV + "privileges"),
    "Databricks. <i>DENY</i>. " + LK("docs.databricks.com", DBX + "sql/language-manual/security-deny"),
])

construir(DESTINO, el, "Bloque 23 - Permisos", "Bloque 23 · Permisos")
