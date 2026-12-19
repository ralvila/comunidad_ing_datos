"""Prueba de mantenimiento: rellena B22_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''reiniciar()
conceder("USE CATALOG", "ventas", "sp_etl")
conceder("USE SCHEMA", "ventas.crm", "sp_etl")
conceder("SELECT", "ventas.crm.clientes", "sp_etl")
conceder("USE SCHEMA", "ventas.plata", "sp_etl")
conceder("MODIFY", "ventas.plata", "sp_etl")
resultado_m1 = (puede_leer("bot-etl", "ventas.crm.clientes")[0], tiene("bot-etl", "MODIFY", "ventas.plata.resumen"),
                tiene("bot-etl", "MODIFY", "ventas.crm.clientes"))''',
'''reiniciar()
conceder("USE CATALOG", "ventas", "analistas_co")
conceder("USE SCHEMA", "ventas.crm", "analistas_co")
conceder("SELECT", "ventas.crm", "analistas_co")
revocar("SELECT", "ventas.crm", "analistas_co")
conceder("SELECT", "ventas.crm.clientes", "analistas_co")
resultado_m2 = (tuple(puede_leer("ana@empresa.com", "ventas.crm.contratos")[1]),
                puede_leer("ana@empresa.com", "ventas.crm.clientes")[0])''',
'''reiniciar()
spark.sql(f"""CREATE OR REPLACE TEMP VIEW v_clientes_dinamica AS
SELECT id, CASE WHEN es_miembro('admins_datos') THEN email ELSE '***' END AS email, region FROM {T_CLIENTES}
WHERE es_miembro('admins_datos') OR (es_miembro('analistas_co') AND region = 'CO')
   OR (es_miembro('analistas_us') AND region = 'US')""")
res = []
for u in ("ana@empresa.com", "li@empresa.com", "sofia@empresa.com"):
    como(u)
    v = spark.table("v_clientes_dinamica")
    res.append((u, v.count(), v.filter("email <> '***'").count()))
como("ana@empresa.com")
resultado_m3 = tuple(res)''',
'''reiniciar()
for p, o in (("USE CATALOG", "ventas"), ("USE SCHEMA", "ventas.crm"), ("SELECT", "ventas.crm.clientes")):
    conceder(p, o, "analistas_co")
crear_politica("tel", "ventas", "COLUMN MASK", "ultimos", para={"account users"}, excepto={"admins_datos"},
               columnas={"t": "has_tag_value('pii', 'telefono')"}, sobre="t", usando=["t", 3])
resultado_d1 = tuple(sorted(r.telefono for r in consultar("ventas.crm.clientes", usuario="ana@empresa.com").collect()))''',
'''reiniciar()
crear_politica("filtro_dom", "ventas", "ROW FILTER", "solo_region", para={"analistas_co"},
               cuando="has_tag_value('dominio', 'clientes')", columnas={"r": "has_tag('geo_region')"}, usando=["r", "CO"])
a = tuple(p["nombre"] for p in politicas_efectivas("ana@empresa.com", "ventas.crm.clientes"))
TAGS["ventas.crm"].pop("dominio")
b = tuple(p["nombre"] for p in politicas_efectivas("ana@empresa.com", "ventas.crm.clientes"))
resultado_d2 = (a, b)''',
'''reiniciar()
for p, o in (("USE CATALOG", "ventas"), ("USE SCHEMA", "ventas.crm"), ("SELECT", "ventas.crm.clientes")):
    conceder(p, o, "analistas_co")
crear_politica("m_catalogo", "ventas", "COLUMN MASK", "enmascarar_email", para={"account users"},
               columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c"])
crear_politica("m_esquema", "ventas.crm", "COLUMN MASK", "ultimos", para={"analistas_co"},
               columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c", 4])
try:
    consultar("ventas.crm.clientes", usuario="ana@empresa.com").collect()
    fallo = False
except RuntimeError:
    fallo = True
crear_politica("m_catalogo", "ventas", "COLUMN MASK", "enmascarar_email", para={"account users"}, excepto={"analistas_co"},
               columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c"])
resultado_s1 = (fallo, tuple(sorted(r.email for r in consultar("ventas.crm.clientes", usuario="ana@empresa.com").collect())))''',
'''reiniciar()
for g in ("analistas_co", "analistas_us"):
    for p, o in (("USE CATALOG", "ventas"), ("USE SCHEMA", "ventas.crm"), ("SELECT", "ventas.crm.clientes")):
        conceder(p, o, g)
crear_politica("emails", "ventas", "COLUMN MASK", "enmascarar_email", para={"account users"}, excepto={"admins_datos"},
               columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c"])
for g, reg in (("analistas_co", "CO"), ("analistas_us", "US")):
    crear_politica(f"region_{reg}", "ventas.crm", "ROW FILTER", "solo_region", para={g},
                   columnas={"r": "has_tag('geo_region')"}, usando=["r", reg])
res = []
for u in sorted(GRUPOS):
    try:
        df = consultar("ventas.crm.clientes", usuario=u)
        res.append((u, True, df.count(), df.filter(~F.col("email").startswith("***")).count()))
    except PermissionError:
        res.append((u, False, 0, 0))
resultado_s2 = tuple(res)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
