"""Prueba de mantenimiento: rellena B13_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegan_archivos("pedidos", "pedidos_2025-01-0[1-5].json")
def salto_bronce():
    q = (spark.readStream.format("json").schema(ESQUEMA_PEDIDOS).load(f"{ENTRADA}/pedidos")
         .withColumn("_archivo", F.col("_metadata.file_name"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/bronce").trigger(availableNow=True).toTable(PB))
    q.awaitTermination()
    return filas_leidas(q)
n = salto_bronce()
resultado_m1 = (n, spark.table(PB).select("_archivo").distinct().count())''',
'''resultado_m2 = (salto_bronce(), spark.table(PB).count())''',
'''spark.sql(f"""CREATE TABLE IF NOT EXISTS {PS} (id_pedido BIGINT, fecha DATE, id_cliente BIGINT, canal STRING,
    estado STRING, total DOUBLE) TBLPROPERTIES (delta.enableChangeDataFeed = true)""")
def upsert(lote, i):
    (lote.dropDuplicates(["id_pedido"]).select("id_pedido", F.to_date("fecha_hora").alias("fecha"), "id_cliente",
        F.lower(F.trim("canal")).alias("canal"), "estado",
        F.round(F.aggregate(F.filter("items", lambda x: x["cantidad"] > 0), F.lit(0.0),
                            lambda a, x: a + x["cantidad"] * x["precio_unitario"]) * (1 - F.col("descuento")), 2).alias("total"))
     .createOrReplaceTempView("lote"))
    lote.sparkSession.sql(f"""MERGE INTO {PS} t USING lote s ON t.id_pedido = s.id_pedido
        WHEN MATCHED AND t.estado <> s.estado THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")
def salto_plata():
    q = (spark.readStream.table(PB).writeStream.foreachBatch(upsert)
         .option("checkpointLocation", f"{CHECKPOINTS}/plata").trigger(availableNow=True).start())
    q.awaitTermination()
salto_plata()
resultado_m3 = (spark.table(PS).count(), tuple(sorted(r.canal for r in spark.table(PS).select("canal").distinct().collect())))''',
'''(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
 .dropDuplicates(["id_cliente"]).select("id_cliente", "nombre", "email", "ciudad", "segmento",
                                        F.lit(0).cast("bigint").alias("secuencia"))
 .write.option("delta.enableChangeDataFeed", "true").saveAsTable(CS))
llegan_archivos("clientes_cdc", "clientes_cdc_001.csv")
def salto_cdc_bronce():
    q = (spark.readStream.format("csv").option("header", True).schema(ESQUEMA_CDC).load(f"{ENTRADA}/cdc")
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/cdc_bronce").trigger(availableNow=True).toTable(CDB))
    q.awaitTermination()
def aplicar(lote, i):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    lote.withColumn("rn", F.row_number().over(w)).filter("rn = 1").createOrReplaceTempView("cdc")
    lote.sparkSession.sql(f"""MERGE INTO {CS} t USING cdc s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET nombre = s.nombre, email = s.email,
             ciudad = s.ciudad, secuencia = s.secuencia
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT (id_cliente, nombre, email, ciudad, segmento, secuencia)
             VALUES (s.id_cliente, s.nombre, s.email, s.ciudad, 'estandar', s.secuencia)""")
def salto_cdc_plata():
    q = (spark.readStream.table(CDB).writeStream.foreachBatch(aplicar)
         .option("checkpointLocation", f"{CHECKPOINTS}/cdc_plata").trigger(availableNow=True).start())
    q.awaitTermination()
salto_cdc_bronce(); salto_cdc_plata()
c = spark.table(CS)
resultado_d1 = (c.count(), c.agg(F.max("secuencia")).first()[0], c.filter("id_cliente = 446").count() > 0)''',
'''llegan_archivos("clientes_cdc", "clientes_cdc_00[23].csv")
salto_cdc_bronce(); salto_cdc_plata()
c = spark.table(CS)
resultado_d2 = (c.count(), c.filter("id_cliente = 446").count() > 0, c.filter("id_cliente = 239").count() > 0,
                c.filter("id_cliente = 450").first().email)''',
'''df = spark.sql(f"SELECT _change_type, count(*) AS n FROM table_changes('{CS}', 1) GROUP BY 1 ORDER BY 1")
resultado_s1 = tuple((r._change_type, r.n) for r in df.collect())''',
'''llegan_archivos("pedidos", "pedidos_2025-01-0[6-9].json"); llegan_archivos("pedidos", "pedidos_2025-01-1*.json")
salto_bronce(); salto_plata()
spark.sql(f"""CREATE OR REPLACE TABLE {GS} AS SELECT c.segmento, count(*) AS pedidos, round(sum(p.total), 2) AS ventas
    FROM {PS} p JOIN {CS} c USING (id_cliente) WHERE p.estado = 'completado' GROUP BY ALL""")
resultado_s2 = tuple((r.segmento, r.pedidos, float(r.ventas)) for r in spark.table(GS).orderBy("segmento").collect())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
