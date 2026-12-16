"""Prueba de mantenimiento: rellena B16_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''resultado_m1 = tuple(tuple(n) for n in orden_topologico(SPEC_E))''',
'''sim = simular(SPEC_E, DURACIONES_E)
resultado_m2 = (max(r["fin"] for r in sim),
                max(sum(1 for r in sim if r["inicio"] <= x["inicio"] < r["fin"]) for x in sim))''',
'''sim = simular(SPEC_E, DURACIONES_E, fallos={"dim_productos": 1})
resultado_m3 = (tuple(sorted(r["tarea"] for r in sim if r["estado"] == "OMITIDA")),
                sum(r["estado"] == "EXITOSA" for r in sim))''',
'''sim = simular(SPEC_E, DURACIONES_E)
fin = {r["tarea"]: r["fin"] for r in sim}
deps = {x["task_key"]: [d["task_key"] for d in x.get("depends_on", [])] for x in SPEC_E["tasks"]}
k = sorted(fin, key=lambda x: (-fin[x], x))[0]
camino = [k]
while deps[k]:
    k = max(deps[k], key=lambda d: fin[d])
    camino.append(k)
resultado_d1 = tuple(reversed(camino))''',
'''def nt(k, *d):
    return {"task_key": k, "notebook_task": {"notebook_path": k}, "depends_on": [{"task_key": x} for x in d]}
SPEC = {"name": NOMBRE_JOB, "max_concurrent_runs": 1,
        "parameters": [{"name": k, "default": v} for k, v in PARAMETROS.items()],
        "tasks": [nt("bronce_pedidos"), nt("clientes_plata"), nt("pedidos_plata", "bronce_pedidos"),
                  nt("oro_ventas", "pedidos_plata", "clientes_plata"), nt("validar", "oro_ventas")]}
estados = ejecutar_job(crear_job(SPEC)) if EN_DATABRICKS else ejecutar_local(SPEC, PARAMETROS)
oro = spark.table(tabla(PREFIJO + "_oro_ventas"))
resultado_d2 = (tuple(sorted(estados.items())), oro.count(), round(oro.agg(F.sum("ventas")).first()[0], 2))''',
'''spec = json.loads(json.dumps(SPEC))
spec["tasks"].append({"task_key": "avisar", "notebook_task": {"notebook_path": "avisar_fallo"},
                      "depends_on": [{"task_key": "validar"}], "run_if": "AT_LEAST_ONE_FAILED"})
if EN_DATABRICKS:
    jid = crear_job(spec)
    e1 = ejecutar_job(jid, {"forzar_fallo": "si"}); e2 = ejecutar_job(jid, {"forzar_fallo": "no"})
else:
    e1 = ejecutar_local(spec, {**PARAMETROS, "forzar_fallo": "si"}); e2 = ejecutar_local(spec, PARAMETROS)
resultado_s1 = (e1["avisar"], e2["avisar"])''',
'''spec = json.loads(json.dumps(SPEC_E))
for x in spec["tasks"]:
    if x["task_key"] == "limpiar_ventas":
        x.update({"max_retries": 2, "min_retry_interval_millis": 60000})
s1 = simular(spec, DURACIONES_E, {"limpiar_ventas": 2}); s2 = simular(spec, DURACIONES_E, {"limpiar_ventas": 3})
h = lambda s: next(r["estado"] for r in s if r["tarea"] == "hechos")
resultado_s2 = (max(r["fin"] for r in s1), h(s1), max(r["fin"] for r in s2), h(s2))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
