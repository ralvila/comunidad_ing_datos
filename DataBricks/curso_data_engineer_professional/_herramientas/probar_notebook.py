"""
Ejecuta localmente (con pyspark) todas las celdas de código de un notebook del curso.
Las líneas `%run ../00_inicio/00_configuracion` se sustituyen por el código de configuración.

Uso: python _herramientas/probar_notebook.py bloque_01_.../B01_teoria_fundamentos.ipynb
"""
import os
import sys
from pathlib import Path

import nbformat

RAIZ = Path(__file__).resolve().parents[1]
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)   # los workers usan el mismo Python (pyarrow)


def celdas_codigo(ruta):
    nb = nbformat.read(ruta, as_version=4)
    return [c.source for c in nb.cells if c.cell_type == "code"]


def main(ruta_nb):
    ruta_nb = Path(ruta_nb).resolve()
    os.chdir(ruta_nb.parent)
    entorno = {"__name__": "__main__"}
    for i, src in enumerate(celdas_codigo(ruta_nb), 1):
        if src.strip().startswith("%run"):
            destino = (ruta_nb.parent / src.strip().split()[1]).resolve().with_suffix(".ipynb")
            for sub in celdas_codigo(destino):
                exec(compile(sub, str(destino), "exec"), entorno)
            continue
        if src.strip().startswith("%pip"):
            print(f"\n────── celda {i} (se omite en local: {src.strip().splitlines()[-1]}) ──────")
            continue
        print(f"\n────── celda {i} ──────")
        exec(compile(src, f"celda_{i}", "exec"), entorno)
    print("\n✅ Todas las celdas se ejecutaron sin errores.")


if __name__ == "__main__":
    main(sys.argv[1])
