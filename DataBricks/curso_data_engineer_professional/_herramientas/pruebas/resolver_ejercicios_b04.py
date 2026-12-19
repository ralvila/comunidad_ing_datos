"""Prueba de mantenimiento: rellena B04_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SCD2_MERGE = '''
def merge_scd2(cambios, s, destino):
    actuales = s.table(destino).filter("es_actual").select("id_cliente", F.col("secuencia").alias("sec_actual"))
    nuevos = (cambios.join(actuales, "id_cliente", "left")
              .filter("sec_actual IS NULL OR secuencia > sec_actual").drop("sec_actual"))
    origen = (nuevos.withColumn("clave_merge", F.col("id_cliente"))
              .unionByName(nuevos.filter("operacion <> 'DELETE'").withColumn("clave_merge", F.lit(None).cast("int"))))
    origen.createOrReplaceTempView("origen_scd2")
    s.sql(f"""MERGE INTO {destino} t USING origen_scd2 o ON t.id_cliente = o.clave_merge AND t.es_actual
        WHEN MATCHED THEN UPDATE SET es_actual = false, vigente_hasta = o.ts_cambio
        WHEN NOT MATCHED AND o.clave_merge IS NULL THEN
          INSERT (id_cliente, nombre, ciudad, secuencia, vigente_desde, vigente_hasta, es_actual)
          VALUES (o.id_cliente, o.nombre, o.ciudad, o.secuencia, o.ts_cambio, NULL, true)""")
'''

SOL = [
'''f = feed()
resultado_m1 = (f.count(), f.select("id_cliente").distinct().count(),
                f.filter("id_cliente = 3").agg(F.max("secuencia")).first()[0])''',
'''u = feed().groupBy("id_cliente").agg(F.max_by(F.struct("*"), "secuencia").alias("u")).select("u.*")
resultado_m2 = (u.count(), tuple(r["id_cliente"] for r in u.filter("operacion = 'DELETE'").orderBy("id_cliente").collect()))''',
'''spark.sql(f"CREATE TABLE {INGENUA} ({DDL_SCD1})")
w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
for i in range(3):
    lote = spark.read.schema(ESQ_CDC).json(f"{RUTA_CDC}/lote_00{i}.json")
    lote.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn").createOrReplaceTempView("c")
    spark.sql(f"""MERGE INTO {INGENUA} t USING c s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED THEN UPDATE SET nombre = s.nombre, email = s.email, ciudad = s.ciudad,
             secuencia = s.secuencia, ts_cambio = s.ts_cambio
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT
             (id_cliente, nombre, email, ciudad, secuencia, ts_cambio)
             VALUES (s.id_cliente, s.nombre, s.email, s.ciudad, s.secuencia, s.ts_cambio)""")
t = spark.table(INGENUA)
resultado_m3 = (t.count(), t.filter("id_cliente = 2").first()["ciudad"])''',
'''spark.sql(f"CREATE TABLE {SCD1} ({DDL_SCD1})")


def scd1(df, _):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn").createOrReplaceTempView("c")
    df.sparkSession.sql(f"""MERGE INTO {SCD1} t USING c s ON t.id_cliente = s.id_cliente
        WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED AND s.secuencia > t.secuencia THEN UPDATE SET nombre = s.nombre, email = s.email,
             ciudad = s.ciudad, secuencia = s.secuencia, ts_cambio = s.ts_cambio
        WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT
             (id_cliente, nombre, email, ciudad, secuencia, ts_cambio)
             VALUES (s.id_cliente, s.nombre, s.email, s.ciudad, s.secuencia, s.ts_cambio)""")


(stream_cdc().writeStream.foreachBatch(scd1).option("checkpointLocation", f"{RUTA_CHK}/scd1")
 .trigger(availableNow=True).start().awaitTermination())
resultado_d1 = tuple((r["id_cliente"], r["ciudad"]) for r in spark.table(SCD1).orderBy("id_cliente").collect())''',
SCD2_MERGE + '''
spark.sql(f"CREATE TABLE {SCD2} ({DDL_SCD2})")


def scd2(df, _):
    w = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    merge_scd2(df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn"), df.sparkSession, SCD2)


(stream_cdc().writeStream.foreachBatch(scd2).option("checkpointLocation", f"{RUTA_CHK}/scd2")
 .trigger(availableNow=True).start().awaitTermination())
d = spark.table(SCD2)
resultado_d2 = (d.count(), d.filter("es_actual").count(), d.filter("id_cliente = 3").count())''',
'''t = "TIMESTAMP '2026-05-01 09:30:00'"
foto = spark.table(SCD2).filter(f"vigente_desde <= {t} AND (vigente_hasta IS NULL OR {t} < vigente_hasta)")
resultado_s1 = tuple((r["id_cliente"], r["ciudad"]) for r in foto.orderBy("id_cliente").collect())''',
'''spark.sql(f"CREATE TABLE {SCD2_COMPLETA} ({DDL_SCD2})")


def scd2_completa(df, _):
    w = Window.partitionBy("id_cliente").orderBy("secuencia")
    numerados = df.withColumn("rn", F.row_number().over(w))
    for (r,) in numerados.select("rn").distinct().orderBy("rn").collect():
        merge_scd2(numerados.filter(F.col("rn") == r).drop("rn"), df.sparkSession, SCD2_COMPLETA)


(stream_cdc().writeStream.foreachBatch(scd2_completa).option("checkpointLocation", f"{RUTA_CHK}/scd2_completa")
 .trigger(availableNow=True).start().awaitTermination())
d = spark.table(SCD2_COMPLETA)
resultado_s2 = (d.count(), d.filter("es_actual").count(),
                tuple(r["ciudad"] for r in d.filter("id_cliente = 3").orderBy("vigente_desde").collect()))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
