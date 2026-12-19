"""Rellena un cuaderno de ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import os
import tempfile

import nbformat
from nbformat.v4 import new_code_cell


def resolver(ruta_nb, soluciones):
    nb = nbformat.read(ruta_nb, as_version=4)
    i = 0
    for c in nb.cells:
        if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
            c.source = soluciones[i]
            i += 1
    assert i == len(soluciones), (i, len(soluciones))
    # En la prueba, una comprobación fallida detiene el notebook (así falla también la ejecución en Databricks)
    if os.environ.get("CALCULAR_VALORES"):
        pos = None
    else:
        pos = next(k for k, c in enumerate(nb.cells) if c.cell_type == "code" and "def comprobar" in c.source)
    if pos is not None:
      nb.cells.insert(pos + 1, new_code_cell(
        "_comprobar_original = comprobar\n\n"
        "def comprobar(ejercicio, valor, esperado):\n"
        "    _comprobar_original(ejercicio, valor, esperado)\n"
        "    assert _huella(valor) == esperado, f'{ejercicio}: {valor!r}'"))
    # Celda final: imprime los valores obtenidos (sirven para actualizar VALORES en el constructor)
    nb.cells.append(new_code_cell(
        'print("VALORES =", {k[len("resultado_"):]: v for k, v in sorted(globals().items()) '
        'if k.startswith("resultado_")})'))
    nombre = os.path.basename(ruta_nb).replace(".ipynb", "_resuelto.ipynb")
    salida = os.path.join(tempfile.gettempdir(), nombre)
    nbformat.write(nb, salida)
    print("Notebook resuelto:", salida)
    return salida
