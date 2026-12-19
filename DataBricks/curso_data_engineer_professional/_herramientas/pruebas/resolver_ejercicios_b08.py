"""Prueba de mantenimiento: rellena B08_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''usd = spark.table(TX).join(spark.table(TASAS), "moneda").withColumn("usd", F.round(F.col("monto") * F.col("a_usd"), 4))
cat = usd.withColumn("categoria", F.when(F.col("usd") < 100, "pequeña").when(F.col("usd") < 1000, "mediana")
                     .otherwise("grande"))
resultado_m1 = tuple((r.categoria, r["count"]) for r in cat.groupBy("categoria").count().orderBy("categoria").collect())''',
'''tasas = {r.moneda: r.a_usd for r in spark.table(TASAS).collect()}


@pandas_udf("double")
def a_usd(monto: pd.Series, moneda: pd.Series) -> pd.Series:
    return (monto * moneda.map(tasas)).round(4)


tp = round(spark.table(TX).select(F.sum(a_usd("monto", "moneda"))).first()[0], 2)
tj = round(usd.agg(F.sum("usd")).first()[0], 2)
resultado_m2 = (tp, tj, tp == tj)''',
'''spark.sql(f"""CREATE OR REPLACE FUNCTION {F_CATEGORIA}(usd DOUBLE) RETURNS STRING COMMENT 'Tamaño de la transacción'
              RETURN CASE WHEN usd < 100 THEN 'pequeña' WHEN usd < 1000 THEN 'mediana' ELSE 'grande' END""")
usd.createOrReplaceTempView("usd_b08e")
r = spark.sql(f"""SELECT count_if({F_CATEGORIA}(usd) = 'pequeña') AS p, count_if({F_CATEGORIA}(usd) = 'grande') AS g
                  FROM usd_b08e""").first()
resultado_m3 = (r.p, r.g)''',
'''@pandas_udf("double")
def p95(x: pd.Series) -> float:
    return float(x.quantile(0.95))


r = usd.groupBy("moneda").agg(p95("usd").alias("p")).orderBy("moneda").collect()
resultado_d1 = tuple((x.moneda, round(x.p, 2)) for x in r)''',
'''def z(pdf: pd.DataFrame) -> pd.DataFrame:
    std = pdf["usd"].std(ddof=0) or 1.0
    pdf["z"] = (pdf["usd"] - pdf["usd"].mean()) / std
    return pdf[["id_tx", "id_cliente", "z"]]


a = usd.groupBy("id_cliente").applyInPandas(z, "id_tx LONG, id_cliente INT, z DOUBLE").filter("abs(z) > 3")
resultado_d2 = (a.count(), a.select("id_cliente").distinct().count())''',
'''import numpy as np


def cuotas(lotes):
    for pdf in lotes:
        g = pdf[pdf["usd"] > 1000]
        centavos = np.round(g["usd"].to_numpy() * 100).astype("int64")
        base_c = (g["usd"].to_numpy() / 3 * 100 // 1).astype("int64")
        ids = g["id_tx"].to_numpy()
        yield pd.DataFrame({"id_tx": np.repeat(ids, 3), "cuota": np.tile([1, 2, 3], len(ids)),
                            "importe": np.column_stack([base_c, base_c, centavos - 2 * base_c]).ravel() / 100})


c = usd.select("id_tx", "usd").mapInPandas(cuotas, "id_tx LONG, cuota INT, importe DOUBLE")
resultado_s1 = (c.count(), round(c.agg(F.sum("importe")).first()[0], 2),
                round(usd.filter("usd > 1000").agg(F.sum("usd")).first()[0], 2))''',
'''@pandas_udf("numero INT, tienda INT")
def partes(s: pd.Series) -> pd.DataFrame:
    e = s.str.extract(r"Compra (\\d+) en TIENDA-(\\d+)").astype("int32")
    e.columns = ["numero", "tienda"]
    return e


p = spark.table(TX).select(partes("descripcion").alias("p")).filter("p.numero = 12")
resultado_s2 = tuple((r.tienda, r["count"]) for r in p.groupBy("p.tienda").count().orderBy("tienda").collect())''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
