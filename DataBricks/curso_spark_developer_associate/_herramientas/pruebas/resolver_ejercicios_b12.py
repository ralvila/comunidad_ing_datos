"""Prueba de mantenimiento: rellena B12_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b12.py bloque_12_udf_pandas_udf/B12_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''@F.udf("string")
def tipo_venta(t):
    return "online" if t is None else "fisica"

resultado_m1 = [tuple(r) for r in ventas.groupBy(tipo_venta("id_tienda").alias("t")).count().orderBy("t").collect()]''',
'''spark.sql("CREATE OR REPLACE TEMPORARY FUNCTION neto(c BIGINT, p DOUBLE, d DOUBLE) RETURNS DOUBLE RETURN c * p * (1 - d)")
resultado_m2 = [tuple(r) for r in spark.sql(
    "SELECT metodo_pago, ROUND(SUM(neto(cantidad, precio_unitario, descuento)), 2) FROM ventas GROUP BY 1 ORDER BY 1").collect()]''',
'''sin_tipo = F.udf(lambda e: e * 2 if e is not None else None)
tipo_mal = F.udf(lambda e: str(e), T.IntegerType())
df = clientes.select(sin_tipo("edad").alias("a"), tipo_mal("edad").alias("b"))
resultado_m3 = (dict(df.dtypes)["a"], df.filter("b IS NULL").count())''',
'''@F.pandas_udf("double")
def neto_pd(c: pd.Series, p: pd.Series, d: pd.Series) -> pd.Series:
    return c * p * (1 - d)

x = ventas.select(neto_pd("cantidad", "precio_unitario", "descuento").alias("p"),
                  (F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))).alias("n"))
resultado_d1 = (x.select(F.round(F.sum("p"), 2)).first()[0], x.filter(F.abs(F.col("p") - F.col("n")) > 1e-9).count())''',
'''@F.pandas_udf("double")
def pond(d: pd.Series, c: pd.Series) -> float:
    return float((d * c).sum() / c.sum())

resultado_d2 = [tuple(r) for r in ventas.groupBy("canal").agg(F.round(pond("descuento", "cantidad"), 4)).orderBy("canal").collect()]''',
'''@F.pandas_udf("double")
def z(v: pd.Series) -> pd.Series:
    return (v - v.mean()) / v.std()

ventas.select(z("precio_unitario").alias("z")).agg(F.mean("z"), F.stddev("z")).show()''',
'''neto = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))
g = ventas.groupBy("id_cliente").agg(F.sum(neto).alias("gasto")).join(clientes.select("id_cliente", "pais"), "id_cliente")

def mejor(pdf):
    return pdf.nlargest(1, "gasto")[["pais", "id_cliente"]]

resultado_s1 = [tuple(r) for r in g.groupBy("pais").applyInPandas(mejor, "pais string, id_cliente long").orderBy("pais").collect()]''',
'''def parciales(lotes):
    for pdf in lotes:
        yield pdf.groupby("canal", as_index=False)["cantidad"].sum()

p = ventas.select("canal", "cantidad").mapInPandas(parciales, "canal string, cantidad long")
resultado_s2 = [tuple(r) for r in p.groupBy("canal").agg(F.sum("cantidad")).orderBy("canal").collect()]''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B12_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
