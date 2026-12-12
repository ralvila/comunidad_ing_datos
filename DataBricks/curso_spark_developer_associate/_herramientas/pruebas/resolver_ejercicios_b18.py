"""Prueba de mantenimiento: rellena B18_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b18.py bloque_18_spark_connect_despliegue/B18_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''def modo_despliegue(comando):
    partes = comando.split()
    master = partes[partes.index("--master") + 1]
    modo = partes[partes.index("--deploy-mode") + 1] if "--deploy-mode" in partes else "client"
    return master, modo

resultado_m1 = tuple(modo_despliegue(c) for c in COMANDOS)''',
'''efectiva = {**DEFAULTS, **SUBMIT, **CODIGO}
resultado_m2 = tuple(sorted(efectiva.items()))''',
'''def recursos(ejecutores, nucleos, memoria_gb):
    return ejecutores * nucleos, round(ejecutores * (memoria_gb + max(0.384, 0.10 * memoria_gb)), 2)

resultado_m3 = tuple(recursos(*c) for c in CLUSTERES)''',
'''import math

def plan(datos_gb, particion_mb, ejecutores, nucleos):
    tareas = math.ceil(datos_gb * 1024 / particion_mb)
    ranuras = ejecutores * nucleos
    oleadas = math.ceil(tareas / ranuras)
    return tareas, oleadas, oleadas * ranuras - tareas

resultado_d1 = tuple(plan(*c) for c in TRABAJOS)''',
'''top = (spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")
            .select(F.explode(F.split(F.lower("value"), r"[^a-záéíóúñü]+")).alias("palabra"))
            .filter(F.length("palabra") >= 5)
            .groupBy("palabra").count()
            .orderBy(F.desc("count"), "palabra").limit(3).collect())
resultado_d2 = tuple((r["palabra"], r["count"]) for r in top)''',
'''import re

def compatible_connect(codigo):
    return not re.search(r"sparkContext|SparkContext|\\.rdd\\b|\\bsc\\.", codigo)

resultado_s1 = tuple(compatible_connect(c) for c in FRAGMENTOS)''',
'''import difflib

def columnas_faltantes(df, columnas):
    existentes = df.columns
    res = []
    for c in columnas:
        if c not in existentes:
            parecidas = difflib.get_close_matches(c, existentes, n=1)
            res.append((c, parecidas[0] if parecidas else None))
    return tuple(res)

resultado_s2 = columnas_faltantes(ventas, PEDIDAS)''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B18_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
