"""Prueba de mantenimiento: rellena B23_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''(spark.table(T["clientes"]).withColumn("id_persona", hash_con_sal("cedula"))
 .drop("nombre", "email", "telefono", "cedula").write.mode("overwrite").saveAsTable(T["clientes_seud"]))
s = spark.table(T["clientes_seud"])
resultado_m1 = (tuple(s.columns), s.select("id_persona").distinct().count(),
                len(s.first().id_persona))''',
'''tk = tokenizar(spark.table(T["clientes"]).select("id", "telefono"), "telefono")
resultado_m2 = (spark.table(T["tokens"]).count(), tk.filter("id = 1").first().telefono)''',
'''escribir_mensajes(1)
escribir_mensajes(2)
d = spark.table(T["mensajes"]).select(detectar("texto").alias("pii"))
por = d.select(F.explode("pii").alias("e")).groupBy("e").count().orderBy("e").collect()
resultado_m3 = (tuple((r.e, r["count"]) for r in por), d.filter(F.size("pii") == 0).count())''',
'''c = spark.table(T["clientes"]).withColumn("rango20", F.floor(F.col("edad") / 20) * 20) \\
    .withColumn("mitad", F.when(F.col("edad") < 40, "<40").otherwise("40+"))
resultado_d1 = (k_anonimato(c, ["edad", "ciudad"]), k_anonimato(c, ["rango20", "ciudad"]), k_anonimato(c, ["mitad"]))''',
'''import shutil
for t in ("mensajes", "mensajes_limpios"):
    spark.sql(f"DROP TABLE IF EXISTS {T[t]}")
shutil.rmtree(CHECKPOINT, ignore_errors=True)
escribir_mensajes(1)
procesar_stream()
n1 = spark.table(T["mensajes_limpios"]).count()
escribir_mensajes(2)
procesar_stream()
l = spark.table(T["mensajes_limpios"])
resultado_d2 = (n1, l.count(), l.filter(F.size("pii") > 0).count())''',
'''if not spark.catalog.tableExists(T["clientes_seud"]):
    (spark.table(T["clientes"]).withColumn("id_persona", hash_con_sal("cedula"))
     .drop("nombre", "email", "telefono", "cedula").write.saveAsTable(T["clientes_seud"]))
h = spark.createDataFrame([("80123456",)], "cedula STRING").select(hash_con_sal("cedula").alias("h")).first().h
spark.sql(f"DELETE FROM {T['clientes']} WHERE cedula = '80123456'")
spark.sql(f"DELETE FROM {T['clientes_seud']} WHERE id_persona = '{h}'")
v0 = spark.read.option("versionAsOf", 0).table(T["clientes"]).filter("cedula = '80123456'").count() == 1
resultado_s1 = (spark.table(T["clientes"]).count(), spark.table(T["clientes_seud"]).count(), v0)''',
'''pat = {"NIT": r"\\b\\d{3}\\.\\d{3}\\.\\d{3}-\\d\\b", **PATRONES}
textos = ["Facturar al NIT 900.123.456-7, contacto ana@empresa.co",
          "Mi cédula es 1023456789 y mi teléfono 315 765 4321", "Sin datos personales"]
df = spark.createDataFrame([(i, t) for i, t in enumerate(textos)], "i INT, t STRING")
resultado_s2 = tuple(r.t for r in df.select("i", enmascarar_texto("t", pat).alias("t")).orderBy("i").collect())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
