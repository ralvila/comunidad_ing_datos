"""Prueba de mantenimiento: rellena B18_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''p = particiones(spark.table(T["ventas_sesgo"]).repartition(8, "id_cliente"))
resultado_m1 = (max(p), round(max(p) / (sum(p) / len(p)), 1))''',
'''v = spark.table(T["ventas"])
a = v.filter("year(fecha) = 2026 AND month(fecha) = 3")
b = v.filter("fecha >= '2026-03-01' AND fecha < '2026-04-01'")
for df in (a, b):
    print([l.strip()[:120] for l in plan(df).splitlines() if "PushedFilters" in l])
resultado_m2 = (b.count(), a.exceptAll(b).count() == 0 and b.exceptAll(a).count() == 0)''',
'''c = F.broadcast(spark.table(T["clientes"]).filter("vip"))
df = spark.table(T["ventas"]).join(c, "id_cliente").groupBy("ciudad").agg(F.round(F.sum("monto"), 2).alias("t"))
print(estrategia_join(df))
resultado_m3 = tuple((r.ciudad, r.t) for r in df.orderBy("ciudad").collect())''',
'''s = spark.table(T["ventas_sesgo"])
cal = s.filter("id_cliente = 0").agg(F.count("*").alias("n"), F.round(F.sum("monto"), 2).alias("total")).first()
resto = s.filter("id_cliente <> 0").groupBy("id_cliente").agg(F.round(F.sum("monto"), 2).alias("total"))
unido = resto.unionByName(spark.createDataFrame([(0, cal.total)], "id_cliente long, total double"))
directo = s.groupBy("id_cliente").agg(F.round(F.sum("monto"), 2).alias("total"))
resultado_d1 = (cal.n, cal.total, unido.exceptAll(directo).count() == 0 and directo.exceptAll(unido).count() == 0)''',
'''s = spark.table(T["ventas_sesgo"]).withColumn("sal", F.col("id_venta") % 8)
p1 = s.groupBy("id_cliente", "sal").agg(F.sum("monto").alias("parcial"))
p2 = p1.groupBy("id_cliente").agg(F.round(F.sum("parcial"), 2).alias("total"))
d = spark.table(T["ventas_sesgo"]).groupBy("id_cliente").agg(F.round(F.sum("monto"), 2).alias("total"))
resultado_d2 = (p1.count(), p2.exceptAll(d).count() == 0 and d.exceptAll(p2).count() == 0)''',
'''def claves_calientes(df, columna, umbral):
    n = df.count()
    r = df.groupBy(columna).count().filter(F.col("count") / n > umbral).orderBy(columna).collect()
    return tuple((x[columna], round(x["count"] / n, 3)) for x in r)
resultado_s1 = (claves_calientes(spark.table(T["ventas_sesgo"]), "id_cliente", 0.05),
                claves_calientes(spark.table(T["ventas"]), "id_cliente", 0.05))''',
'''v = spark.table(T["ventas_sesgo"]).withColumn("sal", F.col("id_venta") % 8)
c = spark.table(T["clientes"]).withColumn("sal", F.explode(F.sequence(F.lit(0), F.lit(7))))
con_sal = v.join(c, ["id_cliente", "sal"]).groupBy("ciudad").agg(F.round(F.sum("monto"), 2).alias("t"))
normal = (spark.table(T["ventas_sesgo"]).join(spark.table(T["clientes"]), "id_cliente")
          .groupBy("ciudad").agg(F.round(F.sum("monto"), 2).alias("t")))
resultado_s2 = (c.count(), con_sal.exceptAll(normal).count() == 0 and normal.exceptAll(con_sal).count() == 0,
                normal.orderBy(F.desc("t")).first().ciudad)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
