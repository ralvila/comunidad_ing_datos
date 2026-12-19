"""Construye la guía teórica en PDF del Bloque 23 (privacidad, PII y gobierno de metadatos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_23 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(23) / "B23_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 23<br/>Privacidad, PII y gobierno de metadatos",
              "Seudonimización, anonimización, detección de PII, derecho al olvido, comentarios y etiquetas",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B23_teoria_privacidad_pii</b>, que seudonimiza con hash con sal y tokens, mide "
            "el k-anonimato, enmascara PII con reglas en lotes y streaming, borra a una persona y documenta la tabla. "
            "Cubre los objetivos 6.3, 6.4 y 7.1."))

el.append(P("1. Seudonimizar o anonimizar", "h1"))
el += tabla(["", "Seudonimización", "Anonimización"], [
    ["Reversible", "Sí, con sal o bóveda", "No"], ["¿Dato personal?", "Sí", "No"],
    ["Unir por persona", "Sí", "No"], ["Técnicas", "Hash con sal, token, cifrado", "Supresión, generalización, agregación"],
], anchos=[1.6, 2.6, 2.8])
el.append(figura(fig["tecnicas"], "Figura 1. Técnica según el tipo de columna.", 16))

el.append(SALTO())
el.append(P("2. Técnicas", "h1"))
el.append(codigo('''
-- Seudónimo estable: la sal viene de un secreto
SELECT sha2(concat(secret('privacidad', 'sal_hash'), cedula), 256) AS id_persona
FROM clientes;
-- Generalización
SELECT concat(floor(edad / 10) * 10, '-', floor(edad / 10) * 10 + 9) AS rango_edad,
       substring(cod_postal, 1, 2) AS zona FROM clientes;
'''))
el += lista([
    "Sin sal, un dominio pequeño (cédulas, teléfonos) se revierte calculando todos los hashes.",
    "Tokenización: bóveda con la correspondencia valor–token, acceso muy restringido; borrar la fila olvida a la persona.",
    "k-anonimato: cada combinación de cuasi-identificadores aparece al menos k veces; en el notebook pasa de 1 a 4 "
    "al ampliar rangos y suprimir la zona.",
])

el.append(P("3. Detección y enmascaramiento", "h1"))
el.append(figura(fig["ingesta"], "Figura 2. Enmascarar en la ingesta, también en streaming.", 16))
el += tabla(["Método", "Para", "Ejemplo"], [
    ["Reglas", "Formatos fijos", "regexp_replace(texto, '<regex email>', '[EMAIL]')"],
    ["ai_mask", "Entidades en texto libre", "ai_mask(texto, array('person','email'))"],
    ["Clasificación de datos", "Descubrir columnas sensibles", "Etiquetas class.email_address…"],
], anchos=[1.7, 2.0, 3.3])
el += lista([
    "ai_mask 1.0 devuelve [MASKED]; 2.0 (beta) un VARIANT con response y [NAME], [EMAIL_ADDRESS]…; DBR 15.4+" +
    L("ai_mask", DBX + "sql/language-manual/functions/ai_mask") + ".",
    "Clasificación de datos: por catálogo, serverless, resultados en system.data_classification.results, origen de "
    "políticas ABAC" + L("Data Classification", DBX + "data-governance/unity-catalog/data-classification") + ".",
    "Orden de reglas: de más a menos específica (la tarjeta antes que la cédula).",
])

el.append(SALTO())
el.append(P("4. Derecho al olvido", "h1"))
el.append(codigo('''
DELETE FROM crm.clientes WHERE id_persona = :id;
REORG TABLE crm.clientes APPLY (PURGE);   -- si hay deletion vectors
VACUUM crm.clientes;                      -- tras la retención (7 días por defecto)
'''))
el.append(P("Hasta el VACUUM los datos siguen en versiones anteriores; revisa también CDF, clones y copias" +
            L("GDPR con Delta", DBX + "security/privacy/gdpr-delta") + "."))
el.append(P("5. Comentarios y etiquetas", "h1"))
el.append(codigo('''
COMMENT ON TABLE crm.clientes IS 'Clientes activos. Contiene PII.';
ALTER TABLE crm.clientes ALTER COLUMN email COMMENT 'Email (PII)';
ALTER TABLE crm.clientes ALTER COLUMN email SET TAGS ('pii' = 'email');
SELECT * FROM system.information_schema.column_tags WHERE tag_name = 'pii';
'''))
el.append(caja("examen", "Seudonimizado sigue siendo personal · hash con sal en secreto · token reversible · k-anonimato "
                         "· ai_mask · clasificación class.* · DELETE + VACUUM · COMMENT y SET TAGS."))
el.append(caja("bien", "Clasificar columnas · enmascarar en la ingesta · tabla de identidad separada · etiquetas."))
el.append(caja("mal", "Hash sin sal · sal en el código · DELETE sin VACUUM · regex para nombres."))
el += seccion_casos_pdf(23, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Seudonimización", "Pseudonymization", "Sustituir identificadores de forma reversible"],
    ["Anonimización", "Anonymization", "Eliminar la identificabilidad de forma irreversible"],
    ["Cuasi-identificador", "Quasi-identifier", "Atributo que combinado identifica"],
    ["Bóveda de tokens", "Token vault", "Tabla de correspondencias valor–token"],
    ["Derecho al olvido", "Right to be forgotten", "Borrado de los datos de una persona"],
], anchos=[1.9, 1.9, 2.6])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>ai_mask function</i>. " + LK("docs.databricks.com", DBX + "sql/language-manual/functions/ai_mask"),
    "Databricks. <i>Data Classification</i>. " + LK("docs.databricks.com", DBX + "data-governance/unity-catalog/data-classification"),
    "Databricks. <i>GDPR and CCPA compliance with Delta Lake</i>. " + LK("docs.databricks.com", DBX + "security/privacy/gdpr-delta"),
    "Databricks. <i>Apply tags</i>. " + LK("docs.databricks.com", DBX + "database-objects/tags"),
])

construir(DESTINO, el, "Bloque 23 - Privacidad, PII y gobierno de metadatos", "Bloque 23 · Privacidad y PII")
