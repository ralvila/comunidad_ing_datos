"""Prueba de mantenimiento: rellena B02_ejercicios con soluciones de referencia para validar las
comprobaciones automáticas. NO compartir con estudiantes: contiene las soluciones.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b02.py bloque_02_arquitectura_spark/B02_ejercicios.ipynb
    cp /tmp/B02_ejercicios_resuelto.ipynb bloque_02_arquitectura_spark/_tmp.ipynb
    python _herramientas/probar_notebook.py bloque_02_arquitectura_spark/_tmp.ipynb && rm bloque_02_arquitectura_spark/_tmp.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''resultado_m1 = {"select": "N", "filter": "N", "groupBy_agg": "W", "union": "N", "orderBy": "W",
                "distinct": "W", "withColumn": "N", "repartition": "W", "coalesce": "N", "join_sortmerge": "W"}
print(plan_fisico(ventas.groupBy("canal").count()))''',
'''import math
tareas = ventas.repartition(40).select(F.spark_partition_id().alias("p")).distinct().count()
resultado_m2 = (tareas, 4 * 4, math.ceil(tareas / 16))''',
'''resultado_m3 = {"construye_dag": "D", "ejecuta_tareas": "E", "asigna_recursos": "CM", "guarda_cache": "E",
                "crea_sparksession": "D", "lanza_executors": "CM", "divide_en_stages": "D", "escribe_shuffle": "E"}''',
'''consulta = (ventas.filter(F.col("cantidad") > 2).withColumn("canal_mayus", F.upper("canal"))
            .groupBy("metodo_pago").agg(F.sum("cantidad").alias("unidades")).orderBy(F.desc("unidades")))
print(plan_fisico(consulta))
resultado_d1 = (2, 3, consulta.first()["metodo_pago"])''',
'''b = (ventas.groupBy(F.pmod(F.hash("id_cliente"), 8).alias("p")).count()
     .orderBy(F.desc("count"), "p").first())
resultado_d2 = (b["p"], b["count"], round(b["count"] / (ventas.count() / 8), 2))''',
'''(ventas.join(productos.select("id_producto", "categoria"), "id_producto")
       .groupBy("categoria").count().orderBy("categoria").show())''',
'''buena = (ventas.filter(F.col("canal") == "web")
         .join(F.broadcast(productos.select("id_producto", "categoria")), "id_producto")
         .groupBy("categoria")
         .agg(F.sum(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))).alias("total"))
         .orderBy(F.desc("total")))
print(plan_fisico(buena))
resultado_s1 = [(r["categoria"], int(round(r["total"]))) for r in buena.collect()]''',
'''c = {r["t"]: r["count"] for r in ventas.groupBy(F.pmod(F.hash("id_cliente"), 16).alias("t")).count().collect()}
slots = [0.0] * 4
for t in range(16):
    i = min(range(4), key=lambda k: (slots[k], k))
    slots[i] += c.get(t, 0) / 1000
resultado_s2 = (round(max(slots), 1), round(ventas.count() / 1000 / 4, 1))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B02_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
