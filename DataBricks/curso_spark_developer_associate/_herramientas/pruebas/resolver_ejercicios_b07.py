"""Prueba de mantenimiento: rellena B07_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b07.py bloque_07_joins/B07_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''resultado_m1 = (ventas.join(tiendas, "id_tienda").count(), ventas.join(tiendas, "id_tienda", "left").count(),
                ventas.join(tiendas, "id_tienda", "left_anti").count())''',
'''a = spark.createDataFrame([(1, "a1"), (1, "a2"), (2, "a3"), (None, "a4")], "k INT, va STRING")
b = spark.createDataFrame([(1, "b1"), (1, "b2"), (3, "b3"), (None, "b4")], "k INT, vb STRING")
resultado_m2 = tuple(a.join(b, "k", h).count() for h in ["inner", "left", "full", "left_semi", "left_anti"]) + \\
               (a.join(b, a.k.eqNullSafe(b.k)).count(),)''',
'''por_expresion = clientes.join(tiendas, (clientes.pais == tiendas.pais) & (clientes.ciudad == tiendas.ciudad))
por_nombre = clientes.join(tiendas, ["pais", "ciudad"])
resultado_m3 = (por_expresion.count(), len(por_expresion.columns), len(por_nombre.columns))''',
'''fecha = F.to_timestamp("fecha_hora")
app = ventas.filter((F.col("canal") == "app") & (F.year(fecha) == 2025) & (F.month(fecha) == 12))
resultado_d1 = [tuple(r) for r in clientes.join(app, "id_cliente", "left_anti").groupBy("pais").count().orderBy("pais").collect()]''',
'''rangos = spark.createDataFrame([(0.0, 50.0, "económico"), (50.0, 200.0, "medio"), (200.0, 1e9, "premium")],
                               "desde DOUBLE, hasta DOUBLE, gama STRING")
cond = (ventas.precio_unitario >= rangos.desde) & (ventas.precio_unitario < rangos.hasta)
resultado_d2 = [(r[0], r[1], round(r[2], 2)) for r in
                ventas.join(F.broadcast(rangos), cond).groupBy("gama").agg(F.count("*"), F.sum("neto")).orderBy("gama").collect()]''',
'''ventas.join(tiendas, "id_tienda").explain()
ventas.join(tiendas.hint("merge"), "id_tienda").explain()''',
'''x, y = clientes.alias("x"), clientes.alias("y")
p = x.join(y, (F.col("x.ciudad") == F.col("y.ciudad")) & (F.col("x.segmento") == F.col("y.segmento"))
              & (F.col("x.id_cliente") < F.col("y.id_cliente")))
top = p.groupBy(F.col("x.ciudad").alias("ciudad")).count().orderBy(F.desc("count"), "ciudad").first()
resultado_s1 = (p.count(), top["ciudad"], top["count"])''',
'''pt = (ventas.join(tiendas, "id_tienda").groupBy("id_tienda", "nombre_tienda", "pais")
              .agg(F.round(F.sum("neto"), 2).alias("total")))
pp = pt.groupBy("pais").agg(F.round(F.avg("total"), 2).alias("promedio_pais"))
inf = pt.join(F.broadcast(pp), "pais").withColumn("indice", F.round(F.col("total") / F.col("promedio_pais"), 2))
t = inf.orderBy(F.desc("indice"), "nombre_tienda").first()
resultado_s2 = (t["nombre_tienda"], t["indice"], inf.filter("indice > 1").count())''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B07_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
