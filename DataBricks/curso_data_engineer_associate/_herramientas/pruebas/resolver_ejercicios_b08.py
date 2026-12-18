"""Prueba de mantenimiento: rellena B08_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''pagina, llamadas, tiendas = 1, 0, []
while pagina:
    resp = api_tiendas(pagina, tamano=4)
    llamadas += 1
    tiendas += resp["data"]
    pagina = resp["next_page"]
resultado_m1 = (llamadas, len(tiendas), sum(t["metros_cuadrados"] for t in tiendas))''',
'''carpeta = f"{RUTA_SALIDA}/ej_tiendas"
Path(carpeta).mkdir(parents=True, exist_ok=True)
pagina = 1
while pagina:
    resp = api_tiendas(pagina, tamano=7)
    with open(f"{carpeta}/pagina_{pagina:03d}.json", "w", encoding="utf-8") as f:
        f.write("\\n".join(json.dumps(r, ensure_ascii=False) for r in resp["data"]))
    pagina = resp["next_page"]
df = spark.read.json(carpeta)
resultado_m2 = (len(list(Path(carpeta).glob("*.json"))), df.count(), df.select("codigo_pais").distinct().count())''',
'''def rangos_jdbc(columna, inferior, superior, n):
    paso = superior // n - inferior // n
    out, actual = [], inferior
    for i in range(n):
        desde = f"{columna} >= {actual}" if i else None
        actual += paso
        hasta = f"{columna} < {actual}" if i < n - 1 else None
        out.append(desde if hasta is None else f"{hasta} or {columna} is null" if desde is None else f"{desde} AND {hasta}")
    return out
resultado_m3 = tuple(rangos_jdbc("id", 0, 1000, 3))''',
'''pedidos_bd = spark.createDataFrame(api_pedidos(0, 10_000)["data"])
mn, mx = pedidos_bd.agg(F.min("id_pedido"), F.max("id_pedido")).first()
resultado_d1 = (mn, mx, tuple(pedidos_bd.filter(c).count() for c in rangos_jdbc("id_pedido", mn, mx + 1, 4)))''',
'''def con_reintentos(funcion, intentos, espera):
    esperas = []
    for i in range(1, intentos + 1):
        try:
            return funcion(), i, tuple(esperas)
        except ConnectionError:
            if i == intentos:
                raise
            esperas.append(espera)
            time.sleep(espera)
            espera *= 2
_, usados, esperas = con_reintentos(ApiInestable(fallos=3).get, 5, 0.01)
resultado_d2 = (usados, esperas)''',
'''def ingerir():
    ultimo = spark.table(TA).agg(F.max("id_pedido")).first()[0] if spark.catalog.tableExists(TA) else 0
    llamadas = 0
    while True:
        datos = api_pedidos(ultimo or 0, 300)["data"]
        if not datos:
            return llamadas, ultimo
        spark.createDataFrame(datos).write.mode("append").saveAsTable(TA)
        llamadas += 1
        ultimo = max(d["id_pedido"] for d in datos)
llamadas, _ = ingerir()
_, ultimo = ingerir()
resultado_s1 = (llamadas, spark.table(TA).count(), ultimo)''',
'''resultado_s2 = ("L", "A", "F", "U", "K", "J", "L")''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
