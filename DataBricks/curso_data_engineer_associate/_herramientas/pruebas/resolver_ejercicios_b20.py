"""Prueba de mantenimiento: rellena B20_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''df = spark.sql(f"""SELECT j.name, COUNT(*) AS n, COUNT_IF(result_state <> 'SUCCEEDED') AS malas
                  FROM {RUNS} JOIN {JOBS} j USING (job_id) GROUP BY j.name ORDER BY j.name""")
resultado_m1 = tuple(tuple(r) for r in df.collect())''',
'''r = spark.sql(f"""
SELECT ROUND(AVG(timestampdiff(SECOND, period_start_time, period_end_time))
             FILTER (WHERE period_start_time < '2025-03-22') / 60, 1) AS antes,
       ROUND(AVG(timestampdiff(SECOND, period_start_time, period_end_time))
             FILTER (WHERE period_start_time >= '2025-03-22') / 60, 1) AS desde
FROM {RUNS} WHERE job_id = 101 AND result_state = 'SUCCEEDED'""").first()
resultado_m2 = (float(r["antes"]), float(r["desde"]))''',
'''re_ = spark.table(TAREAS).filter("attempt_number > 1")
tarea = re_.groupBy("task_key").count().orderBy(F.desc("count")).first()["task_key"]
resultado_m3 = (re_.count(), re_.filter("result_state = 'SUCCEEDED'").count(), tarea)''',
'''cat = (F.when(F.col("error_message").rlike("OutOfMemory|OUT_OF_MEMORY"), "oom")
         .when(F.col("error_message").rlike("ModuleNotFoundError|ImportError"), "libreria")
         .when(F.col("error_message").rlike("CLUSTER_ERROR"), "arranque")
         .when(F.col("error_message").rlike("PERMISSION"), "permisos")
         .when(F.col("error_message").rlike("UNRESOLVED_COLUMN"), "esquema").otherwise("otro"))
df = (spark.table(TAREAS).filter("result_state <> 'SUCCEEDED'").withColumn("categoria", cat)
      .join(spark.table(JOBS), "job_id").groupBy("categoria", "name")
      .agg(F.countDistinct("job_run_id").alias("n")).orderBy("categoria", "name"))
resultado_d1 = tuple(tuple(r) for r in df.collect())''',
'''r = spark.sql(f"""
SELECT date_format(MIN(period_start_time), 'yyyy-MM-dd HH:mm') AS primera,
       date_format(MAX(period_start_time), 'yyyy-MM-dd HH:mm') AS ultima,
       COUNT(DISTINCT job_run_id) AS n, MAX(period_start_time) AS ult
FROM {TAREAS} WHERE job_id = 102 AND error_message LIKE 'ModuleNotFoundError%'""").first()
rec = spark.sql(f"""SELECT date_format(MIN(period_start_time), 'yyyy-MM-dd HH:mm') AS t FROM {RUNS}
                    WHERE job_id = 102 AND result_state = 'SUCCEEDED'
                      AND period_start_time > '{r["ult"]}'""").first()["t"]
resultado_d2 = (r["primera"], r["ultima"], r["n"], rec)''',
'''v = spark.table(VENTAS_SESGO)
def max_part(df, *c):
    return df.repartition(8, *c).groupBy(F.spark_partition_id()).count().agg(F.max("count")).first()[0]
caliente = v.groupBy("id_cliente").count().orderBy(F.desc("count")).first()["id_cliente"]
con_sal = v.withColumn("sal", F.when(F.col("id_cliente") == caliente, F.col("id_venta") % 4).otherwise(F.lit(0)))
resultado_s1 = (max_part(v, "id_cliente"), caliente, max_part(con_sal, "id_cliente", "sal"))''',
'''import math
p95 = spark.sql(f"""SELECT percentile_approx(timestampdiff(SECOND, period_start_time, period_end_time), 0.95)
                    FROM {RUNS} WHERE job_id = 101 AND result_state = 'SUCCEEDED'
                      AND period_start_time < '2025-03-22'""").first()[0]
umbral = math.ceil(p95 * 1.2)
n = spark.sql(f"""SELECT COUNT(*) FROM {RUNS} WHERE job_id = 101
                  AND timestampdiff(SECOND, period_start_time, period_end_time) > {umbral}""").first()[0]
resultado_s2 = (umbral, n, ("RUN_DURATION_SECONDS", "GREATER_THAN", umbral))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
