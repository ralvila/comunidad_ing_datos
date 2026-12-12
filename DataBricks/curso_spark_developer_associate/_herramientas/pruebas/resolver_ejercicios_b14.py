"""Prueba de mantenimiento: rellena B14_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b14.py bloque_14_arquitectura_ejecucion/B14_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''qs = [ventas.filter("cantidad > 2").select("canal", "cantidad"),
      ventas.groupBy("metodo_pago").count(),
      ventas.orderBy("precio_unitario"),
      ventas.filter("canal = 'app'").union(ventas.filter("canal = 'tienda'")),
      ventas.select("metodo_pago").distinct()]
resultado_m1 = tuple("Exchange" in plan_texto(q, "simple") for q in qs)''',
'''r8 = ventas.repartition(8)
resultado_m2 = (particiones(r8), particiones(r8.coalesce(3)), particiones(r8.coalesce(16)))''',
'''q = (ventas.withColumn("x", F.lit(2) * F.lit(3))
           .filter("cantidad > 1").filter("canal = 'web'").select("id_venta", "x"))
t = plan_texto(q)
an, op = seccion(t, "Analyzed Logical Plan"), seccion(t, "Optimized Logical Plan")
resultado_m3 = (len(re.findall(r"\\bFilter\\b", an)), len(re.findall(r"\\bFilter\\b", op)), "6 AS x" in op)''',
'''import math
resultado_d1 = (math.ceil(10 * 1024 / 128), 200, math.ceil(3 * 1024 / 64))''',
'''def es_valida(construir):
    try:
        construir().columns
        return True
    except Exception:
        return False

resultado_d2 = (es_valida(lambda: ventas.select("canal")), es_valida(lambda: ventas.select("pais")),
                es_valida(lambda: ventas.filter("cantidad > 0")))''',
'''print("D3 se responde en la Spark UI")''',
'''q1 = ventas.join(clientes.hint("merge"), "id_cliente").groupBy("pais").count().orderBy(F.desc("count"))
q2 = ventas.join(F.broadcast(clientes), "id_cliente").groupBy("pais").count().orderBy(F.desc("count"))
p1, p2 = plan_texto(q1, "simple"), plan_texto(q2, "simple")
resultado_s1 = (p1.count("hashpartitioning("), p1.count("rangepartitioning("), p2.count("hashpartitioning("))''',
'''import math, statistics
t = [50, 60, 55, 70, 1200, 65, 58, 300, 62, 61]
med = statistics.median(t)
idx = [i for i, x in enumerate(t) if x > 5 * med and x > 256]
resultado_s2 = (idx, math.ceil(max(t) / 64))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B14_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
