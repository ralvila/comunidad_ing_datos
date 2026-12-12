"""Prueba de mantenimiento: rellena B15_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b15.py bloque_15_optimizacion/B15_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''ruta = f"{RUTA_SALIDA}/por_pago"
ventas.repartition("metodo_pago").write.mode("overwrite").partitionBy("metodo_pago").parquet(ruta)
carpetas = len([p for p in Path(ruta).iterdir() if p.name.startswith("metodo_pago=")])
ef = spark.read.parquet(ruta).filter(F.col("metodo_pago") == "efectivo")
resultado_m1 = (carpetas, ef.count(), ef.select("_metadata.file_path").distinct().count())''',
'''ventas.repartition(40).write.mode("overwrite").parquet(f"{RUTA_SALIDA}/a")
ventas.repartition(40).coalesce(4).write.mode("overwrite").parquet(f"{RUTA_SALIDA}/b")
ventas.coalesce(1).write.mode("overwrite").option("maxRecordsPerFile", 3000).parquet(f"{RUTA_SALIDA}/c")
resultado_m2 = tuple(len(archivos_de_datos(f"{RUTA_SALIDA}/{x}", ".parquet")) for x in "abc")''',
'''k = ventas.groupBy("id_tienda").count().orderBy(F.desc("count")).first()
resultado_m3 = (k["id_tienda"], k["count"], round(100 * k["count"] / ventas.count(), 1))''',
'''con_sal = ventas.withColumn("sal", F.col("id_venta") % 8)
f1 = con_sal.groupBy("id_tienda", "sal").agg(F.sum("cantidad").alias("u"))
f2 = f1.groupBy("id_tienda").agg(F.sum("u").alias("u"))
d = ventas.groupBy("id_tienda").agg(F.sum("cantidad").alias("u"))
resultado_d1 = (f2.count(), f2.exceptAll(d).count() == 0 and d.exceptAll(f2).count() == 0,
                con_sal.groupBy("id_tienda", "sal").count().agg(F.max("count")).first()[0])''',
'''bruto = F.sum(F.col("cantidad") * F.col("precio_unitario")).alias("bruto")
ingenuo = (ventas.repartition(50).join(productos.select("id_producto", "categoria").hint("merge"), "id_producto")
                 .groupBy("categoria").agg(bruto))
mejorado = ventas.join(F.broadcast(productos.select("id_producto", "categoria")), "id_producto").groupBy("categoria").agg(bruto)
resultado_d2 = (plan_texto(ingenuo).count("hashpartitioning("), plan_texto(mejorado).count("hashpartitioning("))''',
'''print("D3 se responde en la Spark UI")''',
'''mayor = lambda df: df.groupBy("id_tienda").count().agg(F.max("count")).first()[0]
resultado_s1 = (ventas.join(tiendas, "id_tienda").count(), ventas.join(tiendas, "id_tienda", "left").count(),
                mayor(ventas), mayor(ventas.filter(F.col("id_tienda").isNotNull())))''',
'''resultado_s2 = (200 * 730, 730)''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B15_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
