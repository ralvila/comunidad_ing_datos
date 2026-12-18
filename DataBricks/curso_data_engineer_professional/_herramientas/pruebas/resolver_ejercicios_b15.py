"""Prueba de mantenimiento: rellena B15_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''paginas, todas, token = 0, [], None
while True:
    r = api_get("/api/2.2/jobs/runs/list", job_id=101, limit=7, page_token=token)
    paginas += 1
    todas += r["runs"]
    if not r["has_more"]:
        break
    token = r["next_page_token"]
resultado_m1 = (paginas, len(todas), todas[0]["run_id"])''',
'''def todas_las(**p):
    out, token = [], None
    while True:
        r = api_get("/api/2.2/jobs/runs/list", limit=25, page_token=token, **p)
        out += r["runs"]
        if not r["has_more"]:
            return out
        token = r["next_page_token"]
cuenta = {}
for r in todas_las():
    if r["state"]["result_state"] != "SUCCESS":
        cuenta[JOBS[r["job_id"]]] = cuenta.get(JOBS[r["job_id"]], 0) + 1
resultado_m2 = tuple(sorted((JOBS[j], cuenta.get(JOBS[j], 0)) for j in JOBS))''',
'''fallidas = sorted([r for r in todas_las(job_id=101) if r["state"]["result_state"] == "FAILED"],
                  key=lambda r: r["start_time"])
det = api_get("/api/2.2/jobs/runs/get", run_id=fallidas[1]["run_id"])
t = next(x for x in det["tasks"] if x["state"]["result_state"] == "FAILED")
resultado_m3 = (t["run_id"], t["task_key"], api_get("/api/2.2/jobs/runs/get-output", run_id=t["run_id"])["error"][:20])''',
'''tareas = [(t["task_key"], t["execution_duration"] / 1000) for r in todas_las(job_id=101, expand_tasks=True)
          for t in r["tasks"] if t["state"]["result_state"] == "SUCCESS"]
df = spark.createDataFrame(tareas, "task_key STRING, s DOUBLE")
resultado_d1 = tuple((x.task_key, x.m) for x in df.groupBy("task_key").agg(F.round(F.avg("s"), 1).alias("m"))
                     .orderBy("task_key").collect())''',
'''filas = [(JOBS[r["job_id"]], r["state"]["result_state"],
          datetime.fromtimestamp(r["start_time"] / 1000, tz=timezone.utc).strftime("%Y-%m-%d"))
         for r in todas_las()]
spark.createDataFrame(filas, "job STRING, resultado STRING, dia STRING").createOrReplaceTempView("runs_e15")
a = Alerta("timeouts", "SELECT CAST(resultado = 'TIMEDOUT' AS INT) AS t FROM runs_e15 "
           "WHERE job = 'ingesta_6h' AND dia = '{dia}'", columna="t", agregacion="sum", operador=">=", umbral=1,
           notificar_al_volver=True)
disparada = sum(a.evaluar(dia=f"2026-06-{d:02d}") == "TRIGGERED" for d in range(1, 31))
resultado_d2 = (disparada, len(a.notificaciones))''',
'''d = spark.createDataFrame([(r["state"]["result_state"], r["run_duration"] / 1000,
                            datetime.fromtimestamp(r["start_time"] / 1000, tz=timezone.utc).strftime("%Y-%m-%d"))
                           for r in todas_las(job_id=101)], "resultado STRING, s DOUBLE, dia STRING")
st = d.filter("resultado = 'SUCCESS'").agg(F.mean("s").alias("m"), F.stddev("s").alias("sd")).first()
resultado_s1 = tuple(x.dia for x in d.filter(F.col("s") > st.m + 2 * st.sd).orderBy("dia").collect())''',
'''perfilar(T["pedidos"], "fecha", ["monto", "email"])
con_nulos = spark.table(T["perfil_metricas"]).filter("columna = 'email' AND frac_nulos > 0.1").count()
saltos = spark.table(T["perfil_deriva"]).filter("columna = 'monto' AND abs(delta_media) > 100").count()
resultado_s2 = (con_nulos, saltos)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
