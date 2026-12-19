"""Prueba de mantenimiento: rellena B14_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''m = Motor(JOB)
e = m.ejecutar({"fecha": "2026-06-02"})
resultado_m1 = (e, m.estados["avisar_sin_datos"], spark.table(T["ventas_ciudad"]).count())''',
'''m = Motor(JOB)
m.ejecutar({"fecha": "2026-06-07"})
resultado_m2 = (m.estados["por_ciudad"], m.estados["avisar_sin_datos"], m.estados["auditar"])''',
'''spark.sql(f"DROP TABLE IF EXISTS {T['ventas_ciudad']}")
Motor(JOB).ejecutar({"ciudades": json.dumps(["Bogotá", "Cali"])})
resultado_m3 = tuple(sorted(r.ciudad for r in spark.table(T["ventas_ciudad"]).collect()))''',
'''MOTOR_FALLOS.clear()
MOTOR_FALLOS["intentos"] = {"ingestar": 3}
a = Motor(JOB); ea = a.ejecutar()
job_r = copy.deepcopy(JOB)
job_r["tasks"][0]["max_retries"] = 3
b = Motor(job_r); eb = b.ejecutar()
MOTOR_FALLOS.clear()
resultado_d1 = (ea, a.intentos["ingestar"], eb, b.intentos["ingestar"])''',
'''MOTOR_FALLOS["ciudades_que_fallan"] = {"Medellín"}
eo = Motor(JOB).ejecutar()
job_s = copy.deepcopy(JOB)
[t for t in job_s["tasks"] if t["task_key"] == "auditar"][0]["run_if"] = "ALL_SUCCESS"
c = Motor(job_s); ec = c.ejecutar()
MOTOR_FALLOS.clear()
resultado_d2 = (eo, ec, c.estados["auditar"])''',
'''MOTOR_FALLOS["ciudades_que_fallan"] = {"Cali"}
m = Motor(JOB)
antes = m.ejecutar()
malas = {k for k, e in m.estados.items() if e in ("FAILED", "UPSTREAM_FAILED")}
reparadas = set(malas)
for t in orden_topologico(JOB):
    if any(d["task_key"] in reparadas for d in t.get("depends_on", [])):
        reparadas.add(t["task_key"])
MOTOR_FALLOS.clear()
despues = m.reparar({"ciudades": json.dumps(["Cali"])})
resultado_s1 = (antes, despues, tuple(sorted(reparadas)))''',
'''job_c = copy.deepcopy(JOB)
[t for t in job_c["tasks"] if t["task_key"] == "hay_datos"][0]["condition_task"]["right"] = "50"
ramas, estados = {True: 0, False: 0}, set()
for d in range(1, 8):
    m = Motor(job_c)
    estados.add(m.ejecutar({"fecha": f"2026-06-{d:02d}"}))
    ramas[m.resultado_condicion["hay_datos"]] += 1
resultado_s2 = (ramas[True], ramas[False], tuple(sorted(estados)))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
