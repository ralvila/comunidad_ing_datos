"""Prueba de mantenimiento: rellena B11_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''df = spark.sql(f"""SELECT canal, count(*) AS p, round(sum(total), 2) AS v FROM {TPE}
                   WHERE estado = 'completado' GROUP BY ALL ORDER BY canal""")
resultado_m1 = tuple((r.canal, r.p, float(r.v)) for r in df.collect())''',
'''df = spark.sql(f"""SELECT metodo_pago, count(*) AS p, count(*) FILTER (WHERE estado = 'cancelado') AS c
                   FROM {TPE} GROUP BY ALL ORDER BY metodo_pago""")
resultado_m2 = tuple((r.metodo_pago, r.p, r.c) for r in df.collect())''',
'''df = (spark.table(TPE).filter("estado = 'completado'").groupBy("fecha")
      .pivot("canal", ["app", "tienda", "web"]).count())
resultado_m3 = (df.count(), len(df.columns), df.agg(F.max("tienda")).first()[0])''',
'''df = spark.sql(f"""SELECT canal, estado, grouping(canal) AS gc, grouping(estado) AS ge, count(*) AS n
                   FROM {TPE} GROUP BY ROLLUP(canal, estado)""")
resultado_d1 = (df.count(), df.filter("ge = 1 AND gc = 0").count(), df.filter("gc = 1").first()["n"])''',
'''u = (spark.table(TIT).join(spark.table(TPR), "id_producto").groupBy("categoria", "id_producto")
     .agg(F.sum("cantidad").alias("unidades")))
w = Window.partitionBy("categoria").orderBy(F.desc("unidades"), "id_producto")
df = u.withColumn("rn", F.row_number().over(w)).filter("rn = 1").orderBy("categoria")
resultado_d2 = tuple((r.categoria, r.id_producto, r.unidades) for r in df.collect())''',
'''d = spark.table(TPE).filter("estado = 'completado'").groupBy("fecha").agg(F.sum("total").alias("ventas"))
w = Window.orderBy("fecha")
d = d.withColumn("sube", F.col("ventas") - F.lag("ventas").over(w)).withColumn("acum", F.sum("ventas").over(w))
top = d.orderBy(F.desc("sube")).first()
resultado_s1 = (str(top.fecha), round(top.sube, 2), round(d.filter("fecha = '2025-01-07'").first().acum, 2))''',
'''agg = (spark.table(TPE).filter("estado = 'completado' AND id_cliente IS NOT NULL").groupBy("id_cliente")
       .agg(F.count("*").alias("pedidos"), F.round(F.sum("total"), 2).alias("ventas"),
            F.min("fecha").alias("primera_compra"), F.max("fecha").alias("ultima_compra")))
g = (agg.join(spark.table(TCL).select("id_cliente", "segmento"), "id_cliente")
     .withColumn("puesto_en_segmento", F.dense_rank().over(Window.partitionBy("segmento").orderBy(F.desc("ventas")))))
g.write.mode("overwrite").saveAsTable(TG)
t = spark.table(TG)
resultado_s2 = (t.count(), t.orderBy(F.desc("ventas")).first().id_cliente, t.filter("pedidos >= 5").count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
