"""Construye la guía teórica en PDF del Bloque 13 (multi-hop)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_13 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_multi_hop" / "B13_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 13<br/>Arquitectura multi-hop de punta a punta", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B13_teoria_multi_hop</b>. Integra lo visto en los bloques anteriores en un "
            "flujo incremental completo (objetivos 2.1, 3.1, 3.4 y 3.6) y presenta CDC, SCD y Change Data Feed."))

el.append(P("1. El flujo", "h1"))
el.append(figura(fig["flujo"], "Figura 1. Flujo multi-hop incremental con CDC.", 16))
el += tabla(["Salto", "Técnica", "Garantía"], [
    ["Archivos → bronce", "readStream / Auto Loader + availableNow", "Cada archivo una vez (checkpoint)"],
    ["Bronce → plata", "foreachBatch + MERGE", "Sin duplicados aunque se repita"],
    ["CDC → plata", "MERGE con el último cambio por clave", "Orden por secuencia"],
    ["Plata → oro", "CREATE OR REPLACE, vista materializada o MERGE con CDF", "Consistente con plata"],
], anchos=[1.5, 2.6, 1.9])
el.append(P("Cada salto es idempotente: repetirlo no cambia el resultado" +
            L("Medallion architecture", DBX + "lakehouse/medallion") + "."))

el.append(SALTO())
el.append(P("2. Upsert desde streaming", "h1"))
el.append(codigo('''
def upsert(lote, id_lote):
    lote.dropDuplicates(["id_pedido"]).createOrReplaceTempView("lote")
    lote.sparkSession.sql("""
        MERGE INTO plata t USING lote s ON t.id_pedido = s.id_pedido
        WHEN MATCHED AND t.estado <> s.estado THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *""")

(spark.readStream.table("bronce").writeStream.foreachBatch(upsert)
   .option("checkpointLocation", ".../plata").trigger(availableNow=True).start())
'''))
el.append(P("foreachBatch entrega cada micro-lote como un DataFrame normal" +
            L("foreachBatch", DBX + "structured-streaming/foreach") + "."))

el.append(P("3. CDC y dimensiones lentamente cambiantes", "h1"))
el.append(figura(fig["scd"], "Figura 2. SCD tipo 1 frente a SCD tipo 2.", 15))
el += lista([
    "<b>Último cambio por clave</b> en cada lote (row_number por secuencia descendente).",
    "<b>Control de orden</b>: actualizar solo si s.secuencia > t.secuencia.",
    "<b>DELETE</b> borra; <b>INSERT / UPDATE</b> actualizan o insertan.",
    "<b>SCD 1</b> sobrescribe; <b>SCD 2</b> guarda cada versión con vigencias (lead sobre la secuencia).",
    "En pipelines declarativos: AUTO CDC ... KEYS ... SEQUENCE BY ... APPLY AS DELETE WHEN ... STORED AS SCD TYPE 1|2.",
])

el.append(SALTO())
el.append(P("4. Change Data Feed", "h1"))
el.append(codigo('''
ALTER TABLE plata SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
SELECT * FROM table_changes('plata', 5);                -- desde la versión 5
spark.read.option("readChangeFeed", "true").option("startingVersion", 5).table("plata")
spark.readStream.option("readChangeFeed", "true").table("plata")
'''))
el += tabla(["_change_type", "Significado"], [
    ["insert", "Fila nueva"],
    ["update_preimage / update_postimage", "Antes / después de un UPDATE o MERGE"],
    ["delete", "Fila borrada"],
], anchos=[2.8, 3.2])
el.append(P("Columnas extra: _change_type, _commit_version y _commit_timestamp. Permite propagar actualizaciones y "
            "borrados a la capa siguiente procesando solo lo cambiado" +
            L("Change data feed", DBX + "delta/delta-change-data-feed") + "."))

el.append(P("5. Reprocesar y orquestar", "h1"))
el.append(caja("alerta", "Reprocesar = borrar la tabla destino Y su checkpoint. Solo la tabla: queda vacía (el "
                         "checkpoint cree que ya procesó todo). Solo el checkpoint: duplica (salvo MERGE)."))
el.append(P("Cada salto es una tarea de un Lakeflow Job con dependencias bronce → plata → oro, reintentos y alertas; "
            "un trigger de llegada de archivos lo ejecuta cuando hay datos nuevos" + L("Lakeflow Jobs", DBX + "jobs/") + "."))

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Un checkpoint por consulta · MERGE en plata · CREATE OR REPLACE o vistas materializadas en "
                       "oro · último cambio por clave y control por secuencia · CDF en las tablas plata."))
el.append(caja("mal", "append de bronce a plata sin deduplicar · aplicar CDC en orden de llegada · leer en streaming "
                      "una tabla con UPDATE/DELETE sin CDF."))
el.append(caja("examen", "SCD 1 = último valor; SCD 2 = historial. CDF: enableChangeDataFeed, table_changes, "
                         "readChangeFeed, update_preimage/postimage. foreachBatch + MERGE = upsert desde streaming."))

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Salto", "Hop", "Paso de una capa a la siguiente"],
    ["Idempotente", "Idempotent", "Repetirlo no cambia el resultado"],
    ["Captura de cambios", "Change data capture (CDC)", "Altas, cambios y bajas del origen"],
    ["Dimensión lentamente cambiante", "Slowly changing dimension (SCD)", "Tipo 1 sobrescribe; tipo 2 versiona"],
    ["Fuente de cambios", "Change Data Feed (CDF)", "Registro de filas cambiadas por versión"],
    ["Reprocesamiento completo", "Full refresh", "Recalcular desde cero"],
], anchos=[2.1, 2.2, 1.7])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Use Delta Lake change data feed</i>. " + LK("docs.databricks.com", DBX + "delta/delta-change-data-feed"),
    "Databricks. <i>Upsert into a Delta Lake table using merge</i>. " + LK("docs.databricks.com", DBX + "delta/merge"),
    "Databricks. <i>Use foreachBatch to write to arbitrary data sinks</i>. " + LK("docs.databricks.com", DBX + "structured-streaming/foreach"),
    "Kimball, R. y Ross, M. <i>The Data Warehouse Toolkit</i> (3.ª ed.), cap. 5 (SCD). Wiley, 2013.",
])

construir(DESTINO, el, "Bloque 13 - Multi-hop", "Bloque 13 · Multi-hop")
