"""Prueba de mantenimiento: rellena B06_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegan_archivos("pedidos_2025-01-0[1-3].json")
def cargar_bronce():
    q = (spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).option("maxFilesPerTrigger", 1).load(ENTRADA)
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/bronce")
         .trigger(availableNow=True).toTable(TB))
    q.awaitTermination()
    return q
q = cargar_bronce()
resultado_m1 = (len(filas_por_lote(q)), spark.table(TB).count())''',
'''llegan_archivos("pedidos_2025-01-0[4-6].json")
q = cargar_bronce()
resultado_m2 = (sum(filas_por_lote(q)), spark.table(TB).count())''',
'''df = spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).load(ENTRADA)
resultado_m3 = (df.isStreaming, q.isActive, len(spark.streams.active))''',
'''def cargar_plata():
    q = (spark.readStream.table(TB)
         .filter("estado = 'completado' AND id_cliente IS NOT NULL")
         .select("id_pedido", "fecha_hora", "id_cliente", F.lower("canal").alias("canal"), "metodo_pago",
                 F.round(F.aggregate("items", F.lit(0.0), lambda a, x: a + x["cantidad"] * x["precio_unitario"]), 2).alias("total"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/plata").trigger(availableNow=True).toTable(TS))
    q.awaitTermination()
cargar_plata()
resultado_d1 = (spark.table(TS).count(), tuple(sorted(r.canal for r in spark.table(TS).select("canal").distinct().collect())))''',
'''q = (spark.readStream.table(TS).groupBy("metodo_pago").agg(F.count("*").alias("pedidos"))
     .writeStream.outputMode("complete").option("checkpointLocation", f"{CHECKPOINTS}/por_metodo")
     .trigger(availableNow=True).toTable(TA))
q.awaitTermination()
resultado_d2 = tuple((r.metodo_pago, r.pedidos) for r in spark.table(TA).orderBy("metodo_pago").collect())''',
'''llegan_archivos("pedidos_2025-01-0[7-9].json"); llegan_archivos("pedidos_2025-01-1*.json")
cargar_bronce()
spark.sql(f"CREATE TABLE IF NOT EXISTS {TU} (id_pedido BIGINT, estado STRING)")
def upsert(lote_df, id_lote):
    lote_df.dropDuplicates(["id_pedido"]).createOrReplaceTempView("lote")
    lote_df.sparkSession.sql(f"""MERGE INTO {TU} t USING lote s ON t.id_pedido = s.id_pedido
        WHEN MATCHED THEN UPDATE SET t.estado = s.estado
        WHEN NOT MATCHED THEN INSERT (id_pedido, estado) VALUES (s.id_pedido, s.estado)""")
q = (spark.readStream.table(TB).select("id_pedido", "estado").writeStream.foreachBatch(upsert)
     .option("checkpointLocation", f"{CHECKPOINTS}/unicos").trigger(availableNow=True).start())
q.awaitTermination()
resultado_s1 = (spark.table(TB).count(), spark.table(TU).count())''',
'''cargar_plata()
clientes = (spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
            .dropDuplicates(["id_cliente"]))
q = (spark.readStream.table(TS).join(clientes.select("id_cliente", "segmento"), "id_cliente")
     .groupBy("segmento").agg(F.count("*").alias("pedidos"))
     .writeStream.outputMode("complete").option("checkpointLocation", f"{CHECKPOINTS}/segmento")
     .trigger(availableNow=True).toTable(TJ))
q.awaitTermination()
resultado_s2 = tuple((r.segmento, r.pedidos) for r in spark.table(TJ).orderBy("segmento").collect())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
