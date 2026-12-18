"""Construye la guía teórica en PDF del Bloque 10 (AUTO CDC)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_10 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(10) / "B10_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 10<br/>AUTO CDC", "SCD tipo 1 y 2 declarativo",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B10_teoria_auto_cdc</b>, que aplica un feed CDC desordenado con AUTO CDC (SCD 1 y "
            "SCD 2 con TRACK HISTORY) y hace CDC desde fotos completas. Cubre los objetivos 1.7 y 2.2."))

el.append(P("1. Qué resuelve AUTO CDC", "h1"))
el += tabla(["Problema", "MERGE manual (Bloque 4)", "AUTO CDC"], [
    ["Varios cambios por clave", "row_number / max_by", "Automático"],
    ["Desorden", "Comparar secuencias", "SEQUENCE BY"],
    ["Update tras delete", "Lápidas propias", "Lápidas gestionadas"],
    ["SCD 2", "Clave de merge nula", "STORED AS SCD TYPE 2"],
    ["Fotos completas", "EXCEPT / joins", "from_snapshot_flow"],
], anchos=[1.8, 2.2, 2.0])
el.append(P("Solo existe dentro de pipelines; es el nombre nuevo de APPLY CHANGES" + L("AUTO CDC", DBX + "ldp/cdc") + "."))

el.append(SALTO())
el.append(P("2. Sintaxis", "h1"))
el.append(codigo('''
dp.create_streaming_table("clientes_scd2")
dp.create_auto_cdc_flow(
    target="clientes_scd2", source="clientes_cdc_bronce",
    keys=["id_cliente"], sequence_by=F.col("secuencia"),
    apply_as_deletes=F.expr("operacion = 'DELETE'"),
    except_column_list=["operacion"],
    stored_as_scd_type=2, track_history_column_list=["ciudad"])
'''))
el.append(codigo('''
CREATE FLOW f AS AUTO CDC INTO clientes_scd2
FROM STREAM(clientes_cdc_bronce) KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia COLUMNS * EXCEPT (operacion)
STORED AS SCD TYPE 2 TRACK HISTORY ON (ciudad);
'''))
el += lista([
    "SEQUENCE BY STRUCT(ts, id) para desempatar.",
    "APPLY AS TRUNCATE WHEN solo en SCD 1; IGNORE NULL UPDATES para cambios parciales.",
    "SCD 2 añade __START_AT y __END_AT; vigente = __END_AT IS NULL" +
    L("AUTO CDC INTO", DBX + "ldp/developer/ldp-sql-ref-apply-changes-into") + ".",
])

el.append(P("3. Desorden, borrados y TRACK HISTORY", "h1"))
el.append(figura(fig["desorden"], "Figura 1. Un evento atrasado se intercala en la historia.", 16))
el += lista([
    "SCD 1: un cambio con secuencia menor que la vigente se descarta; uno anterior a un borrado también (lápida).",
    "SCD 2: la historia queda como si los eventos hubieran llegado en orden.",
    "TRACK HISTORY ON (ciudad): un cambio de otra columna actualiza la versión vigente sin crear una nueva.",
    "Las lápidas se conservan pipelines.cdc.tombstoneGCThresholdInSeconds.",
])

el.append(SALTO())
el.append(P("4. CDC desde fotos", "h1"))
el.append(figura(fig["fotos"], "Figura 2. Comparación de fotos sucesivas.", 15))
el.append(codigo('''
def siguiente_foto(ultima_version):          # (DataFrame, versión) o None
    ...
dp.create_auto_cdc_from_snapshot_flow(
    target="productos_scd2", source=siguiente_foto,
    keys=["id_producto"], stored_as_scd_type=2)
'''))
el.append(P("El origen puede ser una tabla (una foto por actualización) o una función con versiones" +
            L("From snapshot", DBX + "ldp/developer/ldp-python-ref-apply-changes-from-snapshot") + "."))

el.append(P("5. Consumir las tablas", "h1"))
el.append(caja("alerta", "El destino de AUTO CDC no es append-only: léelo con una vista materializada, con el CDF o con "
                         "skipChangeCommits. No escribas en él desde fuera del pipeline."))
el.append(caja("examen", "KEYS, SEQUENCE BY, APPLY AS DELETE WHEN, COLUMNS * EXCEPT, STORED AS SCD TYPE 1|2, TRACK HISTORY "
                         "ON. Destino creado antes con create_streaming_table."))
el.append(caja("bien", "Feed crudo en bronce · secuencia de la base con desempate · TRACK HISTORY solo en columnas con "
                       "valor histórico · fotos con from_snapshot."))
el.append(caja("mal", "SEQUENCE BY con la hora de llegada · stream normal sobre el destino · rastrear columnas volátiles."))
el += seccion_casos_pdf(10, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Captura de cambios", "Change data capture", "Feed de inserciones, cambios y borrados"],
    ["Lápida", "Tombstone", "Marca de borrado para descartar cambios atrasados"],
    ["Foto", "Snapshot", "Copia completa de una tabla en un momento"],
    ["Historia rastreada", "Tracked history", "Columnas que generan versiones en SCD 2"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>The AUTO CDC APIs</i>. " + LK("docs.databricks.com", DBX + "ldp/cdc"),
    "Databricks. <i>AUTO CDC INTO</i>. " + LK("docs.databricks.com", DBX + "ldp/developer/ldp-sql-ref-apply-changes-into"),
    "Databricks. <i>create_auto_cdc_from_snapshot_flow</i>. " +
    LK("docs.databricks.com", DBX + "ldp/developer/ldp-python-ref-apply-changes-from-snapshot"),
])

construir(DESTINO, el, "Bloque 10 - AUTO CDC", "Bloque 10 · AUTO CDC: SCD tipo 1 y 2 declarativo")
