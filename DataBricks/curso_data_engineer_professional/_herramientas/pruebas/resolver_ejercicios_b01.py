"""Prueba de mantenimiento: rellena B01_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''for i in range(3):
    llegar_lote(i)


def ingestar():
    q = (leer_stream(RUTA_KAFKA, "json", ESQUEMA_KAFKA, f"{RUTA_CHK}/bronce_esquema")
         .withColumn("archivo_origen", F.col("_metadata.file_path"))
         .withColumn("fecha_evento", (F.col("timestamp") / 1000).cast("timestamp"))
         .writeStream.option("checkpointLocation", f"{RUTA_CHK}/bronce")
         .trigger(availableNow=True).toTable(BRONCE))
    q.awaitTermination()


ingestar()
df = spark.table(BRONCE)
resultado_m1 = (df.count(), tuple((r["topic"], r["count"]) for r in df.groupBy("topic").count().orderBy("topic").collect()))''',
'''ingestar()
a = spark.table(BRONCE).count()
llegar_lote(3)
ingestar()
resultado_m2 = (a, spark.table(BRONCE).count())''',
'''b = spark.read.format("binaryFile").option("pathGlobFilter", "*.json").load(RUTA_KAFKA)
resultado_m3 = (b.count(), int(b.agg(F.sum("length")).first()[0]))''',
'''q = (spark.readStream.table(BRONCE).filter("topic = 'pedidos'")
     .select(F.from_json("value", ESQ_PEDIDOS).alias("v")).select("v.*")
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/plata_pedidos")
     .trigger(availableNow=True).toTable(PLATA_PEDIDOS))
q.awaitTermination()
p = spark.table(PLATA_PEDIDOS)
resultado_d1 = (p.count(), round(p.agg(F.sum(F.col("cantidad") * F.col("precio"))).first()[0], 2))''',
'''q = (spark.readStream.table(BRONCE).filter("topic = 'productos'")
     .select(F.from_json("value", ESQ_PRODUCTOS).alias("v")).select("v.*")
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/plata_productos")
     .trigger(availableNow=True).toTable(PLATA_PRODUCTOS))
q.awaitTermination()
p = spark.table(PLATA_PRODUCTOS)
top = p.groupBy("categoria").count().orderBy(F.desc("count"), "categoria").first()
resultado_d2 = (p.select("id_producto").distinct().count(), top["categoria"], top["count"])''',
'''esq = ESQ_PEDIDOS.replace("cantidad", "unidades")
q = (spark.readStream.table(BRONCE).filter("topic = 'pedidos'")
     .select(F.from_json("value", esq).alias("v")).select("v.*")
     .select("id_pedido", "id_cliente", "id_producto", "unidades", "precio",
             F.round(F.col("unidades") * F.col("precio"), 2).alias("importe"))
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/pedidos_v2")
     .trigger(availableNow=True).toTable(PEDIDOS_V2))
q.awaitTermination()
resultado_s1 = (tuple(spark.table(PEDIDOS_V2).columns), spark.table(PEDIDOS_V2).count())''',
'''llegar_lote(4, corruptos=True)
ingestar()


def separar(df, id_lote):
    d = df.select("offset", "value", F.from_json("value", ESQ_PEDIDOS).alias("v"))
    d.filter("v.id_pedido IS NOT NULL").select("v.*").write.mode("append").saveAsTable(PEDIDOS_OK)
    d.filter("v.id_pedido IS NULL").select("offset", "value").write.mode("append").saveAsTable(CUARENTENA)


q = (spark.readStream.table(BRONCE).filter("topic = 'pedidos'").writeStream.foreachBatch(separar)
     .option("checkpointLocation", f"{RUTA_CHK}/cuarentena").trigger(availableNow=True).start())
q.awaitTermination()
c = spark.table(CUARENTENA)
resultado_s2 = (spark.table(PEDIDOS_OK).count(), c.count(),
                tuple(r["offset"] for r in c.orderBy("offset").limit(3).collect()))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
