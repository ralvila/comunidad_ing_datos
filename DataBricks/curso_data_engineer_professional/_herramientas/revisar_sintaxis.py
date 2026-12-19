"""Comprueba que todas las celdas de código de los notebooks indicados son Python válido (sin ejecutarlas)."""
import ast
import sys

import nbformat

errores = 0
for ruta in sys.argv[1:]:
    nb = nbformat.read(ruta, as_version=4)
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        fuente = "\n".join(l for l in c.source.splitlines() if not l.lstrip().startswith(("%", "!")))
        try:
            ast.parse(fuente)
        except SyntaxError as e:
            errores += 1
            print(f"❌ {ruta} celda {i}: {e}")
print("✅ Sintaxis correcta" if not errores else f"{errores} errores")
sys.exit(1 if errores else 0)
