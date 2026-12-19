"""Prueba de mantenimiento: rellena B24_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"DROP TABLE IF EXISTS {T['dim_cliente']}")
desc = {"id_cliente": "?", "nombre": "Desconocido", "ciudad": "Desconocida", "segmento": "Desconocido"}
cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente", desc)
n2 = cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente")
d = spark.table(T["dim_cliente"])
resultado_m1 = (d.count(), d.agg(F.max("sk_cliente")).first()[0],
                d.filter("id_cliente = 'C04'").first().sk_cliente, n2)''',
'''f = dimension_fecha(date(2026, 1, 1), date(2026, 3, 31))
resultado_m2 = (f.count(), f.filter("es_fin_de_semana").count(),
                f.filter("fecha = '2026-02-14'").first().sk_fecha, f.select("mes").distinct().count())''',
'''c = spark.table(T["pedidos_crudos"])
p = c.groupBy("id_pedido").agg(F.first("envio_pedido").alias("envio"), F.count("*").alias("lineas"))
resultado_m3 = (c.agg(F.sum("envio_pedido")).first()[0], p.agg(F.sum("envio")).first()[0],
                p.filter("lineas > 1").count())''',
'''construir_estrella()
cat = (spark.table(T["fact_ventas"]).join(spark.table(T["dim_producto"]), "sk_producto")
       .groupBy("categoria").agg(F.sum("importe").alias("i")).orderBy("categoria").collect())
resultado_d1 = (tuple((r.categoria, r.i) for r in cat),
                spark.table(T["fact_ventas"]).filter("sk_cliente = -1").count(),
                verificar_fk(T["fact_ventas"], "sk_producto", T["dim_producto"]))''',
'''nuevo = spark.createDataFrame([("C99", "Gina Rojas", "Cali", "mayorista")], spark.table(T["clientes_crm"]).schema)
cargar_dimension(spark.table(T["clientes_crm"]).unionByName(nuevo), T["dim_cliente"], "id_cliente", "sk_cliente")
construir_hechos().createOrReplaceTempView("h_d2")
spark.sql(f"""MERGE INTO {T['fact_ventas']} t USING h_d2 s ON t.id_pedido = s.id_pedido AND t.linea = s.linea
              WHEN MATCHED AND t.sk_cliente = -1 THEN UPDATE SET t.sk_cliente = s.sk_cliente""")
cali = (spark.table(T["fact_ventas"]).join(spark.table(T["dim_cliente"]), "sk_cliente")
        .filter("ciudad = 'Cali'").agg(F.sum("importe")).first()[0])
resultado_d2 = (spark.table(T["dim_cliente"]).filter("id_cliente = 'C99'").first().sk_cliente,
                spark.table(T["fact_ventas"]).filter("sk_cliente = -1").count(), cali)''',
'''construir_estrella()
y = f"""
version: 1.1
source: {T['fact_ventas']}
joins:
  - name: cliente
    source: {T['dim_cliente']}
    on: source.sk_cliente = cliente.sk_cliente
dimensions:
  - name: segmento
    expr: cliente.segmento
measures:
  - name: ingresos
    expr: SUM(importe)
  - name: pedidos
    expr: COUNT(DISTINCT id_pedido)
  - name: ticket
    expr: ROUND(MEASURE(ingresos) / MEASURE(pedidos))
"""
err = crear_metric_view("metricas_s1", y)
filas = consultar_metricas("metricas_s1", ["segmento"], ["ingresos", "pedidos", "ticket"]).collect()
resultado_s1 = (tuple(err), tuple((r.segmento, r.ingresos, r.pedidos, int(r.ticket)) for r in filas))''',
'''construir_estrella()
mv = T["oro_ventas_mes"]
crear_vista_materializada(mv, f"""SELECT d.anio_mes, SUM(f.importe) AS ingresos FROM {T['fact_ventas']} f
                                  JOIN {T['dim_fecha']} d ON f.sk_fecha = d.sk_fecha GROUP BY d.anio_mes""")
spark.sql(f"INSERT INTO {T['fact_ventas']} VALUES (42, 1, 20260315, 1, 4, 2, 240000, 160000)")
antes = spark.table(mv).count()
refrescar(mv)
resultado_s2 = (antes, spark.table(mv).count(), spark.table(mv).filter("anio_mes = '2026-03'").first().ingresos,
                VISTAS_MAT[mv]["refrescos"])''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
