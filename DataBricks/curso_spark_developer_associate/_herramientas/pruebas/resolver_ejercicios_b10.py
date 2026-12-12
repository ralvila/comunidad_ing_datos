"""Prueba de mantenimiento: rellena B10_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b10.py bloque_10_window_functions/B10_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''w = Window.partitionBy("grupo").orderBy(F.desc("nota"))
b = (notas.filter("grupo = 'B'").withColumn("r", F.rank().over(w)).withColumn("d", F.dense_rank().over(w))
          .withColumn("p", F.round(F.percent_rank().over(w), 2)).orderBy(F.desc("nota"), "alumno").collect())
resultado_m1 = ([x["r"] for x in b], [x["d"] for x in b], [x["p"] for x in b])''',
'''u = (ventas.join(productos.select("id_producto", "categoria"), "id_producto")
           .groupBy("categoria", "id_producto").agg(F.sum("cantidad").alias("unidades")))
w = Window.partitionBy("categoria").orderBy(F.desc("unidades"), "id_producto")
resultado_m2 = [(r["categoria"], r["id_producto"], r["unidades"]) for r in
                u.withColumn("rn", F.row_number().over(w)).filter("rn = 1").orderBy("categoria").collect()]''',
'''d = (ventas.filter((F.year("ts") == 2025) & (F.month("ts") == 1))
           .groupBy(F.to_date("ts").alias("dia")).agg(F.sum("cantidad").alias("c"), F.count("*").alias("n")))
wa = Window.orderBy("dia").rowsBetween(Window.unboundedPreceding, Window.currentRow)
r = d.withColumn("ac", F.sum("c").over(wa)).withColumn("an", F.sum("n").over(wa)).filter("dia = '2025-01-10'").first()
resultado_m3 = (r["ac"], r["an"])''',
'''w = Window.partitionBy("id_cliente").orderBy("ts", "id_venta")
e = ventas.withColumn("g", F.datediff("ts", F.lag("ts").over(w)))
resultado_d1 = (round(e.agg(F.avg("g")).first()[0], 1), e.filter("g = 0").count(), e.filter(F.col("g").isNull()).count())''',
'''di = ventas.filter(F.year("ts") == 2025).groupBy(F.to_date("ts").alias("dia")).agg(F.round(F.sum("neto"), 2).alias("t"))
wr = Window.orderBy(F.datediff("dia", F.lit("2025-01-01"))).rangeBetween(-6, 0)
mv = di.withColumn("m", F.round(F.avg("t").over(wr), 2))
mx = mv.orderBy(F.desc("m"), "dia").first()
resultado_d2 = (mv.filter("dia = '2025-03-15'").first()["m"], str(mx["dia"]), mx["m"])''',
'''w = Window.partitionBy("grupo").orderBy("nota")
notas.withColumn("last", F.last("alumno").over(w)).withColumn("s", F.sum("nota").over(w)).show()''',
'''w = Window.partitionBy("id_cliente").orderBy(F.desc("ts"), F.desc("id_venta"))
ul = ventas.withColumn("rn", F.row_number().over(w)).filter("rn = 1")
resultado_s1 = (ul.filter("canal = 'app'").count(), ul.filter(F.year("ts") == 2025).count(),
                str(ul.agg(F.min("ts")).first()[0].date()))''',
'''me = ventas.select("id_cliente", (F.year("ts") * 12 + F.month("ts")).alias("n")).distinct()
isl = me.withColumn("i", F.col("n") - F.row_number().over(Window.partitionBy("id_cliente").orderBy("n")))
rm = isl.groupBy("id_cliente", "i").count().groupBy("id_cliente").agg(F.max("count").alias("r"))
resultado_s2 = (rm.filter("r = 24").count(), round(rm.agg(F.avg("r")).first()[0], 2), rm.agg(F.min("r")).first()[0])''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B10_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
