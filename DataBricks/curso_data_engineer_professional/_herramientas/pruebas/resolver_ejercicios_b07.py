"""Prueba de mantenimiento: rellena B07_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"CREATE TABLE {EVENTOS} AS SELECT id_fila, try_parse_json(json) AS datos FROM {CRUDOS}")
e = spark.table(EVENTOS)
resultado_m1 = (e.filter("datos IS NOT NULL").count(), e.filter("datos IS NULL").count())''',
'''r = spark.sql(f"""SELECT count_if(variant_get(datos, '$.dispositivo', 'variant') IS NULL) AS sin_d,
                         count_if(variant_get(datos, '$.cupon', 'variant') IS NOT NULL) AS con_c
                  FROM {EVENTOS} WHERE datos IS NOT NULL""").first()
resultado_m2 = (r.sin_d, r.con_c)''',
'''r = spark.sql(f"""SELECT COUNT(*) AS n,
                         count_if(schema_of_variant(variant_get(i.value, '$.precio', 'variant')) = 'STRING') AS t
                  FROM {EVENTOS} e, LATERAL variant_explode(variant_get(e.datos, '$.items', 'variant')) AS i""").first()
resultado_m3 = (r.n, r.t)''',
'''r = spark.sql(f"""SELECT variant_get(e.datos, '$.usuario.pais', 'string') AS pais,
                         ROUND(SUM(try_variant_get(i.value, '$.precio', 'double')
                                   * variant_get(i.value, '$.cantidad', 'int')), 2) AS importe
                  FROM {EVENTOS} e, LATERAL variant_explode(variant_get(e.datos, '$.items', 'variant')) AS i
                  GROUP BY 1 ORDER BY 1""")
resultado_d1 = tuple((x.pais, x.importe) for x in r.collect())''',
'''spark.sql(f"""CREATE TABLE {PLATA} AS SELECT
    variant_get(datos, '$.id', 'int') AS id_evento, variant_get(datos, '$.tipo', 'string') AS tipo,
    try_variant_get(datos, '$.ts', 'timestamp') AS ts, variant_get(datos, '$.usuario.pais', 'string') AS pais,
    variant_get(datos, '$.dispositivo.so', 'string') AS so, variant_get(datos, '$.estrellas', 'int') AS estrellas,
    variant_get(datos, '$.texto', 'string') AS texto, datos AS extras
    FROM {EVENTOS} WHERE datos IS NOT NULL""")
p = spark.table(PLATA)
resultado_d2 = (p.count(), p.filter("so IS NULL").count(), p.filter("tipo = 'reseña' AND estrellas <= 2").count())''',
'''k = spark.sql(f"""SELECT variant_get(e.datos, '$.tipo', 'string') AS tipo, c.key AS clave, COUNT(*) AS n
                  FROM {EVENTOS} e, LATERAL variant_explode(e.datos) AS c GROUP BY 1, 2""")
tot = spark.table(PLATA).groupBy("tipo").count()
ok = k.join(tot, "tipo").filter("n = count").groupBy("tipo").agg(F.sort_array(F.collect_list("clave")).alias("c"))
resultado_s1 = tuple((r.tipo, tuple(r.c)) for r in ok.orderBy("tipo").collect())''',
'''res = spark.table(PLATA).filter("tipo = 'reseña'")
distintos = res.select("texto").distinct()
resultado_s2 = (res.count(), distintos.count(),
                distintos.filter(F.col("texto").rlike(r"[\\w.]+@[\\w.]+|\\d{3} \\d{3} \\d{4}")).count())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
