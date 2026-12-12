"""Prueba de mantenimiento: rellena B19_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso; en local requiere pandas 2.x):
    python _herramientas/pruebas/resolver_ejercicios_b19.py bloque_19_pandas_api_spark/B19_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''r = ventas_ps.groupby("metodo_pago").agg({"id_venta": "count", "cantidad": "sum"}).sort_index()
resultado_m1 = tuple((m, int(f["id_venta"]), int(f["cantidad"])) for m, f in r.to_pandas().iterrows())''',
'''v = ventas_ps.copy()
v["importe"] = v["cantidad"] * v["precio_unitario"] * (1 - v["descuento"])
top = (v.merge(clientes_ps[["id_cliente", "ciudad"]], on="id_cliente")
        .groupby("ciudad")["importe"].sum().round(2).sort_values(ascending=False).head(3))
resultado_m2 = tuple((c, float(x)) for c, x in top.to_pandas().items())''',
'''sdf = ventas_ps.set_index("id_venta").to_spark(index_col="id_venta")
de_vuelta = sdf.pandas_api(index_col="id_venta")
resultado_m3 = (sdf.columns[0], len(sdf.columns), de_vuelta.index.name, type(de_vuelta).__name__)''',
'''t = ventas_ps.pivot_table(index=["canal"], columns="metodo_pago", values="cantidad", aggfunc="sum").sort_index()
resultado_d1 = (t.shape, int(t.loc["web", "efectivo"]), t.columns.to_list()[0])''',
'''ventas_ps["mes"] = ventas_ps["fecha_hora"].str.slice(0, 7)
por_mes = ventas_ps[ventas_ps["mes"].str.startswith("2025")]["mes"].value_counts()
mes_max = por_mes.sort_values(ascending=False).index.to_list()[0]
n_sql = ps.sql("SELECT COUNT(*) AS n FROM {v} WHERE canal = 'app' AND descuento >= 0.1", v=ventas_ps)["n"].to_list()[0]
resultado_d2 = (mes_max, int(por_mes.max()), int(n_sql))''',
'''def con_neto(pdf):
    pdf = pdf.copy()
    pdf["neto"] = (pdf["cantidad"] * pdf["precio_unitario"] * (1 - pdf["descuento"])).round(2)
    return pdf

r = ventas_ps[["id_venta", "cantidad", "precio_unitario", "descuento"]].pandas_on_spark.transform_batch(con_neto)
resultado_s1 = (len(r), int((r["neto"] > 1000).sum()), round(float(r["neto"].sum()), 2))''',
'''c = ventas_ps.pivot_table(index=["canal"], columns="metodo_pago", values="id_venta", aggfunc="count")
total = c.sum(axis=1)
pct = c.copy()
for m in c.columns:
    pct[m] = (c[m] / total * 100).round(1)
pct = pct.sort_index()
resultado_s2 = tuple(pct.to_pandas().idxmax(axis=1).items())       # resultado pequeño: to_pandas es seguro
''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B19_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
