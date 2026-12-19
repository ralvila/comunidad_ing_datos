"""Prueba de mantenimiento: rellena B02_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).writeStream.option("checkpointLocation", f"{RUTA_CHK}/visitas")
     .trigger(availableNow=True).toTable(VISITAS))
q.awaitTermination()
resultado_m1 = (sum(1 for p in q.recentProgress if p["numInputRows"] > 0), spark.table(VISITAS).count())''',
'''q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).groupBy("pagina").agg(F.count("*").alias("visitas"))
     .writeStream.outputMode("complete").option("checkpointLocation", f"{RUTA_CHK}/por_pagina")
     .trigger(availableNow=True).toTable(POR_PAGINA))
q.awaitTermination()
resultado_m2 = tuple((r["pagina"], r["visitas"]) for r in spark.table(POR_PAGINA).orderBy("pagina").collect())''',
'''q = (stream_de(RUTA_VISITAS, ESQ_VISITAS).withWatermark("ts_visita", "10 minutes")
     .groupBy(F.window("ts_visita", "10 minutes").alias("w")).agg(F.count("*").alias("visitas"))
     .select(F.date_format("w.start", "HH:mm").alias("inicio"), "visitas")
     .writeStream.outputMode("append").option("checkpointLocation", f"{RUTA_CHK}/ventanas")
     .trigger(availableNow=True).toTable(VENTANAS))
q.awaitTermination()
resultado_m3 = tuple((r["inicio"], r["visitas"]) for r in spark.table(VENTANAS).orderBy("inicio").collect())''',
'''spark.sql(f"CREATE TABLE {GASTO} (id_cliente INT, gasto DOUBLE)")


def upsert(df, _):
    df.createOrReplaceTempView("cambios")
    df.sparkSession.sql(f"""MERGE INTO {GASTO} t USING cambios c ON t.id_cliente = c.id_cliente
        WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")


def correr():
    q = (stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).groupBy("id_cliente").agg(F.round(F.sum("monto"), 2).alias("gasto"))
         .writeStream.outputMode("update").foreachBatch(upsert).option("checkpointLocation", f"{RUTA_CHK}/gasto")
         .trigger(availableNow=True).start())
    q.awaitTermination()


correr()
llegar_lote(3)
correr()
g = spark.table(GASTO)
resultado_d1 = (g.count(), round(g.agg(F.sum("gasto")).first()[0], 2))''',
'''def correr():
    q = (stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).join(spark.read.table(CLIENTES), "id_cliente")
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/enriq").trigger(availableNow=True).toTable(ENRIQ))
    q.awaitTermination()


correr()
spark.createDataFrame([(9, "Cliente 9", "estándar"), (10, "Cliente 10", "oro"), (11, "Cliente 11", "oro")],
                      "id_cliente INT, nombre STRING, nivel STRING").write.mode("append").saveAsTable(CLIENTES)
llegar_lote(4)
correr()
e = spark.table(ENRIQ)
resultado_d2 = (e.count(), spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS).count(), e.filter("id_cliente >= 9").count())''',
'''v = stream_de(RUTA_VISITAS, ESQ_VISITAS).withWatermark("ts_visita", "30 minutes").alias("v")
p = stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).withWatermark("ts_pedido", "30 minutes").alias("p")
q = (v.join(p, F.expr("v.id_cliente = p.id_cliente AND p.ts_pedido BETWEEN v.ts_visita AND v.ts_visita + INTERVAL 10 MINUTES"))
     .select("v.id_visita", "p.id_pedido")
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/conv").trigger(availableNow=True).toTable(CONV))
q.awaitTermination()
c = spark.table(CONV)
resultado_s1 = (c.count(), c.select("id_pedido").distinct().count())''',
'''def repartir(df, id_lote):
    (df.filter("monto >= 150").write.mode("append").option("txnAppId", "b02e_grandes")
       .option("txnVersion", id_lote).saveAsTable(GRANDES))
    (df.filter("monto < 150").write.mode("append").option("txnAppId", "b02e_pequenos")
       .option("txnVersion", id_lote).saveAsTable(PEQUENOS))


q = (stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).writeStream.foreachBatch(repartir)
     .option("checkpointLocation", f"{RUTA_CHK}/repartir").trigger(availableNow=True).start())
q.awaitTermination()
g, pq = spark.table(GRANDES).count(), spark.table(PEQUENOS).count()
repartir(spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS), 0)
resultado_s2 = (g, pq, spark.table(GRANDES).count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
