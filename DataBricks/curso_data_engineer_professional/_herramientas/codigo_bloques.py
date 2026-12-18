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
