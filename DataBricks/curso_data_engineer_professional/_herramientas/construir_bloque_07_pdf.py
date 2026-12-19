"""Construye la guía teórica en PDF del Bloque 7 (VARIANT y funciones de IA)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_07 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(7) / "B07_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
SQL = DBX + "sql/language-manual/"

el = []
el += portada("Bloque 7<br/>VARIANT y funciones de IA", "Datos semiestructurados y enriquecimiento con modelos",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B07_teoria_variant_ia</b>, que carga eventos JSON heterogéneos como VARIANT, los "
            "pasa a plata y enriquece reseñas con funciones de IA. Cubre los objetivos 3.2 y 3.3 de la guía."))

el.append(P("1. VARIANT frente a STRING y STRUCT", "h1"))
el += tabla(["Opción", "Esquema", "Lectura", "Cuándo"], [
    ["STRING (JSON)", "Ninguno", "Parsea en cada consulta", "Solo archivar"],
    ["STRUCT", "Fijo", "Columnar, rápida", "Forma estable"],
    ["VARIANT", "Flexible", "Binaria + shredding", "Forma cambiante"],
], anchos=[1.5, 1.2, 1.8, 1.5])
el.append(figura(fig["capas"], "Figura 1. De JSON crudo a plata tipada.", 16))
el.append(P("VARIANT guarda cualquier valor semiestructurado sin fijar esquema" +
            L("Variant", DBX + "semi-structured/variant") + ". Con Auto Loader o read_files, singleVariantColumn "
            "carga el registro completo en una columna" + L("Ingest as variant", DBX + "ingestion/variant") + "."))

el.append(SALTO())
el.append(P("2. Funciones clave", "h1"))
el.append(codigo('''
try_parse_json(json)                         -- NULL si el JSON está roto
datos:usuario.pais::string                   -- sintaxis de Databricks
variant_get(datos, '$.items[0].sku', 'string')
try_variant_get(datos, '$.precio', 'double') -- NULL si no convierte
schema_of_variant_agg(datos)                 -- esquema de todas las filas
SELECT i.* FROM eventos e,
  LATERAL variant_explode(e.datos:items) AS i   -- pos, key, value
'''))
el += lista([
    "Campo inexistente → NULL, sin error.",
    "Conversión imposible → error con variant_get o ::, NULL con try_variant_get" +
    L("variant_get", SQL + "functions/variant_get") + ".",
    "is_variant_null distingue el null de JSON del NULL de SQL.",
    "En el esquema agregado, un campo con varios tipos aparece como VARIANT.",
])
el.append(caja("examen", "Bronce en VARIANT con try_parse_json; plata con columnas tipadas para los campos estables y una "
                         "columna VARIANT de extras para el resto."))

el.append(P("3. Funciones de IA", "h1"))
el += tabla(["Función", "Uso"], [
    ["ai_classify(texto, array(...))", "Etiquetas fijas"],
    ["ai_extract(texto, array(...))", "Entidades y campos"],
    ["ai_mask(texto, array(...))", "Ocultar datos personales"],
    ["ai_analyze_sentiment, ai_summarize, ai_translate", "Tareas comunes"],
    ["ai_query(endpoint, prompt, ...)", "Modelo o prompt propio"],
], anchos=[3.3, 2.7])
el.append(P("Las versiones nuevas (map('version', ...)) devuelven VARIANT con la respuesta y los errores" +
            L("AI Functions", DBX + "large-language-models/ai-functions") + "."))
el.append(codigo('''
SELECT ai_query('system.ai.<modelo>', 'Clasifica: ' || texto,
                responseFormat => '{"type": "json_object"}',
                failOnError => false) AS r   -- STRUCT<response, errorMessage>
FROM resenas WHERE estrellas <= 2
'''))
el.append(figura(fig["costo"], "Figura 2. Cómo controlar el costo de la IA en lotes.", 15))

el.append(P("4. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "VARIANT en bronce · try_* y conteo de NULL · función de IA específica · solo filas nuevas y "
                       "filtradas · failOnError => false · resultado guardado."))
el.append(caja("mal", "JSON en STRING consultado una y otra vez · STRUCT rígido para APIs cambiantes · ai_query sobre toda "
                      "la tabla en cada refresco · enviar PII al modelo sin necesidad."))
el += seccion_casos_pdf(7, 5)

el.append(SALTO())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Semiestructurado", "Semi-structured", "Datos con forma flexible (JSON)"],
    ["Triturado", "Shredding", "Guardar campos frecuentes de VARIANT como columnas internas"],
    ["Desanidar", "Explode / flatten", "Una fila por elemento de un arreglo"],
    ["Inferencia por lotes", "Batch inference", "Aplicar un modelo a muchas filas"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Query variant data</i>. " + LK("docs.databricks.com", DBX + "semi-structured/variant"),
    "Databricks. <i>Ingest data as semi-structured variant type</i>. " + LK("docs.databricks.com", DBX + "ingestion/variant"),
    "Databricks. <i>AI Functions on Databricks</i>. " + LK("docs.databricks.com", DBX + "large-language-models/ai-functions"),
    "Databricks. <i>ai_query function</i>. " + LK("docs.databricks.com", SQL + "functions/ai_query"),
])

construir(DESTINO, el, "Bloque 7 - VARIANT y funciones de IA", "Bloque 7 · VARIANT y funciones de IA")
