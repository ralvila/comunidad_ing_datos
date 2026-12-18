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
    escribir_texto(ruta, "\n".join(lineas) + "\n")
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
    escribir_texto(f"{RUTA_DEVOLUCIONES}/dev_{lote:03d}.json", "\n".join(filas) + "\n")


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
