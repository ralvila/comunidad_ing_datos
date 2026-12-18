"""Prueba de mantenimiento: rellena B01_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b01.py bloque_01_plataforma_workspace/B01_ejercicios.ipynb
    python _herramientas/probar_notebook.py /tmp/B01_ejercicios_resuelto.ipynb
"""
import sys

from _resolver_comun import resolver

SOL = [
'''resultado_m1 = tuple(sorted((n, len(listar_archivos(f"{RUTA_LANDING}/{n}")))
                            for n, _, es_carpeta in listar_archivos(RUTA_LANDING) if es_carpeta))''',
'''p = spark.read.json(f"{RUTA_LANDING}/pedidos/").withColumn("archivo", F.col("_metadata.file_name"))
resultado_m2 = (p.select("archivo").distinct().count(), p.count(),
                p.filter(F.col("archivo") == "pedidos_2025-01-14.json").count())''',
'''(spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
      .select("*", F.col("_metadata.file_name").alias("archivo_origen"),
              F.col("_metadata.file_size").alias("tamano_archivo"),
              F.current_timestamp().alias("fecha_ingesta"))
      .write.mode("overwrite").saveAsTable(tabla("b01e_clientes_bronce")))
t = spark.table(tabla("b01e_clientes_bronce"))
resultado_m3 = (t.count(), len(t.columns), t.first()["tamano_archivo"])''',
'''prod = spark.read.json(f"{RUTA_LANDING}/productos/productos.json")
por_pais = prod.groupBy(F.col("proveedor.codigo_pais").alias("pais")).count().collect()
resultado_d1 = (tuple(sorted((r["pais"], r["count"]) for r in por_pais)),
                prod.filter(F.array_contains("etiquetas", "eco")).count())''',
'''(spark.read.json(f"{RUTA_LANDING}/pedidos/")
      .dropDuplicates(["id_pedido"])
      .select("id_pedido", F.lower("canal").alias("canal"), "estado", "descuento", F.explode("items").alias("item"))
      .select("id_pedido", "canal", "estado", "descuento", "item.id_producto", "item.cantidad", "item.precio_unitario")
      .filter("cantidad > 0")
      .write.mode("overwrite").saveAsTable(tabla("b01e_items_plata")))
t = spark.table(tabla("b01e_items_plata"))
resultado_d2 = (t.count(), t.select("id_pedido").distinct().count(),
                tuple(sorted(r[0] for r in t.select("canal").distinct().collect())))''',
'''spark.sql(f"""CREATE OR REPLACE TABLE {tabla("b01e_ingresos_canal_oro")} AS
SELECT canal, ROUND(SUM(cantidad * precio_unitario * (1 - descuento)), 2) AS ingresos
FROM {tabla("b01e_items_plata")} WHERE estado = 'completado' GROUP BY canal""")
resultado_s1 = tuple(sorted((r[0], float(r[1])) for r in spark.table(tabla("b01e_ingresos_canal_oro")).collect()))''',
'''lectores = {"csv": lambda r: spark.read.option("header", True).csv(r), "json": spark.read.json,
            "txt": spark.read.text}
filas = []
for carpeta, _, es_carpeta in listar_archivos(RUTA_LANDING):
    if es_carpeta:
        ext = listar_archivos(f"{RUTA_LANDING}/{carpeta}")[0][0].rsplit(".", 1)[1]
        filas.append((carpeta, ext, lectores[ext](f"{RUTA_LANDING}/{carpeta}").count()))
resultado_s2 = tuple(sorted(filas))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
