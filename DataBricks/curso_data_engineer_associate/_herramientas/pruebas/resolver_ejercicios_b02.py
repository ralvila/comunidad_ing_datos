"""Prueba de mantenimiento: rellena B02_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''horas = 1.5 * 30
dbu = 12 * horas
resultado_m1 = (round(dbu * TARIFA_DBU["all_purpose"] + COSTO_VM_USD_HORA * horas, 2),
                round(dbu * TARIFA_DBU["jobs"] + COSTO_VM_USD_HORA * horas, 2),
                round(dbu * TARIFA_DBU["serverless_jobs"], 2))''',
'''resultado_m2 = tuple((w * c, w * m) for w, c, m in CONFIGS)''',
'''resultado_m3 = tuple(math.ceil(p / (w * c)) for p, w, c in ONDAS)''',
'''def revisar_cluster(spec):
    avisos = []
    if not spec.get("autotermination_minutes"):
        avisos.append("sin auto-terminación")
    if "autoscale" not in spec:
        avisos.append("sin autoescalado")
    if "ml" in spec.get("spark_version", ""):
        avisos.append("runtime ML")
    if "spark.executor.memory" in spec.get("spark_conf", {}):
        avisos.append("memoria fijada a mano")
    if spec.get("data_security_mode") == "NONE":
        avisos.append("modo de acceso sin aislamiento")
    return avisos

resultado_d1 = tuple(len(revisar_cluster(c)) for c in CLUSTERS)''',
'''def recomendar_computo(carga):
    if carga.get("necesita_rdd_o_r", False):
        return "cluster dedicated"
    if carga["tipo"] == "bi":
        return "sql warehouse serverless"
    if carga["tipo"] == "pipeline":
        return "serverless pipelines"
    if carga["tipo"] == "job":
        return "serverless jobs standard" if carga.get("puede_esperar") else "serverless jobs performance"
    return "serverless notebooks"

resultado_d2 = tuple(recomendar_computo(c) for c in CARGAS)''',
'''actuales, serie = 2, []
for p in PENDIENTES:
    deseados = min(8, max(2, math.ceil(p / 4)))
    actuales = deseados if deseados > actuales else max(deseados, actuales - 1)
    serie.append(actuales)
resultado_s1 = (tuple(serie), sum(serie))''',
'''def tipo(t):
    if "existing_cluster_id" in t:
        return "all-purpose"
    if "job_cluster_key" in t:
        return "jobs compute"
    if "sql_task" in t:
        return "sql warehouse"
    return "serverless"

tareas = json.loads(JOB_JSON)["tasks"]
clasif = tuple(sorted((t["task_key"], tipo(t)) for t in tareas))
resultado_s2 = (clasif, sum(1 for _, x in clasif if x == "all-purpose"))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
