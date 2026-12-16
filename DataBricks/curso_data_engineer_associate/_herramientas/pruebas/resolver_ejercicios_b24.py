"""Prueba de mantenimiento: rellena B24_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''seg.sql("""CREATE FUNCTION solo_pais_del_grupo(p STRING) RETURNS BOOLEAN
RETURN is_account_group_member('admins') OR (p = 'CO' AND is_account_group_member('analistas_co'))
       OR (p = 'MX' AND is_account_group_member('analistas_mx'))""")
seg.sql("ALTER TABLE crm.clientes SET ROW FILTER solo_pais_del_grupo ON (pais)")
resultado_m1 = tuple(seg.consultar("crm.clientes", U[u]).count() for u in ("admin", "marta", "jorge", "luis"))''',
'''seg.sql("""CREATE FUNCTION email_mascara(e STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('soporte') THEN e ELSE concat('***@', split(e, '@')[1]) END""")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN email SET MASK email_mascara")
resultado_m2 = (seg.consultar("crm.clientes", U["admin"]).filter("id = 1").first()["email"],
                seg.consultar("crm.clientes", U["marta"]).select("email").distinct().count(),
                seg.consultar("crm.clientes", U["luis"]).count())''',
'''seg.sql("ALTER TABLE crm.clientes DROP ROW FILTER")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN email DROP MASK")
resultado_m3 = (seg.consultar("crm.clientes", U["luis"]).count(),
                seg.consultar("crm.clientes", U["marta"]).filter("email LIKE '***%'").count())''',
'''seg.sql("ALTER TABLE crm.clientes ALTER COLUMN email SET TAGS ('pii' = 'email')")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN telefono SET TAGS ('pii' = 'telefono')")
seg.sql("CREATE FUNCTION anonimo(v STRING) RETURNS STRING RETURN '[oculto]'")
seg.sql("""CREATE POLICY pii_analistas ON SCHEMA crm COLUMN MASK anonimo TO analistas EXCEPT analistas_co
FOR TABLES MATCH COLUMNS has_tag('pii') AS c ON COLUMN c""")
filas = []
for nombre, u in U.items():
    df = seg.consultar("crm.clientes", u)
    texto = [c for c, t in df.dtypes if t == "string"]
    filas.append((nombre, tuple(sorted(c for c in texto if df.filter(f"{c} <> '[oculto]'").count() == 0))))
resultado_d1 = tuple(sorted(filas))''',
'''for t in ("crm.clientes", "crm.ventas"):
    seg.sql(f"ALTER TABLE {t} ALTER COLUMN pais SET TAGS ('geo' = 'pais')")
seg.sql("ALTER TABLE crm.ventas SET TAGS ('sensibilidad' = 'alta')")
seg.sql("CREATE FUNCTION pais_es(p STRING, valor STRING) RETURNS BOOLEAN RETURN p = valor")
seg.sql("""CREATE POLICY solo_mx ON SCHEMA crm ROW FILTER pais_es TO analistas_mx FOR TABLES
WHEN has_tag_value('sensibilidad', 'alta') MATCH COLUMNS has_tag_value('geo', 'pais') AS r USING COLUMNS (r, 'MX')""")
resultado_d2 = (seg.consultar("crm.ventas", U["jorge"]).count(), seg.consultar("crm.ventas", U["marta"]).count(),
                seg.consultar("crm.clientes", U["jorge"]).count())''',
'''aristas = [(r[0], r[1]) for r in spark.table(LINAJE).filter("target_table_full_name IS NOT NULL")
           .select("source_table_full_name", "target_table_full_name").collect()]
def recorrer(t, arriba):
    pend, vistos = [t], set()
    while pend:
        x = pend.pop()
        for o, d in aristas:
            a, b = (d, o) if arriba else (o, d)
            if a == x and b not in vistos:
                vistos.add(b); pend.append(b)
    return tuple(sorted(vistos))
resultado_s1 = (recorrer("ventas.oro.resumen_ejecutivo", True), recorrer("ventas.bronce.pedidos_raw", False))''',
'''den = spark.sql(f"""SELECT user_identity.email AS u, COUNT(*) AS n FROM {AUDITORIA}
WHERE service_name = 'unityCatalog' AND response.status_code = 403 GROUP BY 1 ORDER BY n DESC, u""")
top = spark.sql(f"""SELECT request_params['full_name_arg'] AS o, COUNT(*) AS n FROM {AUDITORIA}
WHERE action_name = 'getTable' AND response.status_code = 200 GROUP BY 1 ORDER BY n DESC, o LIMIT 1""").first()
resultado_s2 = (tuple((r.u, r.n) for r in den.collect()), top.o)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
