"""Prueba de mantenimiento: rellena B12_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''g = gateway()
pipeline_ingesta()
qb = ingesta_por_cursor()
resultado_m1 = (g, spark.table(T["clientes"]).count(), qb)''',
'''cambios_en_origen(1)
g = gateway()
pipeline_ingesta()
cl = spark.table(T["clientes"])
resultado_m2 = (g, cl.count(), cl.filter("id_cliente = 3").first().ciudad)''',
'''r = consulta_origen("SELECT count(*) AS n, round(sum(monto), 1) AS total FROM pedidos WHERE id_cliente = 9").first()
resultado_m3 = (r.n, r.total, _ESTADO["transferidas"])''',
'''n = ingesta_por_cursor()
destino = spark.table(T["pedidos_qb"])
fantasmas = destino.join(leer_tabla_origen("pedidos"), "id_pedido", "left_anti").count()
resultado_d1 = (n, destino.filter("id_pedido = 3").first().monto, fantasmas)''',
'''cambios_en_origen(2)
gateway()
pend = spark.table(T["staging_cdc"]).filter(F.col("lsn") > _ESTADO["lsn_aplicado"]).count()
resultado_d2 = (_ESTADO["lsn_extraido"], _ESTADO["lsn_aplicado"], pend)''',
'''pipeline_ingesta()
w = Window.partitionBy("id_cliente").orderBy("lsn")
v = (spark.table(T["staging_cdc"]).withColumn("hasta_lsn", F.lead("lsn").over(w))
     .filter("operacion <> 'DELETE'"))
mas = v.groupBy("id_cliente").count().filter("count > 1").count()
resultado_s1 = (v.count(), v.filter("hasta_lsn IS NULL").count(), mas)''',
'''o = leer_tabla_origen("clientes")
d = spark.table(T["clientes"]).select("id_cliente", "nombre", "ciudad")
iguales = o.exceptAll(d).count() == 0 and d.exceptAll(o).count() == 0
po = leer_tabla_origen("pedidos")
pd_ = spark.table(T["pedidos_qb"])
solo = pd_.join(po, "id_pedido", "left_anti").count()
dist = pd_.alias("d").join(po.alias("o"), "id_pedido").filter(F.col("d.monto") != F.col("o.monto")).count()
resultado_s2 = (iguales, solo, dist)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
