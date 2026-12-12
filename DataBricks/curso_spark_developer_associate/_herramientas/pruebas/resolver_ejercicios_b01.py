"""Prueba de mantenimiento: rellena B01_ejercicios con soluciones de referencia para validar las
comprobaciones automáticas. NO compartir con estudiantes: contiene las soluciones.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b01.py bloque_01_fundamentos_big_data_spark/B01_ejercicios.ipynb
    cp /tmp/B01_ejercicios_resuelto.ipynb bloque_01_fundamentos_big_data_spark/_tmp.ipynb
    python _herramientas/probar_notebook.py bloque_01_fundamentos_big_data_spark/_tmp.ipynb && rm bloque_01_fundamentos_big_data_spark/_tmp.ipynb
"""
import sys, nbformat, os
sys.path.insert(0, "_herramientas")
SOL = [
'''resultado_m1 = [tuple(r) for r in ventas.groupBy("canal").count().orderBy(F.desc("count")).collect()]''',
'''import math
df = spark.range(1000).repartition(7)
n = df.select(F.spark_partition_id().alias("p")).distinct().count()
resultado_m2 = (n, math.ceil(n/3))''',
'''resultado_m3 = {"select": "T", "count": "A", "filter": "T", "show": "A", "groupBy": "T",
             "collect": "A", "withColumn": "T", "take": "A", "orderBy": "T", "toPandas": "A"}''',
'''l = spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")
p = l.select(F.explode(F.split(F.lower("value"), r"[^a-záéíóúñü]+")).alias("w"))
top = [tuple(r) for r in p.filter(F.length("w")>=5).filter(F.col("w")!="spark").groupBy("w").count().orderBy(F.desc("count"),"w").limit(5).collect()]
resultado_d1 = (top, p.filter(F.length("w")>0).distinct().count())''',
'''resultado_d2 = [tuple(r) for r in clientes.filter(F.col("email").isNull() | F.col("edad").isNull()).groupBy("pais").count().orderBy(F.desc("count"),"pais").collect()]''',
'''prod = spark.read.json(f"{RUTA_DATOS}/json/productos.json").select("id_producto","categoria")
r = ventas.join(prod,"id_producto").groupBy("categoria").agg(F.sum(F.col("cantidad")*F.col("precio_unitario")*(1-F.col("descuento"))).alias("t"))
r.explain()''',
'''top = ventas.groupBy("id_cliente").count().orderBy(F.desc("count")).first()
resultado_s1 = (top["id_cliente"], round(100*top["count"]/ventas.count(), 1))''',
'''t = ventas.join(clientes.select("id_cliente","pais"),"id_cliente").withColumn("total",F.col("cantidad")*F.col("precio_unitario")*(1-F.col("descuento"))).withColumn("mes",F.date_format("fecha_hora","yyyy-MM"))
g = t.groupBy("pais","mes").agg(F.sum("total").alias("t"))
top3 = [(r["pais"], r["mes"]) for r in g.orderBy(F.desc("t")).limit(3).collect()]
assert abs(g.agg(F.sum("t")).first()[0] - t.agg(F.sum("total")).first()[0]) < 0.05
resultado_s2 = (top3, g.count())''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]; i += 1
assert i == len(SOL), i
import tempfile
salida = os.path.join(tempfile.gettempdir(), "B01_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
