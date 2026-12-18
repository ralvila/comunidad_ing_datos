"""Construye la guía teórica en PDF del Bloque 21 (optimización)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_21 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_optimizacion" / "B21_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 21<br/>Optimización", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B21_teoria_optimizacion</b>, que mide archivos y data skipping en tablas "
            "escritas de distintas formas. Objetivo del examen 6.4 y soluciones a lo diagnosticado en 6.3."))

el.append(P("1. Archivos pequeños", "h1"))
el.append(codigo('''
OPTIMIZE ventas;                          -- compacta (objetivo ~1 GB por archivo)
DESCRIBE DETAIL ventas;                   -- numFiles, sizeInBytes, clusteringColumns
ALTER TABLE ventas SET TBLPROPERTIES (
  'delta.autoOptimize.optimizeWrite' = 'true',   -- menos archivos al escribir
  'delta.autoOptimize.autoCompact'  = 'true');   -- compacta después de escribir
'''))
el.append(P("OPTIMIZE crea una versión nueva sin cambiar los datos; los archivos viejos quedan para el time travel "
            "hasta el VACUUM" + L("OPTIMIZE", DBX + "delta/optimize") + "."))

el.append(P("2. Data skipping", "h1"))
el.append(figura(fig["skipping"], "Figura 1. El mismo filtro según cómo estén agrupados los datos.", 16))
el += lista([
    "Delta guarda mínimo, máximo y nulos por archivo de las primeras 32 columnas"
    + L("Data skipping", DBX + "delta/data-skipping") + ".",
    "delta.dataSkippingNumIndexedCols / delta.dataSkippingStatsColumns eligen las columnas con estadísticas.",
    "Los datos solo pueden estar bien agrupados para algunas columnas: elige las de los filtros frecuentes.",
])

el.append(SALTO())
el.append(P("3. Particiones, Z-ORDER y liquid clustering", "h1"))
el.append(figura(fig["estrategias"], "Figura 2. Tres formas de agrupar los datos.", 16))
el.append(codigo('''
CREATE TABLE ventas (...) CLUSTER BY (fecha, id_cliente);  -- hasta 4 claves
CREATE TABLE ventas (...) CLUSTER BY AUTO;                 -- elige Databricks
ALTER TABLE ventas CLUSTER BY (canal);                     -- sin reescribir
ALTER TABLE ventas CLUSTER BY NONE;
OPTIMIZE ventas;          -- incremental
OPTIMIZE ventas FULL;     -- reagrupa todo
OPTIMIZE ventas ZORDER BY (id_cliente);   -- método anterior
'''))
el += tabla(["", "Particiones", "Z-ORDER", "Liquid"], [
    ["Cambiar columnas", "Reescribir", "Siguiente OPTIMIZE", "ALTER ... CLUSTER BY"],
    ["Alta cardinalidad", "No", "Sí", "Sí"],
    ["Incremental", "—", "No", "Sí"],
    ["Combinable", "—", "No con liquid", "No con particiones ni Z-ORDER"],
], anchos=[1.5, 1.4, 1.5, 1.6])
el.append(P("Particionar solo tablas de más de 1 TB, por columnas de baja cardinalidad y con particiones de al menos "
            "1 GB" + L("Partitions", DBX + "tables/partitions") + L("Liquid clustering", DBX + "delta/clustering") + "."))

el.append(SALTO())
el.append(P("4. Optimización predictiva", "h1"))
el.append(codigo('''
ALTER CATALOG ventas ENABLE PREDICTIVE OPTIMIZATION;
ALTER SCHEMA ventas.bronce DISABLE PREDICTIVE OPTIMIZATION;
ALTER SCHEMA ventas.plata INHERIT PREDICTIVE OPTIMIZATION;
SELECT * FROM system.storage.predictive_optimization_operations_history;
'''))
el += lista([
    "Ejecuta OPTIMIZE, VACUUM y ANALYZE cuando conviene, con cómputo serverless.",
    "Solo tablas <b>gestionadas</b> de Unity Catalog; se hereda de cuenta, catálogo y esquema.",
    "Necesaria para CLUSTER BY AUTO" + L("Predictive optimization", DBX + "optimizations/predictive-optimization") + ".",
])

el.append(P("5. Consultas", "h1"))
el += tabla(["Problema", "Solución"], [
    ["Se leen demasiados datos", "Filtrar y seleccionar pronto; clustering por columnas de filtro"],
    ["Shuffle grande en un join", "Broadcast de la tabla pequeña (F.broadcast, hint BROADCAST)"],
    ["Skew", "AQE (skew join), salting, tratar aparte la clave caliente"],
    ["Spill", "Reducir el sesgo, más particiones, menos columnas"],
    ["UDF de Python lenta", "Funciones nativas (Photon)"],
    ["OOM en el driver", "Evitar collect/toPandas de tablas grandes"],
], anchos=[2.2, 3.8])
el.append(P("AQE viene activo: junta particiones pequeñas tras el shuffle, divide las sesgadas y cambia a broadcast "
            "en tiempo de ejecución. En serverless no hay cache(); se usa la caché de disco automática."))

el.append(SALTO())
el.append(P("6. VACUUM y ANALYZE", "h1"))
el += lista([
    "VACUUM borra archivos sin uso más antiguos que la retención (7 días por defecto); limita el time travel"
    + L("VACUUM", DBX + "delta/vacuum") + ".",
    "ANALYZE TABLE ... COMPUTE STATISTICS FOR ALL COLUMNS: estadísticas para el optimizador.",
    "Deletion vectors: DELETE/UPDATE/MERGE sin reescribir archivos; OPTIMIZE los consolida.",
])

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Tablas gestionadas con optimización predictiva · liquid clustering por columnas de filtro "
                       "o AUTO · filtrar pronto · broadcast de dimensiones · medir antes de optimizar."))
el.append(caja("mal", "Particionar tablas pequeñas o por columnas de muchos valores · mezclar particiones, Z-ORDER y "
                      "liquid · VACUUM RETAIN 0 HOURS · UDF de Python para funciones nativas."))
el.append(caja("examen", "Archivos pequeños → OPTIMIZE / auto compaction. Liquid: CLUSTER BY, AUTO, ALTER sin "
                         "reescribir, OPTIMIZE incremental. Predictiva: OPTIMIZE + VACUUM + ANALYZE en tablas gestionadas."))

el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Compactación", "Compaction", "Unir archivos pequeños en grandes"],
    ["Omisión de datos", "Data skipping", "No leer archivos que no cumplen el filtro"],
    ["Agrupamiento líquido", "Liquid clustering", "Agrupación incremental por claves"],
    ["Optimización predictiva", "Predictive optimization", "Mantenimiento automático de tablas"],
    ["Poda de particiones", "Partition pruning", "Leer solo las particiones del filtro"],
    ["Sal", "Salting", "Repartir una clave caliente"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Use liquid clustering for tables</i>. " + LK("docs.databricks.com", DBX + "delta/clustering"),
    "Databricks. <i>Predictive optimization</i>. " + LK("docs.databricks.com", DBX + "optimizations/predictive-optimization"),
    "Databricks. <i>Comprehensive guide to optimize Databricks, Spark and Delta Lake workloads</i>. " +
    LK("databricks.com", "https://www.databricks.com/discover/pages/optimize-data-workloads-guide"),
])

construir(DESTINO, el, "Bloque 21 - Optimización", "Bloque 21 · Optimización")
