"""Prueba de mantenimiento: rellena B23_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''uc.sql("GRANT USE CATALOG ON CATALOG ventas TO `analistas`")
uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `analistas`")
resultado_m1 = (uc.puede(MARTA, "SELECT", "ventas.oro.ventas_diarias")[0], uc.puede(MARTA, "SELECT", "ventas.plata.pedidos")[0],
                len(uc.show_grants("ventas.oro.ventas_diarias")))''',
'''pasos = []
for s in ("GRANT USE CATALOG ON CATALOG ventas TO `finanzas`", "GRANT USE SCHEMA ON SCHEMA ventas.oro TO `finanzas`",
          "GRANT SELECT ON VIEW ventas.oro.ventas_diarias TO `finanzas`"):
    uc.sql(s)
    pasos.append(uc.puede(SOFIA, "SELECT", "ventas.oro.ventas_diarias")[0])
resultado_m2 = tuple(pasos)''',
'''val = []
for s in ("GRANT MODIFY ON VIEW ventas.oro.ventas_diarias TO `finanzas`",
          "GRANT READ VOLUME ON TABLE ventas.plata.pedidos TO `finanzas`",
          "GRANT EXECUTE ON FUNCTION ventas.plata.normalizar_ciudad TO `analistas`",
          "GRANT CREATE TABLE ON SCHEMA ventas.plata TO `ingenieria`"):
    try:
        uc.sql(s); val.append(True)
    except ValueError:
        val.append(False)
resultado_m3 = tuple(val)''',
'''uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA ventas.plata TO `analistas`")
uc.sql("REVOKE SELECT ON TABLE ventas.plata.clientes FROM `analistas`")
paso2 = uc.puede(MARTA, "SELECT", "ventas.plata.clientes")[0]
uc.sql("REVOKE SELECT ON SCHEMA ventas.plata FROM `analistas`")
uc.sql("GRANT SELECT ON TABLE ventas.plata.pedidos TO `analistas`")
resultado_d1 = (paso2, uc.puede(MARTA, "SELECT", "ventas.plata.pedidos")[0], uc.puede(MARTA, "SELECT", "ventas.plata.clientes")[0])''',
'''uc.sql("ALTER TABLE ventas.plata.pedidos OWNER TO `analistas_senior`")
t = "ventas.plata.pedidos"
resultado_d2 = (uc.puede(JORGE, "MANAGE", t)[0], uc.puede(MARTA, "MANAGE", t)[0], uc.puede(ANA, "MANAGE", t)[0],
                uc.puede(JORGE, "SELECT", t)[0])''',
'''import re
uc.sql("GRANT USE CATALOG ON CATALOG hive_metastore TO `account users`")
uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA hive_metastore.default TO `account users`")
uc.grupo("becarios", ["pablo@empresa.example"])
t = "hive_metastore.default.ventas_antiguas"
uc.sql(f"DENY SELECT ON TABLE {t} TO `becarios`")
a, b = uc.puede("pablo@empresa.example", "SELECT", t)[0], uc.puede(MARTA, "SELECT", t)[0]
uc.sql(f"REVOKE SELECT ON TABLE {t} FROM `becarios`")
c = uc.puede("pablo@empresa.example", "SELECT", t)[0]
try:
    uc.sql("DENY SELECT ON TABLE ventas.plata.pedidos TO `becarios`")
    codigo = None
except ValueError as e:
    codigo = re.search(r"\\[([A-Z_]+)\\]", str(e)).group(1)
resultado_s1 = (a, b, c, codigo)''',
'''usuarios = sorted(uc.grupos["account users"])
objs = [o for o, d in uc.objetos.items() if d["tipo"] in ("TABLE", "VIEW") and o.startswith("ventas.")]
pares = sum(uc.puede(u, "SELECT", o)[0] for u in usuarios for o in objs)
resultado_s2 = (pares, tuple(u for u in usuarios if uc.puede(u, "SELECT", "ventas.oro.ventas_diarias")[0]))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
