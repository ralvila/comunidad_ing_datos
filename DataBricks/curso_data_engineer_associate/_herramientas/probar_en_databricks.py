"""
Prueba notebooks del curso en un workspace de Databricks (por ejemplo, Free Edition) con cómputo serverless.

1. Sube la carpeta datos/ y los notebooks indicados a /Workspace/Users/<usuario>/_pruebas_curso_de/ (misma estructura
   que el repositorio, así la celda de configuración encuentra los datos).
2. Lanza una ejecución única (runs/submit) por notebook, en paralelo, y espera el resultado.

Requiere las variables de entorno DATABRICKS_HOST y DATABRICKS_TOKEN.

Uso (desde la raíz del curso):
    python _herramientas/probar_en_databricks.py bloque_01_*/B01_teoria_*.ipynb bloque_01_*/B01_ejercicios.ipynb
    python _herramientas/probar_en_databricks.py --resolver bloque_01_*/B01_ejercicios.ipynb   # con soluciones
    python _herramientas/probar_en_databricks.py --valores bloque_05_*/B05_ejercicios.ipynb     # calcula VALORES
    python _herramientas/probar_en_databricks.py --salida <run_id>                              # salida de un run

Con --valores, rellena las soluciones sin comprobaciones estrictas, ejecuta y escribe en
_herramientas/construir_bloque_XX_ejercicios.py los valores obtenidos (con actualizar_valores.py).
"""
import base64 as _b64
import re
import urllib.parse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HOST = os.environ["DATABRICKS_HOST"].rstrip("/")
HOST = HOST if HOST.startswith("http") else "https://" + HOST
TOKEN = os.environ["DATABRICKS_TOKEN"]


def api(metodo, ruta, cuerpo=None):
    req = urllib.request.Request(HOST + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{metodo} {ruta}: {e.code} {e.read()[:400]}") from None


def subir(local, remoto, formato):
    api("POST", "/api/2.0/workspace/import", {"path": remoto, "format": formato, "overwrite": True,
                                              "content": base64.b64encode(Path(local).read_bytes()).decode()})


def salida_run(run_id):
    """Devuelve [(indice, texto)] con la salida de cada celda de un run de notebook."""
    r = api("GET", f"/api/2.2/jobs/runs/get?run_id={run_id}")
    tid = r["tasks"][0]["run_id"] if "tasks" in r else run_id
    e = api("GET", f"/api/2.0/jobs/runs/export?run_id={tid}&views_to_export=CODE")
    m = re.search(r"__DATABRICKS_NOTEBOOK_MODEL = '([^']+)'", e["views"][0]["content"])
    modelo = json.loads(urllib.parse.unquote(_b64.b64decode(m.group(1)).decode()))
    out = []
    for i, cmd in enumerate(modelo["commands"]):
        d = (cmd.get("results") or {}).get("data")
        txt = " ".join(x.get("data", "") if isinstance(x, dict) else str(x) for x in d) if isinstance(d, list) else str(d)
        if txt and txt != "None":
            out.append((i, txt))
    return out


def main(args):
    if args and args[0] == "--salida":
        for i, t in salida_run(int(args[1])):
            print(f"--- celda {i}\n{t[:3000]}")
        return
    valores = "--valores" in args
    resolver = "--resolver" in args or valores
    notebooks = [Path(a).resolve() for a in args if not a.startswith("--")]
    usuario = api("GET", "/api/2.0/preview/scim/v2/Me")["userName"]
    base = f"/Workspace/Users/{usuario}/_pruebas_curso_de"
    carpetas = {base + "/" + str(p.parent.relative_to(RAIZ)) for p in (RAIZ / "datos").rglob("*") if p.is_file()}
    carpetas |= {f"{base}/{nb.parent.relative_to(RAIZ)}" for nb in notebooks}
    for c in sorted(carpetas):
        api("POST", "/api/2.0/workspace/mkdirs", {"path": c})
    for p in (RAIZ / "datos").rglob("*"):
        if p.is_file():
            subir(p, f"{base}/{p.relative_to(RAIZ)}", "AUTO")
    corridas = {}
    for nb in notebooks:
        origen = nb
        if resolver:  # rellena las soluciones de referencia (pruebas/resolver_ejercicios_bXX.py)
            codigo = nb.name[1:3]
            entorno = dict(os.environ, **({"CALCULAR_VALORES": "1"} if valores else {}))
            subprocess.run([sys.executable, str(RAIZ / "_herramientas" / "pruebas" / f"resolver_ejercicios_b{codigo}.py"),
                            str(nb)], check=True, capture_output=True, env=entorno)
            origen = Path(tempfile.gettempdir()) / f"{nb.stem}_resuelto.ipynb"
        remoto = f"{base}/{nb.parent.relative_to(RAIZ)}/{nb.stem}"
        subir(origen, remoto, "JUPYTER")
        r = api("POST", "/api/2.2/jobs/runs/submit", {
            "run_name": f"prueba {nb.stem}", "tasks": [{"task_key": "t", "notebook_task": {"notebook_path": remoto}}]})
        corridas[nb.name] = r["run_id"]
        print(f"▶ {nb.name}: run {r['run_id']}")
    fallos = 0
    pendientes = dict(corridas)
    while pendientes:
        time.sleep(15)
        for nombre, rid in list(pendientes.items()):
            run = api("GET", f"/api/2.2/jobs/runs/get?run_id={rid}")
            estado = run["state"]
            if estado.get("life_cycle_state") in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
                del pendientes[nombre]
                ok = estado.get("result_state") == "SUCCESS"
                dur = run.get("run_duration", 0) / 1000
                print(f"{'✅' if ok else '❌'} {nombre}: {estado.get('result_state')} ({dur:.0f} s) {run.get('run_page_url', '')}")
                if ok and valores:
                    linea = next((t for _, t in salida_run(rid) if t.startswith("VALORES =")), None)
                    if linea:
                        lit = linea.split("=", 1)[1].strip()
                        subprocess.run([sys.executable, str(RAIZ / "_herramientas" / "actualizar_valores.py"),
                                        nombre[1:3], lit], check=True)
                        print("   VALORES actualizados:", lit[:300])
                if not ok:
                    fallos += 1
                    tarea = run["tasks"][0]["run_id"]
                    salida = api("GET", f"/api/2.2/jobs/runs/get-output?run_id={tarea}")
                    print("   ", salida.get("error", ""))
                    print("   ", (salida.get("error_trace") or "")[-1500:])
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
