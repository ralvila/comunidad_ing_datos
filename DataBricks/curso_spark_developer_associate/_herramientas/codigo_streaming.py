"""Celda común del Bloque 17: datos de ventas y simulador de llegada de archivos para Structured Streaming.

Requiere que antes se ejecuten CODIGO_CONFIG y CODIGO_SALIDA (RUTA_DATOS y RUTA_SALIDA definidas).
"""

CODIGO_STREAMING = '''
# 🧰 Datos y simulador de llegada de archivos
import json, time
from pyspark.sql import functions as F

spark.conf.set("spark.sql.session.timeZone", "UTC")   # ventanas de tiempo iguales en todos los entornos

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
ESQUEMA_VENTAS = ventas.schema          # un stream de archivos necesita el esquema por adelantado


def nueva_carpeta(nombre):
    """Crea (vacía) una carpeta dentro de RUTA_SALIDA y devuelve su ruta."""
    ruta = Path(RUTA_SALIDA, nombre)
    shutil.rmtree(ruta, ignore_errors=True)
    ruta.mkdir(parents=True)
    return str(ruta)


def llegar(carpeta, mes, anio=2024, nombre=None):
    """Simula que llega un archivo JSON con las ventas de un mes. Devuelve cuántas filas trae."""
    filas = (ventas.filter(F.substring("fecha_hora", 1, 7) == f"{anio}-{mes:02d}")
                   .orderBy("id_venta").collect())
    nombre = nombre or f"lote_{anio}_{mes:02d}.json"
    temporal = Path(carpeta, f".{nombre}.tmp")       # Spark ignora los archivos que empiezan por "."
    temporal.write_text("\\n".join(json.dumps(f.asDict()) for f in filas) + "\\n")
    temporal.rename(Path(carpeta, nombre))           # aparece "de golpe", como en un sistema real
    return len(filas)


def detener_todo():
    """Detiene cualquier consulta de streaming que siga activa."""
    for q in spark.streams.active:
        q.stop()


print("✅ Listo: ventas, clientes, ESQUEMA_VENTAS, nueva_carpeta(), llegar(), detener_todo()")
'''
