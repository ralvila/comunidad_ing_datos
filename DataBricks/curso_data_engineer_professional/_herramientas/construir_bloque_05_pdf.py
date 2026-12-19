"""Construye la guía teórica en PDF del Bloque 5 (Change Data Feed, borrados y purga)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_05 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(5) / "B05_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 5<br/>Change Data Feed, borrados y purga", "Propagar cambios y borrar de verdad",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B05_teoria_cdf_borrados</b>, que propaga cambios de plata a oro con CDF, atiende "
            "solicitudes de borrado en cascada y purga los datos. Cubre los objetivos 1.9 y 6.4 de la guía."))

el.append(P("1. Qué es el Change Data Feed", "h1"))
el += tabla(["_change_type", "Significado"], [
    ["insert", "Fila nueva"],
    ["update_preimage", "Valores antes de un UPDATE o MERGE"],
    ["update_postimage", "Valores después"],
    ["delete", "Fila borrada (con sus últimos valores)"],
], anchos=[2, 4])
el.append(codigo('''
ALTER TABLE t SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
SELECT * FROM table_changes('t', 2);          -- desde la versión 2
SELECT * FROM table_changes('t', 2, 5);       -- versiones 2 a 5
spark.read.option("readChangeFeed", "true").option("startingVersion", 2).table("t")
'''))
el.append(caja("alerta", "CDF registra solo desde que se activa y guarda archivos extra en _change_data, que VACUUM "
                         "limpia" + L("Change data feed", DBX + "delta/delta-change-data-feed") + "."))

el.append(SALTO())
el.append(P("2. Propagar cambios en streaming", "h1"))
el.append(figura(fig["propagacion"], "Figura 1. Propagación incremental de plata a oro con CDF.", 16))
el.append(codigo('''
def propagar(df, id_lote):
    w = Window.partitionBy("id").orderBy(F.desc("_commit_version"))
    (df.filter("_change_type <> 'update_preimage'")
       .withColumn("rn", F.row_number().over(w)).filter("rn = 1")
       .createOrReplaceTempView("cambios"))
    df.sparkSession.sql("""MERGE INTO oro t USING cambios s ON t.id = s.id
      WHEN MATCHED AND s._change_type = 'delete' THEN DELETE
      WHEN MATCHED THEN UPDATE SET ...
      WHEN NOT MATCHED AND s._change_type <> 'delete' THEN INSERT ...""")

(spark.readStream.option("readChangeFeed", "true").table("plata")
   .writeStream.foreachBatch(propagar)
   .option("checkpointLocation", chk).trigger(availableNow=True).start())
'''))
el.append(P("Variante robusta para agregados: tomar los <b>ids afectados</b> del lote y recalcular solo esos desde la "
            "tabla actual."))

el.append(P("3. Streaming desde tablas que cambian", "h1"))
el += tabla(["Opción", "Efecto", "Cuándo"], [
    ["(ninguna)", "Falla con DELTA_SOURCE_TABLE_IGNORE_CHANGES", "Tablas de solo inserción"],
    ["skipChangeCommits", "Ignora los commits que modifican o borran", "Solo importan las inserciones"],
    ["readChangeFeed", "Procesa cada cambio", "Hay que propagar updates y deletes"],
], anchos=[1.6, 2.6, 1.8])
el.append(P("ignoreDeletes e ignoreChanges son opciones antiguas" +
            L("Streaming reads", DBX + "structured-streaming/delta-lake#ignore-updates-and-deletes") + "."))

el.append(SALTO())
el.append(P("4. Solicitudes de borrado y purga física", "h1"))
el.append(figura(fig["purga"], "Figura 2. Del DELETE lógico al borrado físico.", 15))
el += tabla(["Propiedad", "Por defecto", "Controla"], [
    ["delta.deletedFileRetentionDuration", "7 días", "Antigüedad mínima para que VACUUM borre"],
    ["delta.logRetentionDuration", "30 días", "Historial del log (time travel)"],
], anchos=[2.6, 1.1, 2.3])
el += lista([
    "Tabla de solicitudes + MERGE ... WHEN MATCHED THEN DELETE en cada tabla con datos de la persona" +
    L("GDPR", DBX + "security/privacy/gdpr-delta") + ".",
    "CDF lleva los delete a las capas siguientes.",
    "REORG TABLE t APPLY (PURGE) reescribe los archivos con deletion vectors" +
    L("REORG", DBX + "sql/language-manual/delta-reorg-table") + "; VACUUM los elimina" +
    L("VACUUM", DBX + "delta/vacuum") + ".",
    "VACUUM RETAIN 0 HOURS rompe lecturas en curso y el time travel: nunca en producción.",
])
el.append(caja("examen", "DELETE no basta para el derecho al olvido. Secuencia: DELETE → REORG ... APPLY (PURGE) → "
                         "VACUUM tras la retención. El CDF también contiene datos personales."))

el.append(P("5. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "CDF en plata que alimenta capas incrementales · último cambio por clave · tabla de solicitudes "
                       "· retenciones documentadas · purga programada."))
el.append(caja("mal", "Creer que DELETE borra los archivos · VACUUM con retención 0 en producción · CDF en tablas de "
                      "solo inserción · ignoreChanges en código nuevo."))
el += seccion_casos_pdf(5, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Feed de cambios", "Change Data Feed (CDF)", "Registro fila a fila de los cambios de una tabla Delta"],
    ["Imagen anterior / posterior", "Pre-image / post-image", "Valores antes y después de una actualización"],
    ["Vectores de borrado", "Deletion vectors", "Marcas de filas borradas sin reescribir el archivo"],
    ["Derecho al olvido", "Right to be forgotten", "Obligación de borrar los datos de una persona"],
    ["Purga", "Purge", "Eliminar físicamente los datos del almacenamiento"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Use Delta Lake change data feed</i>. " + LK("docs.databricks.com", DBX + "delta/delta-change-data-feed"),
    "Databricks. <i>GDPR and CCPA compliance with Delta Lake</i>. " + LK("docs.databricks.com", DBX + "security/privacy/gdpr-delta"),
    "Databricks. <i>Remove unused data files with vacuum</i>. " + LK("docs.databricks.com", DBX + "delta/vacuum"),
    "Databricks. <i>What are deletion vectors?</i> " + LK("docs.databricks.com", DBX + "delta/deletion-vectors"),
])

construir(DESTINO, el, "Bloque 5 - Change Data Feed y purga", "Bloque 5 · Change Data Feed, borrados y purga")
