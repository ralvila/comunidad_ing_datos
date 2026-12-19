"""Celdas de preparación de cada bloque (se incrustan en el notebook de teoría y en el cuaderno de ejercicios).

Cada celda espera que antes se haya definido PREFIJO (p. ej. "b01" en la teoría y "b01e" en los ejercicios), para
que la teoría y los ejercicios no se pisen las tablas ni las carpetas.
"""

# ════════════════════════════════════════ Bloque 1 ════════════════════════════════════════
PREP_B01 = r'''
# 🧰 Preparación del Bloque 1: un "tema Kafka" exportado a archivos JSON y utilidades de lectura en streaming
import json
import random
from datetime import datetime, timedelta

from pyspark.sql import functions as F

RUTA_KAFKA = f"{RUTA_LANDING}/{PREFIJO}/kafka"           # cada lote del bus de mensajes llega como un archivo JSON
RUTA_DEVOLUCIONES = f"{RUTA_LANDING}/{PREFIJO}/devoluciones"  # archivos JSON "planos" cuyo esquema cambia
RUTA_CHK = f"{RUTA_CHECKPOINTS}/{PREFIJO}"
ESQUEMA_KAFKA = "key STRING, value STRING, topic STRING, partition INT, offset BIGINT, timestamp BIGINT"
CIUDADES = ["Bogotá", "Medellín", "Cali", "Lima", "Quito", "Santiago"]
CATEGORIAS = ["libros", "hogar", "tecnología", "juguetes"]


def _evento(offset, rnd, ts):
    tema = ("pedidos", "pedidos", "pedidos", "clientes", "productos")[offset % 5]
    if tema == "pedidos":
        clave = offset
        valor = {"id_pedido": offset, "id_cliente": rnd.randint(1, 50), "id_producto": rnd.randint(1, 20),
                 "cantidad": rnd.randint(1, 5), "precio": round(rnd.uniform(5, 200), 2),
                 "fecha_pedido": ts.strftime("%Y-%m-%d %H:%M:%S")}
    elif tema == "clientes":
        clave = rnd.randint(1, 50)
        valor = {"id_cliente": clave, "nombre": f"Cliente {clave}", "email": f"cliente{clave}@correo.com",
                 "ciudad": rnd.choice(CIUDADES), "actualizado": ts.strftime("%Y-%m-%d %H:%M:%S")}
    else:
        clave = rnd.randint(1, 20)
        valor = {"id_producto": clave, "nombre": f"Producto {clave}", "categoria": CATEGORIAS[clave % 4],
                 "precio_lista": round(10 + clave * 7.5, 2)}
    return {"key": str(clave), "value": json.dumps(valor, ensure_ascii=False), "topic": tema,
            "partition": offset % 3, "offset": offset, "timestamp": int(ts.timestamp() * 1000)}


def llegar_lote(lote, n=200, corruptos=False):
    """Simula la llegada del lote `lote` (0, 1, 2...) del bus de mensajes: n eventos de 3 temas en un archivo.
    Con corruptos=True, los pedidos cuyo offset es múltiplo de 10 llegan con un value que no es JSON válido."""
    rnd = random.Random(1000 + lote)
    base = datetime(2026, 1, 1) + timedelta(hours=lote)
    eventos = [_evento(lote * n + i, rnd, base + timedelta(seconds=15 * i)) for i in range(n)]
    if corruptos:
        for e in eventos:
            if e["offset"] % 10 == 0:
                e["value"] = e["value"][:14]          # JSON cortado: '{"id_pedido": ...'
    lineas = [json.dumps(e, ensure_ascii=False) for e in eventos]
    ruta = f"{RUTA_KAFKA}/lote_{lote:03d}.json"
    escribir_texto(ruta, "\n".join(lineas) + "\n", orden=lote)
    return ruta


def llegar_devoluciones(lote):
    """Archivos de devoluciones: el lote 1 trae una columna nueva (motivo) y el 2 un monto mal formado."""
    filas = []
    for i in range(5):
        d = {"id_devolucion": lote * 5 + i, "id_pedido": 100 + lote * 5 + i, "monto": round(10.5 + i, 2)}
        if lote >= 1:
            d["motivo"] = ["talla", "defecto", "retraso", "otro", "talla"][i]
        if lote == 2 and i == 0:
            d["monto"] = "diez"                       # tipo incorrecto: irá a _rescued_data con Auto Loader
        filas.append(json.dumps(d, ensure_ascii=False))
    escribir_texto(f"{RUTA_DEVOLUCIONES}/dev_{lote:03d}.json", "\n".join(filas) + "\n", orden=lote)


def leer_stream(ruta, formato, esquema=None, ubicacion_esquema=None, **opciones):
    """En Databricks usa Auto Loader (cloudFiles). En local, un streaming de archivos normal (mismas columnas,
    sin evolución de esquema ni _rescued_data). Las opciones cloudFiles.* solo se aplican en Databricks."""
    if EN_DATABRICKS:
        lector = (spark.readStream.format("cloudFiles").option("cloudFiles.format", formato)
                  .option("cloudFiles.schemaLocation", ubicacion_esquema))
        if esquema:
            lector = lector.schema(esquema)
    else:
        lector = spark.readStream.format(formato).schema(esquema or spark.read.format(formato).load(ruta).schema)
    for clave, valor in opciones.items():
        if EN_DATABRICKS or not clave.startswith("cloudFiles."):
            lector = lector.option(clave, valor)
    return lector.load(ruta)


def reiniciar_bloque():
    """Borra los archivos y checkpoints del bloque (las tablas se borran aparte)."""
    borrar_ruta(f"{RUTA_LANDING}/{PREFIJO}")
    borrar_ruta(RUTA_CHK)


reiniciar_bloque()
print("✅ Preparación lista: llegar_lote(), llegar_devoluciones(), leer_stream(), reiniciar_bloque()")
print("   RUTA_KAFKA =", RUTA_KAFKA)
'''

# ════════════════════════════════════════ Bloque 2 ════════════════════════════════════════
PREP_B02 = r'''
# 🧰 Preparación del Bloque 2: visitas y pedidos con hora del evento, que llegan en lotes (algunos con retraso)
import json
import random
from datetime import datetime, timedelta

from pyspark.sql import functions as F

RUTA_VISITAS = f"{RUTA_LANDING}/{PREFIJO}/visitas"
RUTA_PEDIDOS = f"{RUTA_LANDING}/{PREFIJO}/pedidos"
RUTA_CHK = f"{RUTA_CHECKPOINTS}/{PREFIJO}"
ESQ_VISITAS = "id_visita BIGINT, id_cliente INT, pagina STRING, ts_visita TIMESTAMP"
ESQ_PEDIDOS = "id_pedido BIGINT, id_cliente INT, monto DOUBLE, ts_pedido TIMESTAMP"
INICIO = datetime(2026, 3, 1, 10, 0, 0)
PAGINAS = ["inicio", "ofertas", "producto", "carrito"]


def _fmt(t):
    return t.strftime("%Y-%m-%d %H:%M:%S")


def llegar_lote(lote, tardios=0):
    """Escribe el lote `lote`: 20 visitas en los 10 minutos [10:00 + 10*lote, +10) y 8 pedidos hechos entre 1 y 20
    minutos después de una visita (el último, del cliente 11, que no navega por la web). Con tardios=k, añade k visitas de hace 40 minutos (datos que llegan tarde)."""
    rnd = random.Random(2000 + lote)
    base = INICIO + timedelta(minutes=10 * lote)
    visitas, pedidos = [], []
    for i in range(20):
        t = base + timedelta(seconds=30 * i)
        visitas.append({"id_visita": lote * 100 + i, "id_cliente": rnd.randint(1, 10),
                        "pagina": rnd.choice(PAGINAS), "ts_visita": _fmt(t)})
    for j in range(8):
        v = visitas[rnd.randrange(20)]
        t = datetime.strptime(v["ts_visita"], "%Y-%m-%d %H:%M:%S") + timedelta(minutes=rnd.randint(1, 20))
        cliente = v["id_cliente"] if j < 7 else 11            # el último pedido es de un cliente sin visitas
        pedidos.append({"id_pedido": lote * 100 + j, "id_cliente": cliente,
                        "monto": round(rnd.uniform(10, 300), 2), "ts_pedido": _fmt(t)})
    for k in range(tardios):
        visitas.append({"id_visita": lote * 100 + 50 + k, "id_cliente": 1, "pagina": "inicio",
                        "ts_visita": _fmt(base - timedelta(minutes=40) + timedelta(seconds=k))})
    escribir_texto(f"{RUTA_VISITAS}/lote_{lote:03d}.json", "\n".join(json.dumps(x) for x in visitas) + "\n", lote)
    escribir_texto(f"{RUTA_PEDIDOS}/lote_{lote:03d}.json", "\n".join(json.dumps(x) for x in pedidos) + "\n", lote)


def stream_de(ruta, esquema):
    """Fuente de streaming de archivos JSON: un archivo (= un lote) por micro-lote, para ver el efecto de cada lote."""
    return spark.readStream.schema(esquema).option("maxFilesPerTrigger", 1).json(ruta)


def reiniciar_bloque():
    borrar_ruta(f"{RUTA_LANDING}/{PREFIJO}")
    borrar_ruta(RUTA_CHK)


reiniciar_bloque()
print("✅ Preparación lista: llegar_lote(lote, tardios=0), stream_de(ruta, esquema), reiniciar_bloque()")
'''

# ════════════════════════════════════════ Bloque 3 ════════════════════════════════════════
PREP_B03 = r'''
# 🧰 Preparación del Bloque 3: pedidos "crudos" con duplicados, nulos, valores inválidos y formatos mezclados
import json
from datetime import datetime, timedelta

from pyspark.sql import functions as F

RUTA_CRUDOS = f"{RUTA_LANDING}/{PREFIJO}/pedidos"
RUTA_CHK = f"{RUTA_CHECKPOINTS}/{PREFIJO}"
ESQ_CRUDO = ("id_pedido BIGINT, id_cliente INT, email STRING, cantidad INT, precio DOUBLE, "
             "fecha_pedido STRING, ts_evento TIMESTAMP")
INICIO = datetime(2026, 4, 1, 8, 0, 0)


def _pedido(i):
    t = INICIO + timedelta(minutes=2 * i)
    return {
        "id_pedido": i,
        "id_cliente": None if i % 17 == 0 else i % 40 + 1,
        "email": f"  Cliente{i % 40 + 1}@Correo.COM " if i % 3 == 0 else f"cliente{i % 40 + 1}@correo.com",
        "cantidad": 0 if i % 13 == 0 else i % 5 + 1,
        "precio": None if i % 19 == 0 else round(5 + (i * 37 % 200) / 2, 2),
        "fecha_pedido": t.strftime("%d/%m/%Y %H:%M") if i % 2 else t.strftime("%Y-%m-%d %H:%M:%S"),
        "ts_evento": t.strftime("%Y-%m-%d %H:%M:%S"),
    }


def llegar_lote(lote):
    """Lote `lote`: pedidos 25*lote .. 25*lote+29. Los 5 últimos se reenvían en el lote siguiente (reintentos del
    productor) y los 2 primeros vienen repetidos dentro del mismo archivo."""
    ids = list(range(25 * lote, 25 * lote + 30))
    filas = [_pedido(i) for i in ids] + [_pedido(i) for i in ids[:2]]
    escribir_texto(f"{RUTA_CRUDOS}/lote_{lote:03d}.json", "\n".join(json.dumps(f) for f in filas) + "\n", lote)


def stream_crudos():
    """Pedidos crudos en streaming, un archivo por micro-lote."""
    return spark.readStream.schema(ESQ_CRUDO).option("maxFilesPerTrigger", 1).json(RUTA_CRUDOS)


def crudos():
    """Los mismos pedidos crudos, en batch."""
    return spark.read.schema(ESQ_CRUDO).json(RUTA_CRUDOS)


def reiniciar_bloque():
    borrar_ruta(f"{RUTA_LANDING}/{PREFIJO}")
    borrar_ruta(RUTA_CHK)


reiniciar_bloque()
print("✅ Preparación lista: llegar_lote(lote), stream_crudos(), crudos(), ESQ_CRUDO, reiniciar_bloque()")
'''

# ════════════════════════════════════════ Bloque 4 ════════════════════════════════════════
PREP_B04 = r'''
# 🧰 Preparación del Bloque 4: un feed CDC de la tabla de clientes de la base de datos operativa
import json
from datetime import datetime, timedelta

from pyspark.sql import functions as F
from pyspark.sql.window import Window

RUTA_CDC = f"{RUTA_LANDING}/{PREFIJO}/cdc_clientes"
RUTA_CHK = f"{RUTA_CHECKPOINTS}/{PREFIJO}"
ESQ_CDC = ("id_cliente INT, nombre STRING, email STRING, ciudad STRING, operacion STRING, "
           "secuencia BIGINT, ts_cambio TIMESTAMP")
_T0 = datetime(2026, 5, 1, 9, 0, 0)
CIUDADES = ["Bogotá", "Medellín", "Cali", "Lima", "Quito"]


def _cambio(id_cliente, operacion, secuencia, ciudad=None, nombre=None):
    return {"id_cliente": id_cliente,
            "nombre": None if operacion == "DELETE" else (nombre or f"Cliente {id_cliente}"),
            "email": None if operacion == "DELETE" else f"cliente{id_cliente}@correo.com",
            "ciudad": None if operacion == "DELETE" else (ciudad or CIUDADES[id_cliente % 5]),
            "operacion": operacion, "secuencia": secuencia,
            "ts_cambio": (_T0 + timedelta(minutes=secuencia)).strftime("%Y-%m-%d %H:%M:%S")}


LOTES_CDC = {
    # Carga inicial: 10 clientes
    0: [_cambio(i, "INSERT", i) for i in range(1, 11)],
    # Cambios: 2 y 3 se mudan (3 dos veces en el mismo lote), 4 se da de baja, llega el 11
    1: [_cambio(2, "UPDATE", 20, "Lima"), _cambio(3, "UPDATE", 21, "Quito"), _cambio(4, "DELETE", 22),
        _cambio(3, "UPDATE", 23, "Cali"), _cambio(11, "INSERT", 24)],
    # Más cambios: un cambio ATRASADO del 2 (secuencia 15 < 20, debe ignorarse), el 5 cambia de nombre,
    # el 11 se da de baja y el 3 vuelve a mudarse
    2: [_cambio(2, "UPDATE", 15, "Medellín"), _cambio(5, "UPDATE", 30, nombre="Cliente Cinco"),
        _cambio(11, "DELETE", 31), _cambio(3, "UPDATE", 32, "Bogotá")],
}


def llegar_lote(lote):
    """Escribe el lote `lote` (0, 1 o 2) del feed CDC en RUTA_CDC."""
    filas = "\n".join(json.dumps(c, ensure_ascii=False) for c in LOTES_CDC[lote]) + "\n"
    escribir_texto(f"{RUTA_CDC}/lote_{lote:03d}.json", filas, orden=lote)


def stream_cdc():
    """Feed CDC en streaming, un archivo (lote) por micro-lote."""
    return spark.readStream.schema(ESQ_CDC).option("maxFilesPerTrigger", 1).json(RUTA_CDC)


def feed():
    """El feed CDC completo en batch."""
    return spark.read.schema(ESQ_CDC).json(RUTA_CDC)


def reiniciar_bloque():
    borrar_ruta(f"{RUTA_LANDING}/{PREFIJO}")
    borrar_ruta(RUTA_CHK)


reiniciar_bloque()
print("✅ Preparación lista: llegar_lote(0|1|2), stream_cdc(), feed(), ESQ_CDC, reiniciar_bloque()")
'''

# ════════════════════════════════════════ Bloque 5 ════════════════════════════════════════
PREP_B05 = r'''
# 🧰 Preparación del Bloque 5: tablas de plata (clientes y pedidos) con Change Data Feed activado
from pyspark.sql import functions as F
from pyspark.sql.window import Window

RUTA_CHK = f"{RUTA_CHECKPOINTS}/{PREFIJO}"
CLIENTES = tabla(f"{PREFIJO}_clientes")
PEDIDOS = tabla(f"{PREFIJO}_pedidos")
CIUDADES = ["Bogotá", "Medellín", "Cali", "Lima", "Quito"]


def crear_tablas():
    """(Re)crea clientes (10) y pedidos (40) con CDF. Versión 0 = CREATE, versión 1 = carga inicial."""
    for t in (CLIENTES, PEDIDOS):
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    spark.sql(f"""CREATE TABLE {CLIENTES} (id_cliente INT, nombre STRING, email STRING, ciudad STRING)
                  TBLPROPERTIES (delta.enableChangeDataFeed = true)""")
    spark.sql(f"""CREATE TABLE {PEDIDOS} (id_pedido INT, id_cliente INT, monto DOUBLE, fecha DATE)
                  TBLPROPERTIES (delta.enableChangeDataFeed = true)""")
    spark.createDataFrame([(i, f"Cliente {i}", f"cliente{i}@correo.com", CIUDADES[i % 5]) for i in range(1, 11)],
                          "id_cliente INT, nombre STRING, email STRING, ciudad STRING") \
         .write.mode("append").saveAsTable(CLIENTES)
    spark.range(1, 41).select(F.col("id").cast("int").alias("id_pedido"),
                              ((F.col("id") % 10) + 1).cast("int").alias("id_cliente"),
                              (F.col("id") * 7.5).alias("monto"),
                              F.date_add(F.lit("2026-06-01").cast("date"), (F.col("id") % 5).cast("int")).alias("fecha")) \
         .write.mode("append").saveAsTable(PEDIDOS)


def version(t):
    """Última versión de una tabla Delta."""
    return spark.sql(f"DESCRIBE HISTORY {t}").agg(F.max("version")).first()[0]


def reiniciar_bloque():
    borrar_ruta(RUTA_CHK)


reiniciar_bloque()
crear_tablas()
print("✅ Preparación lista:", CLIENTES, "y", PEDIDOS, "con CDF | crear_tablas(), version(t), reiniciar_bloque()")
'''

PREP_B06 = r'''
# 🧰 Preparación del Bloque 6: ventas, tiendas, productos e historial de precios
from pyspark.sql import functions as F
from pyspark.sql.window import Window

TIENDAS = tabla(f"{PREFIJO}_tiendas")
PRODUCTOS = tabla(f"{PREFIJO}_productos")
PRECIOS = tabla(f"{PREFIJO}_precios")
VENTAS = tabla(f"{PREFIJO}_ventas")

spark.createDataFrame([(1, "Bogotá", "Andina"), (2, "Medellín", "Andina"), (3, "Cali", "Pacífico"),
                       (4, "Lima", None)], "id_tienda INT, ciudad STRING, region STRING") \
     .write.mode("overwrite").saveAsTable(TIENDAS)
spark.createDataFrame([(1, "Portátil", "tecnología"), (2, "Audífonos", "tecnología"), (3, "Lámpara", "hogar"),
                       (4, "Cojín", "hogar"), (5, "Chaqueta", "ropa"), (6, "Camiseta", "ropa")],
                      "id_producto INT, nombre STRING, categoria STRING").write.mode("overwrite").saveAsTable(PRODUCTOS)
# Precio vigente desde una fecha: los productos 1, 3 y 5 suben un 10 % el 5 de marzo
_base = {1: 1000.0, 2: 80.0, 3: 45.0, 4: 15.0, 5: 120.0, 6: 20.0}
_precios = [(p, "2026-02-01", v) for p, v in _base.items()] + \
           [(p, "2026-03-05", round(_base[p] * 1.1, 2)) for p in (1, 3, 5)]
spark.createDataFrame(_precios, "id_producto INT, desde STRING, precio DOUBLE") \
     .select("id_producto", F.col("desde").cast("date").alias("desde"), "precio") \
     .write.mode("overwrite").saveAsTable(PRECIOS)
# 60 ventas en 10 días; las ventas 20, 40 y 60 tienen una tienda (9) que no existe en TIENDAS
spark.range(1, 61).select(
    F.col("id").cast("int").alias("id_venta"),
    F.date_add(F.lit("2026-03-01").cast("date"), (F.col("id") % 10).cast("int")).alias("fecha"),
    F.when(F.col("id") % 20 == 0, 9).otherwise(F.col("id") % 3 + 1).cast("int").alias("id_tienda"),
    (F.floor(F.col("id") / 3) % 6 + 1).cast("int").alias("id_producto"),
    (F.col("id") % 4 + 1).cast("int").alias("cantidad"),
).write.mode("overwrite").saveAsTable(VENTAS)


def limpiar_bloque():
    for t in (TIENDAS, PRODUCTOS, PRECIOS, VENTAS):
        spark.sql(f"DROP TABLE IF EXISTS {t}")


print("✅ Preparación lista:", VENTAS, "(60)", TIENDAS, "(4)", PRODUCTOS, "(6)", PRECIOS, "(9) | limpiar_bloque()")
'''

PREP_B07 = r'''
# 🧰 Preparación del Bloque 7: eventos JSON heterogéneos y reseñas de clientes
import json
from pyspark.sql import functions as F

CRUDOS = tabla(f"{PREFIJO}_eventos_crudos")
RESENAS_TXT = [
    "El envío llegó tarde y la caja estaba rota. Quiero un reembolso.",
    "Excelente producto, funciona perfecto. Lo recomiendo.",
    "No puedo iniciar sesión en la app desde ayer, me sale error 500.",
    "La factura tiene un cobro doble, por favor revisen mi cuenta.",
    "Muy buena atención, me escribieron a ana.perez@correo.com para confirmar.",
    "Pésima calidad, se dañó en una semana. Llamen al 300 555 1234.",
]


def _evento(i):
    e = {"id": i, "tipo": ["visita", "compra", "reseña"][i % 3], "ts": f"2026-04-01T10:{i:02d}:00",
         "usuario": {"id": 100 + i % 7, "pais": ["CO", "PE", "MX"][(i // 2) % 3]}}
    if i % 4 != 0:
        e["dispositivo"] = {"so": ["android", "ios", "web"][i % 3], "version": f"{i % 5}.0"}
    if e["tipo"] == "compra":
        e["items"] = [{"sku": f"P{(i + k) % 5}", "precio": 10.0 + 5 * ((i + k) % 5), "cantidad": 1 + k}
                      for k in range(1 + i % 3)]
        if i == 7:
            e["items"][0]["precio"] = "12.5"            # un precio que llega como texto
    if e["tipo"] == "reseña":
        e["texto"] = RESENAS_TXT[(i // 3) % len(RESENAS_TXT)]
        e["estrellas"] = [1, 5, 2, 2, 4, 1][(i // 3) % 6]
    if i == 10:
        e["cupon"] = {"codigo": "ABRIL10", "descuento": 0.1}   # campo nuevo que solo trae un evento
    return json.dumps(e, ensure_ascii=False)


filas = [(i, _evento(i)) for i in range(1, 31)] + [(31, '{"id": 31, "tipo": "compra", "items": [')]   # JSON roto
spark.createDataFrame(filas, "id_fila INT, json STRING").write.mode("overwrite").saveAsTable(CRUDOS)


def limpiar_bloque():
    for nombre in ("eventos_crudos", "eventos", "compras_items", "resenas", "eventos_plata"):
        spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_' + nombre)}")


print("✅ Preparación lista:", CRUDOS, "(31 eventos JSON como texto, uno roto) | RESENAS_TXT | limpiar_bloque()")
'''

PREP_B08 = r'''
# 🧰 Preparación del Bloque 8: transacciones en varias monedas y tasas de cambio
import time
import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf, udf

TX = tabla(f"{PREFIJO}_transacciones")
TASAS = tabla(f"{PREFIJO}_tasas")
N_TX = 200_000

spark.createDataFrame([("COP", 0.00025), ("USD", 1.0), ("PEN", 0.27), ("MXN", 0.055)],
                      "moneda STRING, a_usd DOUBLE").write.mode("overwrite").saveAsTable(TASAS)
spark.range(1, N_TX + 1).select(
    F.col("id").alias("id_tx"),
    (F.col("id") % 500 + 1).cast("int").alias("id_cliente"),
    F.element_at(F.array(F.lit("COP"), F.lit("USD"), F.lit("PEN"), F.lit("MXN")),
                 (F.col("id") % 4 + 1).cast("int")).alias("moneda"),
    F.round(F.when(F.col("id") % 4 == 0, F.col("id") % 997 * 4000.0)       # COP: montos grandes
             .otherwise(F.col("id") % 997 * 1.5 + 0.5)
             * F.when(F.col("id") % 9973 == 0, 40).otherwise(1), 2).alias("monto"),   # 20 montos atípicos
    F.concat(F.lit("  Compra "), F.col("id") % 13, F.lit(" en TIENDA-"), F.col("id") % 7, F.lit(" ")).alias("descripcion"),
).write.mode("overwrite").saveAsTable(TX)


def cronometrar(nombre, df):
    """Ejecuta df (sin traer filas) y devuelve los segundos que tardó."""
    inicio = time.time()
    try:
        df.write.format("noop").mode("overwrite").save()
    except Exception:   # si el formato noop no está disponible, forzamos el cálculo de todas las columnas
        df.select(F.sum(F.hash(*df.columns))).collect()
    s = time.time() - inicio
    print(f"⏱️ {nombre}: {s:.2f} s")
    return s


def limpiar_bloque():
    for t in (TX, TASAS):
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    for f in ("iva", "normalizar", "a_usd", "clientes_de"):
        spark.sql(f"DROP FUNCTION IF EXISTS {tabla(PREFIJO + '_' + f)}")


print("✅ Preparación lista:", TX, f"({N_TX:,} filas)", TASAS, "| cronometrar(nombre, df), limpiar_bloque()")
'''

# Utilidades comunes de los bloques de pipelines declarativos (9, 10 y 11). Cada bloque define antes:
# NOMBRE_PIPELINE, ARCHIVOS (nombre de archivo → código), CONFIGURACION (dict), T (tablas) y emular(...).
PIPELINE_COMUN = r'''
import io
import shutil
import time


def ejecutar_pipeline(full_refresh=False, seleccion=None, configuracion=None):
    """Sube el código, crea o actualiza el pipeline y lanza una actualización; espera a que termine.
    full_refresh=True con seleccion=[...] reprocesa solo esas tablas. En local, emula el resultado."""
    global ID_PIPELINE
    config = dict(CONFIGURACION, **(configuracion or {}))
    if not EN_DATABRICKS:
        emular(full_refresh=full_refresh, seleccion=seleccion, config=config)
        print("⏹️ COMPLETED (emulación local)")
        return {"estado": "COMPLETED"}
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.service.pipelines import FileLibrary, PipelineLibrary
    from databricks.sdk.service.workspace import ImportFormat
    w = WorkspaceClient()
    carpeta = f"/Workspace/Users/{w.current_user.me().user_name}/curso_dep_pipelines/{NOMBRE_PIPELINE}"
    w.workspace.mkdirs(carpeta)
    librerias = []
    for nombre, codigo in ARCHIVOS.items():
        ruta = f"{carpeta}/{nombre}"
        w.workspace.upload(ruta, io.BytesIO(codigo.encode()), format=ImportFormat.RAW, overwrite=True)
        librerias.append(PipelineLibrary(file=FileLibrary(path=ruta)))
    spec = dict(name=NOMBRE_PIPELINE, catalog=CATALOGO, schema=ESQUEMA, serverless=True, development=True,
                continuous=False, libraries=librerias, configuration=config)
    existentes = list(w.pipelines.list_pipelines(filter=f"name LIKE '{NOMBRE_PIPELINE}'"))
    if existentes:
        ID_PIPELINE = existentes[0].pipeline_id
        w.pipelines.update(ID_PIPELINE, **spec)
    else:
        ID_PIPELINE = w.pipelines.create(**spec).pipeline_id
    if full_refresh and seleccion:
        r = w.pipelines.start_update(ID_PIPELINE, full_refresh_selection=seleccion)
    else:
        r = w.pipelines.start_update(ID_PIPELINE, full_refresh=full_refresh)
    print(f"▶️ Pipeline {NOMBRE_PIPELINE} ({ID_PIPELINE}) | actualización {r.update_id}")
    inicio = time.time()
    while True:
        estado = w.pipelines.get_update(ID_PIPELINE, r.update_id).update.state.value
        if estado in ("COMPLETED", "FAILED", "CANCELED"):
            break
        time.sleep(15)
    print(f"⏹️ {estado} en {time.time() - inicio:.0f} s")
    if estado != "COMPLETED":
        for e in w.pipelines.list_pipeline_events(ID_PIPELINE, filter="level='ERROR'", max_results=5):
            print("❌", e.message)
        raise RuntimeError(f"La actualización del pipeline terminó en {estado}")
    return {"estado": estado, "id_pipeline": ID_PIPELINE, "id_update": r.update_id}


def borrar_pipeline():
    """Borra el pipeline (y con él sus tablas), las tablas emuladas y la carpeta de entrada."""
    if EN_DATABRICKS:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        for p in w.pipelines.list_pipelines(filter=f"name LIKE '{NOMBRE_PIPELINE}'"):
            w.pipelines.delete(p.pipeline_id)
        for _ in range(24):   # el borrado de las tablas del pipeline puede tardar unos segundos
            if not any(spark.catalog.tableExists(t) for t in T.values()):
                break
            time.sleep(5)
    for t in T.values():
        try:
            spark.sql(f"DROP TABLE IF EXISTS {t}")
        except Exception:
            pass
    shutil.rmtree(ENTRADA, ignore_errors=True)
    _ESTADO.clear()


ID_PIPELINE = None
_ESTADO = {}            # estado de la emulación local (qué archivos se procesaron, con qué parámetros)
'''

PREP_B09 = r'''
# 🧰 Preparación del Bloque 9: pedidos de la web (JSON), la app (CSV) y un histórico; pipeline en Python
import json
from pathlib import Path
from pyspark.sql import functions as F

ENTRADA = f"{RUTA_DATOS}/{PREFIJO}_entrada"
TIENDAS = tabla(f"{PREFIJO}_tiendas")            # dimensión fuera del pipeline
NOMBRE_PIPELINE = f"curso_dep_{PREFIJO}"
T = {n: tabla(f"{PREFIJO}_{n}") for n in ("pedidos_bronce", "pedidos_plata", "ventas_ciudad")}
ESQ_PEDIDOS = "id_pedido BIGINT, ts TIMESTAMP, id_tienda INT, monto DOUBLE"
CONFIGURACION = {"curso.monto_minimo": "0"}


def _pedido(i):
    tienda = None if i % 11 == 0 else i % 4 + 1
    monto = -5.0 if i % 7 == 0 else round(10 + (i * 37) % 90 + 0.5, 2)
    return i, f"2026-05-{1 + i % 20:02d} 1{i % 10}:00:00", tienda, monto


def llegar_lote(lote):
    """Lote n: 10 pedidos por la web (JSON) y 6 por la app (CSV)."""
    web = [_pedido(lote * 100 + k) for k in range(1, 11)]
    app = [_pedido(lote * 100 + k) for k in range(51, 57)]
    escribir_texto(f"{ENTRADA}/web/lote_{lote:03d}.json", "\n".join(
        json.dumps({"id_pedido": i, "ts": ts, "id_tienda": t, "monto": m}) for i, ts, t, m in web), orden=lote)
    escribir_texto(f"{ENTRADA}/app/lote_{lote:03d}.csv", "id_pedido,ts,id_tienda,monto\n" + "\n".join(
        f"{i},{ts},{'' if t is None else t},{m}" for i, ts, t, m in app), orden=lote)
    return len(web) + len(app)


CODIGO_PIPELINE = f"""
from pyspark import pipelines as dp
from pyspark.sql import functions as F

ENTRADA = "{ENTRADA}"
ESQ_PEDIDOS = "{ESQ_PEDIDOS}"
MINIMO = float(spark.conf.get("curso.monto_minimo", "0"))      # parámetro del pipeline

# Bronce: UNA streaming table que reciben TRES flujos
dp.create_streaming_table("{PREFIJO}_pedidos_bronce", comment="Pedidos de la web, la app y el histórico")


@dp.append_flow(target="{PREFIJO}_pedidos_bronce", name="{PREFIJO}_flujo_web")
def flujo_web():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").schema(ESQ_PEDIDOS)
            .load(ENTRADA + "/web").withColumn("canal", F.lit("web")))


@dp.append_flow(target="{PREFIJO}_pedidos_bronce", name="{PREFIJO}_flujo_app")
def flujo_app():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv").option("header", "true")
            .schema(ESQ_PEDIDOS).load(ENTRADA + "/app").withColumn("canal", F.lit("app")))


@dp.append_flow(target="{PREFIJO}_pedidos_bronce", name="{PREFIJO}_flujo_historico", once=True)
def flujo_historico():                     # carga única (backfill): solo corre una vez o en un full refresh
    return spark.read.schema(ESQ_PEDIDOS).json(ENTRADA + "/historico").withColumn("canal", F.lit("historico"))


# Plata: streaming table con expectativas (procesa cada pedido una sola vez)
@dp.table(name="{PREFIJO}_pedidos_plata", comment="Pedidos válidos")
@dp.expect_or_drop("monto_minimo", f"monto > {{MINIMO}}")
@dp.expect_or_drop("tienda_informada", "id_tienda IS NOT NULL")
def pedidos_plata():
    return spark.readStream.table("{PREFIJO}_pedidos_bronce").withColumn("fecha", F.to_date("ts"))


# Vista temporal: solo existe dentro del pipeline
@dp.temporary_view(name="tiendas_activas")
def tiendas_activas():
    return spark.read.table("{TIENDAS}").filter("activa")


# Oro: vista materializada (siempre correcta; refresco incremental cuando se puede)
@dp.materialized_view(name="{PREFIJO}_ventas_ciudad", comment="Ventas por ciudad de tiendas activas")
def ventas_ciudad():
    return (spark.read.table("{PREFIJO}_pedidos_plata").join(spark.read.table("tiendas_activas"), "id_tienda")
            .groupBy("ciudad").agg(F.count("*").alias("pedidos"), F.round(F.sum("monto"), 2).alias("ventas")))
"""
ARCHIVOS = {"transformaciones.py": CODIGO_PIPELINE}


def emular(full_refresh=False, seleccion=None, config=None):
    """Solo en local: reproduce con Spark normal lo que hace el pipeline (que solo existe en Databricks)."""
    minimo = float(config["curso.monto_minimo"])

    def reiniciar(n):
        return full_refresh and (seleccion is None or f"{PREFIJO}_{n}" in seleccion)

    # Bronce (streaming table con 3 flujos): cada archivo se lee una sola vez; el histórico, solo la primera vez
    if reiniciar("pedidos_bronce") or "bronce" not in _ESTADO:
        _ESTADO["bronce"] = set()
        spark.sql(f"DROP TABLE IF EXISTS {T['pedidos_bronce']}")
        (spark.read.schema(ESQ_PEDIDOS).json(f"{ENTRADA}/historico").withColumn("canal", F.lit("historico"))
         .write.saveAsTable(T["pedidos_bronce"]))
    for canal, fmt in (("web", "json"), ("app", "csv")):
        for f in sorted(Path(f"{ENTRADA}/{canal}").glob(f"*.{fmt}")):
            if str(f) not in _ESTADO["bronce"]:
                lector = spark.read.schema(ESQ_PEDIDOS)
                df = lector.json(str(f)) if fmt == "json" else lector.option("header", True).csv(str(f))
                df.withColumn("canal", F.lit(canal)).write.mode("append").saveAsTable(T["pedidos_bronce"])
                _ESTADO["bronce"].add(str(f))
    # Plata (streaming table): solo las filas de bronce aún no procesadas, con el mínimo vigente HOY
    if reiniciar("pedidos_plata") or "plata" not in _ESTADO:
        _ESTADO["plata"] = set()
        spark.sql(f"DROP TABLE IF EXISTS {T['pedidos_plata']}")
    bronce = spark.table(T["pedidos_bronce"])
    pendientes = bronce.filter(~F.col("id_pedido").isin(list(_ESTADO["plata"]))) if _ESTADO["plata"] else bronce
    (pendientes.filter(f"monto > {minimo} AND id_tienda IS NOT NULL").withColumn("fecha", F.to_date("ts"))
     .write.mode("append").saveAsTable(T["pedidos_plata"]))
    _ESTADO["plata"] |= {r.id_pedido for r in pendientes.select("id_pedido").collect()}
    # Oro (vista materializada): siempre el resultado correcto de su consulta
    (spark.table(T["pedidos_plata"]).join(spark.table(TIENDAS).filter("activa"), "id_tienda")
     .groupBy("ciudad").agg(F.count("*").alias("pedidos"), F.round(F.sum("monto"), 2).alias("ventas"))
     .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T["ventas_ciudad"]))
''' + PIPELINE_COMUN + r'''
borrar_pipeline()
spark.createDataFrame([(1, "Bogotá", True), (2, "Medellín", True), (3, "Cali", True), (4, "Lima", False)],
                      "id_tienda INT, ciudad STRING, activa BOOLEAN").write.mode("overwrite").saveAsTable(TIENDAS)
escribir_texto(f"{ENTRADA}/historico/historico.json", "\n".join(
    json.dumps({"id_pedido": i, "ts": ts, "id_tienda": t, "monto": m}) for i, ts, t, m in map(_pedido, range(1, 21))))
for canal in ("web", "app"):
    Path(f"{ENTRADA}/{canal}").mkdir(parents=True, exist_ok=True)
print("✅ Preparación lista | ENTRADA =", ENTRADA, "| histórico: 20 pedidos | pipeline:", NOMBRE_PIPELINE)
print("   llegar_lote(n), ejecutar_pipeline(full_refresh, seleccion, configuracion), borrar_pipeline(), T, TIENDAS")
'''

PREP_B10 = r'''
# 🧰 Preparación del Bloque 10: feed CDC de clientes y fotos (snapshots) de productos; pipeline con AUTO CDC
import json
from pathlib import Path
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ENTRADA = f"{RUTA_DATOS}/{PREFIJO}_entrada"
NOMBRE_PIPELINE = f"curso_dep_{PREFIJO}"
T = {n: tabla(f"{PREFIJO}_{n}") for n in ("clientes_cdc_bronce", "clientes_scd1", "clientes_scd2", "productos_scd2")}
ESQ_CDC = "id_cliente INT, nombre STRING, ciudad STRING, operacion STRING, secuencia BIGINT"
ESQ_FOTO = "id_producto INT, nombre STRING, precio DOUBLE"
CONFIGURACION = {}
_C = lambda i, op, s, ciudad=None, nombre=None: {"id_cliente": i, "nombre": nombre or f"Cliente {i}",  # noqa: E731
                                                 "ciudad": ciudad, "operacion": op, "secuencia": s}
CIUDAD_INICIAL = {1: "Bogotá", 2: "Medellín", 3: "Cali", 4: "Bogotá", 5: "Medellín", 6: "Cali"}
LOTES_CDC = {
    1: [_C(i, "INSERT", i, CIUDAD_INICIAL[i]) for i in range(1, 7)] + [
        _C(2, "UPDATE", 10, "Lima"), _C(3, "UPDATE", 11, "Cali", "Cliente Tres"), _C(4, "DELETE", 12),
        _C(5, "UPDATE", 13, "Quito")],
    2: [_C(2, "UPDATE", 8, "Cali"),                 # llega tarde: es anterior al cambio a Lima (10)
        _C(5, "UPDATE", 20, "Bogotá"), _C(7, "INSERT", 21, "Lima"),
        _C(4, "UPDATE", 9, "Quito")],                # llega tarde y es anterior al borrado (12)
    3: [_C(3, "UPDATE", 30, "Medellín", "Cliente Tres"), _C(2, "UPDATE", 31, "Quito", "Cliente Dos"),
        _C(1, "DELETE", 32)],
}
FOTOS = {
    1: [(1, "Portátil", 1000.0), (2, "Audífonos", 80.0), (3, "Lámpara", 45.0)],
    2: [(1, "Portátil", 1100.0), (2, "Audífonos", 80.0), (4, "Cojín", 15.0)],             # 3 desaparece, 4 es nuevo
    3: [(1, "Portátil", 1100.0), (2, "Audífonos", 75.0), (3, "Lámpara", 45.0), (4, "Cojín", 15.0)],
}


def llegar_lote(lote):
    """Deja en ENTRADA/cdc el lote CDC n y en ENTRADA/productos la foto n del catálogo de productos."""
    escribir_texto(f"{ENTRADA}/cdc/lote_{lote:03d}.json",
                   "\n".join(json.dumps(c, ensure_ascii=False) for c in LOTES_CDC[lote]), orden=lote)
    escribir_texto(f"{ENTRADA}/productos/foto_{lote:03d}.json", "\n".join(
        json.dumps({"id_producto": i, "nombre": n, "precio": p}, ensure_ascii=False) for i, n, p in FOTOS[lote]))
    return len(LOTES_CDC[lote]), len(FOTOS[lote])


CODIGO_PIPELINE = f"""
from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.utils import AnalysisException

ENTRADA = "{ENTRADA}"


@dp.table(name="{PREFIJO}_clientes_cdc_bronce", comment="Cambios CDC de clientes tal como llegan")
def clientes_cdc_bronce():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").schema("{ESQ_CDC}")
            .load(ENTRADA + "/cdc"))


# SCD tipo 1: solo el estado actual
dp.create_streaming_table("{PREFIJO}_clientes_scd1")
dp.create_auto_cdc_flow(
    target="{PREFIJO}_clientes_scd1", source="{PREFIJO}_clientes_cdc_bronce",
    keys=["id_cliente"], sequence_by=F.col("secuencia"),
    apply_as_deletes=F.expr("operacion = 'DELETE'"),
    except_column_list=["operacion"], stored_as_scd_type=1)

# SCD tipo 2: historia, pero solo cuando cambia la ciudad
dp.create_streaming_table("{PREFIJO}_clientes_scd2")
dp.create_auto_cdc_flow(
    target="{PREFIJO}_clientes_scd2", source="{PREFIJO}_clientes_cdc_bronce",
    keys=["id_cliente"], sequence_by=F.col("secuencia"),
    apply_as_deletes=F.expr("operacion = 'DELETE'"),
    except_column_list=["operacion"], stored_as_scd_type=2,
    track_history_column_list=["ciudad"])


# CDC a partir de fotos completas (snapshots) del catálogo de productos
def siguiente_foto(ultima_version):
    v = 1 if ultima_version is None else ultima_version + 1
    try:
        df = spark.read.schema("{ESQ_FOTO}").json(f"{{ENTRADA}}/productos/foto_{{v:03d}}.json")
        df.limit(1).collect()
        return df, v
    except AnalysisException:
        return None                      # no hay foto nueva


dp.create_streaming_table("{PREFIJO}_productos_scd2")
dp.create_auto_cdc_from_snapshot_flow(
    target="{PREFIJO}_productos_scd2", source=siguiente_foto, keys=["id_producto"], stored_as_scd_type=2)
"""
ARCHIVOS = {"transformaciones.py": CODIGO_PIPELINE}


def _scd2_desde_eventos(eventos, rastreadas):
    """Historia SCD2 (como AUTO CDC) a partir de todos los eventos de una clave, ordenados por secuencia."""
    versiones, actual = [], None
    for e in sorted(eventos, key=lambda e: e["secuencia"]):
        if e["operacion"] == "DELETE":
            if actual:
                actual["__END_AT"] = e["secuencia"]
                actual = None
            continue
        if actual and all(actual[c] == e[c] for c in rastreadas):
            actual["nombre"], actual["secuencia"] = e["nombre"], e["secuencia"]   # sin historia: en su sitio
            continue
        if actual:
            actual["__END_AT"] = e["secuencia"]
        actual = {"id_cliente": e["id_cliente"], "nombre": e["nombre"], "ciudad": e["ciudad"],
                  "secuencia": e["secuencia"], "__START_AT": e["secuencia"], "__END_AT": None}
        versiones.append(actual)
    return versiones


def emular(full_refresh=False, seleccion=None, config=None):
    """Solo en local: reproduce con Spark normal el resultado de AUTO CDC (que solo existe en Databricks)."""
    archivos = sorted(Path(f"{ENTRADA}/cdc").glob("*.json"))
    bronce = spark.read.schema(ESQ_CDC).json([str(a) for a in archivos])
    bronce.write.mode("overwrite").saveAsTable(T["clientes_cdc_bronce"])
    eventos = [r.asDict() for r in bronce.collect()]
    por_clave = {}
    for e in eventos:
        por_clave.setdefault(e["id_cliente"], []).append(e)
    scd1 = []
    for k, evs in por_clave.items():
        u = max(evs, key=lambda e: e["secuencia"])
        if u["operacion"] != "DELETE":
            scd1.append((k, u["nombre"], u["ciudad"], u["secuencia"]))
    spark.createDataFrame(scd1, "id_cliente INT, nombre STRING, ciudad STRING, secuencia BIGINT") \
         .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T["clientes_scd1"])
    scd2 = [v for evs in por_clave.values() for v in _scd2_desde_eventos(evs, ["ciudad"])]
    spark.createDataFrame([(v["id_cliente"], v["nombre"], v["ciudad"], v["secuencia"], v["__START_AT"], v["__END_AT"])
                           for v in scd2],
                          "id_cliente INT, nombre STRING, ciudad STRING, secuencia BIGINT, __START_AT BIGINT, "
                          "__END_AT BIGINT").write.mode("overwrite").option("overwriteSchema", "true") \
         .saveAsTable(T["clientes_scd2"])
    # Productos desde fotos: cada versión v compara la foto con la anterior
    filas, abiertas = [], {}
    for v in range(1, 100):
        ruta = Path(f"{ENTRADA}/productos/foto_{v:03d}.json")
        if not ruta.exists():
            break
        foto = {r["id_producto"]: r for r in map(json.loads, ruta.read_text(encoding="utf-8").splitlines())}
        for k in list(abiertas):
            if k not in foto or (foto[k]["nombre"], foto[k]["precio"]) != (abiertas[k][1], abiertas[k][2]):
                abiertas[k][4] = v
                del abiertas[k]
        for k, r in foto.items():
            if k not in abiertas:
                fila = [k, r["nombre"], r["precio"], v, None]
                filas.append(fila)
                abiertas[k] = fila
    spark.createDataFrame([tuple(f) for f in filas],
                          "id_producto INT, nombre STRING, precio DOUBLE, __START_AT BIGINT, __END_AT BIGINT") \
         .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T["productos_scd2"])
''' + PIPELINE_COMUN + r'''
borrar_pipeline()
for sub in ("cdc", "productos"):
    Path(f"{ENTRADA}/{sub}").mkdir(parents=True, exist_ok=True)
print("✅ Preparación lista | ENTRADA =", ENTRADA, "| pipeline:", NOMBRE_PIPELINE)
print("   llegar_lote(1|2|3), LOTES_CDC, FOTOS, ejecutar_pipeline(...), borrar_pipeline(), T")
'''

PREP_B11 = r'''
# 🧰 Preparación del Bloque 11: pedidos con problemas de calidad; pipeline con expectations y cuarentena
import json
from datetime import datetime
from pathlib import Path
from pyspark.sql import functions as F

ENTRADA = f"{RUTA_DATOS}/{PREFIJO}_entrada"
NOMBRE_PIPELINE = f"curso_dep_{PREFIJO}"
T = {n: tabla(f"{PREFIJO}_{n}") for n in ("pedidos_bronce", "pedidos_plata", "pedidos_cuarentena", "ventas_moneda")}
ESQ_PEDIDOS = "id_pedido BIGINT, ts TIMESTAMP, monto DOUBLE, moneda STRING, email STRING"
CONFIGURACION = {"curso.modo_id": "fail"}
REGLAS = {                                   # nombre → condición que debe cumplir un pedido válido
    "monto_positivo": "monto > 0",
    "moneda_valida": "moneda IN ('COP', 'USD', 'PEN')",
}
REGLA_AVISO = ("email_con_arroba", "coalesce(email, '') LIKE '%@%'")
REGLA_ID = ("id_informado", "id_pedido IS NOT NULL")


def llegar_lote(lote, con_id_nulo=False):
    """Lote n: 20 pedidos con algunos montos negativos, monedas no válidas y correos sin @."""
    filas = []
    for k in range(1, 21):
        filas.append({"id_pedido": None if (con_id_nulo and k == 20) else lote * 100 + k,
                      "ts": f"2026-06-{lote:02d} 10:{k:02d}:00",
                      "monto": -10.0 if k % 9 == 0 else float(10 * k + lote),
                      "moneda": "EUR" if k % 7 == 0 else ["COP", "USD", "PEN"][k % 3],
                      "email": f"cliente{k}correo.com" if k % 5 == 0 else f"cliente{k}@correo.com"})
    escribir_texto(f"{ENTRADA}/pedidos/lote_{lote:03d}.json", "\n".join(json.dumps(f) for f in filas), orden=lote)
    return len(filas)


CODIGO_PIPELINE = f"""
from pyspark import pipelines as dp
from pyspark.sql import functions as F

REGLAS = {REGLAS!r}
REGLA_AVISO = {REGLA_AVISO!r}
REGLA_ID = {REGLA_ID!r}
MODO_ID = spark.conf.get("curso.modo_id", "fail")          # 'fail' o 'drop'
TODAS = " AND ".join(f"({{c}})" for c in [*REGLAS.values(), REGLA_ID[1]])


@dp.table(name="{PREFIJO}_pedidos_bronce", comment="Pedidos tal como llegan")
def pedidos_bronce():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").schema("{ESQ_PEDIDOS}")
            .load("{ENTRADA}/pedidos"))


def _plata():
    return spark.readStream.table("{PREFIJO}_pedidos_bronce")


# Plata: un aviso (expect), reglas que descartan (expect_all_or_drop) y una regla crítica (fail o drop)
_plata = dp.expect(*REGLA_AVISO)(_plata)
_plata = dp.expect_all_or_drop(REGLAS)(_plata)
_plata = (dp.expect_or_fail if MODO_ID == "fail" else dp.expect_or_drop)(*REGLA_ID)(_plata)
dp.table(name="{PREFIJO}_pedidos_plata", comment="Pedidos válidos")(_plata)


# Cuarentena: lo que plata descarta, con el motivo, para revisarlo y corregirlo
@dp.table(name="{PREFIJO}_pedidos_cuarentena", comment="Pedidos que no cumplen las reglas")
def pedidos_cuarentena():
    fallidas = F.filter(F.array(*[F.when(~F.expr(c), F.lit(n)) for n, c in [*REGLAS.items(), REGLA_ID]]),
                        lambda x: x.isNotNull())
    return (spark.readStream.table("{PREFIJO}_pedidos_bronce")
            .filter(f"NOT ({{TODAS}})").withColumn("reglas_fallidas", fallidas))


@dp.materialized_view(name="{PREFIJO}_ventas_moneda")
def ventas_moneda():
    return (spark.read.table("{PREFIJO}_pedidos_plata").groupBy("moneda")
            .agg(F.count("*").alias("pedidos"), F.round(F.sum("monto"), 2).alias("ventas")))
"""
ARCHIVOS = {"transformaciones.py": CODIGO_PIPELINE}
EVENTOS_LOCAL = tabla(f"{PREFIJO}_event_log_local")
_ESQ_EXP = "array<struct<name: string, dataset: string, passed_records: bigint, failed_records: bigint>>"


def emular(full_refresh=False, seleccion=None, config=None):
    """Solo en local: reproduce el pipeline y escribe un event log con la misma forma que el de Databricks."""
    modo = config["curso.modo_id"]
    vistos = _ESTADO.setdefault("archivos", set())
    nuevos = [str(f) for f in sorted(Path(f"{ENTRADA}/pedidos").glob("*.json")) if str(f) not in vistos]
    if not nuevos:
        lote = spark.createDataFrame([], ESQ_PEDIDOS)
    else:
        lote = spark.read.schema(ESQ_PEDIDOS).json(nuevos)
    todas = " AND ".join(f"({c})" for c in [*REGLAS.values(), REGLA_ID[1]])
    if modo == "fail" and lote.filter(f"NOT ({REGLA_ID[1]})").count() > 0:
        _evento("update_progress", None, {"update_progress": {"state": "FAILED"}}, nivel="ERROR",
                mensaje=f"Expectation '{REGLA_ID[0]}' violada: la actualización se detiene (expect_or_fail)")
        raise RuntimeError(f"EXPECTATION_VIOLATION: la regla {REGLA_ID[0]} falló y la actualización se detuvo")
    lote.write.mode("append").saveAsTable(T["pedidos_bronce"])
    lote.filter(todas).write.mode("append").saveAsTable(T["pedidos_plata"])
    fallidas = F.filter(F.array(*[F.when(~F.expr(c), F.lit(n)) for n, c in [*REGLAS.items(), REGLA_ID]]),
                        lambda x: x.isNotNull())
    (lote.filter(f"NOT ({todas})").withColumn("reglas_fallidas", fallidas)
     .write.mode("append").saveAsTable(T["pedidos_cuarentena"]))
    (spark.table(T["pedidos_plata"]).groupBy("moneda")
     .agg(F.count("*").alias("pedidos"), F.round(F.sum("monto"), 2).alias("ventas"))
     .write.mode("overwrite").saveAsTable(T["ventas_moneda"]))
    vistos.update(nuevos)
    exps = []
    for n, c in [REGLA_AVISO, *REGLAS.items(), REGLA_ID]:
        r = lote.agg(F.count_if(F.expr(c)).alias("ok"), F.count_if(~F.expr(c)).alias("ko")).first()
        exps.append({"name": n, "dataset": f"{PREFIJO}_pedidos_plata", "passed_records": r.ok or 0,
                     "failed_records": r.ko or 0})
    _evento("flow_progress", f"{PREFIJO}_pedidos_plata",
            {"flow_progress": {"status": "COMPLETED", "metrics": {"num_output_rows": lote.filter(todas).count()},
                               "data_quality": {"dropped_records": lote.count() - lote.filter(todas).count(),
                                                "expectations": exps}}})
    _evento("update_progress", None, {"update_progress": {"state": "COMPLETED"}})


def _evento(tipo, dataset, detalles, nivel="INFO", mensaje=""):
    fila = [(datetime.now(), tipo, nivel, mensaje, dataset, json.dumps(detalles))]
    (spark.createDataFrame(fila, "timestamp TIMESTAMP, event_type STRING, level STRING, message STRING, "
                                 "dataset STRING, details STRING")
     .write.mode("append").saveAsTable(EVENTOS_LOCAL))


def event_log():
    """El event log del pipeline: event_log() en Databricks; una tabla con la misma forma en local."""
    if EN_DATABRICKS:
        return spark.sql(f"SELECT *, origin.dataset_name AS dataset FROM event_log('{ID_PIPELINE}')")
    return spark.table(EVENTOS_LOCAL)


def calidad():
    """Suma de passed/failed por expectativa, leída del event log."""
    return (event_log().filter("event_type = 'flow_progress'")
            .filter(F.get_json_object("details", "$.flow_progress.status") == "COMPLETED")
            .select(F.explode(F.from_json(F.get_json_object("details", "$.flow_progress.data_quality.expectations"),
                                          _ESQ_EXP)).alias("e"))
            .groupBy("e.dataset", "e.name")
            .agg(F.sum("e.passed_records").alias("passed"), F.sum("e.failed_records").alias("failed"))
            .orderBy("name"))
''' + PIPELINE_COMUN + r'''
borrar_pipeline()
spark.sql(f"DROP TABLE IF EXISTS {EVENTOS_LOCAL}")
Path(f"{ENTRADA}/pedidos").mkdir(parents=True, exist_ok=True)
print("✅ Preparación lista | ENTRADA =", ENTRADA, "| pipeline:", NOMBRE_PIPELINE)
print("   llegar_lote(n, con_id_nulo), REGLAS, ejecutar_pipeline(...), event_log(), calidad(), borrar_pipeline(), T")
'''

PREP_B12 = r'''
# 🧰 Preparación del Bloque 12: una base de datos operativa (SQLite) que hace de SQL Server / MySQL / PostgreSQL
import sqlite3
from pathlib import Path
from pyspark.sql import functions as F
from pyspark.sql.window import Window

BD_ORIGEN = f"/tmp/{PREFIJO}_erp.db"          # disco local del driver: la "base de datos externa"
T = {n: tabla(f"{PREFIJO}_{n}") for n in ("staging_cdc", "clientes", "pedidos_qb")}
CIUDADES = ["Bogotá", "Medellín", "Cali", "Lima", "Quito"]
_ESTADO = {"lsn_extraido": 0, "lsn_aplicado": 0, "marca_cursor": 0, "transferidas": 0}


def _crear_origen():
    Path(BD_ORIGEN).unlink(missing_ok=True)
    with sqlite3.connect(BD_ORIGEN) as c:
        c.executescript("""
        CREATE TABLE clientes (id_cliente INTEGER PRIMARY KEY, nombre TEXT, ciudad TEXT);
        CREATE TABLE pedidos (id_pedido INTEGER PRIMARY KEY, id_cliente INTEGER, monto REAL, actualizado_en INTEGER);
        -- Tabla de cambios, como las change tables de SQL Server CDC o el binlog de MySQL
        CREATE TABLE cdc_clientes (lsn INTEGER PRIMARY KEY AUTOINCREMENT, operacion TEXT, id_cliente INTEGER,
                                   nombre TEXT, ciudad TEXT);
        CREATE TRIGGER t_ins AFTER INSERT ON clientes BEGIN
          INSERT INTO cdc_clientes (operacion, id_cliente, nombre, ciudad) VALUES ('INSERT', NEW.id_cliente, NEW.nombre, NEW.ciudad);
        END;
        CREATE TRIGGER t_upd AFTER UPDATE ON clientes BEGIN
          INSERT INTO cdc_clientes (operacion, id_cliente, nombre, ciudad) VALUES ('UPDATE', NEW.id_cliente, NEW.nombre, NEW.ciudad);
        END;
        CREATE TRIGGER t_del AFTER DELETE ON clientes BEGIN
          INSERT INTO cdc_clientes (operacion, id_cliente, nombre, ciudad) VALUES ('DELETE', OLD.id_cliente, NULL, NULL);
        END;
        """)
        c.executemany("INSERT INTO clientes VALUES (?, ?, ?)",
                      [(i, f"Cliente {i}", CIUDADES[(i - 1) % 5]) for i in range(1, 9)])
        c.executemany("INSERT INTO pedidos VALUES (?, ?, ?, ?)",
                      [(i, i % 8 + 1, float((i * 37) % 500 + 10), i) for i in range(1, 2001)])


CAMBIOS = {
    1: ["UPDATE clientes SET ciudad = 'Lima' WHERE id_cliente = 2",
        "UPDATE clientes SET ciudad = 'Quito' WHERE id_cliente = 3",
        "UPDATE clientes SET ciudad = 'Cali' WHERE id_cliente = 3",        # dos cambios seguidos del 3
        "DELETE FROM clientes WHERE id_cliente = 4",
        "INSERT INTO clientes VALUES (9, 'Cliente 9', 'Bogotá')",
        "UPDATE pedidos SET monto = 999, actualizado_en = 2001 WHERE id_pedido = 1",
        "UPDATE pedidos SET monto = 1, actualizado_en = 2002 WHERE id_pedido = 3",
        "UPDATE pedidos SET monto = 3, actualizado_en = 2003 WHERE id_pedido = 3",  # estado intermedio
        "DELETE FROM pedidos WHERE id_pedido = 2",                            # borrado físico
        "INSERT INTO pedidos VALUES (2001, 9, 250, 2004)"],
    2: ["UPDATE clientes SET nombre = 'Cliente Cinco' WHERE id_cliente = 5",
        "DELETE FROM clientes WHERE id_cliente = 9",
        "UPDATE pedidos SET monto = 300, actualizado_en = 2005 WHERE id_pedido = 2001",
        "DELETE FROM pedidos WHERE id_pedido = 5"],
}


def cambios_en_origen(lote):
    """Aplica en la base de origen el lote de cambios 1 o 2 (como lo haría la aplicación operativa)."""
    with sqlite3.connect(BD_ORIGEN) as c:
        for sentencia in CAMBIOS[lote]:
            c.execute(sentencia)
    return len(CAMBIOS[lote])


def consulta_origen(sql):
    """Como una consulta federada con pushdown: la consulta se ejecuta EN la base de origen y solo viaja el resultado."""
    with sqlite3.connect(BD_ORIGEN) as c:
        cur = c.execute(sql)
        columnas = [d[0] for d in cur.description]
        filas = cur.fetchall()
    _ESTADO["transferidas"] = len(filas)
    print(f"🔌 Filas transferidas desde el origen: {len(filas)}")
    return spark.createDataFrame(filas, columnas) if filas else spark.createDataFrame([], ", ".join(f"{x} STRING" for x in columnas))


def leer_tabla_origen(nombre):
    """Sin pushdown: trae la tabla completa y todo el trabajo se hace en Spark."""
    return consulta_origen(f"SELECT * FROM {nombre}")


ESQ_STAGING = "lsn BIGINT, operacion STRING, id_cliente BIGINT, nombre STRING, ciudad STRING"


def gateway():
    """Hace de ingestion gateway: lee el log de cambios desde el último LSN extraído y lo deja en staging."""
    with sqlite3.connect(BD_ORIGEN) as c:
        filas = c.execute("SELECT lsn, operacion, id_cliente, nombre, ciudad FROM cdc_clientes WHERE lsn > ? "
                          "ORDER BY lsn", (_ESTADO["lsn_extraido"],)).fetchall()
    if filas:
        spark.createDataFrame(filas, ESQ_STAGING).write.mode("append").saveAsTable(T["staging_cdc"])
        _ESTADO["lsn_extraido"] = filas[-1][0]
    print(f"🚚 Gateway: {len(filas)} cambios a staging (último LSN {_ESTADO['lsn_extraido']})")
    return len(filas)


def pipeline_ingesta():
    """Hace de ingestion pipeline: aplica a la tabla destino los cambios de staging aún no aplicados (SCD 1)."""
    nuevos = spark.table(T["staging_cdc"]).filter(F.col("lsn") > _ESTADO["lsn_aplicado"])
    if nuevos.isEmpty():
        return 0
    ultimo = (nuevos.withColumn("r", F.row_number().over(Window.partitionBy("id_cliente").orderBy(F.desc("lsn"))))
              .filter("r = 1").drop("r"))
    if not spark.catalog.tableExists(T["clientes"]):
        spark.sql(f"CREATE TABLE {T['clientes']} (id_cliente BIGINT, nombre STRING, ciudad STRING, lsn BIGINT)")
    ultimo.createOrReplaceTempView("cambios_b12")
    spark.sql(f"""
        MERGE INTO {T['clientes']} d USING cambios_b12 c ON d.id_cliente = c.id_cliente
        WHEN MATCHED AND c.operacion = 'DELETE' THEN DELETE
        WHEN MATCHED THEN UPDATE SET nombre = c.nombre, ciudad = c.ciudad, lsn = c.lsn
        WHEN NOT MATCHED AND c.operacion <> 'DELETE' THEN
          INSERT (id_cliente, nombre, ciudad, lsn) VALUES (c.id_cliente, c.nombre, c.ciudad, c.lsn)
    """)
    _ESTADO["lsn_aplicado"] = nuevos.agg(F.max("lsn")).first()[0]
    n = ultimo.count()
    print(f"📥 Pipeline de ingesta: {n} claves actualizadas (LSN aplicado {_ESTADO['lsn_aplicado']})")
    return n


def ingesta_por_cursor():
    """Hace de conector basado en consultas: trae las filas con cursor (actualizado_en) mayor que la marca y las fusiona."""
    nuevos = consulta_origen(f"SELECT * FROM pedidos WHERE actualizado_en > {_ESTADO['marca_cursor']}")
    if nuevos.isEmpty():
        return 0
    if not spark.catalog.tableExists(T["pedidos_qb"]):
        nuevos.limit(0).write.saveAsTable(T["pedidos_qb"])
    nuevos.createOrReplaceTempView("nuevos_b12")
    spark.sql(f"""
        MERGE INTO {T['pedidos_qb']} d USING nuevos_b12 n ON d.id_pedido = n.id_pedido
        WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *
    """)
    _ESTADO["marca_cursor"] = nuevos.agg(F.max("actualizado_en")).first()[0]
    return nuevos.count()


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    Path(BD_ORIGEN).unlink(missing_ok=True)
    _ESTADO.update(lsn_extraido=0, lsn_aplicado=0, marca_cursor=0, transferidas=0)


borrar_todo()
_crear_origen()
print("✅ Preparación lista | base de origen:", BD_ORIGEN)
print("   cambios_en_origen(1|2), consulta_origen(sql), leer_tabla_origen(t), gateway(), pipeline_ingesta(),")
print("   ingesta_por_cursor(), borrar_todo(), T")
'''

PREP_B13 = r'''
# 🧰 Preparación del Bloque 13: un proveedor que comparte ventas con dos distribuidores y una clean room entre dos empresas
from pyspark.sql import functions as F

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("ventas", "clientes_tienda", "clientes_banco", "salida_clean_room")}
REGIONES = ["Norte", "Sur", "Centro"]

# Receptores y sus propiedades (como CREATE RECIPIENT ... PROPERTIES ('region' = 'Norte'))
RECEPTORES = {
    "distribuidor_norte": {"region": "Norte", "protocolo": "databricks"},
    "distribuidor_sur": {"region": "Sur", "protocolo": "databricks"},
    "consultora_externa": {"region": "Centro", "protocolo": "abierto"},
}
SHARES = {}       # nombre → {"activos": {alias: {...}}, "receptores": set()}


def _crear_datos():
    ventas = (spark.range(1, 601).select(
        F.col("id").alias("id_venta"),
        F.expr("date_add(DATE'2026-06-01', CAST(id % 30 AS INT))").alias("fecha"),
        F.element_at(F.array(*[F.lit(r) for r in REGIONES]), (F.col("id") % 3 + 1).cast("int")).alias("region"),
        (F.col("id") % 10 + 1).alias("id_producto"),
        F.round(F.col("id") * 7 % 400 + 20, 2).cast("double").alias("monto"),
        F.lit(0.12).alias("margen")))
    (ventas.write.partitionBy("region").option("delta.enableChangeDataFeed", "true")
     .saveAsTable(T["ventas"]))
    # Dos empresas con clientes en común (identificados por un hash del correo)
    spark.range(1, 401).select(F.sha2(F.concat(F.lit("c"), F.col("id").cast("string"), F.lit("@x.com")), 256)
                               .alias("email_hash"),
                               F.element_at(F.array(F.lit("joven"), F.lit("familia"), F.lit("senior")),
                                            (F.col("id") % 3 + 1).cast("int")).alias("segmento")) \
        .write.saveAsTable(T["clientes_tienda"])
    spark.range(301, 1001).select(F.sha2(F.concat(F.lit("c"), F.col("id").cast("string"), F.lit("@x.com")), 256)
                                  .alias("email_hash"),
                                  (F.col("id") % 5 == 0).alias("tiene_tarjeta")) \
        .write.saveAsTable(T["clientes_banco"])


def crear_share(nombre):
    SHARES[nombre] = {"activos": {}, "receptores": set()}
    print(f"📦 CREATE SHARE {nombre}")


def agregar_tabla(share, tabla_origen, alias, con_historia=False, particion=None, columnas=None):
    """Como ALTER SHARE ... ADD TABLE ... [PARTITION (...)] [WITH HISTORY] AS alias.
    particion: dict columna → valor, o la cadena 'CURRENT_RECIPIENT().region'. columnas: lista (como una vista)."""
    SHARES[share]["activos"][alias] = {"tabla": tabla_origen, "historia": con_historia, "particion": particion,
                                       "columnas": columnas}
    print(f"➕ ALTER SHARE {share} ADD TABLE {alias}" + (" WITH HISTORY" if con_historia else ""))


def conceder(share, receptor):
    if receptor not in RECEPTORES:
        raise ValueError(f"No existe el receptor {receptor}")
    SHARES[share]["receptores"].add(receptor)
    print(f"🔑 GRANT SELECT ON SHARE {share} TO RECIPIENT {receptor}")


def revocar(share, receptor):
    SHARES[share]["receptores"].discard(receptor)
    print(f"🚫 REVOKE SELECT ON SHARE {share} FROM RECIPIENT {receptor}")


def _activo(receptor, share, alias):
    s = SHARES.get(share)
    if s is None or receptor not in s["receptores"]:
        raise PermissionError(f"{receptor} no tiene acceso al share {share}")
    if alias not in s["activos"]:
        raise PermissionError(f"{alias} no está en el share {share}")
    return s["activos"][alias]


def _filtrar(df, receptor, activo):
    p = activo["particion"]
    if p == "CURRENT_RECIPIENT().region":
        df = df.filter(F.col("region") == RECEPTORES[receptor]["region"])
    elif p:
        for col, val in p.items():
            df = df.filter(F.col(col) == val)
    return df.select(*activo["columnas"]) if activo["columnas"] else df


def leer_compartida(receptor, share, alias, version=None):
    """Lo que ve el receptor: solo lo compartido, filtrado por partición. version= requiere WITH HISTORY."""
    a = _activo(receptor, share, alias)
    if version is not None and not a["historia"]:
        raise PermissionError("Viaje en el tiempo no disponible: la tabla se compartió sin WITH HISTORY")
    lector = spark.read.option("versionAsOf", version) if version is not None else spark.read
    return _filtrar(lector.table(a["tabla"]), receptor, a)


def cambios_compartidos(receptor, share, alias, desde_version):
    """Como table_changes() / readChangeFeed del lado del receptor. Requiere WITH HISTORY."""
    a = _activo(receptor, share, alias)
    if not a["historia"]:
        raise PermissionError("El CDF compartido requiere WITH HISTORY")
    df = spark.read.option("readChangeFeed", "true").option("startingVersion", desde_version).table(a["tabla"])
    return _filtrar(df, receptor, dict(a, columnas=(a["columnas"] + ["_change_type", "_commit_version"])
                                       if a["columnas"] else None))


# Clean room: dos colaboradores, notebooks que todos deben aprobar y salidas solo agregadas
COLABORADORES = {"tienda": T["clientes_tienda"], "banco": T["clientes_banco"]}
APROBACIONES = {}


def aprobar(notebook, colaborador):
    APROBACIONES.setdefault(notebook.__name__, set()).add(colaborador)
    print(f"✍️ {colaborador} aprueba {notebook.__name__}")


def ejecutar_en_clean_room(notebook, ejecutor):
    """Ejecuta un notebook de la clean room. Ejecutarlo cuenta como aprobarlo; deben aprobarlo todos."""
    aprobar(notebook, ejecutor)
    faltan = set(COLABORADORES) - APROBACIONES[notebook.__name__]
    if faltan:
        raise PermissionError(f"Falta la aprobación de: {', '.join(sorted(faltan))}")
    tablas = {k: spark.table(v) for k, v in COLABORADORES.items()}
    salida = notebook(tablas)
    salida.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T["salida_clean_room"])
    print(f"✅ Salida escrita para {ejecutor}: {T['salida_clean_room']}")
    return spark.table(T["salida_clean_room"])


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    SHARES.clear()
    APROBACIONES.clear()


borrar_todo()
_crear_datos()
print("✅ Preparación lista | receptores:", ", ".join(RECEPTORES))
print("   crear_share, agregar_tabla, conceder, revocar, leer_compartida, cambios_compartidos,")
print("   aprobar, ejecutar_en_clean_room, borrar_todo, T")
'''

PREP_B14 = r'''
# 🧰 Preparación del Bloque 14: un job de producción (JSON de la API 2.2) y un motor local que lo ejecuta
import copy
import json
import re
from pyspark.sql import functions as F

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("ventas_bronce", "ventas_ciudad", "auditoria")}
CIUDADES = ["Bogotá", "Medellín", "Cali"]

JOB = {
    "name": f"curso_dep_{PREFIJO}_ventas_diarias",
    "parameters": [{"name": "fecha", "default": "2026-06-01"}, {"name": "ciudades", "default": json.dumps(CIUDADES)}],
    "environments": [{"environment_key": "default", "spec": {"environment_version": "4"}}],
    "performance_target": "STANDARD",
    "max_concurrent_runs": 1,
    "timeout_seconds": 3600,
    "health": {"rules": [{"metric": "RUN_DURATION_SECONDS", "op": "GREATER_THAN", "value": 1800}]},
    "email_notifications": {"on_failure": ["datos-oncall@empresa.com"],
                            "on_duration_warning_threshold_exceeded": ["datos-oncall@empresa.com"]},
    "schedule": {"quartz_cron_expression": "0 0 6 * * ?", "timezone_id": "America/Bogota", "pause_status": "PAUSED"},
    "tasks": [
        {"task_key": "ingestar", "environment_key": "default", "max_retries": 2, "min_retry_interval_millis": 60000,
         "notebook_task": {"notebook_path": "../src/ingestar", "base_parameters": {"fecha": "{{job.parameters.fecha}}"}}},
        {"task_key": "validar", "depends_on": [{"task_key": "ingestar"}], "environment_key": "default",
         "notebook_task": {"notebook_path": "../src/validar"}},
        {"task_key": "hay_datos", "depends_on": [{"task_key": "validar"}],
         "condition_task": {"op": "GREATER_THAN", "left": "{{tasks.validar.values.filas}}", "right": "0"}},
        {"task_key": "por_ciudad", "depends_on": [{"task_key": "hay_datos", "outcome": "true"}],
         "for_each_task": {"inputs": "{{job.parameters.ciudades}}", "concurrency": 2,
                           "task": {"task_key": "por_ciudad_iteracion", "environment_key": "default",
                                    "notebook_task": {"notebook_path": "../src/agregar_ciudad",
                                                      "base_parameters": {"ciudad": "{{input}}"}}}}},
        {"task_key": "avisar_sin_datos", "depends_on": [{"task_key": "hay_datos", "outcome": "false"}],
         "notebook_task": {"notebook_path": "../src/avisar"}},
        {"task_key": "auditar", "depends_on": [{"task_key": "por_ciudad"}, {"task_key": "avisar_sin_datos"}],
         "run_if": "ALL_DONE", "notebook_task": {"notebook_path": "../src/auditar"}},
    ],
}


class Contexto:
    """Lo que un notebook de tarea ve: widgets (parámetros) y task values, como dbutils.widgets y dbutils.jobs.taskValues."""
    def __init__(self, motor, tarea, parametros):
        self.motor, self.tarea, self.parametros = motor, tarea, parametros

    def widget(self, nombre):
        return self.parametros[nombre]

    def set_valor(self, clave, valor):
        json.dumps(valor)                      # los task values deben ser serializables en JSON (≤ 48 KiB)
        self.motor.valores.setdefault(self.tarea, {})[clave] = valor

    def get_valor(self, tarea, clave, default=None):
        return self.motor.valores.get(tarea, {}).get(clave, default)


def ingestar(ctx):
    fecha = ctx.widget("fecha")
    n = 0 if fecha.endswith("-07") else 90            # el día 7 no llega nada (para probar el If/Else)
    df = spark.range(n).select(F.lit(fecha).cast("date").alias("fecha"),
                               F.element_at(F.array(*[F.lit(c) for c in CIUDADES]), (F.col("id") % 3 + 1).cast("int"))
                               .alias("ciudad"), (F.col("id") * 13 % 200 + 10).cast("double").alias("monto"))
    df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T["ventas_bronce"])
    ctx.set_valor("filas_ingeridas", n)


def validar(ctx):
    filas = spark.table(T["ventas_bronce"]).filter("monto > 0").count()
    ctx.set_valor("filas", filas)


def agregar_ciudad(ctx):
    ciudad = ctx.widget("ciudad")
    if ciudad in MOTOR_FALLOS.get("ciudades_que_fallan", set()):
        raise RuntimeError(f"Error al agregar {ciudad}")
    r = (spark.table(T["ventas_bronce"]).filter(F.col("ciudad") == ciudad)
         .agg(F.count("*").alias("ventas"), F.sum("monto").alias("monto")).first())
    fila = spark.createDataFrame([(ciudad, r.ventas, float(r.monto or 0))], "ciudad STRING, ventas BIGINT, monto DOUBLE")
    if spark.catalog.tableExists(T["ventas_ciudad"]):
        spark.sql(f"DELETE FROM {T['ventas_ciudad']} WHERE ciudad = '{ciudad}'")
    fila.write.mode("append").saveAsTable(T["ventas_ciudad"])


def avisar(ctx):
    print("   📣 Aviso: hoy no llegaron ventas")


def auditar(ctx):
    estados = {k: v for k, v in ctx.motor.estados.items() if k != "auditar"}
    spark.createDataFrame([(json.dumps(estados),)], "estados STRING").write.mode("append").saveAsTable(T["auditoria"])


NOTEBOOKS = {"../src/ingestar": ingestar, "../src/validar": validar, "../src/agregar_ciudad": agregar_ciudad,
             "../src/avisar": avisar, "../src/auditar": auditar}
MOTOR_FALLOS = {}      # {"intentos": {task_key: n_intentos_que_fallan}, "ciudades_que_fallan": {...}}


class Motor:
    """Ejecuta un job en local con la semántica de Lakeflow Jobs: depends_on, run_if, condition_task, for_each_task,
    task values, referencias {{...}}, reintentos y estado final por tareas hoja. No reemplaza a Databricks."""
    OPS = {"EQUAL_TO": lambda a, b: a == b, "NOT_EQUAL": lambda a, b: a != b,
           "GREATER_THAN": lambda a, b: float(a) > float(b), "GREATER_THAN_OR_EQUAL": lambda a, b: float(a) >= float(b),
           "LESS_THAN": lambda a, b: float(a) < float(b), "LESS_THAN_OR_EQUAL": lambda a, b: float(a) <= float(b)}

    def __init__(self, job):
        self.job = job
        self.estados, self.valores, self.intentos, self.resultado_condicion, self.log = {}, {}, {}, {}, []

    def _resolver(self, texto, parametros, entrada=None):
        def sustituir(m):
            ref = m.group(1).strip()
            if ref == "input":
                return entrada if isinstance(entrada, str) else json.dumps(entrada)
            if ref.startswith("job.parameters."):
                return parametros[ref.split(".", 2)[2]]
            if ref.startswith("tasks.") and ".values." in ref:
                _, tarea, _, clave = ref.split(".", 3)
                v = self.valores.get(tarea, {}).get(clave)
                return v if isinstance(v, str) else json.dumps(v)
            if ref == "job.id":
                return "123"
            raise ValueError(f"Referencia no soportada: {{{{{ref}}}}}")
        return re.sub(r"\{\{([^}]+)\}\}", sustituir, str(texto))

    def _decidir(self, tarea):
        deps = tarea.get("depends_on", [])
        if not deps:
            return "RUN"
        efectivos = []
        for d in deps:
            e = self.estados[d["task_key"]]
            if "outcome" in d and e == "SUCCESS" and self.resultado_condicion.get(d["task_key"]) != (d["outcome"] == "true"):
                e = "EXCLUDED"                                    # rama de la condición que no se tomó
            efectivos.append(e)
        if all(e == "EXCLUDED" for e in efectivos):
            return "EXCLUDED"
        fallo = [e in ("FAILED", "UPSTREAM_FAILED") for e in efectivos]
        regla = tarea.get("run_if", "ALL_SUCCESS")
        si = {"ALL_SUCCESS": not any(fallo), "AT_LEAST_ONE_SUCCESS": not all(fallo), "NONE_FAILED": not any(fallo),
              "ALL_DONE": True, "AT_LEAST_ONE_FAILED": any(fallo), "ALL_FAILED": all(fallo)}[regla]
        if si:
            return "RUN"
        return "EXCLUDED" if regla in ("AT_LEAST_ONE_FAILED", "ALL_FAILED") else "UPSTREAM_FAILED"

    def _ejecutar_notebook(self, task, parametros, entrada=None):
        nt = task["notebook_task"]
        params = {k: self._resolver(v, parametros, entrada) for k, v in nt.get("base_parameters", {}).items()}
        params.update({k: v for k, v in parametros.items() if k not in params})
        clave = task["task_key"]
        maximo = task.get("max_retries", 0)
        for intento in range(maximo + 1):
            self.intentos[clave] = self.intentos.get(clave, 0) + 1
            try:
                if MOTOR_FALLOS.get("intentos", {}).get(clave, 0) >= self.intentos[clave]:
                    raise RuntimeError(f"Fallo transitorio simulado (intento {self.intentos[clave]})")
                NOTEBOOKS[nt["notebook_path"]](Contexto(self, clave, params))
                return "SUCCESS"
            except Exception as e:
                self.log.append((clave, intento + 1, str(e)))
                if intento < maximo:
                    print(f"   🔁 {clave}: intento {intento + 1} falló ({e}); reintento")
        return "FAILED"

    def _ejecutar(self, tarea, parametros):
        if "condition_task" in tarea:
            c = tarea["condition_task"]
            izq, der = self._resolver(c["left"], parametros), self._resolver(c["right"], parametros)
            self.resultado_condicion[tarea["task_key"]] = self.OPS[c["op"]](izq, der)
            print(f"   🔀 {tarea['task_key']}: {izq} {c['op']} {der} → {self.resultado_condicion[tarea['task_key']]}")
            return "SUCCESS"
        if "for_each_task" in tarea:
            fe = tarea["for_each_task"]
            entradas = json.loads(self._resolver(fe["inputs"], parametros))
            resultados = [self._ejecutar_notebook(dict(fe["task"]), parametros, x) for x in entradas]
            print(f"   🔁 {tarea['task_key']}: {len(entradas)} iteraciones (concurrencia {fe.get('concurrency', 1)}), "
                  f"{resultados.count('FAILED')} fallidas")
            return "FAILED" if "FAILED" in resultados else "SUCCESS"
        return self._ejecutar_notebook(tarea, parametros)

    def ejecutar(self, parametros=None, solo=None):
        """Ejecuta el job (o, en una reparación, solo las tareas de `solo`). Devuelve el estado final."""
        p = {x["name"]: x["default"] for x in self.job.get("parameters", [])}
        p.update(parametros or {})
        self.parametros = p
        for tarea in orden_topologico(self.job):
            clave = tarea["task_key"]
            if solo is not None and clave not in solo:
                continue
            decision = self._decidir(tarea)
            self.estados[clave] = self._ejecutar(tarea, p) if decision == "RUN" else decision
            print(f"{'✅' if self.estados[clave] == 'SUCCESS' else '⏭️' if self.estados[clave] == 'EXCLUDED' else '❌'} "
                  f"{clave}: {self.estados[clave]}")
        return self.estado_final()

    def estado_final(self):
        hojas = tareas_hoja(self.job)
        if any(self.estados.get(h) in ("FAILED", "UPSTREAM_FAILED") for h in hojas):
            return "FAILED"
        if any(e in ("FAILED", "UPSTREAM_FAILED") for e in self.estados.values()):
            return "SUCCESS_WITH_FAILURES"
        return "SUCCESS"

    def reparar(self, parametros=None):
        """Repair run: vuelve a ejecutar las tareas fallidas y todo lo que depende de ellas; conserva el resto."""
        malas = {k for k, e in self.estados.items() if e in ("FAILED", "UPSTREAM_FAILED")}
        afectadas = set(malas)
        for t in orden_topologico(self.job):
            if any(d["task_key"] in afectadas for d in t.get("depends_on", [])):
                afectadas.add(t["task_key"])
        print("🛠️ Reparando:", sorted(afectadas))
        return self.ejecutar({**self.parametros, **(parametros or {})}, solo=afectadas)


def orden_topologico(job):
    tareas = {t["task_key"]: t for t in job["tasks"]}
    hechas, orden = set(), []
    while len(orden) < len(tareas):
        listas = [t for k, t in tareas.items() if k not in hechas
                  and all(d["task_key"] in hechas for d in t.get("depends_on", []))]
        if not listas:
            raise ValueError("El grafo de tareas tiene un ciclo o una dependencia inexistente")
        for t in listas:
            hechas.add(t["task_key"])
            orden.append(t)
    return orden


def tareas_hoja(job):
    con_hijos = {d["task_key"] for t in job["tasks"] for d in t.get("depends_on", [])}
    return [t["task_key"] for t in job["tasks"] if t["task_key"] not in con_hijos]


def crear_job_en_databricks(job):
    """Solo en Databricks: crea o actualiza el job con la API REST 2.2 (sin programarlo: queda en PAUSED)."""
    from databricks.sdk import WorkspaceClient
    w = WorkspaceClient()
    existentes = list(w.jobs.list(name=job["name"]))
    if existentes:
        w.api_client.do("POST", "/api/2.2/jobs/reset", body={"job_id": existentes[0].job_id, "new_settings": job})
        return existentes[0].job_id
    return w.api_client.do("POST", "/api/2.2/jobs/create", body=job)["job_id"]


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    MOTOR_FALLOS.clear()


borrar_todo()
print("✅ Preparación lista | job:", JOB["name"], "con", len(JOB["tasks"]), "tareas")
print("   JOB, Motor(job).ejecutar(parametros) / .reparar(), MOTOR_FALLOS, orden_topologico, tareas_hoja, T")
'''

PREP_B15 = r'''
# 🧰 Preparación del Bloque 15: historial de ejecuciones con la forma de la API de Jobs, eventos de un pipeline,
# un motor de alertas y un perfilador de tablas
import json
from datetime import datetime, timedelta, timezone
from pyspark.sql import functions as F

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("pedidos", "perfil_metricas", "perfil_deriva")}
_T0 = datetime(2026, 6, 1, 11, 0, tzinfo=timezone.utc)          # 06:00 en Bogotá
_ms = lambda d: int(d.timestamp() * 1000)                        # noqa: E731
JOBS = {101: "ventas_diarias", 102: "ingesta_6h"}


def _corridas():
    corridas = []
    for i in range(30):                                          # job 101: una vez al día
        inicio = _T0 + timedelta(days=i)
        falla = i in (11, 12)
        dur = (1900 if i == 19 else 600 + (i * 37) % 120) * 1000
        tareas = [{"task_key": "ingestar", "run_id": (1010000 + i) * 10 + 1, "state": {"result_state": "SUCCESS"}, "attempt_number": 0,
                   "execution_duration": dur // 3},
                  {"task_key": "transformar", "run_id": (1010000 + i) * 10 + 2, "state": {"result_state": "FAILED" if falla else "SUCCESS"},
                   "attempt_number": 1 if falla else 0, "execution_duration": dur // 2},
                  {"task_key": "publicar", "run_id": (1010000 + i) * 10 + 3, "state": {"result_state": "UPSTREAM_FAILED" if falla else "SUCCESS"},
                   "attempt_number": 0, "execution_duration": 0 if falla else dur // 6}]
        corridas.append({"job_id": 101, "run_id": 1010000 + i, "run_name": JOBS[101], "trigger": "PERIODIC",
                         "start_time": _ms(inicio), "end_time": _ms(inicio) + dur, "run_duration": dur,
                         "state": {"life_cycle_state": "TERMINATED", "result_state": "FAILED" if falla else "SUCCESS",
                                   "state_message": "Task transformar failed" if falla else ""},
                         "tasks": tareas})
    for i in range(120):                                         # job 102: cada 6 horas
        inicio = _T0 + timedelta(hours=6 * i)
        estado = "TIMEDOUT" if i % 37 == 5 else "SUCCESS"
        dur = (3600 if estado == "TIMEDOUT" else 240 + (i * 53) % 90) * 1000
        corridas.append({"job_id": 102, "run_id": 1020000 + i, "run_name": JOBS[102],
                         "trigger": "PERIODIC" if i % 10 else "ONE_TIME",
                         "start_time": _ms(inicio), "end_time": _ms(inicio) + dur, "run_duration": dur,
                         "state": {"life_cycle_state": "TERMINATED", "result_state": estado,
                                   "state_message": "Run timed out" if estado == "TIMEDOUT" else ""},
                         "tasks": [{"task_key": "cargar", "run_id": (1020000 + i) * 10 + 1, "state": {"result_state": estado}, "attempt_number": 0,
                                    "execution_duration": dur}]})
    return corridas


CORRIDAS = _corridas()
# runs/get-output se llama con el run_id de la TAREA (en jobs de varias tareas)
SALIDAS = {t["run_id"]: {"error": "[UNRESOLVED_COLUMN] A column `monto_total` cannot be resolved. Did you mean `monto`?",
                         "error_trace": "AnalysisException: [UNRESOLVED_COLUMN] ... at transformar, line 42",
                         "metadata": {"task_key": t["task_key"], "job_id": r["job_id"]}}
           for r in CORRIDAS for t in r["tasks"] if t["state"]["result_state"] == "FAILED"}
EVENTOS_PIPELINE = [
    {"timestamp": "2026-06-10T06:00:00Z", "level": "INFO", "event_type": "update_progress", "message": "Update RUNNING"},
    {"timestamp": "2026-06-10T06:03:10Z", "level": "WARN", "event_type": "flow_progress",
     "message": "Expectation monto_positivo failed for 37 records"},
    {"timestamp": "2026-06-10T06:04:00Z", "level": "ERROR", "event_type": "flow_progress",
     "message": "Flow pedidos_plata failed: EXPECTATION_VIOLATION id_informado"},
    {"timestamp": "2026-06-10T06:04:05Z", "level": "ERROR", "event_type": "update_progress", "message": "Update FAILED"},
    {"timestamp": "2026-06-11T06:00:00Z", "level": "INFO", "event_type": "update_progress", "message": "Update COMPLETED"},
]
USAR_API_REAL = False          # en Databricks, True consulta tu workspace en lugar de los datos del curso


def api_get(ruta, **params):
    """GET a la API REST. En local (o con USAR_API_REAL = False) responde con datos del curso con la misma forma."""
    if EN_DATABRICKS and USAR_API_REAL:
        from databricks.sdk import WorkspaceClient
        return WorkspaceClient().api_client.do("GET", ruta, query=params)
    if ruta == "/api/2.2/jobs/runs/list":
        limite = min(int(params.get("limit", 20)), 25)           # la API devuelve como mucho 25 por página
        filas = sorted([r for r in CORRIDAS if "job_id" not in params or r["job_id"] == int(params["job_id"])],
                       key=lambda r: -r["start_time"])
        desde = int(params.get("page_token") or 0)
        pagina = filas[desde:desde + limite]
        if not params.get("expand_tasks"):
            pagina = [{k: v for k, v in r.items() if k != "tasks"} for r in pagina]
        resp = {"runs": pagina, "has_more": desde + limite < len(filas)}
        if resp["has_more"]:
            resp["next_page_token"] = str(desde + limite)
        return resp
    if ruta == "/api/2.2/jobs/runs/get":
        return next(r for r in CORRIDAS if r["run_id"] == int(params["run_id"]))
    if ruta == "/api/2.2/jobs/runs/get-output":
        rid = int(params["run_id"])
        if any(r["run_id"] == rid and len(r["tasks"]) > 1 for r in CORRIDAS):
            raise ValueError("INVALID_PARAMETER_VALUE: Retrieving the output of runs with multiple tasks is not "
                             "supported. Please retrieve the output of each individual task run instead.")
        return SALIDAS.get(rid, {"notebook_output": {"result": "OK"}})
    if ruta.startswith("/api/2.0/pipelines/") and ruta.endswith("/events"):
        return {"events": EVENTOS_PIPELINE}
    raise ValueError(f"Ruta no emulada: {ruta}")


class Alerta:
    """Como una alerta de Databricks SQL: consulta, valor (primera fila o agregación), operador, umbral, estados
    OK / TRIGGERED / ERROR, estado para resultado vacío, aviso al volver a OK y renotificación."""
    OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b,
           "==": lambda a, b: a == b, "!=": lambda a, b: a != b}

    def __init__(self, nombre, sql, columna, operador, umbral, agregacion=None, estado_vacio="OK",
                 notificar_al_volver=False, renotificar=False):
        self.nombre, self.sql, self.columna, self.operador, self.umbral = nombre, sql, columna, operador, umbral
        self.agregacion, self.estado_vacio = agregacion, estado_vacio
        self.notificar_al_volver, self.renotificar = notificar_al_volver, renotificar
        self.estado, self.historial, self.notificaciones = "OK", [], []

    def evaluar(self, **parametros):
        anterior = self.estado
        try:
            df = spark.sql(self.sql.format(**parametros))
            if df.isEmpty():
                valor, nuevo = None, self.estado_vacio
            else:
                if self.agregacion:
                    valor = df.agg(getattr(F, self.agregacion)(self.columna)).first()[0]
                else:
                    valor = df.first()[self.columna]
                nuevo = "TRIGGERED" if self.OPS[self.operador](valor, self.umbral) else "OK"
        except Exception as e:
            valor, nuevo = str(e)[:60], "ERROR"
        self.estado = nuevo
        self.historial.append((parametros, valor, nuevo))
        if nuevo in ("TRIGGERED", "ERROR") and (anterior != nuevo or self.renotificar):
            self.notificaciones.append((parametros, nuevo, valor))
        elif nuevo == "OK" and anterior != "OK" and self.notificar_al_volver:
            self.notificaciones.append((parametros, "OK", valor))
        return nuevo


def _crear_pedidos():
    (spark.range(1, 3001).select(
        F.col("id").alias("id_pedido"),
        F.expr("date_add(DATE'2026-06-01', CAST((id - 1) % 10 AS INT))").alias("fecha"),
        F.when((F.col("id") % 10 == 7) & (F.col("id") % 3 == 0), None)          # el 7 de junio pierde correos
         .otherwise(F.concat(F.lit("c"), F.col("id").cast("string"), F.lit("@x.com"))).alias("email"),
        F.when(F.col("id") % 10 == 4, F.col("id") % 50 + 900)                    # el 4 de junio los montos se disparan
         .otherwise(F.col("id") % 50 + 20).cast("double").alias("monto"))
     .write.mode("overwrite").saveAsTable(T["pedidos"]))


def perfilar(tabla_origen, columna_tiempo, columnas):
    """Como data profiling (perfil TimeSeries): métricas por ventana diaria y deriva frente a la ventana anterior."""
    df = spark.table(tabla_origen)
    filas = []
    for c in columnas:
        agg = (df.groupBy(F.col(columna_tiempo).alias("ventana"))
               .agg(F.count("*").alias("filas"), (F.sum(F.col(c).isNull().cast("int")) / F.count("*")).alias("frac_nulos"),
                    F.countDistinct(c).alias("distintos"),
                    (F.avg(c) if dict(df.dtypes)[c] in ("double", "bigint", "int") else F.lit(None).cast("double"))
                    .alias("media"))
               .withColumn("columna", F.lit(c)))
        filas.append(agg)
    metricas = filas[0]
    for x in filas[1:]:
        metricas = metricas.unionByName(x)
    metricas.write.mode("overwrite").saveAsTable(T["perfil_metricas"])
    from pyspark.sql.window import Window
    w = Window.partitionBy("columna").orderBy("ventana")
    (spark.table(T["perfil_metricas"])
     .withColumn("delta_frac_nulos", F.col("frac_nulos") - F.lag("frac_nulos").over(w))
     .withColumn("delta_media", F.col("media") - F.lag("media").over(w))
     .withColumn("_previa", F.lag("ventana").over(w)).filter("_previa IS NOT NULL").drop("_previa")
     .write.mode("overwrite").saveAsTable(T["perfil_deriva"]))
    return spark.table(T["perfil_metricas"])


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")


borrar_todo()
_crear_pedidos()
print("✅ Preparación lista |", len(CORRIDAS), "ejecuciones de", len(JOBS), "jobs")
print("   api_get(ruta, **params), Alerta(...), perfilar(tabla, columna_tiempo, columnas), JOBS, T")
'''

PREP_B16 = r'''
# 🧰 Preparación del Bloque 16: copias de tablas del sistema (billing, lakeflow, access, query) con datos del curso
from datetime import datetime, timedelta
from pyspark.sql import functions as F
from pyspark.sql.window import Window

USAR_SISTEMA_REAL = False     # en Databricks, True apunta SIS al catálogo system real (necesitas permisos)
_NOMBRES = ["billing.usage", "billing.list_prices", "lakeflow.jobs", "lakeflow.job_run_timeline",
            "access.audit", "access.table_lineage", "query.history"]
SIS = {n: (f"system.{n}" if EN_DATABRICKS and USAR_SISTEMA_REAL else tabla(f"{PREFIJO}_sys_{n.replace('.', '_')}"))
       for n in _NOMBRES}
WS = 1234567890
_D0 = datetime(2026, 6, 1)
JOBS_DEF = {11: ("ventas_diarias", "ana@empresa.com", {"equipo": "ventas"}),
            12: ("ingesta_crm", "luis@empresa.com", {"equipo": "datos"}),
            13: ("modelo_churn", "sp-ml", {"equipo": "ml"}),
            14: ("reporte_finanzas", "marta@empresa.com", {})}


def _crear():
    # lakeflow.jobs: una fila por cambio de la definición (el job 12 se renombró el día 15; el 14 se borró)
    jobs = [(WS, j, n, o, t, _D0 - timedelta(days=30), None) for j, (n, o, t) in JOBS_DEF.items()]
    jobs += [(WS, 12, "ingesta_crm_v2", "luis@empresa.com", {"equipo": "datos"}, _D0 + timedelta(days=14), None),
             (WS, 14, "reporte_finanzas", "marta@empresa.com", {}, _D0 + timedelta(days=20), _D0 + timedelta(days=20))]
    spark.createDataFrame(jobs, "workspace_id BIGINT, job_id BIGINT, name STRING, creator_id STRING, "
                                "tags MAP<STRING,STRING>, change_time TIMESTAMP, delete_time TIMESTAMP") \
        .write.mode("overwrite").saveAsTable(SIS["lakeflow.jobs"])
    runs, usage, rid = [], [], 0
    for d in range(30):
        dia = _D0 + timedelta(days=d)
        for j, (nombre, dueno, tags) in JOBS_DEF.items():
            if j == 14 and d >= 20:
                continue
            rid += 1
            horas = 3 if j == 13 else 1                                # el modelo tarda 2 h 40 min
            inicio = dia + timedelta(hours=2 + j % 3)
            fin = inicio + timedelta(minutes=160 if j == 13 else 20 + (d * 7 + j) % 25)
            falla = (j == 12 and d in (5, 6, 7)) or (j == 13 and d == 18)
            # job_run_timeline: una fila por cada hora que dura la ejecución
            t = inicio
            while t < fin:
                corte = min(fin, t.replace(minute=0, second=0) + timedelta(hours=1))
                ultimo = corte == fin
                runs.append((WS, j, rid, t, corte, "CRON", "JOB_RUN",
                             ("FAILED" if falla else "SUCCEEDED") if ultimo else None,
                             ("RUN_EXECUTION_ERROR" if falla else "SUCCESS") if ultimo else None))
                t = corte
            sku = "PREMIUM_JOBS_SERVERLESS_COMPUTE_US_EAST" if j != 13 else "PREMIUM_JOBS_COMPUTE"
            dbus = round((fin - inicio).total_seconds() / 3600 * (12 if j == 13 else 4), 3)
            usage.append((WS, f"r{rid}", sku, "AWS", inicio, fin, dia.date(), tags, "DBU", dbus,
                          {"job_id": str(j), "job_run_id": str(rid), "warehouse_id": None, "cluster_id": None},
                          {"run_as": dueno}, "JOBS", {"is_serverless": j != 13}))
        # un SQL warehouse y un cluster all-purpose del equipo de analítica
        usage.append((WS, f"w{d}", "PREMIUM_SERVERLESS_SQL_COMPUTE_US_EAST", "AWS", dia, dia + timedelta(hours=8),
                      dia.date(), {"equipo": "analitica"}, "DBU", 24.0 + (d % 5),
                      {"job_id": None, "job_run_id": None, "warehouse_id": "wh1", "cluster_id": None},
                      {"run_as": None}, "SQL", {"is_serverless": True}))
        usage.append((WS, f"c{d}", "PREMIUM_ALL_PURPOSE_COMPUTE", "AWS", dia, dia + timedelta(hours=10),
                      dia.date(), {} if d % 2 else {"equipo": "analitica"}, "DBU", 30.0,
                      {"job_id": None, "job_run_id": None, "warehouse_id": None, "cluster_id": "c-777"},
                      {"run_as": None}, "ALL_PURPOSE", {"is_serverless": False}))
    spark.createDataFrame(runs, "workspace_id BIGINT, job_id BIGINT, run_id BIGINT, period_start_time TIMESTAMP, "
                                "period_end_time TIMESTAMP, trigger_type STRING, run_type STRING, "
                                "result_state STRING, termination_code STRING") \
        .write.mode("overwrite").saveAsTable(SIS["lakeflow.job_run_timeline"])
    spark.createDataFrame(usage, "workspace_id BIGINT, record_id STRING, sku_name STRING, cloud STRING, "
                                 "usage_start_time TIMESTAMP, usage_end_time TIMESTAMP, usage_date DATE, "
                                 "custom_tags MAP<STRING,STRING>, usage_unit STRING, usage_quantity DOUBLE, "
                                 "usage_metadata STRUCT<job_id: STRING, job_run_id: STRING, warehouse_id: STRING, "
                                 "cluster_id: STRING>, identity_metadata STRUCT<run_as: STRING>, "
                                 "billing_origin_product STRING, product_features STRUCT<is_serverless: BOOLEAN>") \
        .write.mode("overwrite").saveAsTable(SIS["billing.usage"])
    precios = [("PREMIUM_JOBS_SERVERLESS_COMPUTE_US_EAST", 0.35, _D0 - timedelta(days=365), _D0 + timedelta(days=15)),
               ("PREMIUM_JOBS_SERVERLESS_COMPUTE_US_EAST", 0.30, _D0 + timedelta(days=15), None),   # bajó el día 16
               ("PREMIUM_JOBS_COMPUTE", 0.15, _D0 - timedelta(days=365), None),
               ("PREMIUM_SERVERLESS_SQL_COMPUTE_US_EAST", 0.70, _D0 - timedelta(days=365), None),
               ("PREMIUM_ALL_PURPOSE_COMPUTE", 0.55, _D0 - timedelta(days=365), None)]
    spark.createDataFrame([(s, "AWS", "USD", "DBU", ini, fin, {"default": str(p), "effective_list": {"default": str(p)}})
                           for s, p, ini, fin in precios],
                          "sku_name STRING, cloud STRING, currency_code STRING, usage_unit STRING, "
                          "price_start_time TIMESTAMP, price_end_time TIMESTAMP, "
                          "pricing STRUCT<default: STRING, effective_list: STRUCT<default: STRING>>") \
        .write.mode("overwrite").saveAsTable(SIS["billing.list_prices"])
    audit = []
    for d in range(30):
        dia = _D0 + timedelta(days=d, hours=9)
        audit.append((dia, dia.date(), WS, "ana@empresa.com", "unityCatalog", "getTable",
                      {"full_name_arg": "main.ventas.pedidos"}, 200, "10.0.0.5"))
        if d in (10, 11):
            for k in range(4):                                          # intentos sin permiso
                audit.append((dia + timedelta(minutes=k), dia.date(), WS, "becario@empresa.com", "unityCatalog",
                              "getTable", {"full_name_arg": "main.rrhh.salarios"}, 403, "181.50.3.9"))
        if d == 12:
            audit.append((dia, dia.date(), WS, "marta@empresa.com", "unityCatalog", "updatePermissions",
                          {"securable_full_name": "main.rrhh.salarios", "changes": "GRANT SELECT TO becario"},
                          200, "10.0.0.8"))
        audit.append((dia, dia.date(), WS, "luis@empresa.com", "jobs", "runNow", {"job_id": "12"}, 200, "10.0.0.6"))
    spark.createDataFrame(audit, "event_time TIMESTAMP, event_date DATE, workspace_id BIGINT, user_email STRING, "
                                 "service_name STRING, action_name STRING, request_params MAP<STRING,STRING>, "
                                 "status_code INT, source_ip_address STRING") \
        .select("event_time", "event_date", "workspace_id", F.struct(F.col("user_email").alias("email"))
                .alias("user_identity"), "service_name", "action_name", "request_params",
                F.struct(F.col("status_code")).alias("response"), "source_ip_address") \
        .write.mode("overwrite").saveAsTable(SIS["access.audit"])
    linaje = [("main.bronce.pedidos", "main.plata.pedidos", "JOB", "11"),
              ("main.plata.pedidos", "main.oro.ventas_dia", "JOB", "11"),
              ("main.plata.clientes", "main.oro.ventas_dia", "JOB", "11"),
              ("main.bronce.crm", "main.plata.clientes", "JOB", "12"),
              ("main.oro.ventas_dia", "main.oro.reporte_mensual", "NOTEBOOK", "n-55"),
              ("main.plata.clientes", "main.ml.features_churn", "JOB", "13")]
    spark.createDataFrame([(s, t, e, i, _D0) for s, t, e, i in linaje],
                          "source_table_full_name STRING, target_table_full_name STRING, entity_type STRING, "
                          "entity_id STRING, event_time TIMESTAMP").write.mode("overwrite") \
        .saveAsTable(SIS["access.table_lineage"])
    consultas = [(f"q{i}", ["ana@empresa.com", "luis@empresa.com", "marta@empresa.com"][i % 3], "FINISHED" if i % 17
                  else "FAILED", "wh1", 1000 + (i * 7919) % 90000, (i * 104729) % 5_000_000_000,
                  "SELECT * FROM main.oro.ventas_dia" if i % 4 else "SELECT * FROM main.plata.pedidos",
                  _D0 + timedelta(hours=i)) for i in range(1, 501)]
    spark.createDataFrame(consultas, "statement_id STRING, executed_by STRING, execution_status STRING, "
                                     "warehouse_id STRING, total_duration_ms BIGINT, read_bytes BIGINT, "
                                     "statement_text STRING, start_time TIMESTAMP") \
        .select("statement_id", "executed_by", "execution_status", F.struct("warehouse_id").alias("compute"),
                "total_duration_ms", "read_bytes", "statement_text", "start_time") \
        .write.mode("overwrite").saveAsTable(SIS["query.history"])


def borrar_todo():
    if not (EN_DATABRICKS and USAR_SISTEMA_REAL):
        for t in SIS.values():
            spark.sql(f"DROP TABLE IF EXISTS {t}")


if not (EN_DATABRICKS and USAR_SISTEMA_REAL):
    borrar_todo()
    _crear()
print("✅ Preparación lista | tablas del sistema del curso:")
for n, t in SIS.items():
    print(f"   SIS['{n}'] → {t}")
'''

PREP_B17 = r'''
# 🧰 Preparación del Bloque 17: eventos escritos en muchos archivos pequeños para comparar diseños de tabla
import json
from pyspark.sql import functions as F

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("eventos_pequenos", "eventos_por_fecha", "eventos_lc", "eventos_dv")}
SIN_AUTO = ("'delta.autoOptimize.optimizeWrite' = 'false', 'delta.autoOptimize.autoCompact' = 'false'")


def generar_eventos(n=300_000):
    return spark.range(n).select(
        F.col("id").alias("id_evento"),
        (F.col("id") % 500).alias("id_cliente"),
        F.expr("date_add(DATE'2026-03-01', CAST((id DIV 500) % 60 AS INT))").alias("fecha"),
        F.element_at(F.array(*[F.lit(x) for x in ("web", "app", "tienda")]), ((F.col("id") / 7).cast("int") % 3 + 1))
        .alias("canal"),
        F.round(F.col("id") * 13 % 1000 / 10, 2).alias("monto"))


def archivos(t):
    """Número de archivos de datos de la versión actual (DESCRIBE DETAIL)."""
    return spark.sql(f"DESCRIBE DETAIL {t}").first().numFiles


def archivos_con(t, condicion):
    """Archivos que contienen alguna fila que cumple la condición: lo mínimo que una consulta tendría que leer."""
    return spark.table(t).filter(condicion).select("_metadata.file_path").distinct().count()


def historial(t):
    return [r.operation for r in spark.sql(f"DESCRIBE HISTORY {t}").orderBy("version").collect()]


def metricas(t, version=None):
    h = spark.sql(f"DESCRIBE HISTORY {t}")
    fila = (h.filter(F.col("version") == version) if version is not None else h.orderBy(F.desc("version"))).first()
    return dict(fila.operationMetrics)


def log_local(t):
    """Solo en local: lee los commits JSON del _delta_log (en Unity Catalog no se accede a la ruta de una tabla gestionada)."""
    from pathlib import Path
    ubicacion = spark.sql(f"DESCRIBE DETAIL {t}").first().location.replace("file:", "")
    commits = sorted(str(p) for p in Path(ubicacion, "_delta_log").glob("*.json"))
    return spark.read.json(commits).withColumn("commit", F.col("_metadata.file_name"))


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")


borrar_todo()
# 200 archivos pequeños, como dejaría un streaming con micro-lotes frecuentes
(generar_eventos().repartition(200).write
 .option("delta.autoOptimize.optimizeWrite", "false").saveAsTable(T["eventos_pequenos"]))
spark.sql(f"ALTER TABLE {T['eventos_pequenos']} SET TBLPROPERTIES ({SIN_AUTO})")
print("✅ Preparación lista |", T["eventos_pequenos"], "con", archivos(T["eventos_pequenos"]), "archivos")
print("   generar_eventos(), archivos(t), archivos_con(t, cond), historial(t), metricas(t), log_local(t), T, SIN_AUTO")
'''


PREP_B18 = r'''
# 🧰 Preparación del Bloque 18: ventas, clientes y una tabla con sesgo para leer planes y comparar joins
import contextlib, io, re, time
from pyspark.sql import functions as F

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("ventas", "ventas_ordenadas", "clientes", "ventas_sesgo")}


def fijar(clave, valor):
    """Cambia una configuración de Spark; en serverless algunas no se pueden cambiar y solo se avisa."""
    try:
        spark.conf.set(clave, str(valor))
        return True
    except Exception as e:
        print(f"⚠️  {clave} no se puede cambiar aquí ({type(e).__name__}); se usa el valor por defecto")
        return False


def plan(df, modo="formatted"):
    """Devuelve como texto lo que imprime df.explain(modo)."""
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        df.explain(mode=modo)
    return salida.getvalue()


def estrategia_join(df):
    """Estrategias de join que aparecen en el plan físico."""
    return sorted(set(re.findall(r"(BroadcastHashJoin|SortMergeJoin|ShuffledHashJoin|BroadcastNestedLoopJoin)",
                                 plan(df, "simple"))))


def particiones(df):
    """Filas por partición física (spark_partition_id): muestra el sesgo y el efecto de AQE."""
    return [r["count"] for r in df.groupBy(F.spark_partition_id().alias("p")).count().orderBy("p").collect()]


def cronometrar(fn):
    inicio = time.time()
    resultado = fn()
    return resultado, round(time.time() - inicio, 2)


def archivos_leidos(df):
    """Archivos distintos de los que salen las filas del DataFrame (después de los filtros)."""
    return df.select("_metadata.file_path").distinct().count()


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")


borrar_todo()
fijar("spark.sql.adaptive.enabled", "true")
ciudades = F.element_at(F.array(*[F.lit(c) for c in ("Bogotá", "Medellín", "Cali", "Lima", "Quito")]),
                        (F.col("id") % 5 + 1).cast("int"))
(spark.range(10_000).select(F.col("id").alias("id_cliente"), ciudades.alias("ciudad"),
                            (F.col("id") % 3 == 0).alias("vip"))
 .write.saveAsTable(T["clientes"]))
(spark.range(600_000).select(
    F.col("id").alias("id_venta"), (F.col("id") * 7 % 10_000).alias("id_cliente"),
    F.expr("date_add(DATE'2026-01-01', CAST(id % 180 AS INT))").alias("fecha"),
    F.round(F.col("id") % 997 / 3, 2).alias("monto"))
 .repartition(12).write.option("delta.autoOptimize.optimizeWrite", "false").saveAsTable(T["ventas"]))
# Las mismas ventas escritas en 12 archivos ordenados por fecha: cada archivo cubre un rango de días
(spark.table(T["ventas"]).repartitionByRange(12, "fecha").sortWithinPartitions("fecha")
 .write.option("delta.autoOptimize.optimizeWrite", "false").saveAsTable(T["ventas_ordenadas"]))
# El cliente 0 concentra la mitad de las ventas: una clave caliente
(spark.range(400_000).select(
    F.col("id").alias("id_venta"),
    F.when(F.col("id") % 2 == 0, F.lit(0)).otherwise(F.col("id") % 10_000).alias("id_cliente"),
    F.round(F.col("id") % 997 / 3, 2).alias("monto"))
 .write.saveAsTable(T["ventas_sesgo"]))
print("✅ Preparación lista |", ", ".join(T.values()))
print("   fijar(clave, valor), plan(df), estrategia_join(df), particiones(df), cronometrar(fn), archivos_leidos(df)")
'''


PREP_B19 = r'''
# 🧰 Preparación del Bloque 19: un mini proyecto con transformaciones y pruebas que se ejecutan con pytest
import builtins, importlib, os, subprocess, sys, tempfile, textwrap
os.environ.setdefault("PYARROW_IGNORE_TIMEZONE", "1")
from pathlib import Path
from pyspark.sql import functions as F, types as Ty
from pyspark.testing import assertDataFrameEqual, assertSchemaEqual
from pyspark.errors import PySparkAssertionError

try:
    import pytest
except ImportError:  # en serverless o en clusters sin pytest
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pytest"], check=True)
    import pytest

PROYECTO = Path(tempfile.gettempdir()) / f"{PREFIJO}_proyecto"
TABLA_SALIDA = tabla(f"{PREFIJO}_total_ciudad")
builtins.spark_curso = spark            # la fixture de conftest.py reutiliza esta sesión

TRANSFORMACIONES = """
from pyspark.sql import DataFrame, functions as F


def limpiar_pedidos(df: DataFrame) -> DataFrame:
    \"\"\"Quita duplicados por id_pedido y montos no positivos; normaliza email y ciudad.\"\"\"
    return (df.dropDuplicates(["id_pedido"])
              .filter(F.col("monto") > 0)
              .withColumn("email", F.lower(F.trim("email")))
              .withColumn("ciudad", F.initcap(F.trim("ciudad"))))


def total_por_ciudad(df: DataFrame) -> DataFrame:
    return df.groupBy("ciudad").agg(F.round(F.sum("monto"), 2).alias("total"), F.count("*").alias("pedidos"))


def con_impuesto(tasa: float):
    \"\"\"Devuelve una transformación para usar con DataFrame.transform.\"\"\"
    def _aplicar(df: DataFrame) -> DataFrame:
        return df.withColumn("monto_con_impuesto", F.round(F.col("monto") * (1 + tasa), 2))
    return _aplicar
"""

CONFTEST = """
import builtins
import pytest
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
    # En un repositorio real: SparkSession local o DatabricksSession.builder.getOrCreate() (Databricks Connect)
    return getattr(builtins, "spark_curso", None) or SparkSession.builder.getOrCreate()
"""


def escribir(nombre, codigo):
    """Escribe un archivo del mini proyecto."""
    ruta = PROYECTO / nombre
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(textwrap.dedent(codigo).lstrip())
    return ruta


def ejecutar_pytest(*argumentos, archivo=None):
    """Ejecuta pytest sobre el proyecto (o solo sobre `archivo`) y devuelve el código de salida:
    0 = todo pasó, 1 = alguna prueba falló, 2 = error al importar o recoger las pruebas."""
    sys.dont_write_bytecode = True                     # sin __pycache__ en el workspace
    for m in [m for m in sys.modules if m.startswith(("transformaciones", "test_"))]:
        del sys.modules[m]                             # recargar los cambios
    if str(PROYECTO) not in sys.path:
        sys.path.insert(0, str(PROYECTO))
    destino = PROYECTO / archivo if archivo else PROYECTO
    return int(pytest.main([str(destino), "-q", "-p", "no:cacheprovider", *argumentos]))


def importar_transformaciones():
    if str(PROYECTO) not in sys.path:
        sys.path.insert(0, str(PROYECTO))
    sys.modules.pop("transformaciones", None)
    return importlib.import_module("transformaciones")


def pedidos_crudos():
    return spark.createDataFrame([
        (1, " Ana@Correo.COM ", "bogotá ", 120.0), (1, " Ana@Correo.COM ", "bogotá ", 120.0),
        (2, "luis@correo.com", "MEDELLÍN", 80.5), (3, "eva@correo.com", "cali", -5.0),
        (4, "SOL@correo.com", " cali", 40.25), (5, "rui@correo.com", "Bogotá", 0.0),
    ], "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")


def borrar_todo():
    import shutil
    shutil.rmtree(PROYECTO, ignore_errors=True)
    spark.sql(f"DROP TABLE IF EXISTS {TABLA_SALIDA}")


borrar_todo()
escribir("transformaciones.py", TRANSFORMACIONES)
escribir("conftest.py", CONFTEST)
print("✅ Preparación lista | proyecto en", PROYECTO)
print("   escribir(nombre, codigo), ejecutar_pytest(*args, archivo=None), importar_transformaciones(), pedidos_crudos()")
'''


PREP_B20 = r'''
# 🧰 Preparación del Bloque 20: un proyecto Python con estructura src/, su wheel y herramientas de versiones
import importlib, importlib.metadata as md, shutil, subprocess, sys, tempfile, textwrap
from pathlib import Path
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.version import Version

RAIZ = Path(tempfile.gettempdir()) / f"{PREFIJO}_repo"
PROYECTO = RAIZ / "mi_paquete"
LIBS = RAIZ / "_libs"               # destino de instalación de la demo (en Databricks usarías %pip)

ARCHIVOS = {
    "pyproject.toml": """
        [build-system]
        requires = ["setuptools>=61"]
        build-backend = "setuptools.build_meta"

        [project]
        name = "mi_paquete"
        version = "0.1.0"
        requires-python = ">=3.10"
        dependencies = ["packaging>=21"]

        [tool.setuptools.packages.find]
        where = ["src"]
    """,
    "src/mi_paquete/__init__.py": """
        from .limpieza import normalizar_email
        __all__ = ["normalizar_email"]
    """,
    "src/mi_paquete/limpieza.py": """
        def normalizar_email(texto):
            return texto.strip().lower() if texto else None
    """,
    "src/mi_paquete/reportes/__init__.py": "",
    "src/mi_paquete/reportes/resumen.py": """
        from ..limpieza import normalizar_email      # import relativo: sube un nivel dentro del paquete


        def dominios(emails):
            return sorted({normalizar_email(e).split("@")[1] for e in emails if e})
    """,
    "tests/test_limpieza.py": """
        from mi_paquete import normalizar_email


        def test_normaliza():
            assert normalizar_email(" A@X.COM ") == "a@x.com"
    """,
}


def escribir(ruta, contenido, base=None):
    destino = (base or PROYECTO) / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(textwrap.dedent(contenido).lstrip())
    return destino


def arbol(carpeta=None):
    carpeta = Path(carpeta or PROYECTO)
    for p in sorted(carpeta.rglob("*")):
        if "__pycache__" in p.parts or ".egg-info" in str(p) or "build" in p.relative_to(carpeta).parts[:1]:
            continue
        print("    " * (len(p.relative_to(carpeta).parts) - 1) + ("📁 " if p.is_dir() else "📄 ") + p.name)


def pip(*argumentos):
    """Ejecuta pip en un subproceso y devuelve (código, salida)."""
    r = subprocess.run([sys.executable, "-m", "pip", *argumentos], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def construir_wheel(carpeta=None):
    """Construye el wheel del proyecto en dist/ y devuelve su ruta."""
    carpeta = Path(carpeta or PROYECTO)
    shutil.rmtree(carpeta / "dist", ignore_errors=True)
    codigo, salida = pip("wheel", str(carpeta), "--no-deps", "--no-build-isolation", "-w", str(carpeta / "dist"), "-q")
    if codigo != 0:   # sin setuptools en el entorno: pip lo descarga en un entorno aislado
        codigo, salida = pip("wheel", str(carpeta), "--no-deps", "-w", str(carpeta / "dist"), "-q")
    if codigo != 0:
        raise RuntimeError(salida[-800:])
    for p in (carpeta / "build", *carpeta.glob("src/*.egg-info")):
        shutil.rmtree(p, ignore_errors=True)
    return next((carpeta / "dist").glob("*.whl"))


def instalar_en_libs(wheel):
    """Instala el wheel en una carpeta aparte y la pone en sys.path (la demo no toca el entorno del curso)."""
    shutil.rmtree(LIBS, ignore_errors=True)
    codigo, salida = pip("install", "--no-deps", "--target", str(LIBS), str(wheel), "-q")
    if codigo != 0:
        raise RuntimeError(salida[-800:])
    if str(LIBS) not in sys.path:
        sys.path.insert(0, str(LIBS))
    for m in [m for m in sys.modules if m.startswith("mi_paquete")]:
        del sys.modules[m]
    importlib.invalidate_caches()
    return sorted(p.name for p in LIBS.iterdir())


def version_instalada(paquete, rutas=None):
    """Versión de un paquete según sus metadatos (en rutas concretas si se indican)."""
    if not rutas:
        try:
            return md.version(paquete)
        except md.PackageNotFoundError:
            return None
    for d in md.distributions(path=[str(r) for r in rutas]):
        if d.metadata["Name"].lower().replace("-", "_") == paquete.lower().replace("-", "_"):
            return d.version
    return None


def borrar_todo():
    shutil.rmtree(RAIZ, ignore_errors=True)
    for r in (str(LIBS), str(PROYECTO / "src")):
        while r in sys.path:
            sys.path.remove(r)
    for m in [m for m in sys.modules if m.startswith("mi_paquete")]:
        del sys.modules[m]


borrar_todo()
for ruta, contenido in ARCHIVOS.items():
    escribir(ruta, contenido)
print("✅ Preparación lista | proyecto en", PROYECTO)
print("   arbol(), escribir(ruta, contenido), construir_wheel(), instalar_en_libs(wheel), version_instalada(p), pip(*args)")
print("   Requirement, SpecifierSet, Version (paquete packaging)")
'''


PREP_B21 = r'''
# 🧰 Preparación del Bloque 21: un bundle (databricks.yml) y un emulador de validate / plan / deploy / run / destroy
import copy, itertools, json, os, re, subprocess, sys
try:
    import yaml
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pyyaml"], check=True)
    import yaml

BUNDLE_YML = """
bundle:
  name: ventas

variables:
  catalogo:
    description: Catálogo donde escribe el bundle
    default: dev_ventas
  correo_alertas:
    default: datos@empresa.com

artifacts:
  paquete:
    type: whl
    path: .
    build: uv build --wheel

resources:
  jobs:
    ventas_diarias:
      name: ventas-diarias
      schedule:
        quartz_cron_expression: "0 0 6 * * ?"
        timezone_id: America/Bogota
      email_notifications:
        on_failure: ["${var.correo_alertas}"]
      parameters:
        - name: catalogo
          default: ${var.catalogo}
      environments:
        - environment_key: default
          spec:
            environment_version: "4"
            dependencies: ["../dist/*.whl"]
      tasks:
        - task_key: ingestar
          notebook_task:
            notebook_path: ../src/ingestar.ipynb
        - task_key: transformar
          depends_on: [{task_key: ingestar}]
          environment_key: default
          python_wheel_task:
            package_name: ventas
            entry_point: transformar
  pipelines:
    ventas_plata:
      name: ventas-plata
      catalog: ${var.catalogo}
      schema: plata
      serverless: true
      libraries:
        - glob: {include: ../src/pipeline/**}

targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://dbc-ejemplo.cloud.databricks.com
  prod:
    mode: production
    git:
      branch: main
    workspace:
      host: https://dbc-ejemplo.cloud.databricks.com
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    variables:
      catalogo: prod_ventas
    run_as:
      service_principal_name: 6f1c0e3a-0000-4b2a-9c1d-sp-ventas
    permissions:
      - group_name: ingenieria-datos
        level: CAN_MANAGE
"""

USUARIO = "ana.gomez@empresa.com"
ESTADO = {}                       # el "workspace" emulado: lo desplegado por target
_IDS = itertools.count(1001)
CORRIDAS = {}


def cargar(texto=BUNDLE_YML):
    return yaml.safe_load(texto)


def nombre_corto(usuario):
    return re.sub(r"[^a-zA-Z0-9]", "_", usuario.split("@")[0])


def _fusionar(base, cambios):
    """Los mapeos de un target se fusionan sobre los de nivel superior (las listas se reemplazan)."""
    for k, v in cambios.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _fusionar(base[k], v)
        else:
            base[k] = copy.deepcopy(v)
    return base


def _sustituir(obj, valores):
    if isinstance(obj, dict):
        return {k: _sustituir(v, valores) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sustituir(v, valores) for v in obj]
    if isinstance(obj, str):
        def rep(m):
            if m.group(1) not in valores:
                raise KeyError(f"referencia no definida: ${{{m.group(1)}}}")
            return str(valores[m.group(1)])
        return re.sub(r"\$\{([a-zA-Z0-9_.]+)\}", rep, obj)
    return obj


def validar(b, target=None):
    """Errores de configuración que detectaría `databricks bundle validate` (versión simplificada)."""
    errores = []
    if not b.get("bundle", {}).get("name"):
        errores.append("falta bundle.name")
    targets = b.get("targets", {})
    if target and target not in targets:
        errores.append(f"el target '{target}' no existe")
    if sum(1 for t in targets.values() if t.get("default")) > 1:
        errores.append("más de un target con default: true")
    definidas = set(b.get("variables", {}))
    texto = json.dumps(b)
    for v in sorted(set(re.findall(r"\$\{var\.([a-zA-Z0-9_]+)\}", texto)) - definidas):
        errores.append(f"variable no declarada: {v}")
    for clave, job in b.get("resources", {}).get("jobs", {}).items():
        claves = [t.get("task_key") for t in job.get("tasks", [])]
        if None in claves:
            errores.append(f"jobs.{clave}: tarea sin task_key")
        for d in {c for c in claves if claves.count(c) > 1}:
            errores.append(f"jobs.{clave}: task_key repetido '{d}'")
        for t in job.get("tasks", []):
            for dep in t.get("depends_on", []):
                if dep.get("task_key") not in claves:
                    errores.append(f"jobs.{clave}.{t.get('task_key')}: depende de '{dep.get('task_key')}', que no existe")
    for nombre, t in targets.items():
        if t.get("mode") == "production" and not t.get("run_as") and not t.get("permissions"):
            errores.append(f"targets.{nombre}: production requiere run_as (service principal) o permissions")
    return errores


def resolver(b, target=None, usuario=USUARIO, rama="main", variables=None, force=False):
    """Configuración final de un target: fusión, variables (default → target → --var), sustituciones y modo."""
    b = copy.deepcopy(b)
    targets = b.pop("targets", {})
    target = target or next((n for n, t in targets.items() if t.get("default")), None)
    t = copy.deepcopy(targets[target])
    vars_target = t.pop("variables", {})
    _fusionar(b, t)
    valores_var = {k: v.get("default") for k, v in b.get("variables", {}).items()}
    valores_var.update(vars_target)
    valores_var.update({k: os.environ[f"BUNDLE_VAR_{k}"] for k in valores_var if f"BUNDLE_VAR_{k}" in os.environ})
    valores_var.update(variables or {})
    faltan = [k for k, v in valores_var.items() if v is None]
    if faltan:
        raise ValueError(f"variables sin valor: {faltan} (usa --var o un default)")
    valores = {f"var.{k}": v for k, v in valores_var.items()}
    valores.update({"bundle.name": b["bundle"]["name"], "bundle.target": target,
                    "workspace.current_user.userName": usuario,
                    "workspace.current_user.short_name": nombre_corto(usuario)})
    b = _sustituir(b, valores)
    b["bundle"]["target"] = target
    modo = b.get("mode")
    if modo == "development":
        prefijo = f"[dev {nombre_corto(usuario)}] "
        for tipo in ("jobs", "pipelines"):
            for r in b.get("resources", {}).get(tipo, {}).values():
                r["name"] = prefijo + r["name"]
                r.setdefault("tags", {})["dev"] = nombre_corto(usuario)
        for j in b.get("resources", {}).get("jobs", {}).values():
            if "schedule" in j:
                j["schedule"].setdefault("pause_status", "PAUSED")
            j.setdefault("max_concurrent_runs", 4)
        for p in b.get("resources", {}).get("pipelines", {}).values():
            p["development"] = True
    elif modo == "production":
        rama_target = b.get("git", {}).get("branch")
        if rama_target and rama != rama_target and not force:
            raise ValueError(f"la rama actual '{rama}' no coincide con git.branch '{rama_target}' (usa --force)")
        for p in b.get("resources", {}).get("pipelines", {}).values():
            if p.get("development"):
                raise ValueError("en production los pipelines deben tener development: false")
        for j in b.get("resources", {}).get("jobs", {}).values():
            if "schedule" in j:
                j["schedule"].setdefault("pause_status", "UNPAUSED")
    b.setdefault("workspace", {}).setdefault(
        "root_path", f"/Workspace/Users/{usuario}/.bundle/{b['bundle']['name']}/{target}")
    return b


def _recursos(b):
    return {f"{tipo}.{clave}": r for tipo, rs in b.get("resources", {}).items() for clave, r in rs.items()}


def plan(b, target=None, **kw):
    """Lo que haría `bundle deploy`: crear, actualizar, borrar o nada, comparando con lo desplegado."""
    final = resolver(b, target, **kw)
    t = final["bundle"]["target"]
    antes = ESTADO.get(t, {})
    ahora = _recursos(final)
    cambios = []
    for k in sorted(set(antes) | set(ahora)):
        if k not in antes:
            cambios.append(("create", k))
        elif k not in ahora:
            cambios.append(("delete", k))
        elif antes[k]["config"] != ahora[k]:
            cambios.append(("update", k))
        else:
            cambios.append(("skip", k))
    return cambios


def desplegar(b, target=None, **kw):
    final = resolver(b, target, **kw)
    t = final["bundle"]["target"]
    cambios = plan(b, target, **kw)
    estado = ESTADO.setdefault(t, {})
    ahora = _recursos(final)
    for accion, k in cambios:
        if accion == "create":
            estado[k] = {"id": next(_IDS), "config": ahora[k]}
        elif accion == "update":
            estado[k]["config"] = ahora[k]
        elif accion == "delete":
            del estado[k]
    return [c for c in cambios if c[0] != "skip"]


def vincular(target, clave, id_existente, config):
    """`bundle deployment bind`: el bundle pasa a gestionar un recurso que ya existía."""
    ESTADO.setdefault(target, {})[clave] = {"id": id_existente, "config": config}


def destruir(target):
    borrados = sorted(ESTADO.pop(target, {}))
    return borrados


def api(metodo, ruta, cuerpo=None, target="dev"):
    """REST API emulada sobre lo desplegado (formas de Jobs API 2.2 y Repos API 2.0)."""
    estado = ESTADO.get(target, {})
    jobs = {v["id"]: v for k, v in estado.items() if k.startswith("jobs.")}
    if (metodo, ruta) == ("GET", "/api/2.2/jobs/list"):
        return {"jobs": [{"job_id": i, "settings": {"name": v["config"]["name"]}} for i, v in sorted(jobs.items())]}
    if (metodo, ruta) == ("POST", "/api/2.2/jobs/run-now"):
        if cuerpo["job_id"] not in jobs:
            return {"error_code": "RESOURCE_DOES_NOT_EXIST", "message": f"Job {cuerpo['job_id']} does not exist."}
        run_id = next(_IDS) * 1000
        CORRIDAS[run_id] = {"run_id": run_id, "job_id": cuerpo["job_id"],
                            "job_parameters": cuerpo.get("job_parameters", {}),
                            "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}
        return {"run_id": run_id}
    if (metodo, ruta) == ("GET", "/api/2.2/jobs/runs/get"):
        return CORRIDAS.get(cuerpo["run_id"], {"error_code": "RESOURCE_DOES_NOT_EXIST"})
    m = re.fullmatch(r"/api/2.0/repos/(\d+)", ruta)
    if metodo == "PATCH" and m:
        return {"id": int(m.group(1)), "branch": cuerpo["branch"], "head_commit_id": "a1b2c3d"}
    return {"error_code": "ENDPOINT_NOT_FOUND", "message": f"{metodo} {ruta}"}


def borrar_todo():
    ESTADO.clear()
    CORRIDAS.clear()


borrar_todo()
print("✅ Preparación lista | BUNDLE_YML, cargar(), validar(b), resolver(b, target), plan(b, target),")
print("   desplegar(b, target), vincular(...), destruir(target), api(metodo, ruta, cuerpo), ESTADO")
'''


PREP_B22 = r'''
# 🧰 Preparación del Bloque 22: privilegios de Unity Catalog con herencia, governed tags y políticas ABAC emuladas
import copy, re
from pyspark.sql import functions as F

T_CLIENTES = tabla(f"{PREFIJO}_clientes")

# Usuarios y grupos de la cuenta (emulados)
GRUPOS = {"ana@empresa.com": {"analistas_co"}, "li@empresa.com": {"analistas_us"},
          "sofia@empresa.com": {"admins_datos"}, "bot-etl": {"sp_etl"}}
USUARIO_ACTUAL = {"valor": "ana@empresa.com"}


def como(usuario):
    """Cambia el usuario con el que se evalúan permisos, políticas y la función SQL es_miembro()."""
    USUARIO_ACTUAL["valor"] = usuario
    grupos = frozenset(GRUPOS.get(usuario, set()))
    # es_miembro(grupo) ≈ is_account_group_member(grupo); se vuelve a registrar con los grupos del usuario
    spark.udf.register("es_miembro", lambda g: g in grupos, "boolean")
    return usuario


como("ana@empresa.com")

# ── Privilegios con herencia: catálogo → esquema → tabla ─────────────────────────────
DUENOS = {"ventas": "sofia@empresa.com", "ventas.crm": "sofia@empresa.com", "ventas.crm.clientes": "sofia@empresa.com"}
CONCESIONES = set()          # (privilegio, objeto, principal)


def conceder(privilegio, objeto, principal):
    CONCESIONES.add((privilegio.upper(), objeto, principal))


def revocar(privilegio, objeto, principal):
    CONCESIONES.discard((privilegio.upper(), objeto, principal))


def _ancestros(objeto):
    partes = objeto.split(".")
    return [".".join(partes[:i]) for i in range(1, len(partes) + 1)]


def _principales(usuario):
    return {usuario, *GRUPOS.get(usuario, set()), "account users"}


def tiene(usuario, privilegio, objeto):
    """¿Tiene el privilegio sobre el objeto, directo o heredado de un padre (o por ALL PRIVILEGES / ser dueño)?"""
    p = _principales(usuario)
    for a in _ancestros(objeto):
        if DUENOS.get(a) in p:
            return True
        if any((x, a, q) in CONCESIONES for x in (privilegio.upper(), "ALL PRIVILEGES") for q in p):
            return True
    return False


def puede_leer(usuario, tabla_uc):
    """Para leer una tabla hacen falta USE CATALOG + USE SCHEMA + SELECT."""
    cat, esq, _ = tabla_uc.split(".")
    faltan = [n for n, ok in (("USE CATALOG", tiene(usuario, "USE CATALOG", cat)),
                              ("USE SCHEMA", tiene(usuario, "USE SCHEMA", f"{cat}.{esq}")),
                              ("SELECT", tiene(usuario, "SELECT", tabla_uc))) if not ok]
    return (not faltan, faltan)


# ── Governed tags y políticas ABAC ──────────────────────────────────────────────────
TAGS = {"ventas": {}, "ventas.crm": {"dominio": "clientes"}, "ventas.crm.clientes": {"sensibilidad": "alta"}}
TAGS_COLUMNA = {"ventas.crm.clientes": {"email": {"pii": "email"}, "telefono": {"pii": "telefono"},
                                         "region": {"geo_region": ""}}}
FUNCIONES = {   # nombre → (parámetros, expresión SQL)  ≈ CREATE FUNCTION ... RETURN ...
    "enmascarar_email": (["e"], "concat('***', substring(e, instr(e, '@')))"),
    "ultimos": (["t", "n"], "concat('***', right(t, n))"),
    "solo_region": (["r", "reg"], "r = reg"),
}
POLITICAS = []


def crear_politica(nombre, en, tipo, funcion, para, excepto=(), cuando=None, columnas=None, sobre=None, usando=()):
    """≈ CREATE POLICY nombre ON <en> {ROW FILTER|COLUMN MASK} funcion TO para EXCEPT excepto FOR TABLES
         WHEN cuando MATCH COLUMNS columnas [ON COLUMN sobre] USING COLUMNS usando"""
    POLITICAS[:] = [p for p in POLITICAS if not (p["nombre"] == nombre and p["en"] == en)]
    POLITICAS.append(dict(nombre=nombre, en=en, tipo=tipo, funcion=funcion, para=set(para), excepto=set(excepto),
                          cuando=cuando, columnas=columnas or {}, sobre=sobre, usando=list(usando)))


def _tags_heredados(objeto):
    t = {}
    for a in _ancestros(objeto):
        t.update(TAGS.get(a, {}))
    return t


def _cumple(cond, tags):
    """has_tag('k') / has_tag_value('k', 'v') combinados con AND / OR."""
    if not cond:
        return True
    expr = re.sub(r"has_tag_value\('([^']+)',\s*'([^']*)'\)", lambda m: str(tags.get(m.group(1)) == m.group(2)), cond)
    expr = re.sub(r"has_tag\('([^']+)'\)", lambda m: str(m.group(1) in tags), expr)
    return eval(expr.replace("AND", "and").replace("OR", "or").replace("NOT", "not"))


def politicas_efectivas(usuario, tabla_uc):
    """Las políticas que aplican a este usuario en esta tabla (≈ SHOW EFFECTIVE POLICIES)."""
    p = _principales(usuario)
    tags_t = _tags_heredados(tabla_uc)
    res = []
    for pol in POLITICAS:
        if pol["en"] not in _ancestros(tabla_uc) or not (pol["para"] & p) or (pol["excepto"] & p):
            continue
        if not _cumple(pol["cuando"], tags_t):
            continue
        cols = {}
        for alias, cond in pol["columnas"].items():
            hallada = [c for c, tg in TAGS_COLUMNA.get(tabla_uc, {}).items() if _cumple(cond, tg)]
            if not hallada:
                break
            cols[alias] = hallada[0]
        else:
            res.append({**pol, "resueltas": cols})
    return res


def _expresion(pol):
    params, cuerpo = FUNCIONES[pol["funcion"]]
    args = [pol["resueltas"].get(a, a) if isinstance(a, str) and a in pol["resueltas"] else
            (f"'{a}'" if isinstance(a, str) else str(a)) for a in pol["usando"]]
    for prm, val in zip(params, args):
        cuerpo = re.sub(rf"\b{prm}\b", val, cuerpo)
    return cuerpo


def consultar(tabla_uc, df=None, usuario=None):
    """Lee la tabla como lo haría Unity Catalog para el usuario: permisos + filtro de filas + máscaras."""
    usuario = usuario or USUARIO_ACTUAL["valor"]
    ok, faltan = puede_leer(usuario, tabla_uc)
    if not ok:
        raise PermissionError(f"PERMISSION_DENIED: {usuario} no tiene {', '.join(faltan)}")
    df = df if df is not None else spark.table(T_CLIENTES)
    pols = politicas_efectivas(usuario, tabla_uc)
    filtros = {_expresion(p) for p in pols if p["tipo"] == "ROW FILTER"}
    if len(filtros) > 1:
        raise RuntimeError("Solo puede aplicar un filtro de filas distinto por tabla y usuario: acceso bloqueado")
    for f in filtros:
        df = df.filter(F.expr(f))
    mascaras = {}
    for p in [p for p in pols if p["tipo"] == "COLUMN MASK"]:
        mascaras.setdefault(p["resueltas"][p["sobre"]], set()).add(_expresion(p))
    for col, exprs in mascaras.items():
        if len(exprs) > 1:
            raise RuntimeError(f"COLUMN_MASKS_FEATURE_NOT_SUPPORTED.MULTIPLE_MASKS en la columna {col}")
        df = df.withColumn(col, F.expr(exprs.pop()))
    return df


_INICIAL = copy.deepcopy((GRUPOS, TAGS, TAGS_COLUMNA))


def reiniciar():
    """Vuelve al estado inicial: sin concesiones ni políticas, grupos y etiquetas originales, usuario ana."""
    g, t, tc = copy.deepcopy(_INICIAL)
    for actual, original in ((GRUPOS, g), (TAGS, t), (TAGS_COLUMNA, tc)):
        actual.clear()
        actual.update(original)
    CONCESIONES.clear()
    POLITICAS.clear()
    como("ana@empresa.com")


def borrar_todo():
    spark.sql(f"DROP TABLE IF EXISTS {T_CLIENTES}")
    for v in ("v_clientes_dinamica",):
        spark.sql(f"DROP VIEW IF EXISTS {v}")
    CONCESIONES.clear()
    POLITICAS.clear()


borrar_todo()
spark.createDataFrame([
    (1, "Laura Gómez", "laura@correo.com", "3001234567", "CO", 4_500_000),
    (2, "John Smith", "john@mail.com", "2125550101", "US", 7_200),
    (3, "Pedro Ruiz", "pedro@correo.com", "3109876543", "CO", 3_100_000),
    (4, "Emily Chen", "emily@mail.com", "4155550199", "US", 9_800),
    (5, "Valentina Ríos", "vale@correo.com", "3204567890", "CO", 6_000_000),
], "id INT, nombre STRING, email STRING, telefono STRING, region STRING, ingreso BIGINT").write.saveAsTable(T_CLIENTES)
print("✅ Preparación lista | tabla", T_CLIENTES, "(en el emulador: ventas.crm.clientes)")
print("   como(usuario), conceder/revocar(priv, objeto, principal), tiene(...), puede_leer(...)")
print("   TAGS, TAGS_COLUMNA, FUNCIONES, crear_politica(...), politicas_efectivas(...), consultar(tabla_uc), reiniciar()")
'''


PREP_B23 = r'''
# 🧰 Preparación del Bloque 23: datos personales para seudonimizar, anonimizar, detectar y documentar
import shutil, tempfile
from pathlib import Path
from pyspark.sql import functions as F, Window

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("clientes", "tokens", "mensajes", "mensajes_limpios", "clientes_seud")}
CHECKPOINT = str(Path(tempfile.gettempdir()) / f"{PREFIJO}_chk")

# En Databricks la sal sale de un secreto: dbutils.secrets.get("privacidad", "sal_hash"). Nunca en el código.
USAR_SECRETO = False   # True si creaste el ámbito de secretos "privacidad" con la clave "sal_hash"
SAL = dbutils.secrets.get("privacidad", "sal_hash") if EN_DATABRICKS and USAR_SECRETO else "sal-de-demo-no-usar"


def hash_con_sal(col, sal=None):
    """SHA-256 de (sal + valor): seudónimo estable, no reversible sin la sal."""
    return F.sha2(F.concat(F.lit(sal or SAL), F.col(col).cast("string")), 256)


def tokenizar(df, col):
    """Reemplaza cada valor distinto por un token TK-xxxxxx y guarda la correspondencia en la bóveda (T['tokens'])."""
    nuevos = df.select(F.col(col).alias("valor")).distinct()
    if spark.catalog.tableExists(T["tokens"]):
        existentes = spark.table(T["tokens"])
        base = existentes.count()
        nuevos = nuevos.join(existentes, "valor", "left_anti")
    else:
        base = 0
    (nuevos.withColumn("n", F.row_number().over(Window.orderBy("valor")) + base)
     .select("valor", F.format_string("TK-%06d", "n").alias("token"))
     .write.mode("append").saveAsTable(T["tokens"]))
    bov = spark.table(T["tokens"])
    return df.join(bov.withColumnRenamed("valor", col), col, "left").drop(col).withColumnRenamed("token", col)


def detokenizar(df, col):
    bov = spark.table(T["tokens"]).withColumnRenamed("token", col)
    return df.join(bov, col, "left").drop(col).withColumnRenamed("valor", col)


PATRONES = {   # reglas de detección (expresiones regulares de Java)
    "EMAIL": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "TELEFONO": r"\b3\d{2}[ -]?\d{3}[ -]?\d{4}\b",
    "TARJETA": r"\b(?:\d{4}[ -]?){3}\d{4}\b",
    "CEDULA": r"\b\d{7,10}\b",
}


def enmascarar_texto(col, patrones=None):
    """Sustituye cada patrón por [ETIQUETA] (el orden importa: primero los más específicos)."""
    c = F.col(col)
    for etiqueta, rx in (patrones or PATRONES).items():
        c = F.regexp_replace(c, rx, f"[{etiqueta}]")
    return c


def detectar(col, patrones=None):
    """Array con las etiquetas de PII encontradas en el texto."""
    return F.filter(F.array(*[F.when(F.col(col).rlike(rx), F.lit(e)) for e, rx in (patrones or PATRONES).items()]),
                    lambda x: x.isNotNull())


def k_anonimato(df, cuasi):
    """Tamaño del grupo más pequeño de filas con los mismos cuasi-identificadores."""
    return df.groupBy(*cuasi).count().agg(F.min("count")).first()[0]


def escribir_mensajes(lote):
    filas = {1: [(1, "Hola, soy Laura, mi correo es laura.gomez@correo.com y mi celular 300 123 4567"),
                 (2, "Pagué con la tarjeta 4111 1111 1111 1111, ¿por qué no llega el pedido?")],
             2: [(3, "Mi cédula es 1023456789, actualicen mis datos por favor"),
                 (4, "Todo bien, gracias por la atención")]}[lote]
    spark.createDataFrame(filas, "id INT, texto STRING").write.mode("append").saveAsTable(T["mensajes"])


def procesar_stream():
    """Streaming incremental: enmascara el texto de los mensajes nuevos y los escribe en la tabla limpia."""
    q = (spark.readStream.table(T["mensajes"])
         .select("id", detectar("texto").alias("pii"), enmascarar_texto("texto").alias("texto"))
         .writeStream.option("checkpointLocation", CHECKPOINT).trigger(availableNow=True)
         .toTable(T["mensajes_limpios"]))
    q.awaitTermination()


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    shutil.rmtree(CHECKPOINT, ignore_errors=True)


borrar_todo()
spark.createDataFrame([
    (1, "Laura Gómez", "laura.gomez@correo.com", "3001234567", "1023456789", 34, "Bogotá", "110111", "diabetes"),
    (2, "Pedro Ruiz", "pedro.ruiz@correo.com", "3109876543", "80123456", 41, "Bogotá", "110221", "ninguno"),
    (3, "Valentina Ríos", "vale.rios@correo.com", "3204567890", "1098765432", 29, "Medellín", "050001", "asma"),
    (4, "Carlos Mejía", "carlos.m@correo.com", "3157654321", "79876543", 52, "Cali", "760001", "hipertensión"),
    (5, "Sara León", "sara.leon@correo.com", "3012223344", "1012345678", 37, "Bogotá", "110111", "ninguno"),
    (6, "Andrés Díaz", "andres.d@correo.com", "3185556677", "1034567890", 45, "Medellín", "050021", "asma"),
    (7, "Lucía Mora", "lucia.mora@correo.com", "3127778899", "52345678", 31, "Cali", "760042", "ninguno"),
    (8, "Jorge Peña", "jorge.p@correo.com", "3169990011", "71234567", 58, "Bogotá", "110221", "diabetes"),
], "id INT, nombre STRING, email STRING, telefono STRING, cedula STRING, edad INT, ciudad STRING, cod_postal STRING, "
   "diagnostico STRING").write.saveAsTable(T["clientes"])
print("✅ Preparación lista |", T["clientes"], "(8 clientes con datos personales)")
print("   hash_con_sal(col), tokenizar(df, col), detokenizar(df, col), PATRONES, enmascarar_texto(col), detectar(col)")
print("   k_anonimato(df, cuasi), escribir_mensajes(lote), procesar_stream()")
'''

PREP_B24 = r'''
# 🧰 Preparación del Bloque 24: pedidos crudos para construir un esquema en estrella, vistas materializadas y
# metric views
import re
import yaml
from datetime import date, timedelta
from pyspark.sql import functions as F, Window

T = {n: tabla(f"{PREFIJO}_{n}") for n in ("clientes_crm", "productos_erp", "pedidos_crudos", "dim_cliente",
                                           "dim_producto", "dim_fecha", "fact_ventas", "fact_pedidos",
                                           "oro_ventas_mes")}


def pedidos_crudos():
    """41 pedidos de enero y febrero de 2026 con 1 a 3 líneas; el envío es del PEDIDO y se repite en cada línea."""
    precios = {"P01": 18000, "P02": 12000, "P03": 25000, "P04": 120000, "P05": 8000}
    filas = []
    for i in range(1, 42):
        cliente = "C99" if i == 41 else f"C0{(i % 6) + 1}"          # C99 no existe (aún) en el CRM
        fecha = date(2026, 1, 1) + timedelta(days=(i * 3) % 59)
        for j in range(1, 2 + i % 3):
            p = f"P0{((i + j) % 5) + 1}"
            filas.append((i, j, fecha, cliente, p, 1 + (i * j) % 4, precios[p], 5000 + (i % 4) * 2500))
    return spark.createDataFrame(filas, "id_pedido INT, linea INT, fecha DATE, id_cliente STRING, id_producto STRING, "
                                        "cantidad INT, precio_unitario INT, envio_pedido INT")


def cargar_dimension(df, tabla_dim, clave_natural, sk, desconocido=None):
    """Emula una columna IDENTITY: añade las claves naturales nuevas con sk = máximo actual + 1, 2, 3...
    Si la tabla no existe y se pasa `desconocido` (dict con las columnas), crea el miembro sk = -1."""
    existe = spark.catalog.tableExists(tabla_dim)
    if existe:
        actual = spark.table(tabla_dim)
        base = actual.agg(F.max(sk)).first()[0] or 0
        df = df.join(actual.select(clave_natural), clave_natural, "left_anti")
    else:
        base = 0
    nuevas = (df.withColumn(sk, (F.row_number().over(Window.orderBy(clave_natural)) + F.lit(base)).cast("bigint"))
              .select(sk, *df.columns))
    if not existe and desconocido is not None:
        miembro = spark.createDataFrame([tuple([-1] + [desconocido.get(c) for c in df.columns])], nuevas.schema)
        nuevas = miembro.unionByName(nuevas)
    nuevas.write.mode("append").saveAsTable(tabla_dim)
    return nuevas.count()


def dimension_fecha(inicio, fin):
    """Una fila por día con clave entera aaaammdd y atributos de calendario."""
    dias = [inicio + timedelta(days=d) for d in range((fin - inicio).days + 1)]
    return (spark.createDataFrame([(d,) for d in dias], "fecha DATE")
            .select(F.date_format("fecha", "yyyyMMdd").cast("int").alias("sk_fecha"), "fecha",
                    F.year("fecha").alias("anio"), F.month("fecha").alias("mes"),
                    F.date_format("fecha", "yyyy-MM").alias("anio_mes"),
                    F.dayofweek("fecha").alias("dia_semana"),
                    F.dayofweek("fecha").isin(1, 7).alias("es_fin_de_semana")))


def construir_hechos(crudos=None):
    """fact_ventas (grano: línea de pedido) con claves sustitutas; clientes sin dimensión → sk_cliente = -1."""
    crudos = crudos if crudos is not None else spark.table(T["pedidos_crudos"])
    dc = spark.table(T["dim_cliente"]).select("sk_cliente", "id_cliente")
    dp = spark.table(T["dim_producto"]).select("sk_producto", "id_producto", "costo_unitario")
    return (crudos.join(dc, "id_cliente", "left").join(dp, "id_producto", "left")
            .select("id_pedido", "linea",
                    F.date_format("fecha", "yyyyMMdd").cast("int").alias("sk_fecha"),
                    F.coalesce("sk_cliente", F.lit(-1).cast("bigint")).alias("sk_cliente"), "sk_producto",
                    "cantidad", (F.col("cantidad") * F.col("precio_unitario")).alias("importe"),
                    (F.col("cantidad") * F.col("costo_unitario")).alias("costo")))


def construir_estrella():
    """Atajo: crea (o recrea) dimensiones y hechos completos a partir de las tablas de origen."""
    for n in ("dim_cliente", "dim_producto", "dim_fecha", "fact_ventas", "fact_pedidos"):
        spark.sql(f"DROP TABLE IF EXISTS {T[n]}")
    cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente",
                     {"id_cliente": "?", "nombre": "Desconocido", "ciudad": "Desconocida", "segmento": "Desconocido"})
    cargar_dimension(spark.table(T["productos_erp"]), T["dim_producto"], "id_producto", "sk_producto")
    dimension_fecha(date(2026, 1, 1), date(2026, 3, 31)).write.saveAsTable(T["dim_fecha"])
    construir_hechos().write.saveAsTable(T["fact_ventas"])
    (spark.table(T["pedidos_crudos"]).groupBy("id_pedido").agg(F.first("envio_pedido").alias("envio"))
     .write.saveAsTable(T["fact_pedidos"]))


def verificar_pk(tabla_, columnas):
    """Las PK de Databricks son INFORMATIVAS: no se validan. Esto cuenta duplicados y nulos de la clave."""
    df = spark.table(tabla_)
    nulos = df.filter(" OR ".join(f"{c} IS NULL" for c in columnas)).count()
    duplicados = df.groupBy(*columnas).count().filter("count > 1").count()
    return {"duplicados": duplicados, "nulos": nulos}


def verificar_fk(hecho, columna, dimension, columna_dim=None):
    """Cuenta filas huérfanas del hecho (FK sin fila en la dimensión): Databricks tampoco lo impide."""
    d = spark.table(dimension).select(F.col(columna_dim or columna).alias(columna))
    return spark.table(hecho).join(d, columna, "left_anti").count()


# --- Vistas materializadas (emuladas con CTAS + REFRESH manual) ---
VISTAS_MAT = {}


def crear_vista_materializada(nombre, consulta):
    """Emula CREATE MATERIALIZED VIEW: guarda la definición y materializa el resultado."""
    VISTAS_MAT[nombre] = {"consulta": consulta, "refrescos": 0}
    return refrescar(nombre)


def refrescar(nombre):
    """Emula REFRESH MATERIALIZED VIEW (siempre completo en local; Databricks intenta hacerlo incremental)."""
    v = VISTAS_MAT[nombre]
    spark.sql(v["consulta"]).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(nombre)
    v["refrescos"] += 1
    return spark.table(nombre).count()


# --- Metric views (emuladas: YAML → SQL con GROUP BY) ---
METRIC_VIEWS = {}
AGREGADOS = re.compile(r"\b(SUM|COUNT|AVG|MIN|MAX|MEASURE|APPROX_COUNT_DISTINCT|PERCENTILE|MEDIAN|ANY_VALUE)\s*\(", re.I)


def crear_metric_view(nombre, texto_yaml):
    """Valida el YAML como lo haría CREATE VIEW ... WITH METRICS y lo registra. Devuelve la lista de errores."""
    d = yaml.safe_load(texto_yaml)
    errores = []
    for k in ("version", "source"):
        if k not in d:
            errores.append(f"falta '{k}'")
    campos = d.get("dimensions") or d.get("fields") or []
    if not campos and not d.get("measures"):
        errores.append("hace falta al menos una dimensión o una medida")
    for c in campos:
        if AGREGADOS.search(c["expr"]):
            errores.append(f"la dimensión '{c['name']}' no puede agregar")
    for m in d.get("measures", []):
        if not AGREGADOS.search(m["expr"]):
            errores.append(f"la medida '{m['name']}' debe usar una función de agregación")
    if not errores:
        METRIC_VIEWS[nombre] = d
    return errores


def sql_metricas(nombre, dimensiones=(), medidas=(), filtro=None):
    """SQL equivalente a SELECT dims, MEASURE(m)... FROM metric_view [WHERE filtro] GROUP BY dims."""
    d = METRIC_VIEWS[nombre]
    campos = {c["name"]: c["expr"] for c in (d.get("dimensions") or d.get("fields") or [])}
    med = {m["name"]: m["expr"] for m in d.get("measures", [])}

    def expandir(expr):   # una medida puede usar MEASURE(otra_medida)
        return re.sub(r"MEASURE\((\w+)\)", lambda m: "(" + expandir(med[m.group(1)]) + ")", expr)

    def con_campos(expr):  # el filtro de la consulta usa nombres de dimensiones
        for n in sorted(campos, key=len, reverse=True):
            expr = re.sub(rf"(?<![\w.]){re.escape(n)}(?![\w(])", f"({campos[n]})", expr)
        return expr

    origen = f"{d['source']} AS source" + "".join(
        f" LEFT JOIN {j['source']} AS {j['name']} ON {j.get('on', j.get(True))}"   # PyYAML lee on: como True
        for j in d.get("joins", []))
    condiciones = [c for c in (d.get("filter"), filtro and con_campos(filtro)) if c]
    sel = [f"{campos[x]} AS `{x}`" for x in dimensiones] + [f"{expandir(med[x])} AS `{x}`" for x in medidas]
    return ("SELECT " + ", ".join(sel) + " FROM " + origen +
            (" WHERE " + " AND ".join(f"({c})" for c in condiciones) if condiciones else "") +
            (" GROUP BY " + ", ".join(campos[x] for x in dimensiones) if dimensiones else ""))


def consultar_metricas(nombre, dimensiones=(), medidas=(), filtro=None):
    df = spark.sql(sql_metricas(nombre, dimensiones, medidas, filtro))
    return df.orderBy(*[f"`{x}`" for x in dimensiones]) if dimensiones else df


def borrar_todo():
    for t in T.values():
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    VISTAS_MAT.clear()
    METRIC_VIEWS.clear()


borrar_todo()
spark.createDataFrame([("C01", "Ana Torres", "Bogotá", "minorista"), ("C02", "Bruno Gil", "Medellín", "mayorista"),
                       ("C03", "Carla Paz", "Cali", "minorista"), ("C04", "Diego Ruiz", "Bogotá", "mayorista"),
                       ("C05", "Elena Mora", "Barranquilla", "minorista"), ("C06", "Fabio León", "Medellín", "minorista")],
                      "id_cliente STRING, nombre STRING, ciudad STRING, segmento STRING").write.saveAsTable(T["clientes_crm"])
spark.createDataFrame([("P01", "Café de origen", "Bebidas", 11000), ("P02", "Té verde", "Bebidas", 7000),
                       ("P03", "Taza de cerámica", "Accesorios", 15000), ("P04", "Molino eléctrico", "Equipos", 80000),
                       ("P05", "Filtros de papel", "Accesorios", 3000)],
                      "id_producto STRING, nombre STRING, categoria STRING, costo_unitario INT").write.saveAsTable(T["productos_erp"])
pedidos_crudos().write.saveAsTable(T["pedidos_crudos"])
print("✅ Preparación lista |", T["pedidos_crudos"], "(", spark.table(T["pedidos_crudos"]).count(), "líneas de 41 pedidos )")
print("   Orígenes: T['clientes_crm'] (6), T['productos_erp'] (5)")
print("   cargar_dimension(df, tabla, clave_natural, sk, desconocido), dimension_fecha(inicio, fin), construir_hechos()")
print("   construir_estrella(), verificar_pk(tabla, cols), verificar_fk(hecho, col, dim)")
print("   crear_vista_materializada(nombre, sql), refrescar(nombre), crear_metric_view(nombre, yaml),")
print("   sql_metricas(...), consultar_metricas(nombre, dimensiones, medidas, filtro)")
'''
