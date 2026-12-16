"""Prueba de mantenimiento: rellena B19_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''DBX_YML = """
bundle:
  name: inventario
include:
  - resources/*.yml
targets:
  dev:
    mode: development
    default: true
"""
JOB_YML = """
resources:
  jobs:
    carga:
      name: carga_inventario
      tasks:
        - task_key: leer
          notebook_task:
            notebook_path: ../src/leer.py
"""
LEER = "# Databricks notebook source\\nprint('hola')\\n"
escribir_bundle(PROYECTO, {"databricks.yml": DBX_YML, "resources/carga.job.yml": JOB_YML, "src/leer.py": LEER})
c = validar_bundle(PROYECTO, usuario=ANA)
job = c["resources"]["jobs"]["carga"]
resultado_m1 = (job["name"], c["workspace"]["root_path"], job["tasks"][0]["notebook_task"]["notebook_path"])''',
'''DBX_YML = """
bundle:
  name: inventario
include:
  - resources/*.yml
variables:
  esquema:
    default: inv_dev
targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
    workspace:
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    variables:
      esquema: inv
"""
JOB_YML = """
resources:
  jobs:
    carga:
      name: carga_inventario
      parameters:
        - name: esquema
          default: ${var.esquema}
      tasks:
        - task_key: leer
          notebook_task:
            notebook_path: ../src/leer.py
"""
escribir_bundle(PROYECTO, {"databricks.yml": DBX_YML, "resources/carga.job.yml": JOB_YML, "src/leer.py": LEER})
d, p = validar_bundle(PROYECTO, "dev", usuario=ANA), validar_bundle(PROYECTO, "prod", usuario=ANA)
resultado_m2 = (d["variables"]["esquema"], p["variables"]["esquema"], p["workspace"]["root_path"],
                p["resources"]["jobs"]["carga"]["name"])''',
'''e = {"BUNDLE_VAR_esquema": "inv_env"}
v1 = validar_bundle(PROYECTO, "prod", entorno=e, usuario=ANA)["variables"]["esquema"]
v2 = validar_bundle(PROYECTO, "prod", entorno=e, variables={"esquema": "inv_cli"}, usuario=ANA)["variables"]["esquema"]
ruta = PROYECTO / ".databricks" / "bundle" / "dev" / "variable-overrides.json"
ruta.parent.mkdir(parents=True, exist_ok=True)
ruta.write_text(json.dumps({"esquema": "inv_local"}))
v3 = validar_bundle(PROYECTO, "dev", usuario=ANA)["variables"]["esquema"]
ruta.unlink()
resultado_m3 = (v1, v2, v3)''',
'''ruta_job = PROYECTO / "resources" / "carga.job.yml"
y = yaml.safe_load(ruta_job.read_text())
y["resources"]["jobs"]["carga"]["schedule"] = {"quartz_cron_expression": "0 0 5 * * ?", "timezone_id": "UTC",
                                               "pause_status": "UNPAUSED"}
ruta_job.write_text(yaml.safe_dump(y, sort_keys=False))
d, p = validar_bundle(PROYECTO, "dev", usuario=ANA), validar_bundle(PROYECTO, "prod", usuario=ANA)
resultado_d1 = (d["resources"]["jobs"]["carga"]["schedule"]["pause_status"],
                p["resources"]["jobs"]["carga"]["schedule"]["pause_status"],
                tuple(sorted(d["resources"]["jobs"]["carga"].get("tags", {}).items())))''',
'''y = yaml.safe_load(ruta_job.read_text())
y["resources"]["jobs"]["carga"]["tags"] = {"equipo": "datos"}
ruta_job.write_text(yaml.safe_dump(y, sort_keys=False))
ruta_dbx = PROYECTO / "databricks.yml"
conf = yaml.safe_load(ruta_dbx.read_text())
conf["targets"]["prod"]["resources"] = {"jobs": {"carga": {"max_concurrent_runs": 1, "tags": {"entorno": "prod"}}}}
ruta_dbx.write_text(yaml.safe_dump(conf, sort_keys=False))
d, p = validar_bundle(PROYECTO, "dev", usuario=ANA), validar_bundle(PROYECTO, "prod", usuario=ANA)
jp, jd = p["resources"]["jobs"]["carga"], d["resources"]["jobs"]["carga"]
resultado_d2 = (tuple(sorted(jp["tags"].items())), jp.get("max_concurrent_runs"), jd.get("max_concurrent_runs"),
                tuple(t["task_key"] for t in jp["tasks"]))''',
'''(PROYECTO / "resources" / "limpieza.pipeline.yml").write_text("""
resources:
  pipelines:
    limpieza:
      name: limpieza_inv
      serverless: true
      catalog: workspace
      schema: ${var.esquema}
""")
conf = yaml.safe_load(ruta_dbx.read_text())
conf["targets"]["staging"] = {"workspace": {"root_path": "/Workspace/Shared/.bundle/${bundle.name}/staging"},
                              "variables": {"esquema": "inv_stg"}}
ruta_dbx.write_text(yaml.safe_dump(conf, sort_keys=False))
d, s = validar_bundle(PROYECTO, "dev", usuario=ANA), validar_bundle(PROYECTO, "staging", usuario=ANA)
pd, ps = d["resources"]["pipelines"]["limpieza"], s["resources"]["pipelines"]["limpieza"]
resultado_s1 = (pd["name"], pd.get("development"), ps["name"], ps["schema"],
                tuple(sorted(yaml.safe_load(ruta_dbx.read_text())["targets"])))''',
'''filas = []
for t in sorted(yaml.safe_load(ruta_dbx.read_text())["targets"]):
    c = validar_bundle(PROYECTO, t, usuario=ANA)
    j = c["resources"]["jobs"]["carga"]
    filas.append((t, j["name"], j["schedule"]["pause_status"], c["variables"]["esquema"], c["workspace"]["root_path"]))
try:
    validar_bundle(PROYECTO, "qa", usuario=ANA)
    mensaje = None
except ValueError as e:
    mensaje = str(e)
resultado_s2 = tuple(filas) + (mensaje,)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
