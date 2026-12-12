"""Prueba de mantenimiento: rellena B16_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b16.py bloque_16_depuracion/B16_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''def error(accion):
    try:
        accion()
    except PySparkException as e:
        return e
    return None

ops = [lambda: ventas.select("monto").collect(),
       lambda: ventas.select(F.col("cantidad") / F.lit(0)).collect(),
       lambda: ventas.select(F.col("metodo_pago").cast("int")).collect()]
errores = [error(o) for o in ops]
resultado_m1 = tuple(e.getErrorClass().split(".")[0] for e in errores)''',
'''resultado_m2 = tuple(e.getSqlState()[:2] for e in errores)''',
'''c = sucios.withColumn("i", F.expr("try_cast(valor AS INT)"))
resultado_m3 = (c.filter("i IS NOT NULL").count(), c.filter("valor IS NOT NULL AND i IS NULL").count(),
                c.filter("valor IS NULL").count())''',
'''n = ventas.select(F.try_divide("precio_unitario", "descuento").alias("r")).filter("r IS NULL").count()
e = error(lambda: ventas.select(F.col("precio_unitario") / F.col("descuento")).collect())
resultado_d1 = (n, e.getErrorClass())''',
'''def primer_paso_roto(df, pasos):
    for i, paso in enumerate(pasos):
        try:
            df = paso(df)
            df.limit(1).collect()
        except PySparkException as e:
            return i, e.getErrorClass().split(".")[0]
    return None

resultado_d2 = primer_paso_roto(ventas, PASOS_A) + primer_paso_roto(ventas, PASOS_B)''',
'''print("D3 se responde con logs y la Spark UI")''',
'''def validar(df):
    r = df.select(
        F.sum(F.when((F.col("canal") != "tienda") & F.col("id_tienda").isNull(), 1).otherwise(0)),
        F.sum(F.when((F.col("canal") == "tienda") & F.col("id_tienda").isNotNull(), 1).otherwise(0)),
        F.sum(F.when(F.try_to_timestamp("fecha_hora").isNull(), 1).otherwise(0)),
        F.count("*") - F.countDistinct("id_venta")).first()
    return tuple(int(x) for x in r)

resultado_s1 = validar(ventas)''',
'''def iguales(a, b):
    if [(f.name, f.dataType) for f in a.schema] != [(f.name, f.dataType) for f in b.schema]:
        return False
    return a.exceptAll(b).count() == 0 and b.exceptAll(a).count() == 0

resultado_s2 = (iguales(ventas, ventas.orderBy(F.desc("id_venta"))), iguales(ventas, ventas.limit(19999)),
                iguales(ventas, ventas.withColumn("cantidad", F.col("cantidad").cast("double"))))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B16_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
