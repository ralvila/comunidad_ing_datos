"""Prueba de mantenimiento: rellena B05_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''c = spark.read.option("readChangeFeed", "true").option("startingVersion", 2).table(CLIENTES)
resultado_m1 = tuple((r[0], r[1]) for r in c.groupBy("_change_type").count().orderBy("_change_type").collect())''',
'''c = spark.sql(f"SELECT * FROM table_changes('{CLIENTES}', 2, 4) WHERE _change_type <> 'update_preimage'")
resultado_m2 = (c.select("id_cliente").distinct().count(),
                c.filter("_change_type = 'delete'").first()["_commit_version"])''',
'''spark.sql(f"CREATE TABLE {NUEVA} AS SELECT * FROM {CLIENTES}")
spark.sql(f"UPDATE {NUEVA} SET ciudad = 'Cali' WHERE id_cliente IN (1, 2)")
spark.sql(f"ALTER TABLE {NUEVA} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
spark.sql(f"UPDATE {NUEVA} SET ciudad = 'Bogotá' WHERE id_cliente IN (1, 2, 3)")
try:
    spark.read.option("readChangeFeed", "true").option("startingVersion", 0).table(NUEVA).count()
    fallo = False
except Exception:
    fallo = True
resultado_m3 = (fallo, spark.read.option("readChangeFeed", "true").option("startingVersion", 2).table(NUEVA).count())''',
'''spark.sql(f"CREATE TABLE {ORO} (id_cliente INT, nombre STRING, ciudad STRING)")


def propagar(df, _):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("_commit_version"))
    (df.filter("_change_type <> 'update_preimage'").withColumn("rn", F.row_number().over(w))
       .filter("rn = 1").createOrReplaceTempView("c"))
    df.sparkSession.sql(f"""MERGE INTO {ORO} t USING c s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s._change_type = 'delete' THEN DELETE
        WHEN MATCHED THEN UPDATE SET nombre = s.nombre, ciudad = s.ciudad
        WHEN NOT MATCHED AND s._change_type <> 'delete' THEN INSERT (id_cliente, nombre, ciudad)
             VALUES (s.id_cliente, s.nombre, s.ciudad)""")


def correr():
    (spark.readStream.option("readChangeFeed", "true").option("startingVersion", 0).table(CLIENTES)
     .writeStream.foreachBatch(propagar).option("checkpointLocation", f"{RUTA_CHK}/oro")
     .trigger(availableNow=True).start().awaitTermination())


correr()
resultado_d1 = tuple((r["id_cliente"], r["ciudad"]) for r in spark.table(ORO).orderBy("id_cliente").collect())''',
'''(spark.readStream.option("skipChangeCommits", "true").option("startingVersion", 0).table(PEDIDOS)
 .writeStream.option("checkpointLocation", f"{RUTA_CHK}/copia").trigger(availableNow=True).toTable(COPIA)
 .awaitTermination())
resultado_d2 = (spark.table(COPIA).count(), spark.table(PEDIDOS).count(),
                spark.table(COPIA).filter("id_pedido = 1").first()["monto"])''',
'''spark.createDataFrame([(6,), (8,)], "id_cliente INT").write.saveAsTable(SOLICITUDES)
for t in (CLIENTES, PEDIDOS):
    spark.sql(f"""MERGE INTO {t} USING {SOLICITUDES} s ON {t}.id_cliente = s.id_cliente WHEN MATCHED THEN DELETE""")
correr()
resultado_s1 = (spark.table(ORO).count(), spark.table(PEDIDOS).count(),
                spark.read.option("readChangeFeed", "true").option("startingVersion", 0).table(PEDIDOS)
                .filter("_change_type = 'delete'").count())''',
'''actual = version(CLIENTES)
ultima = max(v for v in range(actual + 1)
             if spark.read.option("versionAsOf", v).table(CLIENTES).filter("id_cliente = 6").count() > 0)
filas = (spark.read.option("readChangeFeed", "true").option("startingVersion", 0).table(CLIENTES)
         .filter("id_cliente = 6").count())
resultado_s2 = (actual, ultima, filas)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
