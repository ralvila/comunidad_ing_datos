"""Construye la guía teórica en PDF del Bloque 4 (CDC y SCD con MERGE)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_04 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(4) / "B04_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 4<br/>CDC y SCD con MERGE", "Captura de cambios, SCD tipo 1 y tipo 2",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B04_teoria_cdc_scd</b>, que aplica un feed CDC de clientes con cambios "
            "desordenados y borrados. Base de los objetivos 1.7 y 2.2 (que el Bloque 10 resuelve con AUTO CDC) y 3.1."))

el.append(P("1. El feed CDC", "h1"))
el += tabla(["Campo", "Ejemplo", "Para qué"], [
    ["Clave", "id_cliente", "Qué fila cambió"],
    ["Operación", "INSERT / UPDATE / DELETE (Debezium: c / u / d)", "Qué hacer en destino"],
    ["Secuencia", "LSN, SCN, posición del binlog", "Ordenar los cambios"],
    ["Datos", "after (y a veces before)", "Lo que se escribe"],
], anchos=[1.2, 2.8, 2.0])
el.append(caja("alerta", "Ordena por la secuencia de la base, nunca por la hora de llegada: los cambios pueden llegar "
                         "desordenados" + L("CDC", DBX + "ldp/what-is-change-data-capture") + "."))

el.append(P("2. Un cambio por clave", "h1"))
el.append(codigo('''
w = Window.partitionBy("id").orderBy(F.desc("secuencia"))
ultimo = df.withColumn("rn", F.row_number().over(w)).filter("rn = 1")
# o bien
ultimo = (df.groupBy("id")
          .agg(F.max_by(F.struct("*"), "secuencia").alias("u")).select("u.*"))
'''))
el.append(P("Sin este paso, el MERGE falla con DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE."))

el.append(SALTO())
el.append(P("3. SCD tipo 1", "h1"))
el.append(codigo('''
MERGE INTO clientes t USING cambios s ON t.id = s.id
WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET ...
WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ...
'''))
el += lista([
    "Las cláusulas WHEN MATCHED se evalúan en orden; gana la primera que cumple" + L("MERGE", DBX + "delta/merge") + ".",
    "s.secuencia &gt; t.secuencia ignora los cambios atrasados.",
    "Un UPDATE atrasado de una clave ya borrada la resucitaría: hacen falta lápidas (o AUTO CDC).",
])

el.append(P("4. SCD tipo 2", "h1"))
el.append(figura(fig["scd"], "Figura 1. SCD1 guarda el estado; SCD2 guarda cada versión.", 16))
el.append(figura(fig["truco"], "Figura 2. El truco de la clave de merge nula.", 15))
el.append(codigo('''
origen = (nuevos.withColumn("clave_merge", F.col("id"))
          .unionByName(nuevos.filter("operacion <> 'DELETE'")
                       .withColumn("clave_merge", F.lit(None))))
MERGE INTO dim t USING origen o ON t.id = o.clave_merge AND t.es_actual
WHEN MATCHED THEN UPDATE SET es_actual = false, vigente_hasta = o.ts
WHEN NOT MATCHED AND o.clave_merge IS NULL
  THEN INSERT (..., es_actual) VALUES (..., true)
'''))
el.append(P("Foto a una fecha: WHERE t &gt;= vigente_desde AND (vigente_hasta IS NULL OR t &lt; vigente_hasta)."))

el.append(SALTO())
el.append(P("5. Tipos de SCD", "h1"))
el += tabla(["Tipo", "Qué hace"], [
    ["0", "Nunca cambia"], ["1", "Sobrescribe"], ["2", "Fila nueva por versión con vigencias"],
    ["3", "Columna con el valor anterior"], ["4", "Tabla actual + tabla de historia"], ["6", "1 + 2 + 3"],
], anchos=[1, 5])
el.append(caja("examen", "SCD1 = sobrescribir. SCD2 = cerrar la vigente + insertar la nueva. Cambios desordenados y "
                         "borrados tardíos → AUTO CDC con SEQUENCE BY (Bloque 10)" + L("AUTO CDC", DBX + "ldp/cdc") + "."))

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Ordenar por secuencia · un cambio por clave · comparar secuencias en el MERGE · feed crudo en "
                       "bronce · AUTO CDC cuando hay pipelines declarativos."))
el.append(caja("mal", "MERGE sin deduplicar · aplicar cambios sin comparar secuencias · borrar físicamente en SCD2."))
el += seccion_casos_pdf(4, 7)

el.append(SALTO())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Captura de cambios", "Change Data Capture (CDC)", "Leer solo lo que cambió en una base"],
    ["Dimensión lentamente cambiante", "Slowly Changing Dimension", "Dimensión cuyos atributos cambian"],
    ["Lápida", "Tombstone", "Marca de un borrado para ignorar cambios atrasados"],
    ["Secuencia", "Sequence", "Orden real de los cambios en la base"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Upsert into a Delta Lake table using merge</i>. " + LK("docs.databricks.com", DBX + "delta/merge"),
    "Databricks. <i>The AUTO CDC APIs</i>. " + LK("docs.databricks.com", DBX + "ldp/cdc"),
    "Kimball, R. y Ross, M. <i>The Data Warehouse Toolkit</i>, 3.ª ed. Wiley, 2013 (capítulo de SCD).",
])

construir(DESTINO, el, "Bloque 4 - CDC y SCD", "Bloque 4 · CDC y SCD con MERGE")
