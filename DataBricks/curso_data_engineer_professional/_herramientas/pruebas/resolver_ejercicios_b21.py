"""Prueba de mantenimiento: rellena B21_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''b = cargar()
d = resolver(b, "dev", usuario="luis.perez@empresa.com")["resources"]["jobs"]["ventas_diarias"]
p = resolver(b, "prod")["resources"]["jobs"]["ventas_diarias"]
resultado_m1 = (d["name"], p["name"], d["schedule"]["pause_status"])''',
'''b = cargar()
b["resources"]["jobs"]["ventas_diarias"]["tasks"].append({"task_key": "ingestar", "notebook_task": {"notebook_path": "x"}})
b["resources"]["pipelines"]["ventas_plata"]["schema"] = "${var.esquema_plata}"
b["targets"]["prod"]["default"] = True
resultado_m2 = tuple(sorted(validar(b)))''',
'''b = cargar()
cat = lambda f: f["resources"]["pipelines"]["ventas_plata"]["catalog"]
r = [cat(resolver(b, "dev")), cat(resolver(b, "prod"))]
os.environ["BUNDLE_VAR_catalogo"] = "env_ventas"
r.append(cat(resolver(b, "prod")))
r.append(cat(resolver(b, "prod", variables={"catalogo": "cli_ventas"})))
del os.environ["BUNDLE_VAR_catalogo"]
resultado_m3 = tuple(r)''',
'''b = cargar()
desplegar(b, "dev")
b2 = cargar()
b2["resources"]["jobs"]["limpieza"] = {"name": "limpieza-semanal",
                                      "tasks": [{"task_key": "borrar", "notebook_task": {"notebook_path": "../src/b.ipynb"}}]}
del b2["resources"]["pipelines"]
b2["resources"]["jobs"]["ventas_diarias"]["schedule"]["timezone_id"] = "UTC"
resultado_d1 = tuple(c for c in plan(b2, "dev") if c[0] != "skip")''',
'''b = cargar()
try:
    resolver(b, "prod", rama="develop")
    fallo = False
except ValueError:
    fallo = True
resultado_d2 = (fallo, resolver(b, "prod", rama="develop", force=True)["resources"]["jobs"]["ventas_diarias"]["name"])''',
'''b = cargar()
cfg = {**resolver(b, "prod")["resources"]["jobs"]["ventas_diarias"], "name": "ventas manual"}
vincular("prod", "jobs.ventas_diarias", 555, cfg)
acc = dict((k, a) for a, k in plan(b, "prod"))["jobs.ventas_diarias"]
desplegar(b, "prod")
e = ESTADO["prod"]["jobs.ventas_diarias"]
resultado_s1 = (acc, e["id"], e["config"]["name"])''',
'''b = cargar()
desplegar(b, "prod")
jid = next(j["job_id"] for j in api("GET", "/api/2.2/jobs/list", target="prod")["jobs"]
           if j["settings"]["name"] == "ventas-diarias")
res = []
for c in ("prod_ventas", "prod_ventas_ajustes", "prod_ventas"):
    rid = api("POST", "/api/2.2/jobs/run-now", {"job_id": jid, "job_parameters": {"catalogo": c}}, target="prod")["run_id"]
    r = api("GET", "/api/2.2/jobs/runs/get", {"run_id": rid})
    res.append((r["job_parameters"]["catalogo"], r["state"]["result_state"]))
resultado_s2 = (tuple(res), api("POST", "/api/2.2/jobs/run-now", {"job_id": 999}, target="prod")["error_code"])''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
