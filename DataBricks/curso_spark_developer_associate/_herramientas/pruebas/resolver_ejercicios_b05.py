"""Prueba de mantenimiento: rellena B05_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b05.py bloque_05_transformaciones_basicas/B05_ejercicios.ipynb
    cp /tmp/B05_ejercicios_resuelto.ipynb bloque_05_transformaciones_basicas/_tmp.ipynb
    python _herramientas/probar_notebook.py bloque_05_transformaciones_basicas/_tmp.ipynb && rm bloque_05_transformaciones_basicas/_tmp.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''df_final = (ventas.withColumnRenamed("canal", "canal_venta").withColumnRenamed("canal", "x")
            .drop("no_existe", "descuento").withColumn("cantidad", F.col("cantidad").cast("long"))
            .withColumn("neto", F.lit(0)))
resultado_m1 = df_final.columns''',
'''a = ventas.filter((F.col("descuento") > 0) & (F.col("canal") == "tienda")).count()
b = clientes.filter(F.col("edad").isNull() | (F.col("edad") > 70)).count()
c = ventas.filter(~F.col("metodo_pago").isin("efectivo", "transferencia") & F.col("precio_unitario").between(100, 500)).count()
resultado_m2 = (a, b, c)''',
'''resultado_m3 = (clientes.dropna().count(), clientes.dropna(thresh=8).count(),
                clientes.dropna(subset=["edad"]).count(), clientes.fillna(0).filter(F.col("email").isNull()).count())''',
'''sucio = spark.createDataFrame([(x,) for x in ["10", "20", "x", "3.5", "-4", None, "abc", "8"]], "valor STRING")
t = sucio.select("valor", F.expr("try_cast(valor AS INT)").alias("n"))
resultado_d1 = (t.agg(F.sum("n")).first()[0], t.filter(F.col("valor").isNotNull() & F.col("n").isNull()).count())''',
'''top5 = [r[0] for r in clientes.orderBy(F.desc("edad"), "id_cliente").limit(5).collect()]
jovenes = [r[0] for r in clientes.orderBy(F.col("edad").asc_nulls_last(), F.desc("id_cliente")).limit(3).collect()]
por_defecto = [r[0] for r in clientes.orderBy("edad", "id_cliente").limit(2).collect()]
resultado_d2 = (top5, jovenes, por_defecto)''',
'''clientes.dropDuplicates(["pais"]).select("pais", "id_cliente").orderBy("pais").show()''',
'''mediana = int(clientes.approxQuantile("edad", [0.5], 0.0)[0])
clientes_limpios = (clientes.fillna({"email": "sin_email", "edad": mediana}).filter(F.col("edad") <= 75)
                    .dropDuplicates(["nombre", "apellido", "pais", "edad"]))
resultado_s1 = (clientes_limpios.count(), round(clientes_limpios.agg(F.avg("edad")).first()[0], 2))''',
'''q1, q3 = ventas.approxQuantile("precio_unitario", [0.25, 0.75], 0.0)
limite = q3 + 1.5 * (q3 - q1)
atipicos = ventas.filter(F.col("precio_unitario") > limite).count()
resultado_s2 = (q1, q3, atipicos, round(100 * atipicos / ventas.count(), 2))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B05_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
