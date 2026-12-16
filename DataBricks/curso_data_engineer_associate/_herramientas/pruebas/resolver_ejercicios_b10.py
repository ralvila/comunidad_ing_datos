"""Prueba de mantenimiento: rellena B10_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''r = spark.table(CB).agg(F.count("*").alias("f"), F.countDistinct("id_cliente").alias("c"),
    F.count_if(F.col("email").isNull() | (F.trim("email") == "")).alias("e"),
    F.count_if(F.col("fecha_registro").like("__/__/____")).alias("d")).first()
resultado_m1 = (r.f, r.c, r.e, r.d)''',
'''iso = F.to_date(F.try_to_timestamp("fecha_registro", F.lit("yyyy-MM-dd")))
dmy = F.to_date(F.try_to_timestamp("fecha_registro", F.lit("dd/MM/yyyy")))
clientes = spark.table(CB).select(F.col("id_cliente").try_cast("bigint").alias("id_cliente"), "nombre",
    F.nullif(F.lower(F.trim("email")), F.lit("")).alias("email"), F.col("edad").try_cast("int").alias("edad"),
    "ciudad", "segmento", F.coalesce(iso, dmy).alias("fecha_registro"))
r = clientes.agg(F.count_if(F.col("fecha_registro").isNull()).alias("n"), F.min("fecha_registro").alias("mi"),
                 F.max("fecha_registro").alias("ma")).first()
resultado_m2 = (r.n, str(r.mi), str(r.ma))''',
'''clientes_unicos = clientes.dropDuplicates(["id_cliente"])
r = clientes_unicos.agg(F.count("*").alias("f"), F.count_if(F.col("segmento") == "oro").alias("o"),
                        F.round(F.avg("edad"), 1).alias("e")).first()
resultado_m3 = (r.f, r.o, r.e)''',
'''w = Window.partitionBy("id_pedido").orderBy(F.desc("_archivo"))
pedidos = (spark.table(PB).withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
           .withColumn("canal", F.lower("canal")))
h = pedidos.join(clientes_unicos.select("id_cliente"), "id_cliente", "left_anti")
resultado_d1 = (pedidos.count(), h.filter("id_cliente IS NULL").count(), h.filter("id_cliente IS NOT NULL").count())''',
'''cdc = (spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes_cdc/clientes_cdc_001.csv")
       .filter("operacion = 'INSERT'")
       .select(F.col("id_cliente").cast("bigint").alias("id_cliente"), "nombre", "email", "ciudad"))
todos = clientes_unicos.select("id_cliente", "nombre", "email", "ciudad", "segmento").unionByName(cdc, allowMissingColumns=True)
resultado_d2 = (todos.count(), todos.filter("segmento IS NULL").count(), todos.agg(F.max("id_cliente")).first()[0])''',
'''ok = clientes_unicos.select("id_cliente", F.lit(True).alias("ok"))
ev = (pedidos.join(ok, "id_cliente", "left")
      .withColumn("motivo", F.concat_ws(", ", F.when(F.col("ok").isNull(), F.lit("cliente inexistente")),
                                        F.when(~F.forall("items", lambda x: x["cantidad"] > 0), F.lit("cantidad inválida"))))
      .drop("ok"))
ev.filter("motivo = ''").drop("motivo").write.mode("overwrite").saveAsTable(tabla("b10e_pedidos_plata"))
ev.filter("motivo <> ''").write.mode("overwrite").saveAsTable(tabla("b10e_pedidos_cuarentena"))
q = spark.table(tabla("b10e_pedidos_cuarentena"))
resultado_s1 = (spark.table(tabla("b10e_pedidos_plata")).count(), q.count(),
                tuple((r.motivo, r["count"]) for r in q.groupBy("motivo").count().orderBy("motivo").collect()))''',
'''dias = spark.sql("SELECT explode(sequence(DATE'2025-01-01', DATE'2025-01-14')) AS dia")
reales = (pedidos.filter("canal = 'tienda'").groupBy("id_tienda", F.to_date("fecha_hora").alias("dia"))
          .agg(F.count("*").alias("pedidos")))
cal = (dias.crossJoin(spark.table(TT).select("id_tienda")).join(reales, ["id_tienda", "dia"], "left")
       .withColumn("pedidos", F.coalesce("pedidos", F.lit(0))))
resultado_s2 = (cal.count(), cal.filter("pedidos = 0").count(), cal.agg(F.max("pedidos")).first()[0])''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
