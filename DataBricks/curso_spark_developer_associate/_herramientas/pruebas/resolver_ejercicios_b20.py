"""Prueba de mantenimiento: rellena B20_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso; en local requiere delta-spark):
    python _herramientas/pruebas/resolver_ejercicios_b20.py bloque_20_desarrollo_databricks/B20_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''def partes_uc(nombre, catalogo="workspace", esquema="curso_spark"):
    partes = [p.strip("`") for p in nombre.split(".")]
    return tuple([catalogo, esquema][:3 - len(partes)] + partes)

resultado_m1 = tuple(partes_uc(n) for n in NOMBRES)''',
'''def procesar(params):
    try:
        canal = params.get("canal", "web")
        minimo = int(params.get("minimo", "1"))
    except ValueError:
        return "error"
    if canal not in {"web", "app", "tienda"}:
        return "error"
    return ventas.filter((F.col("canal") == canal) & (F.col("cantidad") >= minimo)).count()

resultado_m2 = tuple(procesar(p) for p in PARAMETROS)''',
'''TM = tabla("b20e_app")
ventas.filter("canal = 'app' AND fecha_hora < '2024-02'").write.format("delta").mode("overwrite").saveAsTable(TM)
spark.sql(f"UPDATE {TM} SET descuento = 0 WHERE metodo_pago = 'efectivo'")
spark.sql(f"DELETE FROM {TM} WHERE cantidad >= 4")
hist = spark.sql(f"DESCRIBE HISTORY {TM}")
resultado_m3 = (spark.table(TM).count(), spark.table(TM).filter("descuento = 0").count(),
                hist.filter(F.col("operation").isin("UPDATE", "DELETE")).count())''',
'''v0 = spark.read.option("versionAsOf", 0).table(TM)
actual = spark.table(TM)
resultado_d1 = (v0.count(), actual.count(), v0.select("id_venta").exceptAll(actual.select("id_venta")).count())''',
'''existentes = (spark.table(TM).orderBy("id_venta").limit(10).withColumn("cantidad", F.col("cantidad") + 100))
nuevas = ventas.filter("canal = 'app' AND fecha_hora >= '2024-02-01' AND fecha_hora < '2024-02-03'")
existentes.unionByName(nuevas).createOrReplaceTempView("cambios_d2")
antes = spark.table(TM).count()
spark.sql(f"""MERGE INTO {TM} t USING cambios_d2 c ON t.id_venta = c.id_venta
              WHEN MATCHED THEN UPDATE SET t.cantidad = c.cantidad
              WHEN NOT MATCHED THEN INSERT *""")
despues = spark.table(TM)
resultado_d2 = (despues.count(), despues.filter("cantidad > 100").count(), despues.count() - antes)''',
'''extra = spark.table(TM).orderBy("id_venta").limit(3).withColumn("origen", F.lit("manual"))
try:
    extra.write.format("delta").mode("append").saveAsTable(TM)
    fallo = False
except Exception:
    fallo = True
extra.write.format("delta").mode("append").option("mergeSchema", "true").saveAsTable(TM)
t = spark.table(TM)
resultado_s1 = (fallo, len(t.columns), t.filter("origen IS NULL").count())''',
'''TD = tabla("b20e_diarias")
spark.sql(f"DROP TABLE IF EXISTS {TD}")

def cargar_dia(fecha):
    dia = ventas.filter(F.to_date("fecha_hora") == F.lit(fecha)).withColumn("dia", F.to_date("fecha_hora"))
    dia.write.format("delta").mode("overwrite").option("replaceWhere", f"dia = DATE'{fecha}'").saveAsTable(TD)
    return spark.table(TD).count()

resultado_s2 = tuple(cargar_dia(f) for f in DIAS)''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B20_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
