"""Prueba de mantenimiento: rellena B21_ejercicios con soluciones de referencia. NO compartir con estudiantes.

Uso (desde la raíz del curso):
    python _herramientas/pruebas/resolver_ejercicios_b21.py bloque_21_buenas_practicas/B21_ejercicios.ipynb
"""
import os
import sys
import tempfile

import nbformat

SOL = [
'''import re
import unicodedata

def a_snake_case(nombre):
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    con_guiones = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", sin_tildes.strip())
    return re.sub(r"[^a-z0-9]+", "_", con_guiones.lower()).strip("_")

resultado_m1 = tuple(a_snake_case(n) for n in NOMBRES_SUCIOS)''',
'''nuevas = {
    "importe": F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2),
    "mes": F.substring("fecha_hora", 1, 7),
    "es_grande": F.col("cantidad") >= 4,
}
r = ventas.withColumns(nuevas)
resultado_m2 = (tuple(r.columns[-3:]), r.filter("es_grande").count(), r.select("mes").distinct().count())''',
'''def limpiar(df):
    return df.filter(F.col("id_cliente").isNotNull())

def con_importe(df):
    return df.withColumn("importe", F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")))

def solo_anio(anio):
    def _f(df):
        return df.filter(F.col("fecha_hora").startswith(str(anio)))
    return _f

def resumir(df):
    return (df.groupBy("canal").agg(F.count("*").alias("ventas"), F.round(F.sum("importe"), 2).alias("total"))
              .orderBy("canal"))

filas = ventas.transform(limpiar).transform(con_importe).transform(solo_anio(2025)).transform(resumir).collect()
resultado_m3 = tuple((f["canal"], f["ventas"], f["total"]) for f in filas)''',
'''class ListaHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.registros = []
    def emit(self, record):
        self.registros.append((record.levelname, record.getMessage()))

log = logging.getLogger("b21.d1")
log.setLevel(logging.INFO)
log.handlers.clear()
manejador = ListaHandler()
log.addHandler(manejador)
log.propagate = False

log.info("Filas leídas: %d", SUCIOS.count())
invalidas = SUCIOS.filter("cantidad <= 0 OR precio_unitario <= 0").count()
if invalidas:
    log.warning("Filas con cantidad o precio no positivos: %d", invalidas)
log.debug("No debe aparecer")
nulos = SUCIOS.filter(F.col("canal").isNull()).count()
if nulos:
    log.error("Filas sin canal: %d", nulos)
resultado_d1 = tuple(manejador.registros)''',
'''entrada = SUCIOS.select("cantidad", "precio_unitario", "descuento")
esperado = spark.createDataFrame(
    [(2, 10.0, 0.1, 18.0), (0, 5.0, 0.0, 0.0), (1, -3.0, 0.2, -2.4), (5, 7.5, 0.9, 3.75), (3, 12.0, None, 36.0),
     (1, 8.0, 0.0, 8.0)], "cantidad int, precio_unitario double, descuento double, importe double")

def pasa(funcion):
    obtenido = funcion(entrada)
    return obtenido.exceptAll(esperado).count() == 0 and esperado.exceptAll(obtenido).count() == 0

resultado_d2 = (pasa(importe_correcto), pasa(importe_con_error))''',
'''def ejecutar(df, config):
    for condicion in config["filtros"]:
        df = df.filter(F.expr(condicion))
    metricas = [F.expr(expr).alias(nombre) for nombre, expr in config["metricas"].items()]
    return df.groupBy(*config["agrupar_por"]).agg(*metricas).orderBy(config["orden"])

resultado_s1 = tuple(tuple(f) for f in ejecutar(ventas, CONFIG).collect())''',
'''REGLAS = {
    "id_unico": None,
    "canal_informado": "canal IS NOT NULL",
    "cantidad_positiva": "cantidad > 0",
    "precio_positivo": "precio_unitario > 0",
    "descuento_valido": "descuento BETWEEN 0 AND 0.5",
    "fecha_legible": "try_to_timestamp(fecha_hora, 'yyyy-MM-dd HH:mm:ss') IS NOT NULL",
}

def validar(df, reglas):
    exprs = [F.sum(F.when(~F.coalesce(F.expr(c), F.lit(False)), 1).otherwise(0)).alias(n)
             for n, c in reglas.items() if c is not None]
    fila = df.select(*exprs, (F.count("*") - F.countDistinct("id_venta")).alias("id_unico")).first().asDict()
    return tuple((n, int(fila[n])) for n in reglas)

resultado_s2 = validar(SUCIOS, REGLAS)''',
]
nb = nbformat.read(sys.argv[1], as_version=4)
i = 0
for c in nb.cells:
    if c.cell_type == "code" and c.source.startswith("# ✍️ Tu solución"):
        c.source = SOL[i]
        i += 1
assert i == len(SOL), i
salida = os.path.join(tempfile.gettempdir(), "B21_ejercicios_resuelto.ipynb")
nbformat.write(nb, salida)
print("Notebook resuelto:", salida)
