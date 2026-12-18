"""Prueba de mantenimiento: rellena B07_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''def cargar_pedidos():
    q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/pedidos").option("cloudFiles.inferColumnTypes", "true")
         .load(f"{ENTRADA}/pedidos").withColumn("archivo_origen", F.col("_metadata.file_name"))
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/pedidos").trigger(availableNow=True).toTable(TB))
    q.awaitTermination()
    return q
llegan_archivos("pedidos", "pedidos_2025-01-0[1-5].json")
cargar_pedidos()
resultado_m1 = (spark.table(TB).count(), spark.table(TB).select("archivo_origen").distinct().count())''',
'''llegan_archivos("clientes", "clientes.csv")
def lector(inferir, carpeta):
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv").option("header", "true")
            .option("cloudFiles.inferColumnTypes", inferir).option("cloudFiles.schemaLocation", f"{ESQUEMAS}/{carpeta}")
            .load(f"{ENTRADA}/clientes"))
a, b = dict(lector("false", "cli_a").dtypes), dict(lector("true", "cli_b").dtypes)
resultado_m2 = (a["edad"], b["edad"], b["id_cliente"])''',
'''llegan_archivos("pedidos", "pedidos_2025-01-0[6-9].json"); llegan_archivos("pedidos", "pedidos_2025-01-10.json")
q = cargar_pedidos()
resultado_m3 = (sum(filas_por_lote(q)), spark.table(TB).count())''',
'''llegan_archivos("pagos", "pagos.csv")
q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv").option("header", "true").option("sep", ";")
     .option("cloudFiles.inferColumnTypes", "true").option("cloudFiles.schemaHints", "monto STRING")
     .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/pagos").load(f"{ENTRADA}/pagos")
     .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/pagos").trigger(availableNow=True).toTable(TP))
q.awaitTermination()
t = spark.table(TP)
resultado_d1 = (t.count(), dict(t.dtypes)["monto"], t.filter("estado = 'aprobado'").count())''',
'''def cargar_eventos():
    q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/eventos").option("cloudFiles.inferColumnTypes", "true")
         .load(f"{ENTRADA}/eventos_web")
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/eventos").option("mergeSchema", "true")
         .trigger(availableNow=True).toTable(TE))
    try:
        q.awaitTermination(); return True
    except Exception:
        return False
llegan_archivos("eventos_web", "eventos_00[1-3].json"); cargar_eventos()
llegan_archivos("eventos_web", "eventos_00[4-5].json")
fallo = not cargar_eventos()
ok = cargar_eventos()
resultado_d2 = (fallo, ok, "dispositivo" in spark.table(TE).columns, spark.table(TE).count())''',
'''carpeta = f"{ENTRADA}/eventos_rescate"
def cargar_rescate():
    q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/eventos_rescate")
         .option("cloudFiles.schemaEvolutionMode", "rescue").load(carpeta)
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/eventos_rescate").trigger(availableNow=True).toTable(TR))
    q.awaitTermination()
llegan_archivos("eventos_web", "eventos_00[1-3].json", carpeta); cargar_rescate()
llegan_archivos("eventos_web", "eventos_00[4-5].json", carpeta); cargar_rescate()
t = spark.table(TR)
resultado_s1 = (t.count(), t.filter("_rescued_data IS NOT NULL").count(), "dispositivo" in t.columns)''',
'''lotes = []
for n in [1, 2, 3]:
    llegan_archivos("clientes_cdc", f"clientes_cdc_00{n}.csv")
    q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv").option("header", "true")
         .option("cloudFiles.inferColumnTypes", "true").option("cloudFiles.schemaLocation", f"{ESQUEMAS}/cdc")
         .load(f"{ENTRADA}/clientes_cdc")
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/cdc").trigger(availableNow=True).toTable(TC))
    q.awaitTermination()
    lotes.append(sum(filas_por_lote(q)))
ops = tuple((r.operacion, r["count"]) for r in spark.table(TC).groupBy("operacion").count().orderBy("operacion").collect())
resultado_s2 = (tuple(lotes), ops)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
