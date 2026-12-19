"""Prueba de mantenimiento: rellena B16_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''c = spark.sql(f"""
SELECT u.*, u.usage_quantity * CAST(p.pricing.effective_list.default AS DOUBLE) AS usd
FROM {SIS['billing.usage']} u JOIN {SIS['billing.list_prices']} p
  ON u.sku_name = p.sku_name AND u.cloud = p.cloud AND u.usage_end_time >= p.price_start_time
 AND (p.price_end_time IS NULL OR u.usage_end_time < p.price_end_time)""")
c.createOrReplaceTempView("c_e16")
mal = spark.sql(f"SELECT 1 FROM {SIS['billing.usage']} u JOIN {SIS['billing.list_prices']} p ON u.sku_name = p.sku_name").count()
resultado_m1 = (round(c.agg(F.sum("usd")).first()[0], 2), mal)''',
'''w = Window.partitionBy("job_id").orderBy(F.desc("change_time"))
j = spark.table(SIS["lakeflow.jobs"]).withColumn("rn", F.row_number().over(w)).filter("rn = 1")
j.createOrReplaceTempView("j_e16")
resultado_m2 = (tuple(r.name for r in j.orderBy("job_id").collect()), j.filter("delete_time IS NOT NULL").count())''',
'''t = spark.table("c_e16").agg(F.sum("usd").alias("t"),
                             F.sum(F.when(F.col("custom_tags")["equipo"].isNull(), F.col("usd"))).alias("s")).first()
resultado_m3 = round(t.s / t.t * 100, 1)''',
'''e = (spark.table(SIS["lakeflow.job_run_timeline"]).groupBy("run_id")
     .agg(F.count("*").alias("n"), ((F.max("period_end_time").cast("long") - F.min("period_start_time").cast("long")) / 60)
          .alias("min")))
resultado_d1 = (e.filter("n > 1").count(), int(e.agg(F.max("min")).first()[0]))''',
'''por_run = spark.sql("""SELECT usage_metadata.job_id AS job_id, usage_metadata.job_run_id AS run, SUM(usd) AS usd
                       FROM c_e16 WHERE usage_metadata.job_id IS NOT NULL GROUP BY ALL""")
r = (por_run.groupBy("job_id").agg(F.round(F.avg("usd"), 3).alias("m"))
     .join(spark.table("j_e16").select(F.col("job_id").cast("string").alias("job_id"), "name"), "job_id")
     .orderBy(F.desc("m")))
resultado_d2 = tuple((x.name, x.m) for x in r.collect())''',
'''a = spark.table(SIS["access.audit"])
neg = (a.filter("response.status_code = 403")
       .groupBy(F.col("user_identity.email").alias("u"), F.col("request_params")["full_name_arg"].alias("t"))
       .agg(F.count("*").alias("n"), F.countDistinct("event_date").alias("d"), F.min("event_time").alias("p")))
grants = a.filter("action_name = 'updatePermissions'").select(
    F.col("request_params")["securable_full_name"].alias("t"), F.col("event_time").alias("g"))
res = []
for x in neg.collect():
    hubo = grants.filter((F.col("t") == x.t) & (F.col("g") > x.p)).count() > 0
    res.append((x.u, x.n, x.d, hubo))
resultado_s1 = tuple(sorted(res))''',
'''lin = spark.table(SIS["access.table_lineage"]).select("source_table_full_name", "target_table_full_name").collect()
def impacto(t):
    pend, af = {t}, set()
    while pend:
        sig = {r.target_table_full_name for r in lin if r.source_table_full_name in pend} - af
        af |= sig
        pend = sig
    return len(af)
resultado_s2 = (impacto("main.bronce.pedidos"), impacto("main.bronce.crm"))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
