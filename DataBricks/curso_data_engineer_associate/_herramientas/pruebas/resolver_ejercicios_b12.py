"""Prueba de mantenimiento: rellena B12_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''q = f"""SELECT count(*) AS p, round(sum(total), 2) AS v FROM {TPE}
        WHERE estado = 'completado' AND canal = :canal AND fecha >= :desde"""
r = spark.sql(q, args={"canal": "app", "desde": "2025-01-07"}).first()
resultado_m1 = (r.p, float(r.v))''',
'''res = [(t.split(".")[-1], spark.sql("SELECT count(*) AS n FROM IDENTIFIER(:t)", args={"t": t}).first().n)
       for t in [TPE, TIT, TCL, TPR, TTI]]
resultado_m2 = tuple(sorted(res))''',
'''spark.sql("DECLARE OR REPLACE VARIABLE umbral DOUBLE DEFAULT 500")
q = f"SELECT count(*) FROM {TPE} WHERE total > umbral"
a = spark.sql(q).first()[0]
spark.sql("SET VAR umbral = 1500")
resultado_m3 = (a, spark.sql(q).first()[0])''',
'''spark.sql("DECLARE OR REPLACE VARIABLE sentencia STRING")
spark.sql("DECLARE OR REPLACE VARIABLE clientes BIGINT")
spark.sql("SET VAR sentencia = 'SELECT count(DISTINCT id_cliente) FROM ' || :t", args={"t": TPE})
spark.sql("EXECUTE IMMEDIATE sentencia INTO clientes")
resultado_d1 = spark.sql("SELECT clientes").first()[0]''',
'''spark.sql(f"""CREATE OR REPLACE VIEW {VD} AS SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
              FROM {TPE} WHERE estado = 'completado' GROUP BY ALL""")
v = spark.sql("SELECT ventas FROM IDENTIFIER(:v) WHERE canal = :canal AND fecha = :fecha",
              args={"v": VD, "canal": "tienda", "fecha": "2025-01-14"}).first()[0]
resultado_d2 = (spark.table(VD).count(), float(v))''',
'''resultado_s1 = spark.sql(f"""SELECT count_if(n = 3 AND ventas < 0.8 * media) FROM (
    SELECT ventas, avg(ventas) OVER (PARTITION BY canal ORDER BY fecha ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING) AS media,
           count(*) OVER (PARTITION BY canal ORDER BY fecha ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING) AS n
    FROM {VD})""").first()[0]''',
'''spark.sql(f"""CREATE OR REPLACE TABLE {TK} AS SELECT
    round(sum(total) FILTER (WHERE estado = 'completado'), 2) AS ventas,
    round(avg(total) FILTER (WHERE estado = 'completado'), 2) AS ticket_medio,
    round(100 * count_if(estado = 'cancelado') / count(*), 1) AS pct_cancelados,
    count(DISTINCT id_cliente) FILTER (WHERE estado = 'completado') AS clientes_activos
    FROM {TPE}""")
r = spark.table(TK).first()
resultado_s2 = (float(r.ventas), float(r.ticket_medio), float(r.pct_cancelados), r.clientes_activos)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
