"""Prueba de mantenimiento: rellena B03_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b03.py bloque_03_entorno_desarrollo/B03_ejercicios.ipynb
    cp /tmp/B03_ejercicios_resuelto.ipynb bloque_03_entorno_desarrollo/_tmp.ipynb
    python _herramientas/probar_notebook.py bloque_03_entorno_desarrollo/_tmp.ipynb && rm bloque_03_entorno_desarrollo/_tmp.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''resultado_m1 = {"spark.sql.shuffle.partitions": "R", "spark.executor.memory": "E", "spark.sql.session.timeZone": "R",
                "spark.driver.memory": "E", "spark.sql.autoBroadcastJoinThreshold": "R", "spark.executor.cores": "E",
                "spark.sql.ansi.enabled": "R", "spark.master": "E"}''',
'''resultado_m2 = (1, 3, 20, "sc://localhost:15002")''',
'''lc = lambda p: spark.read.option("header", True).option("inferSchema", True).csv(p)
resultado_m3 = (lc(f"{RUTA_DATOS}/csv/ventas.csv").count(), spark.read.json(f"{RUTA_DATOS}/json/productos.json").count(),
                spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt").count(), len(lc(f"{RUTA_DATOS}/csv/clientes.csv").columns))''',
'''import pandas as pd
tiendas = spark.createDataFrame(pd.read_excel(f"{RUTA_DATOS}/excel/tiendas.xlsx"))
resultado_d1 = [tuple(r) for r in ventas.filter(F.col("canal") == "tienda").join(tiendas, "id_tienda")
                .groupBy("pais").count().orderBy(F.desc("count"), "pais").collect()]''',
'''resultado_d2 = [tuple(r) for r in spark.sql(f"""
    SELECT metodo_pago, COUNT(*) AS ventas FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet`
    WHERE cantidad >= 3 GROUP BY metodo_pago ORDER BY ventas DESC, metodo_pago""").collect()]''',
'''orig = spark.conf.get("spark.sql.shuffle.partitions")
spark.conf.set("spark.sql.shuffle.partitions", "16")
print(ventas.groupBy("canal").count().select(F.spark_partition_id()).distinct().count())
spark.conf.set("spark.sql.shuffle.partitions", orig)''',
'''orig_tz = spark.conf.get("spark.sql.session.timeZone")
spark.conf.set("spark.sql.session.timeZone", "UTC")
utc = ventas.filter(F.to_date("fecha_hora") == "2025-01-01").count()
bog = ventas.filter(F.to_date(F.from_utc_timestamp("fecha_hora", "America/Bogota")) == "2025-01-01").count()
spark.conf.set("spark.sql.session.timeZone", orig_tz)
resultado_s1 = (utc, bog)''',
'''import pandas as pd
def leer(ruta):
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".csv":
        return spark.read.option("header", True).option("inferSchema", True).csv(ruta)
    if ext == ".json":
        return spark.read.json(ruta)
    if ext == ".parquet":
        return spark.read.parquet(ruta)
    if ext == ".txt":
        return spark.read.text(ruta)
    if ext == ".xlsx":
        return spark.createDataFrame(pd.read_excel(ruta))
    raise ValueError(ext)
archivos = []
for raiz, dirs, nombres in os.walk(RUTA_DATOS):
    dirs[:] = [d for d in dirs if not d.endswith(".parquet") and not d.startswith("_")]
    for n in nombres:
        if os.path.splitext(n)[1] in {".csv", ".json", ".parquet", ".txt", ".xlsx"}:
            archivos.append((n, os.path.join(raiz, n)))
    for d in os.listdir(raiz):
        if d.endswith(".parquet") and os.path.isdir(os.path.join(raiz, d)):
            archivos.append((d, os.path.join(raiz, d)))
resultado_s2 = sorted((n, leer(p).count()) for n, p in archivos)
print(resultado_s2)''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B03_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
