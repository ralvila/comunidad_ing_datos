"""Prueba de mantenimiento: rellena B03_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"""CREATE OR REPLACE TABLE {TE} AS SELECT * FROM v_pedidos
              WHERE estado = 'completado' AND fecha_hora < '2025-01-08'""")
t = spark.table(TE)
resultado_m1 = (t.count(), len(t.columns), spark.sql(f"DESCRIBE DETAIL {TE}").first()["format"])''',
'''con_reintentos(f"UPDATE {TE} SET descuento = 0 WHERE metodo_pago = 'efectivo'")
con_reintentos(f"DELETE FROM {TE} WHERE total < 0")
t = spark.table(TE)
resultado_m2 = (t.count(), t.filter("descuento = 0").count(), t.filter("total < 0").count())''',
'''v = spark.sql(f"DESCRIBE HISTORY {TE}").filter("operation = 'DELETE'").agg(F.max("version")).first()[0]
resultado_m3 = (spark.sql(f"SELECT * FROM {TE} VERSION AS OF {v - 1}").count(), spark.table(TE).count())''',
'''existentes = spark.table(TE).orderBy("id_pedido").limit(10).withColumn("estado", F.lit("devuelto"))
nuevos = pedidos.filter("estado = 'completado' AND CAST(fecha_hora AS DATE) = '2025-01-08' AND total >= 0")
existentes.unionByName(nuevos).createOrReplaceTempView("cambios_d1")
antes = spark.table(TE).count()
con_reintentos(f"""MERGE INTO {TE} t USING cambios_d1 s ON t.id_pedido = s.id_pedido
                   WHEN MATCHED THEN UPDATE SET t.estado = s.estado WHEN NOT MATCHED THEN INSERT *""")
t = spark.table(TE)
resultado_d1 = (t.count(), t.filter("estado = 'devuelto'").count(), t.count() - antes)''',
'''con_reintentos(f"ALTER TABLE {TE} ADD CONSTRAINT total_positivo CHECK (total >= 0)")
try:
    spark.table(TE).orderBy("id_pedido").limit(1).withColumn("total", F.lit(-5.0)).write.mode("append").saveAsTable(TE)
    fallo_check = False
except Exception:
    fallo_check = True
extra = spark.table(TE).orderBy("id_pedido").limit(3).withColumn("cupon", F.lit("ENERO"))
try:
    extra.write.mode("append").saveAsTable(TE)
    fallo_esquema = False
except Exception:
    fallo_esquema = True
extra.write.mode("append").option("mergeSchema", "true").saveAsTable(TE)
t = spark.table(TE)
resultado_d2 = (fallo_check, fallo_esquema, len(t.columns), t.count())''',
'''suma = lambda: spark.table(TE).agg(F.round(F.sum("total"), 2)).first()[0]
suma_antes = suma()
con_reintentos(f"UPDATE {TE} SET total = 0")
suma_error = suma()
v = spark.sql(f"DESCRIBE HISTORY {TE}").filter("operation = 'UPDATE'").agg(F.max("version")).first()[0]
con_reintentos(f"RESTORE TABLE {TE} TO VERSION AS OF {v - 1}")
resultado_s1 = (suma_antes, suma_error, suma())''',
'''spark.sql(f"CREATE OR REPLACE TABLE {TL} CLUSTER BY (canal) AS SELECT * FROM v_pedidos WHERE fecha_hora < '2025-01-04'")
for d in ["2025-01-04", "2025-01-05", "2025-01-06"]:
    con_reintentos(f"INSERT INTO {TL} SELECT * FROM v_pedidos WHERE CAST(fecha_hora AS DATE) = '{d}'")
con_reintentos(f"ALTER TABLE {TL} CLUSTER BY (id_cliente)")
antes = spark.sql(f"DESCRIBE DETAIL {TL}").first()["numFiles"]
con_reintentos(f"OPTIMIZE {TL}")
det = spark.sql(f"DESCRIBE DETAIL {TL}").first()
resultado_s2 = (tuple(det["clusteringColumns"]), spark.table(TL).count(), det["numFiles"] <= antes)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
