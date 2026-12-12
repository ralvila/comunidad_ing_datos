"""Prueba de mantenimiento: rellena B09_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b09.py bloque_09_funciones_sql/B09_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''c = clientes.withColumn("codigo", F.concat(F.upper(F.substring("pais", 1, 3)), F.lit("-"),
                                          F.lpad(F.col("id_cliente").cast("string"), 4, "0")))
resultado_m1 = ([r[0] for r in c.filter("id_cliente <= 3").orderBy("id_cliente").select("codigo").collect()],
                c.select(F.substring("codigo", 1, 3)).distinct().count())''',
'''resultado_m2 = (ventas.filter(F.dayofweek("ts").isin(1, 7)).count(),
                ventas.filter(F.to_date("ts") == F.last_day("ts")).count(),
                ventas.filter((F.year("ts") == 2025) & (F.month("ts") == 12)).count())''',
'''valores = spark.createDataFrame([(v,) for v in ["0.5", "1.5", "2.5", "3.5", "-0.5", "-1.5"]], "x STRING") \\
               .select(F.col("x").cast("decimal(3,1)").alias("x"))
r = valores.select(F.round("x", 0).alias("r"), F.bround("x", 0).alias("b"))
resultado_m3 = (int(r.agg(F.sum("r")).first()[0]), int(r.agg(F.sum("b")).first()[0]), r.filter(F.col("r") != F.col("b")).count())''',
'''resultado_d1 = (productos.filter(F.col("nombre").rlike(" Pro$")).count(),
                productos.select(F.regexp_extract("nombre", r"^(\\S+)", 1)).distinct().count())''',
'''resultado_d2 = (productos.filter(F.exists("etiquetas", lambda e: e.startswith("e"))).count(),
                productos.select(F.sum(F.size(F.filter("etiquetas", lambda e: e != "popular")))).first()[0],
                productos.select(F.sum(F.aggregate("etiquetas", F.lit(0), lambda acc, e: acc + F.length(e)))).first()[0])''',
'''print(spark.conf.get("spark.sql.session.timeZone"))''',
'''j = ventas.filter("id_venta <= 1000").select("id_venta", F.to_json(F.struct("id_venta", "canal", "cantidad")).alias("j"))
p = j.select(F.from_json("j", "id_venta INT, canal STRING, cantidad INT").alias("e"))
resultado_s1 = (p.filter("e.canal = 'web'").count(),
                j.select(F.sum(F.get_json_object("j", "$.cantidad").cast("int"))).first()[0],
                j.filter("id_venta = 1").first()["j"])''',
'''pc = (ventas.groupBy("id_cliente", "canal").agg(F.sum("cantidad").alias("u"))
             .groupBy("id_cliente").agg(F.map_from_entries(F.collect_list(F.struct("canal", "u"))).alias("m")))
web = F.coalesce(F.element_at("m", "web"), F.lit(0))
tienda = F.coalesce(F.element_at("m", "tienda"), F.lit(0))
top = pc.select("id_cliente", F.element_at("m", "app").alias("app")).orderBy(F.desc("app"), "id_cliente").first()
resultado_s2 = (pc.filter(web > tienda).count(), top["id_cliente"], top["app"])''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B09_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
