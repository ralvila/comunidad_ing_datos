"""Prueba de mantenimiento: rellena B05_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''resultado_m1 = tuple(spark.sql(f"""
    SELECT COUNT(*), COUNT(DISTINCT _metadata.file_name)
    FROM read_files('{RUTA_LANDING}/pedidos/', format => 'json')""").first())''',
'''f = spark.sql(f"""
    SELECT COUNT(*) AS n, ROUND(SUM(CAST(replace(monto, ',', '.') AS DECIMAL(12, 2))), 2) AS s, MIN(fecha) AS d
    FROM read_files('{RUTA_LANDING}/pagos/pagos.csv', format => 'csv', header => true, sep => ';',
                    dateFormat => 'dd/MM/yyyy', schemaHints => 'fecha DATE, monto STRING')
    WHERE estado = 'aprobado'""").first()
resultado_m2 = (f["n"], float(f["s"]), str(f["d"]))''',
'''resultado_m3 = tuple(spark.sql(f"""
    SELECT COUNT(*), COUNT(DISTINCT id_cliente), COUNT_IF(email IS NULL)
    FROM read_files('{RUTA_LANDING}/clientes/clientes.csv', format => 'csv', header => true)""").first())''',
'''spark.sql(f"""CREATE OR REPLACE TABLE {TB} AS
    SELECT *, _metadata.file_name AS archivo_origen, current_timestamp() AS fecha_ingesta
    FROM read_files('{RUTA_LANDING}/pedidos/', format => 'json')""")
t = spark.table(TB)
top = t.groupBy("archivo_origen").count().orderBy(F.desc("count"), "archivo_origen").first()["archivo_origen"]
resultado_d1 = (t.count(), t.count() - t.select("id_pedido").distinct().count(), top)''',
'''ENTRADA = f"{RUTA_SALIDA}/entrada"
spark.sql(f"DROP TABLE IF EXISTS {TC}")
spark.sql(f"CREATE TABLE {TC}")
copiar = lambda: spark.sql(f"COPY INTO {TC} FROM '{ENTRADA}' FILEFORMAT = JSON COPY_OPTIONS ('mergeSchema' = 'true')").first()["num_inserted_rows"]
llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-0[1-7].json")
n1 = copiar(); n2 = copiar()
llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-0[89].json")
llegan_archivos(f"{RUTA_LANDING}/pedidos", ENTRADA, "pedidos_2025-01-1[0-4].json")
n3 = copiar()
resultado_d2 = (n1, n2, n3, spark.table(TC).count())''',
'''viejo = spark.sql(f"SELECT * FROM read_files('{RUTA_LANDING}/eventos_web/eventos_00[1-3].json', format => 'json')")
esq = viejo.drop("_rescued_data").schema.simpleString()[7:-1]
rescatados = spark.sql(f"""SELECT COUNT_IF(_rescued_data IS NOT NULL)
    FROM read_files('{RUTA_LANDING}/eventos_web/', format => 'json', schema => '{esq}')""").first()[0]
todo = spark.sql(f"SELECT * FROM read_files('{RUTA_LANDING}/eventos_web/', format => 'json')")
hay = "dispositivo" in todo.columns
resultado_s1 = (rescatados, hay, todo.filter("dispositivo IS NOT NULL").count() if hay else 0)''',
'''fac = (spark.read.text(f"{RUTA_LANDING}/facturas/", wholetext=True)
       .select(F.col("_metadata.file_name").alias("archivo"),
               F.regexp_extract("value", r"Pedido: (\\\\d+)", 1).cast("bigint").alias("id_pedido"),
               F.regexp_extract("value", r"Total: ([\\\\d.]+)", 1).cast("double").alias("total")))
ids = spark.read.json(f"{RUTA_LANDING}/pedidos/").select("id_pedido").distinct()
filas = tuple(sorted((r.archivo, r.id_pedido, r.total) for r in fac.collect()))
resultado_s2 = (filas, fac.join(ids, "id_pedido", "left_semi").count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
