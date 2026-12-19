"""Construye la guía teórica en PDF del Bloque 24 (modelado dimensional, vistas materializadas y metric views)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_24 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(24) / "B24_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 24<br/>Modelado: dimensional, vistas materializadas y metric views",
              "Esquema en estrella, grano, claves sustitutas IDENTITY, PK/FK informativas, vistas materializadas y "
              "metric views con MEASURE()",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B24_teoria_modelado</b>, que construye una estrella a partir de pedidos crudos, "
            "demuestra el error de mezclar granos, emula claves IDENTITY y llegadas tardías, valida restricciones, "
            "refresca una vista materializada y consulta una metric view. Cubre los objetivos 9.1 y 9.2."))

el.append(P("1. Modelado dimensional", "h1"))
el.append(figura(fig["estrella"], "Figura 1. Esquema en estrella del notebook.", 16))
el += tabla(["Pieza", "Qué es", "Ejemplo"], [
    ["Grano", "Qué representa una fila del hecho", "una línea de pedido"],
    ["Hecho", "Medidas del proceso al grano", "cantidad, importe, costo"],
    ["Dimensión", "Contexto para filtrar y agrupar", "cliente, producto, fecha"],
    ["Clave sustituta", "Entero sin significado", "sk_cliente"],
], anchos=[1.6, 2.8, 2.6])
el += lista([
    "Pasos de Kimball: proceso de negocio → <b>grano</b> → dimensiones → hechos" +
    L("Data modeling", DBX + "transform/data-modeling") + ".",
    "Estrella (dimensiones desnormalizadas) frente a copo de nieve (normalizadas, más joins).",
    "Medidas aditivas, semiaditivas (saldos) y no aditivas (porcentajes: se recalculan, no se promedian).",
    "Mezclar granos (envío del pedido en cada línea) cuenta varias veces: en el notebook, 720 000 frente a 357 500.",
])

el.append(SALTO())
el.append(P("2. Claves sustitutas y restricciones", "h1"))
el.append(codigo('''
CREATE TABLE oro.dim_cliente (
  sk_cliente BIGINT GENERATED ALWAYS AS IDENTITY,
  id_cliente STRING NOT NULL, ciudad STRING,
  CONSTRAINT pk_cliente PRIMARY KEY (sk_cliente) RELY);
ALTER TABLE oro.fact_ventas ADD CONSTRAINT fk_cliente
  FOREIGN KEY (sk_cliente) REFERENCES oro.dim_cliente (sk_cliente);
ALTER TABLE oro.fact_ventas ADD CONSTRAINT cant_pos CHECK (cantidad > 0);
'''))
el += tabla(["Restricción", "¿Se valida?", "Nota"], [
    ["NOT NULL / CHECK", "Sí", "La escritura falla"],
    ["PRIMARY KEY / FOREIGN KEY", "No (informativa)", "Unity Catalog; RELY permite optimizar"],
    ["IDENTITY", "Genera valores", "Únicos y crecientes, no consecutivos; sin concurrencia"],
], anchos=[2.2, 1.6, 3.2])
el += lista([
    "GENERATED ALWAYS no deja escribir el valor; BY DEFAULT sí (miembro -1)" +
    L("Identity columns", DBX + "delta/generated-columns#identity") + ".",
    "RELY: el optimizador confía en la PK/FK (elimina joins, simplifica DISTINCT); si no se cumple, resultados "
    "incorrectos" + L("CONSTRAINT clause", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-constraint") + ".",
    "Miembro desconocido sk = -1 para hechos que llegan antes que su dimensión; después se actualizan con MERGE.",
])

el.append(SALTO())
el.append(P("3. Vistas materializadas", "h1"))
el.append(figura(fig["consumo"], "Figura 2. Tres formas de exponer la estrella.", 16))
el.append(codigo('''
CREATE OR REPLACE MATERIALIZED VIEW oro.ventas_mes
  SCHEDULE EVERY 1 HOUR          -- o CRON '...' AT TIME ZONE ... o TRIGGER ON UPDATE
AS SELECT anio_mes, ciudad, SUM(importe) AS ingresos FROM ... GROUP BY ALL;
REFRESH MATERIALIZED VIEW oro.ventas_mes;
'''))
el += lista([
    "SQL warehouse Pro/serverless o pipeline; el refresco lo ejecuta un pipeline serverless, incremental si se puede" +
    L("Materialized views", DBX + "views/materialized") + ".",
    "Entre refrescos pueden estar desactualizadas; se refrescan con los permisos del dueño.",
    "Sin OPTIMIZE, VACUUM, CLONE ni IDENTITY: mantenimiento automático.",
])

el.append(P("4. Metric views", "h1"))
el.append(codigo('''
CREATE OR REPLACE VIEW oro.ventas_metricas WITH METRICS LANGUAGE YAML AS $$
version: 1.1
source: oro.fact_ventas
joins:
  - name: cliente
    source: oro.dim_cliente
    on: source.sk_cliente = cliente.sk_cliente
dimensions:
  - name: ciudad
    expr: cliente.ciudad
measures:
  - name: ingresos
    expr: SUM(importe)
  - name: margen_pct
    expr: SUM(importe - costo) * 100.0 / SUM(importe)
$$;
SELECT ciudad, MEASURE(margen_pct) FROM oro.ventas_metricas GROUP BY ciudad;
'''))
el += lista([
    "Dimensiones sin agregación; medidas con agregación, recalculadas al grano de cada consulta" +
    L("Metric views", DBX + "metric-views/") + ".",
    "Una medida puede reutilizar otras con MEASURE(); 'fields' es el sinónimo nuevo de 'dimensions'.",
    "Promediar ratios pre-agregados da otro número: en el notebook 38,73 % frente al 36,49 % real.",
])
el.append(caja("examen", "Grano primero · estrella · IDENTITY no consecutivo · PK/FK informativas + RELY · CHECK y "
                         "NOT NULL validados · MV con SCHEDULE/REFRESH · metric view YAML + MEASURE()."))
el.append(caja("bien", "Un hecho por grano · miembro -1 · RELY solo con datos garantizados · métricas en metric views."))
el.append(caja("mal", "Mezclar granos · confiar en la PK · promediar porcentajes · OPTIMIZE sobre una MV."))
el += seccion_casos_pdf(24, 5)

el.append(SALTO())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Grano", "Grain", "Qué representa una fila del hecho"],
    ["Clave sustituta", "Surrogate key", "Entero generado, sin significado de negocio"],
    ["Dimensión que llega tarde", "Late-arriving dimension", "Hecho que llega antes que su dimensión"],
    ["Vista materializada", "Materialized view", "Resultado precalculado que se refresca"],
    ["Medida", "Measure", "Agregación reutilizable de una metric view"],
], anchos=[1.9, 1.9, 2.6])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Data modeling</i>. " + LK("docs.databricks.com", DBX + "transform/data-modeling"),
    "Databricks. <i>Identity columns</i>. " + LK("docs.databricks.com", DBX + "delta/generated-columns#identity"),
    "Databricks. <i>CONSTRAINT clause</i>. " + LK("docs.databricks.com", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-constraint"),
    "Databricks. <i>Materialized views</i>. " + LK("docs.databricks.com", DBX + "views/materialized"),
    "Databricks. <i>Unity Catalog metric views</i>. " + LK("docs.databricks.com", DBX + "metric-views/"),
    "Kimball, R. y Ross, M. <i>The Data Warehouse Toolkit</i>, 3.ª ed. Wiley, 2013.",
])

construir(DESTINO, el, "Bloque 24 - Modelado dimensional, vistas materializadas y metric views",
          "Bloque 24 · Modelado")
