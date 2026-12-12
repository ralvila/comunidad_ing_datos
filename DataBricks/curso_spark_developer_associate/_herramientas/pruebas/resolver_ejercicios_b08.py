"""Prueba de mantenimiento: rellena B08_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b08.py bloque_08_lectura_escritura/B08_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''raw = spark.read.csv(f"{RUTA_DATOS}/csv/ventas.csv")
resultado_m1 = (len(raw.columns), raw.columns[0], raw.dtypes[0][1], raw.count())''',
'''ruta = f"{RUTA_SALIDA}/personas.csv"
with open(ruta, "w", encoding="utf-8") as f:
    f.write("id,nombre,edad\\n1,Ana,30\\n2,Luis,xx\\n3,Eva\\n4,Juan,41,extra\\n5,Sara,25\\n")
perm = spark.read.option("header", True).schema("id INT, nombre STRING, edad INT, _corrupt_record STRING").csv(ruta).collect()
drop = spark.read.option("header", True).option("mode", "DROPMALFORMED").schema("id INT, nombre STRING, edad INT").csv(ruta).collect()
resultado_m2 = (len(perm), len(drop), sum(1 for r in perm if r["_corrupt_record"] is not None),
                sum(r["edad"] or 0 for r in perm))''',
'''ruta = f"{RUTA_SALIDA}/modos"
shutil.rmtree(ruta, ignore_errors=True)
ventas.limit(100).write.parquet(ruta)
ventas.limit(50).write.mode("append").parquet(ruta)
ventas.limit(30).write.mode("ignore").parquet(ruta)
ventas.limit(10).write.mode("append").parquet(ruta)
antes = spark.read.parquet(ruta).count()
ventas.limit(5).write.mode("overwrite").parquet(ruta)
resultado_m3 = (antes, spark.read.parquet(ruta).count())''',
'''ruta = f"{RUTA_SALIDA}/por_canal_pago"
ventas.write.mode("overwrite").partitionBy("canal", "metodo_pago").parquet(ruta)
hojas = [p for p in Path(ruta).glob("*/*") if p.is_dir()]
resultado_d1 = (len(hojas), spark.read.parquet(ruta).columns[-2:],
                spark.read.parquet(f"{ruta}/canal=web/metodo_pago=efectivo").count())''',
'''ruta = f"{RUTA_DATOS}/csv/tiendas.csv"
mal = spark.read.option("header", True).schema("nombre_tienda STRING, id_tienda INT, pais STRING, ciudad STRING, metros_cuadrados INT").csv(ruta)
bien = spark.read.option("header", True).schema("id_tienda INT, nombre_tienda STRING, pais STRING, ciudad STRING, metros_cuadrados INT").csv(ruta)
resultado_d2 = (mal.filter(F.col("id_tienda").isNull()).count(), bien.filter(F.col("id_tienda").isNull()).count())''',
'''for nombre, df in [("r3", ventas.repartition(3)), ("c1", ventas.coalesce(1))]:
    df.write.mode("overwrite").csv(f"{RUTA_SALIDA}/{nombre}")
    print(nombre, len(archivos_de_datos(f"{RUTA_SALIDA}/{nombre}", ".csv")))''',
'''enero = (ventas.filter((F.year("fecha_hora") == 2025) & (F.month("fecha_hora") == 1))
              .withColumn("dia", F.to_date("fecha_hora").cast("string")))
for c in ["dinamico", "estatico"]:
    enero.write.mode("overwrite").partitionBy("dia").parquet(f"{RUTA_SALIDA}/{c}")
correccion = enero.filter(F.col("dia").isin("2025-01-10", "2025-01-20")).withColumn("cantidad", F.lit(0))
correccion.write.mode("overwrite").option("partitionOverwriteMode", "dynamic").partitionBy("dia").parquet(f"{RUTA_SALIDA}/dinamico")
correccion.write.mode("overwrite").partitionBy("dia").parquet(f"{RUTA_SALIDA}/estatico")
din = spark.read.parquet(f"{RUTA_SALIDA}/dinamico")
resultado_s1 = (din.select("dia").distinct().count(), din.agg(F.sum("cantidad")).first()[0],
                spark.read.parquet(f"{RUTA_SALIDA}/estatico").select("dia").distinct().count())''',
'''base = f"{RUTA_SALIDA}/evol"
spark.createDataFrame([(1, "a"), (2, "b")], "id INT, x STRING").write.mode("overwrite").parquet(f"{base}/lote=1")
spark.createDataFrame([(3, "c", 1.5)], "id INT, x STRING, y DOUBLE").write.mode("overwrite").parquet(f"{base}/lote=2")
spark.createDataFrame([(4, True)], "id INT, z BOOLEAN").write.mode("overwrite").parquet(f"{base}/lote=3")
m = spark.read.option("mergeSchema", True).parquet(base)
resultado_s2 = (sorted(m.columns), m.count(), m.filter(F.col("y").isNull()).count(), m.filter(F.col("x").isNull()).count())''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B08_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
