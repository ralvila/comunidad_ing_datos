"""Prueba de mantenimiento: rellena B11_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b11.py bloque_11_spark_sql/B11_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''resultado_m1 = [tuple(r) for r in spark.sql(
    "SELECT pais, COUNT(*) AS n FROM clientes GROUP BY pais HAVING COUNT(*) > 85 ORDER BY n DESC").collect()]''',
'''a = spark.sql(f"SELECT COUNT(*) FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet` WHERE canal = 'app' AND metodo_pago = 'efectivo'").first()[0]
c = spark.sql(f"SELECT * FROM csv.`{RUTA_DATOS}/csv/tiendas.csv`")
resultado_m2 = (a, len(c.columns), c.first()[0])''',
'''q = lambda s: spark.sql(s).first()[0]
resultado_m3 = tuple(q(f"SELECT COUNT(*) FROM (SELECT pais FROM clientes {op} SELECT pais FROM tiendas)")
                     for op in ["UNION ALL", "UNION", "INTERSECT", "EXCEPT"])''',
'''def contar(pais, edad_min):
    return spark.sql("SELECT COUNT(*) FROM clientes WHERE pais = :pais AND edad >= :edad",
                     args={"pais": pais, "edad": edad_min}).first()[0]

resultado_d1 = (contar("Chile", 40), contar("Perú", 60), contar("x' OR '1'='1", 0))''',
'''resultado_d2 = [tuple(r) for r in spark.sql("""
    WITH g AS (SELECT id_cliente, SUM(cantidad * precio_unitario * (1 - descuento)) AS total FROM ventas GROUP BY id_cliente)
    SELECT c.segmento, COUNT(*) AS n FROM g JOIN clientes c USING (id_cliente)
    WHERE g.total > (SELECT AVG(total) FROM g) GROUP BY c.segmento ORDER BY c.segmento""").collect()]''',
'''try:
    otra = spark.newSession()
    print(otra.catalog.tableExists("ventas"))
except Exception as e:
    print("newSession no disponible:", type(e).__name__)''',
'''t = f"{ESQ}.b11e_pagos"
spark.sql(f"DROP TABLE IF EXISTS {t}")
spark.sql(f"CREATE TABLE {t} AS SELECT metodo_pago, COUNT(*) AS n FROM ventas GROUP BY metodo_pago")
spark.sql(f"INSERT INTO {t} VALUES ('cripto', 0)")
r = spark.sql(f"SELECT COUNT(*) AS filas, SUM(n) AS s FROM {t}").first()
tipo = spark.sql(f"DESCRIBE EXTENDED {t}").filter("col_name = 'Type'").first()["data_type"]
spark.sql(f"DROP TABLE {t}")
resultado_s1 = (r["filas"], r["s"], tipo, spark.catalog.tableExists(t))''',
'''q = lambda s: spark.sql(s).first()[0]
resultado_s2 = (
    q("""SELECT COUNT(*) FROM productos p WHERE NOT EXISTS (SELECT 1 FROM ventas v WHERE v.id_producto = p.id_producto
         AND v.canal = 'app' AND to_date(to_timestamp(v.fecha_hora)) BETWEEN '2025-12-01' AND '2025-12-07')"""),
    q("SELECT COUNT(*) FROM clientes WHERE id_cliente NOT IN (SELECT id_tienda FROM ventas)"),
    q("SELECT COUNT(*) FROM clientes c WHERE NOT EXISTS (SELECT 1 FROM ventas v WHERE v.id_tienda = c.id_cliente)"))''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B11_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
