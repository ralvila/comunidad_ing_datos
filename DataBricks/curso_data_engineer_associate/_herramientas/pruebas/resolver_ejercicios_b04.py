"""Prueba de mantenimiento: rellena B04_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''spark.sql(f"CREATE SCHEMA IF NOT EXISTS {ESQ} COMMENT 'Práctica del Bloque 4'")
t = f"{ESQ}.clientes_mx"
spark.sql(f"""CREATE OR REPLACE TABLE {t} AS
              SELECT id_cliente, nombre, ciudad, segmento FROM src_clientes WHERE codigo_pais = 'MX'""")
tipo = spark.sql(f"DESCRIBE EXTENDED {t}").filter("col_name = 'Type'").first()["data_type"]
resultado_m1 = (spark.table(t).count(), tipo, len(spark.table(t).columns))''',
'''sql = spark.sql("""SELECT canal, COUNT(*) AS pedidos FROM src_pedidos WHERE estado = 'completado'
                   GROUP BY canal ORDER BY canal""")
df = (spark.table("src_pedidos").filter("estado = 'completado'")
      .groupBy("canal").agg(F.count("*").alias("pedidos")).orderBy("canal"))
a = tuple((r.canal, r.pedidos) for r in sql.collect())
b = tuple((r.canal, r.pedidos) for r in df.collect())
resultado_m2 = (a, a == b)''',
'''spark.table("src_clientes").write.mode("overwrite").saveAsTable(f"{ESQ}.clientes")
spark.sql(f"""CREATE OR REPLACE VIEW {ESQ}.v_clientes_pais AS
              SELECT codigo_pais, COUNT(*) AS clientes FROM {ESQ}.clientes GROUP BY codigo_pais""")
spark.sql(f"CREATE OR REPLACE TEMP VIEW tv_clientes_oro AS SELECT * FROM {ESQ}.clientes WHERE segmento = 'oro'")
es_temp = spark.sql("SHOW VIEWS").filter("viewName = 'tv_clientes_oro'").first()["isTemporary"]
resultado_m3 = (spark.table(f"{ESQ}.v_clientes_pais").count(), spark.table("tv_clientes_oro").count(), es_temp)''',
'''t = f"{ESQ}.ventas_categoria"
spark.sql(f"""CREATE OR REPLACE TABLE {t} (categoria STRING, ingresos DOUBLE)
              COMMENT 'Ingresos por categoría (oro)' TBLPROPERTIES ('capa' = 'oro')""")
spark.sql(f"""INSERT INTO {t}
              SELECT p.categoria, ROUND(SUM(it.cantidad * it.precio_unitario), 2)
              FROM (SELECT explode(items) AS it FROM src_pedidos WHERE estado = 'completado') AS x
              JOIN src_productos AS p ON x.it.id_producto = p.id_producto
              GROUP BY p.categoria""")
top = spark.table(t).orderBy(F.desc("ingresos")).first()["categoria"]
capa = spark.sql(f"SHOW TBLPROPERTIES {t} ('capa')").first()["value"]
resultado_d1 = (spark.table(t).count(), top, capa)''',
'''def pedidos_por(canal, desde):
    return spark.sql("SELECT COUNT(*) FROM src_pedidos WHERE canal = :canal AND fecha_hora >= :desde",
                     args={"canal": canal, "desde": desde}).first()[0]
resultado_d2 = (pedidos_por("web", "2025-01-07"), pedidos_por("app", "2025-01-10"),
                pedidos_por("web' OR '1'='1", "2025-01-01"))''',
'''def copiar_pais(pais):
    destino = f"{ESQ}.clientes_{pais.lower()}"
    spark.sql("CREATE OR REPLACE TABLE IDENTIFIER(:destino) AS SELECT * FROM IDENTIFIER(:origen) WHERE codigo_pais = :pais",
              args={"destino": destino, "origen": f"{ESQ}.clientes", "pais": pais})
    return spark.table(destino).count()
co, pe = copiar_pais("CO"), copiar_pais("PE")
nombres = sorted(r.tableName for r in spark.sql(f"SHOW TABLES IN {ESQ}").filter("NOT isTemporary").collect()
                 if r.tableName.startswith("clientes"))
resultado_s1 = (co, pe, tuple(nombres))''',
'''inv = []
for r in spark.sql(f"SHOW TABLES IN {ESQ}").filter("NOT isTemporary").collect():
    nombre = f"{ESQ}.{r.tableName}"
    tipo = spark.sql(f"DESCRIBE EXTENDED {nombre}").filter("col_name = 'Type'").first()["data_type"]
    inv.append((r.tableName, tipo, len(spark.table(nombre).columns)))
resultado_s2 = tuple(sorted(inv))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
