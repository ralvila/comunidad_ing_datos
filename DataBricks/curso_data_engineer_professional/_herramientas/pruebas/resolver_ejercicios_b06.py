"""Prueba de mantenimiento: rellena B06_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''w = Window.partitionBy("v.id_venta").orderBy(F.desc("p.desde"))
vv = (spark.table(VENTAS).alias("v")
      .join(spark.table(PRECIOS).alias("p"),
            (F.col("v.id_producto") == F.col("p.id_producto")) & (F.col("p.desde") <= F.col("v.fecha")))
      .withColumn("rn", F.row_number().over(w)).filter("rn = 1")
      .select("v.*", "p.precio", (F.col("v.cantidad") * F.col("p.precio")).alias("monto")))
vv.createOrReplaceTempView("ventas_valor")
resultado_m1 = (vv.count(), round(vv.agg(F.sum("monto")).first()[0], 2))''',
'''v, t = spark.table(VENTAS), spark.table(TIENDAS)
tres = (v.filter("id_tienda <= 3").groupBy("id_producto").agg(F.countDistinct("id_tienda").alias("n"))
        .filter("n = 3").count())
resultado_m2 = (v.join(t, "id_tienda", "left_anti").count(),
                tuple(sorted(r.ciudad for r in t.join(v, "id_tienda", "left_anti").collect())), tres)''',
'''tot = spark.table("ventas_valor").filter("id_tienda <= 3").groupBy("id_tienda", "id_producto") \\
           .agg(F.sum("monto").alias("total"))
w = Window.partitionBy("id_tienda").orderBy(F.desc("total"), "id_producto")
top = tot.withColumn("rn", F.row_number().over(w)).filter("rn = 1").orderBy("id_tienda")
resultado_m3 = tuple((r.id_tienda, r.id_producto, round(r.total, 2)) for r in top.collect())''',
'''d = spark.table("ventas_valor").filter("id_tienda <= 3").groupBy("id_tienda", "fecha") \\
         .agg(F.sum("monto").alias("ventas"))
w = Window.partitionBy("id_tienda").orderBy("fecha")
d = d.withColumn("aumento", F.col("ventas") - F.lag("ventas").over(w))
w2 = Window.partitionBy("id_tienda").orderBy(F.desc("aumento"), "fecha")
m = d.filter("aumento IS NOT NULL").withColumn("rn", F.row_number().over(w2)).filter("rn = 1").orderBy("id_tienda")
resultado_d1 = tuple((r.id_tienda, str(r.fecha), round(r.aumento, 2)) for r in m.collect())''',
'''r = spark.sql(f"""SELECT grouping_id(t.region, t.ciudad) AS g, t.region, t.ciudad, ROUND(SUM(v.monto), 2) AS ventas
    FROM ventas_valor v JOIN {TIENDAS} t USING (id_tienda) GROUP BY ROLLUP(t.region, t.ciudad)
    ORDER BY g, t.region, t.ciudad""")
resultado_d2 = tuple((x.g, x.region, x.ciudad, x.ventas) for x in r.collect())''',
'''d = spark.table("ventas_valor").groupBy("fecha").agg(F.sum("monto").alias("ventas"))
w = Window.orderBy("fecha")
d = d.withColumn("sube", F.coalesce(F.col("ventas") > F.lag("ventas").over(w), F.lit(False)))
d = d.withColumn("racha", F.sum(F.when(F.col("sube"), 0).otherwise(1)).over(w))
r = (d.filter("sube").groupBy("racha").agg(F.count("*").alias("dias"), F.min("fecha").alias("inicio"))
     .orderBy(F.desc("dias"), "inicio").first())
resultado_s1 = (r.dias, str(r.inicio))''',
'''base = spark.sql(f"""SELECT coalesce(t.region, 'TOTAL') AS region, p.categoria, SUM(v.monto) AS ventas
    FROM ventas_valor v JOIN {TIENDAS} t USING (id_tienda) JOIN {PRODUCTOS} p USING (id_producto)
    GROUP BY GROUPING SETS ((t.region, p.categoria), (p.categoria))""")
piv = base.groupBy("region").pivot("categoria", ["tecnología", "hogar", "ropa"]).sum("ventas")
filas = sorted(piv.collect(), key=lambda r: (r.region == "TOTAL", r.region))
resultado_s2 = tuple((r.region, round(r["tecnología"], 2), round(r.hogar, 2), round(r.ropa, 2)) for r in filas)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
