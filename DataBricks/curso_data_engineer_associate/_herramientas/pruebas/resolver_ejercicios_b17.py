"""Prueba de mantenimiento: rellena B17_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''reglas = ["ALL_SUCCESS", "AT_LEAST_ONE_SUCCESS", "NONE_FAILED", "ALL_DONE", "AT_LEAST_ONE_FAILED", "ALL_FAILED"]
resultado_m1 = tuple(sorted(r for r in reglas if _cumple(r, ["EXITOSA", "OMITIDA"])))''',
'''e = correr(SPEC, {"desde": "2025-01-10"})
resultado_m2 = (e["pedidos_plata"], e["sin_datos"], spark.table(tabla(PREFIJO + "_oro_canal_web")).count())''',
'''e = correr(SPEC, {"desde": "2025-03-01"})
resultado_m3 = tuple(sorted(k for k, v in e.items() if v == "OMITIDA"))''',
'''spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_oro_canal_web')}")
s = copia(SPEC)
tarea(s, "oro_por_canal")["for_each_task"].update({"inputs": json.dumps(["app", "tienda"]), "concurrency": 1})
e = correr(s)
resultado_d1 = (e["oro_por_canal"], spark.catalog.tableExists(tabla(PREFIJO + "_oro_canal_web")),
                spark.catalog.tableExists(tabla(PREFIJO + "_oro_canal_tienda")))''',
'''s = copia(SPEC)
s["tasks"].append({"task_key": "registrar", "notebook_task": {"notebook_path": "avisar_sin_datos"},
                   "depends_on": [{"task_key": "pedidos_plata"}, {"task_key": "sin_datos"}], "run_if": "NONE_FAILED"})
resultado_d2 = (correr(s)["registrar"], correr(s, {"desde": "2025-03-01"})["registrar"])''',
'''MARCA.unlink(missing_ok=True)
s = copia(SPEC)
tarea(s, "inestable")["max_retries"] = 0
ULTIMO_SPEC = s
e1 = correr(s)
e2 = reparar()
resultado_s1 = (e1["inestable"], e1["validar"], e1["avisar_fallo"], e2["inestable"], e2["validar"], e2["avisar_fallo"])''',
'''s = copia(SPEC)
tarea(s, "inestable")["max_retries"] = 0
tarea(s, "avisar_fallo")["depends_on"] = [{"task_key": "inestable"}, {"task_key": "validar"}]
MARCA.unlink(missing_ok=True)
e = correr(s)
resultado_s2 = (e["inestable"], e["validar"], e["avisar_fallo"])''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
