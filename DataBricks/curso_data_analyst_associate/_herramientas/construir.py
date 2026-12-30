"""Construye y prueba bloques. Uso: python _herramientas/construir.py 5 6 7   (sin números: todos)

Por cada bloque: ejecuta la teoría, guarda los resultados para el PDF, calcula las respuestas de los ejercicios,
comprueba el cuaderno con las soluciones de referencia y sin ellas, y escribe notebooks y PDF.
"""
import contextlib
import importlib
import io
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import nbformat  # noqa: E402

from bloque import CACHE  # noqa: E402
from configuracion import DATOS  # noqa: E402


def cargar(n):
    return importlib.import_module(f"contenido.b{n:02d}").b


def disponibles():
    return sorted(int(f.stem[1:]) for f in (Path(__file__).parent / "contenido").glob("b[0-9][0-9].py"))


class Ejecutor:
    """Ejecuta un notebook celda por celda, como lo haría Databricks (las celdas %sql pasan por ejecutar_sql)."""

    def __init__(self):
        self.g = {"__name__": "__main__"}

    def notebook(self, ruta, datos=False):
        salidas = []
        for i, c in enumerate(x for x in nbformat.read(ruta, as_version=4).cells if x.cell_type == "code"):
            buf = io.StringIO()
            if c.source == DATOS.strip("\n") and not datos:
                continue                       # los datos ya están: el bloque los acaba de crear
            try:
                with contextlib.redirect_stdout(buf):
                    if c.source.startswith("%sql"):
                        self.g["_sqldf"] = None
                        self.g["ejecutar_sql"]("", c.source[5:])
                    else:
                        exec(compile(c.source, f"celda_{i}", "exec"), self.g)
            except Exception as e:
                raise RuntimeError(f"{Path(ruta).name}, celda {i}:\n{c.source[:600]}\n→ {str(e)[:900]}") from None
            res = {"fuente": c.source, "texto": buf.getvalue(), "columnas": [], "filas": [], "total": 0}
            df = self.g.get("_sqldf")
            if c.source.startswith("%sql") and df is not None and df.columns:
                if "operationParameters" in df.columns:      # DESCRIBE HISTORY: solo las columnas útiles
                    df = df.select("version", "operation")
                elif "numFiles" in df.columns:               # DESCRIBE DETAIL
                    df = df.select("format", "name", "numFiles", "sizeInBytes")
                elif len(df.columns) > 9:
                    df = df.select(*df.columns[:9])
                filas = df.collect()
                res.update(columnas=df.columns, total=len(filas),
                             filas=[[None if v is None else _celda(v) for v in f] for f in filas[:8]])
            salidas.append(res)
        return salidas


def _celda(v):
    if isinstance(v, float):
        return f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) < 1e15 else str(v)
    t = str(v).replace("spark_catalog", "workspace")
    return t if len(t) <= 160 else t[:157] + "..."


def construir(n, ej):
    b = cargar(n)
    b.verificar()
    t0 = time.time()
    b.teoria()
    sal = ej.notebook(b.ruta_teoria, datos=True)
    por_fuente = {s["fuente"]: s for s in sal}
    cache = {"salidas": [{k: por_fuente["%sql\n" + it[1]][k] for k in ("columnas", "filas", "total")}
                         for it in b.items if it[0] == "sql"], "ejercicios": {}}
    for it in b.items:
        r = por_fuente.get("%sql\n" + it[1]) if it[0] == "sql" else None
        if r and r["columnas"] and not r["total"] and "🧱" not in it[1]:
            print(f"⚠️ Bloque {n}: resultado vacío en: {it[1][:90]!r}", file=sys.stderr)
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"b{n:02d}.json"
    f.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    tmp = Path(tempfile.gettempdir()) / f"resuelto_b{n:02d}.ipynb"
    # 1) calcular las respuestas, 2) comprobar con soluciones, 3) comprobar que en blanco no se da por bueno
    b.cuaderno(resuelto=True, destino=tmp)
    ej.g.pop("_resumen", None)
    nb = nbformat.read(tmp, as_version=4)
    for c in nb.cells:
        if c.cell_type == "code" and c.source.startswith("# ✅ Comprobación"):
            cod = c.source.split('"')[1].lower()
            c.source = f"HUELLAS = globals().get('HUELLAS', {{}}); HUELLAS['{cod}'] = _resumen('r_{cod}')"
    nbformat.write(nb, tmp)
    ej.g["HUELLAS"] = {}
    ej.notebook(tmp)
    cache["ejercicios"] = ej.g["HUELLAS"]
    assert all(v[0] > 0 for v in cache["ejercicios"].values()), ("ejercicio sin filas", cache["ejercicios"])
    f.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    b.cuaderno(resuelto=True, destino=tmp)
    ok = sum("✅ ¡" in s["texto"] for s in ej.notebook(tmp))
    b.cuaderno()
    vacio = ej.notebook(b.ruta("ejercicios.ipynb"))
    mal = sum("✅ ¡" in s["texto"] for s in vacio)
    assert ok == 7 and mal == 0, (ok, mal)
    b.guia()
    b.evaluacion()
    print(f"✅ Bloque {n:02d}: teoría sin errores, 7/7 ejercicios comprobados, PDF escritos ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or disponibles()
    os.environ.setdefault("CURSO_CARPETA", tempfile.mkdtemp(prefix="curso_analista_"))
    e = Ejecutor()
    fallos = 0
    for n in nums:
        try:
            construir(n, e)
        except Exception as error:
            fallos += 1
            print(f"❌ Bloque {n:02d}: {type(error).__name__}: {error}", flush=True)
    sys.exit(1 if fallos else 0)
