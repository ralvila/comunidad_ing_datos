"""Sustituye el diccionario VALORES de construir_bloque_XX_ejercicios.py por el impreso por la prueba resuelta.

Uso: python _herramientas/actualizar_valores.py 01 "{'m1': ..., ...}"
"""
import ast
import pprint
import re
import sys
from pathlib import Path

ruta = Path(__file__).parent / f"construir_bloque_{sys.argv[1]}_ejercicios.py"
valores = ast.literal_eval(sys.argv[2])
orden = sorted(valores, key=lambda k: ("mds".index(k[0]), k))
texto = "VALORES = {\n" + "".join(f"    {k!r}: {pprint.pformat(valores[k], width=110, compact=True)},\n"
                                  for k in orden) + "}\n"
s = ruta.read_text(encoding="utf-8")
s = re.sub(r"VALORES = \{\n(?:.*?\n)?\}\n", lambda _: texto, s, count=1, flags=re.S)
ruta.write_text(s, encoding="utf-8")
print(texto)
