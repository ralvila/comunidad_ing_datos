"""Prueba de mantenimiento: rellena B22_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"CREATE TABLE {n('productos')} (id BIGINT, nombre STRING, precio DOUBLE)")
spark.sql(f"INSERT INTO {n('productos')} VALUES (1, 'teclado', 80.0), (2, 'monitor', 900.0), (3, 'ratón', 25.0)")
spark.sql(f"CREATE VIEW {n('productos_caros')} AS SELECT * FROM {n('productos')} WHERE precio > 50")
spark.sql(f"CREATE FUNCTION {n('con_iva')}(p DOUBLE) RETURNS DOUBLE RETURN ROUND(p * 1.19, 2)")
nombres = tuple(sorted(r["tableName"] for r in spark.sql(f"SHOW TABLES IN {ESQ_COMPLETO}").collect()
                       if not r["isTemporary"]))
resultado_m1 = (nombres, tuple(tipo(n(x)) for x in nombres), spark.catalog.functionExists(n("con_iva")))''',
'''r = spark.sql(f"SELECT {n('con_iva')}(100), ROUND(SUM({n('con_iva')}(precio)), 2) FROM {n('productos')}").first()
resultado_m2 = (float(r[0]), float(r[1]))''',
'''spark.sql(f"COMMENT ON TABLE {n('productos')} IS 'Catálogo de productos'")
spark.sql(f"ALTER TABLE {n('productos')} ALTER COLUMN precio COMMENT 'Precio sin IVA'")
col = [r["comment"] for r in spark.sql(f"DESCRIBE TABLE {n('productos')}").collect() if r["col_name"] == "precio"][0]
esq = [r["info_value"] for r in spark.sql(f"DESCRIBE SCHEMA EXTENDED {ESQ_COMPLETO}").collect()
       if r["info_name"] == "Comment"][0]
resultado_m3 = (info(n("productos"), "Comment"), col, esq)''',
'''spark.sql(f"CREATE TABLE {n('temporal')} AS SELECT * FROM {n('productos')}")
antes = spark.table(n("temporal")).count()
spark.sql(f"DROP TABLE {n('temporal')}")
ex = existe(n("temporal"))
spark.sql(f"CREATE TABLE {n('temporal')} (id BIGINT)")
resultado_d1 = (antes, ex, spark.table(n("temporal")).count())''',
'''spark.sql(f"CREATE TABLE {n('copia_caros')} AS SELECT * FROM {n('productos_caros')}")
spark.sql(f"INSERT INTO {n('productos')} VALUES (4, 'portátil', 3500.0)")
resultado_d2 = (spark.table(n("productos_caros")).count(), spark.table(n("copia_caros")).count(), tipo(n("copia_caros")))''',
'''resultado_s1 = ("gestionada", "volumen", "externa", "vista", "volumen", "gestionada")''',
'''inv = [(r["tableName"], tipo(n(r["tableName"]))) for r in spark.sql(f"SHOW TABLES IN {ESQ_COMPLETO}").collect()
       if not r["isTemporary"]]
for f in spark.sql(f"SHOW USER FUNCTIONS IN {ESQ_COMPLETO}").collect():
    partes = f[0].split(".")
    if len(partes) > 1 and partes[-2] == ESQ:
        inv.append((partes[-1], "FUNCTION"))
resultado_s2 = tuple(sorted(inv))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
