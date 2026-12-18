"""Prueba de mantenimiento: rellena B15_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''c = spark.table(CB)
resultado_m1 = (c.filter("email IS NULL").count(), c.filter("edad IS NULL").count(),
                c.filter("fecha_registro LIKE '__/__/____'").count())''',
'''clientes = (spark.table(CB).drop("_archivo").dropDuplicates()
            .withColumn("email", F.lower(F.trim("email")))
            .withColumn("fecha_registro", F.coalesce(F.to_date(F.try_to_timestamp("fecha_registro", F.lit("yyyy-MM-dd"))),
                                                     F.to_date(F.try_to_timestamp("fecha_registro", F.lit("dd/MM/yyyy"))))))
resultado_m2 = (clientes.count(), clientes.filter("fecha_registro IS NULL").count(),
                str(clientes.agg(F.min("fecha_registro")).first()[0]), clientes.filter("email <> lower(email)").count())''',
'''ids = spark.table(PB).select("id_pedido").distinct().withColumn("_existe", F.lit(True))
pagos = (spark.table(PGB).withColumn("monto", F.regexp_replace("monto", ",", ".").cast("double"))
         .withColumn("fecha", F.to_date(F.try_to_timestamp("fecha", F.lit("dd/MM/yyyy"))))
         .withColumn("id_pedido", F.col("id_pedido").cast("bigint"))
         .join(ids, "id_pedido", "left"))
REGLAS = {"monto_positivo": "monto > 0", "fecha_valida": "fecha IS NOT NULL",
          "estado_valido": "estado IN ('aprobado', 'rechazado')", "pedido_existe": "_existe"}
resultado_m3 = tuple(sorted((n, pagos.filter(~F.coalesce(F.expr(e), F.lit(False))).count()) for n, e in REGLAS.items()))''',
'''fallos = F.filter(F.array(*[F.when(~F.coalesce(F.expr(e), F.lit(False)), F.lit(n)) for n, e in REGLAS.items()]),
                  lambda x: x.isNotNull())
ev = pagos.withColumn("reglas_fallidas", fallos)
guardar(ev.filter(F.size("reglas_fallidas") == 0).drop("reglas_fallidas", "_existe"), tabla("b15e_pagos_plata"))
guardar(ev.filter(F.size("reglas_fallidas") > 0).drop("_existe"), tabla("b15e_pagos_cuarentena"))
pl = spark.table(tabla("b15e_pagos_plata"))
resultado_d1 = (pl.count(), spark.table(tabla("b15e_pagos_cuarentena")).count(),
                round(pl.filter("estado = 'aprobado'").agg(F.sum("monto")).first()[0], 2))''',
'''T = tabla("b15e_pagos_plata")
spark.sql(f"ALTER TABLE {T} ADD CONSTRAINT monto_positivo CHECK (monto > 0)")
spark.sql(f"ALTER TABLE {T} ADD CONSTRAINT estado_valido CHECK (estado IN ('aprobado', 'rechazado'))")
antes = spark.table(T).count()
try:
    spark.sql(f"""INSERT INTO {T} SELECT * FROM (SELECT * FROM {T} LIMIT 1)
                  UNION ALL SELECT id_pedido, id_pago, -1, fecha, estado FROM (SELECT * FROM {T} LIMIT 1)""")
    fallo = False
except Exception:
    fallo = True
n = spark.sql(f"SHOW TBLPROPERTIES {T}").filter("key LIKE 'delta.constraints.%'").count()
resultado_d2 = (antes, spark.table(T).count(), n, fallo)''',
'''p = (spark.table(PB).dropDuplicates(["id_pedido"])
     .withColumn("f", F.filter(F.array(F.when(F.col("id_cliente").isNull(), F.lit("cliente_informado")),
                                       F.when(~F.expr("forall(items, x -> x.cantidad > 0)"), F.lit("cantidades_positivas"))),
                               lambda x: x.isNotNull()))
     .filter(F.size("f") > 0).groupBy("f").count())
resultado_s1 = tuple(sorted((tuple(r.f), r["count"]) for r in p.collect()))''',
'''h = pagos.filter("_existe IS NULL")
mx = spark.table(PB).agg(F.max("id_pedido")).first()[0]
resultado_s2 = (h.count(), h.filter(F.col("id_pedido") > mx).count(),
                round(h.filter("estado = 'aprobado'").agg(F.sum("monto")).first()[0], 2))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
