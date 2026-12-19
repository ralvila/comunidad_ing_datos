"""Prueba de mantenimiento: rellena B10_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegar_lote(1)
ejecutar_pipeline()
s2 = spark.table(T["clientes_scd2"])
resultado_m1 = (spark.table(T["clientes_scd1"]).count(), s2.count(), s2.filter("__END_AT IS NULL").count())''',
'''llegar_lote(2)
ejecutar_pipeline()
s1 = spark.table(T["clientes_scd1"])
resultado_m2 = (s1.filter("id_cliente = 2").first().ciudad,
                spark.table(T["clientes_scd2"]).filter("id_cliente = 2").count(),
                s1.filter("id_cliente = 4").count() > 0)''',
'''llegar_lote(3)
ejecutar_pipeline()
resultado_m3 = tuple((r.id_cliente, r.ciudad) for r in spark.table(T["clientes_scd1"]).orderBy("id_cliente").collect())''',
'''f = spark.table(T["clientes_scd2"]).filter("__START_AT <= 9 AND (__END_AT IS NULL OR 9 < __END_AT)")
resultado_d1 = tuple((r.id_cliente, r.ciudad) for r in f.orderBy("id_cliente").collect())''',
'''p = spark.table(T["productos_scd2"])
a, b = p.alias("a"), p.alias("b")
vuelven = (a.filter("__END_AT IS NOT NULL")
           .join(b, (F.col("a.id_producto") == F.col("b.id_producto")) & (F.col("b.__START_AT") > F.col("a.__END_AT")))
           .join(p.alias("c"), (F.col("a.id_producto") == F.col("c.id_producto"))
                 & (F.col("c.__START_AT") == F.col("a.__END_AT")), "left_anti")
           .select("a.id_producto").distinct().count())
resultado_d2 = (p.count(), p.filter("__END_AT IS NULL").count(), vuelven)''',
'''maximo = spark.table(T["clientes_cdc_bronce"]).agg(F.max("secuencia")).first()[0]
h = (spark.table(T["clientes_scd2"]).filter("id_cliente = 2")
     .withColumn("d", F.coalesce("__END_AT", F.lit(maximo)) - F.col("__START_AT")).orderBy("__START_AT"))
resultado_s1 = tuple((r.ciudad, r.d) for r in h.collect())''',
'''u = (spark.table(T["clientes_cdc_bronce"]).groupBy("id_cliente")
     .agg(F.max_by(F.struct("*"), "secuencia").alias("u")).select("u.*")
     .filter("operacion <> 'DELETE'").select("id_cliente", "nombre", "ciudad", "secuencia"))
s1 = spark.table(T["clientes_scd1"]).select("id_cliente", "nombre", "ciudad", "secuencia")
resultado_s2 = (u.exceptAll(s1).count() == 0 and s1.exceptAll(u).count() == 0, s1.count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
