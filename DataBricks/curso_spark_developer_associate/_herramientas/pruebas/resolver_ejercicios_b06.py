"""Prueba de mantenimiento: rellena B06_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b06.py bloque_06_transformaciones_avanzadas/B06_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''resultado_m1 = [(r[0], r[1], round(r[2], 2))
                for r in ventas.groupBy("canal").agg(F.count("*"), F.sum("neto")).orderBy("canal").collect()]''',
'''cond = F.col("descuento") > 0
resultado_m2 = [(r[0], r[1], round(100 * r[2], 1)) for r in
                ventas.groupBy("metodo_pago").agg(F.count(F.when(cond, 1)), F.avg(F.when(cond, 1).otherwise(0)))
                .orderBy("metodo_pago").collect()]''',
'''a = spark.createDataFrame([(1, "Ana", 30), (2, "Luis", 25)], "id INT, nombre STRING, edad INT")
b = spark.createDataFrame([("Eva", 3), ("Luis", 2)], "nombre STRING, id INT")
u = a.unionByName(b, allowMissingColumns=True)
resultado_m3 = (u.count(), u.filter(F.col("edad").isNull()).count(), u.distinct().count(),
                u.select("id", "nombre").distinct().count())''',
'''tabla = ventas.groupBy("canal").pivot("metodo_pago").agg(F.sum("cantidad"))
fila = tabla.filter("canal = 'web'").first()
resultado_d1 = (len(tabla.columns), fila["efectivo"], fila["tarjeta_credito"])''',
'''r = clientes.rollup("pais", "segmento").agg(F.count("*").alias("n"), F.grouping("segmento").alias("gs"),
                                             F.grouping("pais").alias("gp"))
resultado_d2 = (r.count(), r.filter("gs = 1 AND gp = 0").count(), r.filter("gp = 1").first()["n"],
                clientes.cube("pais", "segmento").count().count())''',
'''x = clientes.select("nombre", "apellido"); y = clientes.select("apellido", "nombre")
print(x.union(y).filter("nombre = 'Moreno'").count(), x.unionByName(y).filter("nombre = 'Moreno'").count())''',
'''v = (ventas.join(productos.select("id_producto", "categoria"), "id_producto")
     .withColumn("anio", F.year(F.to_timestamp("fecha_hora"))).filter("categoria = 'Libros'"))
c24 = v.filter("anio = 2024").select("id_cliente"); c25 = v.filter("anio = 2025").select("id_cliente")
resultado_s1 = (c24.subtract(c25).count(), c24.intersect(c25).count(), c24.exceptAll(c25).count())''',
'''def con_categoria(df):
    return df.join(productos.select("id_producto", "categoria"), "id_producto")

def estrella(df):
    return (df.groupBy("categoria", "id_producto").agg(F.sum("neto").alias("total"))
              .groupBy("categoria").agg(F.max_by("id_producto", "total").alias("id_producto"),
                                        F.max("total").alias("total")))

resultado_s2 = [(r[0], r[1], round(r[2], 2))
                for r in ventas.transform(con_categoria).transform(estrella).orderBy("categoria").collect()]''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B06_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
