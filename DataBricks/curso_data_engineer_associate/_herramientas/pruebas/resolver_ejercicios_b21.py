"""Prueba de mantenimiento: rellena B21_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''crear_vacia(DIARIO)
escribir_por_lotes(ventas_df().filter("fecha BETWEEN '2025-05-01' AND '2025-05-20'"), DIARIO, "fecha")
antes = archivos(DIARIO)
spark.sql(f"OPTIMIZE {DIARIO}")
v = spark.sql(f"DESCRIBE HISTORY {DIARIO}").first()["version"]
mismas = spark.read.option("versionAsOf", v - 1).table(DIARIO).count() == spark.table(DIARIO).count()
resultado_m1 = (antes, archivos(DIARIO), mismas)''',
'''crear_vacia(MES)
escribir_por_lotes(ventas_df().withColumn("_mes", F.month("fecha")), MES, "_mes")
crear_vacia(AZAR)
escribir_por_lotes(ventas_df().withColumn("_lote", F.col("id_venta") % 12), AZAR, "_lote")
resultado_m2 = (candidatos(MES, "fecha", "2025-07-04"), candidatos(AZAR, "fecha", "2025-07-04"),
                candidatos(MES, "fecha", "2025-07-25", "2025-08-05"),
                candidatos(AZAR, "fecha", "2025-07-25", "2025-08-05"))''',
'''crear_vacia(LIQ, "CLUSTER BY (id_cliente, fecha)")
claves = lambda: tuple(spark.sql(f"DESCRIBE DETAIL {LIQ}").first()["clusteringColumns"])
c1 = claves()
spark.sql(f"ALTER TABLE {LIQ} CLUSTER BY (canal)")
c2 = claves()
spark.sql(f"ALTER TABLE {LIQ} CLUSTER BY NONE")
resultado_m3 = (c1, c2, claves())''',
'''for t in (PART, PART_CANAL):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
ventas_df(12000).coalesce(1).write.partitionBy("id_cliente").saveAsTable(PART)
ventas_df(12000).coalesce(1).write.partitionBy("canal").saveAsTable(PART_CANAL)
resultado_d1 = (archivos(PART), spark.table(PART).count() // archivos(PART), archivos(PART_CANAL))''',
'''spark.sql(f"OPTIMIZE {AZAR} ZORDER BY (id_cliente)")
h = spark.sql(f"DESCRIBE HISTORY {AZAR}").first()
resultado_d2 = (h["operation"], h["operationParameters"]["zOrderBy"], int(h["operationMetrics"]["numRemovedFiles"]))''',
'''filas = []
for t in (DIARIO, MES, PART):
    n = archivos(t)
    fpa = spark.table(t).count() // n
    filas.append((t.split(".")[-1], n, fpa, fpa < 5000))
resultado_s1 = tuple(sorted(filas))''',
'''crear_vacia(RANGOS)
escribir_por_lotes(ventas_df().withColumn("_bloque", F.floor((F.col("id_cliente") - 1) / 100)), RANGOS, "_bloque")
cc, cf = candidatos(RANGOS, "id_cliente", 500), candidatos(RANGOS, "fecha", "2025-07-04")
spark.sql(f"ALTER TABLE {RANGOS} CLUSTER BY (fecha)")
resultado_s2 = (cc, cf, tuple(spark.sql(f"DESCRIBE DETAIL {RANGOS}").first()["clusteringColumns"]), archivos(RANGOS))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
