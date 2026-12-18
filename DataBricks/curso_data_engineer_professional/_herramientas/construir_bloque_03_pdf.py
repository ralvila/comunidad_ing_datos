"""Construye la guía teórica en PDF del Bloque 3 (calidad y deduplicación en plata)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_03 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(3) / "B03_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 3<br/>Calidad y deduplicación en plata", "Restricciones, cuarentena y deduplicación",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B03_teoria_calidad_plata</b>, que limpia pedidos crudos con duplicados, nulos y "
            "formatos mezclados. Apoya los objetivos 3.1 (transformaciones) y 3.4 (cuarentena de registros malos), "
            "que el Bloque 11 lleva a los pipelines declarativos."))
el.append(figura(fig["flujo"], "Figura 1. De bronce a plata con calidad garantizada.", 16))

el.append(P("1. Restricciones de Delta", "h1"))
el.append(codigo('''
ALTER TABLE plata ALTER COLUMN id_cliente SET NOT NULL;
ALTER TABLE plata ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0);
ALTER TABLE plata DROP CONSTRAINT cantidad_positiva;
SHOW TBLPROPERTIES plata;      -- delta.constraints.cantidad_positiva
'''))
el += lista([
    "Una fila que viola la restricción hace fallar <b>toda</b> la escritura (o el micro-lote, que detiene el stream)"
    + L("Constraints", DBX + "tables/constraints") + ".",
    "Añadir un CHECK verifica los datos existentes; si alguno lo incumple, el ALTER falla.",
    "PRIMARY KEY y FOREIGN KEY en Unity Catalog son informativas (no se hacen cumplir).",
])
el.append(caja("tip", "Restricción = red de seguridad. Para filtrar datos malos usa cuarentena o expectations."))

el.append(SALTO())
el.append(P("2. Cuarentena", "h1"))
el.append(codigo('''
REGLAS = {"cliente_presente": "id_cliente IS NOT NULL",
          "cantidad_positiva": "cantidad > 0"}
fallos = [F.when(~F.coalesce(F.expr(c), F.lit(False)), F.lit(n))
          for n, c in REGLAS.items()]
e = df.withColumn("motivos", F.filter(F.array(*fallos), lambda x: x.isNotNull()))
e.filter(F.size("motivos") == 0)  # → plata
e.filter(F.size("motivos") > 0)   # → cuarentena
'''))
el.append(P("Una condición sobre un nulo da NULL, no false: por eso el coalesce(..., false). En streaming, todo esto "
            "va dentro de un foreachBatch que escribe en las dos tablas."))

el.append(P("3. Deduplicación", "h1"))
el += tabla(["Herramienta", "Elimina", "Estado / costo"], [
    ["distinct()", "Filas idénticas en todas las columnas", "Batch"],
    ["dropDuplicates(['id'])", "Una fila cualquiera por clave", "Streaming sin watermark: estado infinito"],
    ["row_number() / QUALIFY", "La fila que elijas por clave", "Batch o foreachBatch"],
    ["withWatermark + dropDuplicates(['id', 'ts'])", "Mismo id y misma ts", "Estado acotado"],
    ["withWatermark + dropDuplicatesWithinWatermark(['id'])", "Mismo id aunque cambie ts, dentro del watermark", "Estado acotado"],
    ["MERGE ... WHEN NOT MATCHED THEN INSERT", "Todo lo que ya exista en destino", "Lee el destino"],
], anchos=[2.6, 2.0, 1.6])
el.append(caja("examen", "Insert-only merge: deduplica el lote antes, porque dos filas del origen con la misma clave "
                         "nueva se insertarían las dos" + L("Merge deduplication", DBX + "delta/merge") + "."))

el.append(SALTO())
el.append(P("4. Normalización", "h1"))
el.append(codigo('''
.withColumn("email", F.lower(F.trim("email")))
.withColumn("fecha", F.coalesce(
    F.expr("try_to_timestamp(fecha, 'yyyy-MM-dd HH:mm:ss')"),
    F.expr("try_to_timestamp(fecha, 'dd/MM/yyyy HH:mm')")))
SELECT try_cast('abc' AS INT);   -- NULL (con ANSI, CAST fallaría)
'''))

el.append(P("5. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Bronce intacto · reglas con nombre y motivo · deduplicar lote y destino · try_* para tipos · "
                       "restricciones como última red."))
el.append(caja("mal", "Filtrar con restricciones · dropDuplicates en streaming sin watermark · MERGE sin deduplicar "
                      "el origen · borrar inválidos sin rastro."))
el.append(caja("examen", "Violación de CHECK → falla toda la escritura. dropDuplicatesWithinWatermark → distinta ts, "
                         "dentro del watermark. QUALIFY → filtra por función de ventana."))

el += seccion_casos_pdf(3, 6)
el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Cuarentena", "Quarantine", "Tabla con los registros rechazados y su motivo"],
    ["Restricción", "Constraint", "Regla que Delta comprueba al escribir"],
    ["Deduplicación", "Deduplication", "Eliminar registros repetidos"],
    ["Merge de solo inserción", "Insert-only merge", "MERGE que solo inserta lo nuevo"],
], anchos=[1.8, 1.7, 2.5])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Constraints</i>. " + LK("docs.databricks.com", DBX + "tables/constraints"),
    "Databricks. <i>Upsert into a Delta Lake table using merge</i>. " + LK("docs.databricks.com", DBX + "delta/merge"),
    "Apache Spark. <i>Streaming deduplication</i>. " + LK("spark.apache.org", "https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html"),
])

construir(DESTINO, el, "Bloque 3 - Calidad y deduplicación", "Bloque 3 · Calidad y deduplicación en plata")
