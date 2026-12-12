"""Prueba de mantenimiento: rellena B13_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b13.py bloque_13_cache_persistencia/B13_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''n = StorageLevel.MEMORY_AND_DISK_2
props = (n.useDisk, n.useMemory, n.useOffHeap, n.deserialized, n.replication)
nombres = ["MEMORY_ONLY", "MEMORY_AND_DISK", "DISK_ONLY", "DISK_ONLY_2", "DISK_ONLY_3", "MEMORY_ONLY_2", "OFF_HEAP"]
resultado_m1 = (props, sorted(x for x in nombres if not getattr(StorageLevel, x).useMemory))''',
'''util = 8192 - 300
resultado_m2 = (round(util * 0.6, 1), round(util * 0.6 * 0.5, 1), round(util * 0.4, 1), round(max(384, 0.1 * 8192), 1))''',
'''f = ventas.select(
    F.sum(F.when(F.col("cantidad") == 10, 1).otherwise(0)),
    F.sum(F.when(F.col("descuento") == 0, 1).otherwise(0)),
    F.sum(F.when(F.col("id_tienda").isNull(), 1).otherwise(0))).first()
resultado_m3 = tuple(int(x) for x in f)''',
'''from itertools import chain
mapa = F.create_map(*[F.lit(x) for x in chain(*IVA.items())])
neto = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))
b = ventas.join(productos.select("id_producto", "categoria"), "id_producto")
resultado_d1 = [tuple(r) for r in b.groupBy("categoria").agg(F.round(F.sum(neto * mapa[F.col("categoria")]), 2))
                .orderBy("categoria").collect()]''',
'''import io
from contextlib import redirect_stdout

def plan(df):
    s = io.StringIO()
    with redirect_stdout(s):
        df.explain()
    return s.getvalue()

j1 = ventas.join(F.broadcast(productos), "id_producto")
j2 = ventas.join(productos.hint("merge"), "id_producto")
resultado_d2 = ("Broadcast" in plan(j1), "Broadcast" in plan(j2), j1.count() == j2.count())''',
'''print("D3 se hace en local o en un clúster clásico")''',
'''filas = (ventas.groupBy("canal", F.date_format(F.to_timestamp("fecha_hora"), "yyyy-MM").alias("mes"))
         .agg(F.sum(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))).alias("n")).collect())
mejor = {}
for r in filas:
    if r.canal not in mejor or r.n > mejor[r.canal][0]:
        mejor[r.canal] = (r.n, r.mes)
resultado_s1 = [(c, mejor[c][1]) for c in sorted(mejor)]''',
'''import math
resultado_s2 = (round(60 * 1024 / 200, 1), math.ceil(60 * 1024 / 128))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B13_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
