"""Prueba de mantenimiento: rellena B03_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''c = crudos()
resultado_m1 = (c.count(), c.select("id_pedido").distinct().count(), c.distinct().count())''',
'''spark.sql(f"CREATE TABLE {ESTRICTA} (id_pedido BIGINT, id_cliente INT NOT NULL, cantidad INT, precio DOUBLE)")
spark.sql(f"ALTER TABLE {ESTRICTA} ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0)")
cols = ["id_pedido", "id_cliente", "cantidad", "precio"]
fallo = False
try:
    crudos().select(*cols).write.mode("append").saveAsTable(ESTRICTA)
except Exception:
    fallo = True
crudos().filter("id_cliente IS NOT NULL AND cantidad > 0").select(*cols).write.mode("append").saveAsTable(ESTRICTA)
resultado_m2 = (fallo, spark.table(ESTRICTA).count())''',
'''c = crudos()
resultado_m3 = (c.filter(F.expr("try_to_timestamp(fecha_pedido, 'yyyy-MM-dd HH:mm:ss')").isNull()).count(),
                c.select("email").distinct().count(),
                c.select(F.lower(F.trim("email"))).distinct().count())''',
'''def separar(df, _):
    fallos = [F.when(~F.coalesce(F.expr(c), F.lit(False)), F.lit(n)) for n, c in REGLAS.items()]
    e = df.withColumn("motivos", F.filter(F.array(*fallos), lambda x: x.isNotNull()))
    e.filter(F.size("motivos") == 0).drop("motivos").write.mode("append").saveAsTable(VALIDOS)
    e.filter(F.size("motivos") > 0).write.mode("append").saveAsTable(CUARENTENA)


q = (stream_crudos().writeStream.foreachBatch(separar).option("checkpointLocation", f"{RUTA_CHK}/cuarentena")
     .trigger(availableNow=True).start())
q.awaitTermination()
pm = spark.table(CUARENTENA).select(F.explode("motivos").alias("m")).groupBy("m").count().orderBy("m")
resultado_d1 = (spark.table(VALIDOS).count(), spark.table(CUARENTENA).count(),
                tuple((r["m"], r["count"]) for r in pm.collect()))''',
'''q = (stream_crudos().withWatermark("ts_evento", "30 minutes").dropDuplicatesWithinWatermark(["id_pedido"])
     .writeStream.option("checkpointLocation", f"{RUTA_CHK}/unicos").trigger(availableNow=True).toTable(UNICOS))
q.awaitTermination()
u = spark.table(UNICOS)
resultado_d2 = (u.count(), u.select("id_pedido").distinct().count())''',
'''spark.sql(f"CREATE TABLE {PLATA} (id_pedido BIGINT, id_cliente INT, cantidad INT, precio DOUBLE, ts_evento TIMESTAMP)")


def insertar(df, _):
    (df.dropDuplicates(["id_pedido"]).select("id_pedido", "id_cliente", "cantidad", "precio", "ts_evento")
       .createOrReplaceTempView("lote"))
    df.sparkSession.sql(f"MERGE INTO {PLATA} t USING lote s ON t.id_pedido = s.id_pedido WHEN NOT MATCHED THEN INSERT *")


def correr():
    (stream_crudos().writeStream.foreachBatch(insertar).option("checkpointLocation", f"{RUTA_CHK}/plata")
     .trigger(availableNow=True).start().awaitTermination())


correr()
llegar_lote(3); llegar_lote(4)
escribir_texto(f"{RUTA_CRUDOS}/lote_099.json", "\\n".join(json.dumps(_pedido(i)) for i in (1, 2, 3)) + "\\n", 99)
correr()
p = spark.table(PLATA)
resultado_s1 = (p.count(), p.select("id_pedido").distinct().count())''',
'''from pyspark.sql.window import Window
w = Window.partitionBy("id_pedido").orderBy(F.desc("ts_evento"))
crudos().withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn").write.saveAsTable(ACTUAL)
corr = (crudos().filter("id_pedido BETWEEN 10 AND 15").dropDuplicates(["id_pedido"])
        .withColumn("precio", F.when(F.col("id_pedido") == 15, F.lit(0.0)).otherwise(F.col("precio") + 1))
        .withColumn("ts_evento", F.when(F.col("id_pedido") == 15, F.col("ts_evento") - F.expr("INTERVAL 1 DAY"))
                    .otherwise(F.col("ts_evento") + F.expr("INTERVAL 1 DAY"))))
corr.createOrReplaceTempView("correcciones")
spark.sql(f"""MERGE INTO {ACTUAL} t USING correcciones s ON t.id_pedido = s.id_pedido
              WHEN MATCHED AND s.ts_evento > t.ts_evento THEN UPDATE SET *""")
a = spark.table(ACTUAL)
resultado_s2 = (a.count(), round(a.agg(F.sum("precio")).first()[0], 2))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
