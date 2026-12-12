"""Prueba de mantenimiento: rellena B04_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b04.py bloque_04_dataframes/B04_ejercicios.ipynb
    cp /tmp/B04_ejercicios_resuelto.ipynb bloque_04_dataframes/_tmp.ipynb
    python _herramientas/probar_notebook.py bloque_04_dataframes/_tmp.ipynb && rm bloque_04_dataframes/_tmp.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''ddl = ("id_cliente INT, nombre STRING, apellido STRING, email STRING, edad INT, pais STRING, ciudad STRING, "
       "segmento STRING, fecha_registro DATE")
df = spark.read.schema(ddl).option("header", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
resultado_m1 = df.schema.simpleString()
print(df.filter(F.col("fecha_registro").isNull()).count())''',
'''fila = ventas.filter(F.col("id_venta") == 100).first()
resultado_m2 = (fila["canal"], fila.metodo_pago, fila[ventas.columns.index("cantidad")])''',
'''resultado_m3 = [spark.range(3).dtypes[0][1], spark.createDataFrame([(1,)], ["x"]).dtypes[0][1],
                spark.createDataFrame([1], "int").dtypes[0][1], clientes.describe("edad").dtypes[1][1],
                spark.createDataFrame([(Decimal("1.5"),)], ["d"]).dtypes[0][1],
                spark.createDataFrame([(1.5,)], ["f"]).dtypes[0][1]]''',
'''n = productos.filter((F.size("etiquetas") >= 2) & F.array_contains("etiquetas", "eco")).count()
top = (productos.filter(F.col("categoria") == "Tecnología").select(F.explode("etiquetas").alias("etiqueta"))
       .groupBy("etiqueta").count().orderBy(F.desc("count"), "etiqueta").first())
resultado_d1 = (n, top["etiqueta"])''',
'''resultado_d2 = [(r[0], r[1], float(r[2])) for r in productos.groupBy("proveedor.pais")
                .agg(F.count("*").alias("n"), F.round(F.avg("precio_unitario"), 2).alias("m"))
                .orderBy(F.desc("n"), "pais").collect()]''',
'''clientes.describe().show(); clientes.summary().show()''',
'''propuesto = StructType.fromDDL(
    "id_producto INT, nombre STRING, categoria STRING, precio_unitario DECIMAL(10,2), "
    "proveedor STRUCT<nombre: STRING, pais: STRING, telefono: STRING>, etiquetas ARRAY<STRING>")
def _planos(s, pre=""):
    out = {}
    for f in s.fields:
        r = f"{pre}.{f.name}" if pre else f.name
        if isinstance(f.dataType, StructType):
            out.update(_planos(f.dataType, r))
        else:
            out[r] = f.dataType.simpleString()
    return out
def diferencias(a, b):
    pa, pb = _planos(a), _planos(b)
    return sorted((k, pa.get(k, "(falta)"), pb.get(k, "(falta)")) for k in set(pa) | set(pb) if pa.get(k) != pb.get(k))
resultado_s1 = diferencias(productos.schema, propuesto)''',
'''m = (clientes.groupBy("segmento", "pais").count().groupBy("segmento")
     .agg(F.map_from_entries(F.collect_list(F.struct("pais", "count"))).alias("paises")))
m.printSchema()
resultado_s2 = (m.filter(F.col("segmento") == "Oro").first()["paises"]["México"],
                m.filter(F.col("segmento") == "Platino").select(F.size("paises")).first()[0])''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B04_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
