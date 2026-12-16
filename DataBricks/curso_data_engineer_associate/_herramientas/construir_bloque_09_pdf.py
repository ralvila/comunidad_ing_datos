"""Construye la guía teórica en PDF del Bloque 9 (datos semiestructurados, funciones de orden superior y UDF)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_09 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_semiestructurados" / "B09_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 9<br/>Datos semiestructurados, funciones de orden superior y UDF",
              "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B09_teoria_semiestructurados</b>. Cubre el objetivo 2.7 (datos "
            "semiestructurados, JSON anidado) y parte del 3.3 (manipular columnas, filas y estructuras)."))

el.append(P("1. Tipos complejos", "h1"))
el += tabla(["Tipo", "Qué es", "Acceso"], [
    ["STRUCT", "Registro con campos con nombre", "proveedor.nombre · proveedor.*"],
    ["ARRAY", "Lista ordenada del mismo tipo", "a[0] · get(a, 0) · size(a)"],
    ["MAP", "Pares clave-valor", "m['k'] · map_keys(m) · element_at(m, 'k')"],
], anchos=[1.2, 2.4, 2.4])
el.append(caja("alerta", "En modo ANSI (el de serverless), a[0] sobre un array vacío da error. get(a, 0) o "
                         "try_element_at(a, 1) devuelven NULL."))

el.append(P("2. JSON guardado como texto", "h1"))
el.append(codigo('''
SELECT json:pagina.referer, json:propiedades.tiempo_ms::int  -- ':' (Databricks)
FROM eventos;
SELECT get_json_object(json, '$.pagina.referer') FROM eventos;   -- devuelve STRING
SELECT from_json(json, schema_of_json('{"a": 1}')) FROM eventos; -- STRUCT tipado
'''))
el += lista([
    "<b>:</b> recorre el JSON con puntos y corchetes; el resultado es texto y se convierte con ::tipo" +
    L("Query JSON strings", DBX + "semi-structured/json") + ".",
    "<b>from_json</b> pone NULL en los campos ausentes e ignora los que no están en el esquema.",
    "<b>schema_of_json</b> deduce el esquema de un ejemplo; <b>to_json</b> hace el camino inverso.",
])

el.append(P("3. VARIANT", "h1"))
el += tabla(["", "STRING JSON", "STRUCT", "VARIANT"], [
    ["Esquema fijo", "No", "Sí", "No"],
    ["Cambios de esquema", "Sin problema", "Evolucionar", "Sin problema"],
    ["Lectura", "Lenta", "La más rápida", "Rápida"],
    ["Cuándo", "Guardar tal cual", "Esquema estable", "JSON variable"],
], anchos=[1.6, 1.5, 1.5, 1.4])
el.append(codigo('''
CREATE TABLE eventos_v AS SELECT parse_json(json) AS v FROM eventos;
SELECT variant_get(v, '$.pagina.referer', 'string'),
       try_variant_get(v, '$.pagina.url', 'int'),          -- NULL si no convierte
       v:propiedades.tiempo_ms::int                  -- ':' en Databricks
FROM eventos_v;
'''))
el.append(P("read_files y Auto Loader pueden ingerir cada registro como una sola columna VARIANT "
            "(singleVariantColumn)" + L("Variant", DBX + "semi-structured/variant") + "."))

el.append(SALTO())
el.append(P("4. Aplanar arrays", "h1"))
el.append(figura(fig["explode"], "Figura 1. explode cambia la granularidad: una fila por elemento.", 16))
el += tabla(["Función", "Qué hace"], [
    ["explode(a)", "Una fila por elemento; descarta arrays vacíos o NULL"],
    ["explode_outer(a)", "Igual, pero conserva esas filas con NULL"],
    ["posexplode(a)", "Añade la posición (pos)"],
    ["inline(array de structs)", "Explota y separa los campos en columnas"],
    ["collect_list / collect_set", "Inversas: agrupan en un array (con / sin repetidos)"],
], anchos=[2.2, 3.8])
el.append(caja("mal", "Explotar antes de un join y luego sumar: las filas se multiplican y los totales se duplican."))

el.append(SALTO())
el.append(P("5. Funciones de orden superior", "h1"))
el.append(figura(fig["hof"], "Figura 2. Funciones de orden superior: trabajan dentro del array.", 16))
el.append(codigo('''
SELECT transform(items, x -> x.id_producto)                    AS productos,
       filter(items, x -> x.cantidad > 0)                       AS validos,
       exists(items, x -> x.cantidad < 0)                       AS hay_errores,
       forall(items, x -> x.cantidad > 0)                       AS todo_bien,
       aggregate(items, 0D, (acc, x) -> acc + x.cantidad * x.precio_unitario) AS bruto
FROM pedidos;
'''))
el.append(P("Son más simples y rápidas que explode + groupBy cuando el resultado sigue siendo una fila por "
            "registro" + L("Higher-order functions", DBX + "semi-structured/higher-order-functions") +
            ". En Python: F.transform, F.filter, F.exists, F.forall y F.aggregate con lambdas."))

el.append(SALTO())
el.append(P("6. UDF de SQL", "h1"))
el.append(codigo('''
CREATE OR REPLACE FUNCTION main.ventas.total_item(c BIGINT, p DOUBLE, d DOUBLE)
  RETURNS DOUBLE COMMENT 'Importe con descuento'
  RETURN round(c * p * (1 - d), 2);

CREATE OR REPLACE FUNCTION main.ventas.items_de(id BIGINT)
  RETURNS TABLE (id_producto BIGINT, cantidad BIGINT)
  RETURN SELECT i.id_producto, i.cantidad FROM pedidos LATERAL VIEW inline(items) i
         WHERE id_pedido = id;
'''))
el += tabla(["Tipo", "Rendimiento", "Cuándo"], [
    ["Funciones nativas", "Máximo", "Siempre que existan"],
    ["UDF de SQL", "Como las nativas (se expanden)", "Lógica SQL reutilizable y gobernada"],
    ["Pandas UDF", "Medio (Arrow, por lotes)", "Librerías de Python"],
    ["UDF de Python", "Bajo (fila a fila)", "Último recurso"],
], anchos=[1.6, 2.2, 2.2])
el.append(P("En Unity Catalog las funciones son objetos del esquema: se gobiernan con el permiso EXECUTE y "
            "aparecen en el linaje" + L("CREATE FUNCTION", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-sql-function") + "."))

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Convertir el JSON a STRUCT o VARIANT en plata · VARIANT si el esquema cambia · funciones de "
                       "orden superior antes que explode + groupBy · UDF de SQL con COMMENT y permisos."))
el.append(caja("mal", "explode sin pensar en la granularidad · perder filas con explode cuando hay arrays vacíos · "
                      "UDF de Python para algo que ya existe · consultar JSON como texto en cada informe."))
el.append(caja("examen", "json:a.b[0]::int · explode vs explode_outer · collect_list vs collect_set · transform / "
                         "filter / exists / aggregate · CREATE FUNCTION ... RETURNS ... RETURN."))

el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Dato semiestructurado", "Semi-structured data", "Con estructura flexible (JSON, XML)"],
    ["Estructura", "Struct", "Registro con campos con nombre"],
    ["Arreglo", "Array", "Lista ordenada"],
    ["Mapa", "Map", "Pares clave-valor"],
    ["Aplanar", "Flatten / explode", "Una fila por elemento"],
    ["Función de orden superior", "Higher-order function", "Recibe una lambda"],
    ["Función definida por el usuario", "User-defined function (UDF)", "Función propia con nombre"],
], anchos=[2.1, 2.0, 1.9])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Query JSON strings</i>. " + LK("docs.databricks.com", DBX + "semi-structured/json"),
    "Databricks. <i>Query variant data</i>. " + LK("docs.databricks.com", DBX + "semi-structured/variant"),
    "Databricks. <i>Higher-order functions</i>. " + LK("docs.databricks.com", DBX + "semi-structured/higher-order-functions"),
    "Databricks. <i>User-defined functions (UDFs) in Unity Catalog</i>. " + LK("docs.databricks.com", DBX + "udf/unity-catalog"),
])

construir(DESTINO, el, "Bloque 9 - Datos semiestructurados y UDF", "Bloque 9 · Semiestructurados, HOF y UDF")
