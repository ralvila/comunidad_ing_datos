"""Prueba de mantenimiento: rellena B13_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''crear_share("sur")
agregar_tabla("sur", T["ventas"], "ventas_sur", particion={"region": "Sur"})
conceder("sur", "distribuidor_sur")
v = leer_compartida("distribuidor_sur", "sur", "ventas_sur")
resultado_m1 = (v.count(), round(v.agg(F.sum("monto")).first()[0], 2))''',
'''crear_share("todos")
agregar_tabla("todos", T["ventas"], "ventas", particion="CURRENT_RECIPIENT().region",
              columnas=["id_venta", "fecha", "region", "id_producto", "monto"])
for r in RECEPTORES:
    conceder("todos", r)
resultado_m2 = tuple((r, leer_compartida(r, "todos", "ventas").count()) for r in sorted(RECEPTORES))''',
'''revocar("todos", "consultora_externa")
try:
    leer_compartida("consultora_externa", "todos", "ventas")
    fallo = False
except PermissionError:
    fallo = True
resultado_m3 = (len(SHARES["todos"]["receptores"]), fallo)''',
'''agregar_tabla("todos", T["ventas"], "ventas_hist", con_historia=True, particion="CURRENT_RECIPIENT().region")
v0 = spark.sql(f"DESCRIBE HISTORY {T['ventas']}").agg(F.max("version")).first()[0]
spark.sql(f"DELETE FROM {T['ventas']} WHERE id_producto = 3")
resultado_d1 = (leer_compartida("distribuidor_sur", "todos", "ventas_hist", version=v0).count(),
                leer_compartida("distribuidor_sur", "todos", "ventas_hist").count())''',
'''c = cambios_compartidos("distribuidor_norte", "todos", "ventas_hist", v0 + 1)
resultado_d2 = tuple((r._change_type, r["count"]) for r in c.groupBy("_change_type").count().orderBy("_change_type").collect())''',
'''def por_segmento_y_tarjeta(t):
    return (t["tienda"].join(t["banco"], "email_hash").groupBy("segmento", "tiene_tarjeta")
            .agg(F.count("*").alias("clientes")).filter("clientes >= 20"))
aprobar(por_segmento_y_tarjeta, "banco")
s = ejecutar_en_clean_room(por_segmento_y_tarjeta, "tienda")
resultado_s1 = tuple((r.segmento, r.tiene_tarjeta, r.clientes) for r in s.orderBy("segmento", "tiene_tarjeta").collect())''',
'''en_salida = sum(x[2] for x in resultado_s1)
def total_comunes(t):
    return t["tienda"].join(t["banco"], "email_hash").agg(F.count("*").alias("total"))
aprobar(total_comunes, "banco")
total = ejecutar_en_clean_room(total_comunes, "tienda").first().total
resultado_s2 = (total, en_salida, total - en_salida)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
