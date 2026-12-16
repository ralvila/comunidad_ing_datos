"""Prueba de mantenimiento: rellena B14_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegan_archivos("pedidos", "pedidos_*.json"); llegan_archivos("clientes_cdc", "*.csv")
ejecutar_pipeline()
resultado_m1 = (spark.table(T["pedidos_bronce"]).count(), spark.table(T["pedidos_plata"]).count(),
                spark.table(T["clientes_cdc_bronce"]).count())''',
'''plata = spark.table(T["pedidos_plata"])
resultado_m2 = (spark.table(T["pedidos_bronce"]).select("id_pedido").distinct().count() - plata.count(),
                plata.filter("total <= 0").count())''',
'''scd1 = spark.table(T["clientes_scd1"])
borrados = spark.table(T["clientes_cdc_bronce"]).filter("operacion = 'DELETE'").select("id_cliente").distinct()
top = spark.table(T["oro_clientes_ciudad"]).orderBy(F.desc("clientes"), "ciudad").first()
resultado_m3 = (scd1.count(), borrados.join(scd1, "id_cliente", "left_anti").count(), top.ciudad)''',
'''s2 = spark.table(T["clientes_scd2"])
resultado_d1 = (s2.count(), s2.filter("__END_AT IS NULL").count(), s2.filter("__END_AT IS NOT NULL").count(),
                s2.groupBy("id_cliente").count().filter("count > 1").count())''',
'''foto = spark.table(T["clientes_scd2"]).filter("__START_AT <= 80 AND (__END_AT > 80 OR __END_AT IS NULL)")
resultado_d2 = (foto.count(), foto.filter("id_cliente = 239").count() > 0, foto.filter("id_cliente = 327").first().email)''',
'''o = spark.table(T["oro_ventas_diarias"])
f = o.orderBy(F.desc("ventas")).first()
resultado_s1 = (str(f.fecha), f.canal, float(f.ventas),
                float(o.filter("canal = 'web'").agg(F.round(F.sum("ventas"), 2)).first()[0]))''',
'''w = Window.partitionBy("id_cliente").orderBy("secuencia")
mia = (spark.table(T["clientes_cdc_bronce"]).withColumn("__END_AT", F.lead("secuencia").over(w))
       .filter("operacion <> 'DELETE'").select("id_cliente", "email", F.col("secuencia").alias("__START_AT"), "__END_AT"))
suya = spark.table(T["clientes_scd2"]).select("id_cliente", "email", "__START_AT", "__END_AT")
resultado_s2 = (mia.count(), mia.exceptAll(suya).count() + suya.exceptAll(mia).count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
