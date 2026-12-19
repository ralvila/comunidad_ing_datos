"""Construye la guía teórica en PDF del Bloque 17 (diseño y mantenimiento de tablas)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_17 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(17) / "B17_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 17<br/>Diseño y mantenimiento de tablas",
              "Log de Delta, data skipping, particiones, liquid clustering, deletion vectors y optimización predictiva",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B17_teoria_optimizacion_tablas</b>, que crea la misma tabla de 300 000 eventos sin "
            "organizar, particionada y con liquid clustering, y compara cuántos archivos lee cada filtro. Cubre los "
            "objetivos de diseño de tablas y de optimización de la guía."))

el.append(P("1. El registro de transacciones", "h1"))
el.append(figura(fig["delta_log"], "Figura 1. Commits JSON con acciones add/remove y un checkpoint que resume el estado.", 16))
el += tabla(["Acción", "Qué registra"], [
    ["protocol", "Versión mínima de lector/escritor y table features"],
    ["metaData", "Esquema, columnas de partición o clustering, propiedades"],
    ["add / remove", "Archivo que entra o sale, con estadísticas (filas, mín, máx, nulos)"],
    ["commitInfo", "Operación, usuario y métricas (lo que muestra DESCRIBE HISTORY)"],
], anchos=[1.6, 5.0])
el += lista([
    "Checkpoint en Parquet cada cierto número de commits para no leer todos los JSON" +
    L("Delta Lake", DBX + "delta/") + ".",
    "remove no borra: VACUUM borra los archivos retirados cuando pasa delta.deletedFileRetentionDuration (7 días por "
    "defecto).",
])

el.append(SALTO())
el.append(P("2. Data skipping y archivos pequeños", "h1"))
el += lista([
    "Delta guarda mín/máx por archivo de las primeras 32 columnas (delta.dataSkippingNumIndexedCols) o de "
    "delta.dataSkippingStatsColumns" + L("Data skipping", DBX + "delta/data-skipping") + ".",
    "Solo salta archivos si los datos parecidos están juntos: con datos al azar, un cliente aparece en todos.",
    "Archivos pequeños: OPTIMIZE (bin-packing), optimized writes, auto compaction u optimización predictiva" +
    L("OPTIMIZE", DBX + "delta/optimize") + ".",
])
el.append(P("En el notebook: 200 archivos, el cliente 7 aparece en 192 y un día en los 200. OPTIMIZE los deja en 1."))

el.append(P("3. Particiones, ZORDER y liquid clustering", "h1"))
el.append(figura(fig["disposicion"], "Figura 2. Cuántos archivos lee un filtro por cliente según la disposición.", 16))
el += tabla(["", "PARTITIONED BY", "ZORDER BY", "CLUSTER BY (liquid)"], [
    ["Columnas", "Baja cardinalidad", "Cualquiera", "Hasta 4, alta o baja cardinalidad"],
    ["Cambiar claves", "Reescribir la tabla", "En cada OPTIMIZE", "ALTER TABLE ... CLUSTER BY, sin reescribir"],
    ["Incremental", "—", "No: reescribe lo que toca", "Sí; OPTIMIZE FULL reagrupa todo"],
    ["Combinable", "Con ZORDER", "Dentro de particiones", "No con particiones ni ZORDER"],
], anchos=[1.3, 1.6, 1.7, 2.4])
el.append(codigo('''
CREATE TABLE eventos (id_cliente INT, fecha DATE, canal STRING)
CLUSTER BY (id_cliente, fecha);
ALTER TABLE eventos CLUSTER BY (canal);   -- solo metadatos
OPTIMIZE eventos FULL;                    -- reagrupa lo existente
ALTER TABLE eventos CLUSTER BY AUTO;      -- gestionadas + optimización predictiva
ALTER TABLE eventos CLUSTER BY NONE;      -- desactiva
'''))
el += lista([
    "Particionar solo tablas grandes (más de 1 TB) con particiones de al menos 1 GB.",
    "Databricks recomienda liquid clustering para todas las tablas nuevas, también streaming tables y vistas "
    "materializadas" + L("Liquid clustering", DBX + "delta/clustering") + ".",
])

el.append(SALTO())
el.append(P("4. Deletion vectors", "h1"))
el.append(figura(fig["dv"], "Figura 3. Copy-on-write frente a merge-on-read.", 16))
el += lista([
    "delta.enableDeletionVectors = true: DELETE, UPDATE y MERGE marcan filas en vez de reescribir archivos" +
    L("Deletion vectors", DBX + "delta/deletion-vectors") + ".",
    "En el notebook: sin DV se copian 299 700 filas; con DV, 0 filas copiadas y 1 deletion vector.",
    "Limpieza física: OPTIMIZE, REORG TABLE t APPLY (PURGE) u optimización predictiva.",
])

el.append(P("5. Tablas gestionadas y optimización predictiva", "h1"))
el.append(codigo('''
ALTER CATALOG ventas ENABLE PREDICTIVE OPTIMIZATION;
ALTER SCHEMA ventas.bronce INHERIT PREDICTIVE OPTIMIZATION;
SELECT * FROM system.storage.predictive_optimization_operations_history;
'''))
el += lista([
    "Ejecuta OPTIMIZE, VACUUM y ANALYZE cuando conviene, en serverless, solo en tablas gestionadas de Unity Catalog" +
    L("Predictive optimization", DBX + "optimizations/predictive-optimization") + ".",
    "Las tablas externas no la tienen: su mantenimiento es tuyo.",
    "Tablas gestionadas Delta o Iceberg; UniForm (delta.universalFormat.enabledFormats = 'iceberg') para lectores "
    "externos sin copiar datos.",
])
el.append(P("6. Propiedades clave", "h1"))
el += tabla(["Propiedad", "Para qué"], [
    ["delta.dataSkippingStatsColumns", "Columnas con estadísticas"],
    ["delta.autoOptimize.optimizeWrite / autoCompact", "Escritura optimizada y compactación"],
    ["delta.enableDeletionVectors", "Deletion vectors"],
    ["delta.deletedFileRetentionDuration / logRetentionDuration", "Duración del time travel"],
    ["delta.universalFormat.enabledFormats", "UniForm (Iceberg)"],
], anchos=[3.6, 3.0])
el.append(caja("examen", "Log JSON + checkpoint · estadísticas en 32 columnas · liquid incremental con claves cambiables "
                         "y OPTIMIZE FULL · no mezclar con particiones ni ZORDER · DV = merge-on-read · optimización "
                         "predictiva solo en gestionadas."))
el.append(caja("bien", "Liquid clustering en tablas nuevas · gestionadas con optimización predictiva · DV para cambios "
                       "pequeños · columnas filtradas con estadísticas."))
el.append(caja("mal", "Particionar por columnas de alta cardinalidad o tablas pequeñas · ZORDER nocturno en tablas enormes "
                      "· mantenimiento manual duplicado · table features sin revisar lectores externos."))
el += seccion_casos_pdf(17, 7)

el.append(SALTO())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Registro de transacciones", "Transaction log", "Carpeta _delta_log con los commits"],
    ["Salto de datos", "Data skipping", "Ignorar archivos por sus estadísticas mín/máx"],
    ["Agrupamiento líquido", "Liquid clustering", "Organización incremental por claves cambiables"],
    ["Vector de borrado", "Deletion vector", "Marca de filas borradas sin reescribir el archivo"],
    ["Optimización predictiva", "Predictive optimization", "Mantenimiento automático en tablas gestionadas"],
    ["Compactación", "Compaction / bin-packing", "Unir archivos pequeños en grandes"],
], anchos=[1.9, 1.9, 2.6])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Use liquid clustering for tables</i>. " + LK("docs.databricks.com", DBX + "delta/clustering"),
    "Databricks. <i>What are deletion vectors?</i> " + LK("docs.databricks.com", DBX + "delta/deletion-vectors"),
    "Databricks. <i>Predictive optimization for Unity Catalog managed tables</i>. " +
    LK("docs.databricks.com", DBX + "optimizations/predictive-optimization"),
    "Databricks. <i>Data skipping for Delta Lake</i>. " + LK("docs.databricks.com", DBX + "delta/data-skipping"),
])

construir(DESTINO, el, "Bloque 17 - Diseño y mantenimiento de tablas", "Bloque 17 · Diseño y mantenimiento de tablas")
