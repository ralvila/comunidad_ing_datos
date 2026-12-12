"""Prueba de mantenimiento: rellena B17_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b17.py bloque_17_structured_streaming/B17_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''E1 = nueva_carpeta("m1")
for mes in (1, 2, 3):
    llegar(E1, mes)
f1 = spark.readStream.schema(ESQUEMA_VENTAS).option("maxFilesPerTrigger", 1).json(E1)
q = (f1.groupBy("canal").count().writeStream.format("memory").queryName("m1").outputMode("complete")
       .option("checkpointLocation", f"{RUTA_SALIDA}/chk/m1").trigger(availableNow=True).start())
q.awaitTermination()
filas = tuple((r["canal"], r["count"]) for r in spark.table("m1").orderBy("canal").collect())
resultado_m1 = (len(q.recentProgress), sum(p["numInputRows"] for p in q.recentProgress), filas)''',
'''E2 = nueva_carpeta("m2")
llegar(E2, 1)
f2 = spark.readStream.schema(ESQUEMA_VENTAS).json(E2)
sin = f2.select("id_venta", "canal")
con = f2.groupBy("canal").count()
res = []
for i, (df, modo) in enumerate([(sin, "append"), (sin, "update"), (sin, "complete"),
                                (con, "append"), (con, "update"), (con, "complete")]):
    try:
        qq = (df.writeStream.format("memory").queryName(f"m2_{i}").outputMode(modo)
                .option("checkpointLocation", f"{RUTA_SALIDA}/chk/m2_{i}").trigger(availableNow=True).start())
        qq.awaitTermination()
        res.append(True)
    except Exception:
        res.append(False)
resultado_m2 = tuple(res)''',
'''E3 = nueva_carpeta("m3")
efectivo = spark.readStream.schema(ESQUEMA_VENTAS).json(E3).filter(F.col("metodo_pago") == "efectivo")

def ejecutar():
    q = (efectivo.writeStream.format("parquet").option("checkpointLocation", f"{RUTA_SALIDA}/chk/m3")
                 .trigger(availableNow=True).start(f"{RUTA_SALIDA}/m3_salida"))
    q.awaitTermination()
    return sum(p["numInputRows"] for p in q.recentProgress)

contar = lambda: spark.read.parquet(f"{RUTA_SALIDA}/m3_salida").count()
llegar(E3, 1); llegar(E3, 2)
ejecutar()
a = contar()
llegar(E3, 3)
ejecutar()
b = contar() - a
c = ejecutar()
resultado_m3 = (a, b, c, contar())''',
'''E4 = nueva_carpeta("d1")
for mes in (1, 2, 3):
    llegar(E4, mes)
semanas = (spark.readStream.schema(ESQUEMA_VENTAS).json(E4)
                .withColumn("ts", F.to_timestamp("fecha_hora"))
                .groupBy(F.window("ts", "7 days", "1 day")).count())
q = (semanas.writeStream.format("memory").queryName("d1").outputMode("complete")
            .option("checkpointLocation", f"{RUTA_SALIDA}/chk/d1").trigger(availableNow=True).start())
q.awaitTermination()
r = spark.table("d1").agg(F.count("*"), F.max("count")).first()
resultado_d1 = (r[0], r[1])''',
'''E5 = nueva_carpeta("d2")
llegar(E5, 3)
diario = (spark.readStream.schema(ESQUEMA_VENTAS).option("maxFilesPerTrigger", 1).json(E5)
               .withColumn("ts", F.to_timestamp("fecha_hora"))
               .withWatermark("ts", "35 days").groupBy(F.window("ts", "1 day")).count())

def ejecutar_d2():
    q = (diario.writeStream.format("noop").outputMode("update")
               .option("checkpointLocation", f"{RUTA_SALIDA}/chk/d2").trigger(availableNow=True).start())
    q.awaitTermination()
    return q

ejecutar_d2()
llegar(E5, 2)
q = ejecutar_d2()
p = [p for p in q.recentProgress if p["numInputRows"] > 0][-1]
resultado_d2 = (p["numInputRows"], p["stateOperators"][0]["numRowsDroppedByWatermark"])''',
'''E6 = nueva_carpeta("s1")
for mes in (1, 2, 3):
    llegar(E6, mes)
llegar(E6, 3, nombre="lote_2024_03_reenvio.json")
unicas = spark.readStream.schema(ESQUEMA_VENTAS).option("maxFilesPerTrigger", 1).json(E6).dropDuplicates(["id_venta"])
q = (unicas.writeStream.format("parquet").option("checkpointLocation", f"{RUTA_SALIDA}/chk/s1")
           .trigger(availableNow=True).start(f"{RUTA_SALIDA}/s1_salida"))
q.awaitTermination()
resultado_s1 = (len(q.recentProgress), sum(p["numInputRows"] for p in q.recentProgress),
                spark.read.parquet(f"{RUTA_SALIDA}/s1_salida").count())''',
'''E7 = nueva_carpeta("s2")
RES = f"{RUTA_SALIDA}/s2_resumen"
f7 = spark.readStream.schema(ESQUEMA_VENTAS).option("maxFilesPerTrigger", 1).json(E7)

def resumir(df_lote, id_lote):
    (df_lote.agg(F.count("*").alias("filas")).withColumn("id_lote", F.lit(id_lote))
            .write.mode("append").parquet(RES))

def ejecutar_s2():
    q = (f7.writeStream.foreachBatch(resumir).option("checkpointLocation", f"{RUTA_SALIDA}/chk/s2")
           .trigger(availableNow=True).start())
    q.awaitTermination()

llegar(E7, 1); llegar(E7, 2)
ejecutar_s2()
llegar(E7, 3)
ejecutar_s2()
resultado_s2 = tuple((r["id_lote"], r["filas"]) for r in spark.read.parquet(RES).orderBy("id_lote").collect())''',]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B17_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
