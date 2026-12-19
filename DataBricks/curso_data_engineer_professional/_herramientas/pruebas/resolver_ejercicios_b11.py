"""Prueba de mantenimiento: rellena B11_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegar_lote(1)
ejecutar_pipeline()
resultado_m1 = tuple(spark.table(T[n]).count() for n in ("pedidos_bronce", "pedidos_plata", "pedidos_cuarentena"))''',
'''resultado_m2 = tuple((r.name, r.failed) for r in calidad().orderBy("name").collect())''',
'''resultado_m3 = tuple((r.moneda, r.pedidos, r.ventas)
                     for r in spark.table(T["ventas_moneda"]).orderBy("moneda").collect())''',
'''llegar_lote(2, con_id_nulo=True)
try:
    ejecutar_pipeline()
    fallo = False
except RuntimeError:
    fallo = True
resultado_d1 = (fallo, spark.table(T["pedidos_plata"]).count())''',
'''CONFIGURACION["curso.modo_id"] = "drop"
ejecutar_pipeline()
c = spark.table(T["pedidos_cuarentena"])
resultado_d2 = (spark.table(T["pedidos_plata"]).count(), c.count(), c.filter("id_pedido IS NULL").count())''',
'''ev = event_log()
fallidas = (ev.filter("event_type = 'update_progress'")
            .filter(F.get_json_object("details", "$.update_progress.state") == "FAILED").count())
fp = (ev.filter("event_type = 'flow_progress'").filter(F.col("dataset") == f"{PREFIJO}_pedidos_plata")
      .filter(F.get_json_object("details", "$.flow_progress.status") == "COMPLETED"))
desc = fp.agg(F.sum(F.get_json_object("details", "$.flow_progress.data_quality.dropped_records").cast("int"))).first()[0]
resultado_s1 = (fallidas, fp.count(), desc)''',
'''t = (calidad().withColumn("tasa", F.round(F.col("failed") / (F.col("passed") + F.col("failed")) * 100, 1))
     .orderBy(F.desc("tasa"), "name").first())
resultado_s2 = (t.name, t.tasa)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
