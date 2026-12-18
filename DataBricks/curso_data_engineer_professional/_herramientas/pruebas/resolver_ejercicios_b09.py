"""Prueba de mantenimiento: rellena B09_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''llegar_lote(1)
llegar_lote(2)
ejecutar_pipeline()
b = spark.table(T["pedidos_bronce"])
resultado_m1 = (b.count(), spark.table(T["pedidos_plata"]).count(), b.filter("canal = 'historico'").count())''',
'''ejecutar_pipeline()
n1 = spark.table(T["pedidos_bronce"]).count()
llegar_lote(3)
ejecutar_pipeline()
b = spark.table(T["pedidos_bronce"])
resultado_m2 = (n1, b.count(), b.filter("canal = 'historico'").count())''',
'''o = spark.table(T["ventas_ciudad"])
resultado_m3 = (round(o.agg(F.sum("ventas")).first()[0], 2), o.orderBy(F.desc("pedidos"), "ciudad").first().ciudad)''',
'''CONFIGURACION["curso.monto_minimo"] = "40"
llegar_lote(4)
ejecutar_pipeline()
p = spark.table(T["pedidos_plata"])
resultado_d1 = (p.count(), p.filter("monto <= 40").count(),
                p.filter("floor(id_pedido / 100) = 4").agg(F.min("monto")).first()[0])''',
'''ejecutar_pipeline(full_refresh=True, seleccion=[f"{PREFIJO}_pedidos_plata"])
p = spark.table(T["pedidos_plata"])
resultado_d2 = (p.count(), p.filter("monto <= 40").count(), spark.table(T["pedidos_bronce"]).count())''',
'''spark.sql(f"UPDATE {TIENDAS} SET activa = true WHERE id_tienda = 4")
ejecutar_pipeline()
o = spark.table(T["ventas_ciudad"])
resultado_s1 = (o.count(), o.filter("ciudad = 'Lima'").first().pedidos)''',
'''ejecutar_pipeline(full_refresh=True)
b = spark.table(T["pedidos_bronce"])
resultado_s2 = (b.count(), b.filter("canal = 'historico'").count(), spark.table(T["pedidos_plata"]).count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
