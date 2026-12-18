"""Prueba de mantenimiento: rellena B09_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''df = spark.sql(f"SELECT get_json_object(json, '$.tipo') AS tipo, count(*) AS eventos FROM {TE} GROUP BY 1")
resultado_m1 = tuple((r.tipo, r.eventos) for r in df.orderBy("tipo").collect())''',
'''r = spark.sql(f"""SELECT count_if(array_contains(etiquetas, 'top_ventas')) a, count_if(size(etiquetas) = 0) b,
    size(array_distinct(flatten(collect_list(etiquetas)))) c FROM {TPR}""").first()
resultado_m2 = (r.a, r.b, r.c)''',
'''r = (spark.table(TP).select(F.explode("items").alias("i"))
     .agg(F.count("*").alias("f"), F.sum(F.when(F.col("i.cantidad") > 0, F.col("i.cantidad"))).alias("u"),
          F.count_if(F.col("i.cantidad") < 0).alias("n")).first())
resultado_m3 = (r.f, r.u, r.n)''',
'''ejemplo = spark.table(TE).filter("json LIKE '%dispositivo%'").first()["json"]
esquema = spark.sql(f"SELECT schema_of_json('{ejemplo}')").first()[0]
e = spark.table(TE).select(F.from_json("json", esquema).alias("e"))
con = e.filter("e.dispositivo IS NOT NULL").count()
tipos = tuple(sorted(r[0] for r in e.select("e.dispositivo.tipo").dropna().distinct().collect()))
media = e.select(F.round(F.avg("e.propiedades.tiempo_ms"), 1)).first()[0]
resultado_d1 = (con, tipos, media)''',
'''r = spark.sql(f"""SELECT round(sum(aggregate(filter(items, x -> x.cantidad > 0), 0D,
    (acc, x) -> acc + x.cantidad * x.precio_unitario) * (1 - descuento)), 2) AS s,
    count_if(forall(items, x -> x.cantidad > 0)) AS n FROM {TP}""").first()
resultado_d2 = (float(r.s), r.n)''',
'''spark.sql(f"CREATE OR REPLACE FUNCTION {FN}(c STRING) RETURNS STRING RETURN lower(trim(c))")
df = spark.sql(f"SELECT {FN}(canal) AS canal, count(*) AS pedidos FROM {TP} GROUP BY 1")
resultado_s1 = tuple((r.canal, r.pedidos) for r in df.orderBy("canal").collect())''',
'''spark.sql(f"CREATE OR REPLACE TABLE {TV} AS SELECT parse_json(json) AS v FROM {TE}")
df = spark.sql(f"""SELECT variant_get(v, '$.pagina.referer', 'string') AS referer,
    count_if(variant_get(v, '$.tipo', 'string') = 'compra') AS compras,
    round(avg(variant_get(v, '$.propiedades.tiempo_ms', 'int')), 1) AS media FROM {TV} GROUP BY 1""")
resultado_s2 = tuple((r.referer, r.compras, float(r.media)) for r in df.orderBy("referer").collect())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
