"""Prueba de mantenimiento: rellena B17_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"CREATE TABLE {T['eventos_por_fecha']} PARTITIONED BY (canal) AS SELECT * FROM {T['eventos_pequenos']}")
d = spark.sql(f"DESCRIBE DETAIL {T['eventos_por_fecha']}").first()
t = spark.table(T["eventos_por_fecha"])
resultado_m1 = (tuple(d.partitionColumns), t.select("canal").distinct().count(), t.filter("canal = 'app'").count())''',
'''spark.sql(f"CREATE TABLE {T['eventos_lc']} CLUSTER BY (id_cliente) AS SELECT * FROM {T['eventos_pequenos']}")
spark.sql(f"ALTER TABLE {T['eventos_lc']} CLUSTER BY (fecha, canal)")
d = spark.sql(f"DESCRIBE DETAIL {T['eventos_lc']}").first()
resultado_m2 = (tuple(d.clusteringColumns), historial(T["eventos_lc"])[-1])''',
'''antes = archivos(T["eventos_pequenos"])
spark.sql(f"OPTIMIZE {T['eventos_pequenos']}")
v = spark.sql(f"DESCRIBE HISTORY {T['eventos_pequenos']}").agg(F.max("version")).first()[0]
viejo = spark.read.option("versionAsOf", v - 1).table(T["eventos_pequenos"])
nuevo = spark.table(T["eventos_pequenos"])
resultado_m3 = (archivos(T["eventos_pequenos"]) < antes,
                viejo.exceptAll(nuevo).count() == 0 and nuevo.exceptAll(viejo).count() == 0)''',
'''spark.sql(f"""CREATE TABLE {T['eventos_dv']} TBLPROPERTIES ('delta.enableDeletionVectors' = 'true')
AS SELECT * FROM {T['eventos_pequenos']}""")
spark.sql(f"DELETE FROM {T['eventos_dv']} WHERE id_cliente = 7")
m = metricas(T["eventos_dv"])
resultado_d1 = (int(m["numCopiedRows"]), int(m["numDeletionVectorsAdded"]) > 0, int(m["numDeletedRows"]))''',
'''v0 = spark.read.option("versionAsOf", 0).table(T["eventos_dv"]).count()
v1 = spark.read.option("versionAsOf", 1).table(T["eventos_dv"]).count()
spark.sql(f"RESTORE TABLE {T['eventos_dv']} TO VERSION AS OF 0")
resultado_d2 = (v0 - v1, spark.table(T["eventos_dv"]).count(), historial(T["eventos_dv"])[-1])''',
'''e = spark.table(T["eventos_pequenos"])
n = e.count()
res = []
for c in ("canal", "fecha", "id_cliente"):
    k = e.select(c).distinct().count()
    res.append((c, k, n // k, n // k >= 50_000))
resultado_s1 = tuple(res)''',
'''e = spark.table(T["eventos_pequenos"])
dia = e.groupBy("fecha").count().agg(F.avg("count")).first()[0]
mes = e.groupBy(F.date_format("fecha", "yyyy-MM")).count()
resultado_s2 = (float(dia), float(mes.agg(F.avg("count")).first()[0]), mes.count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
