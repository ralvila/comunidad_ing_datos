"""Celdas de preparación de cada bloque (compartidas entre el notebook de teoría y el de ejercicios)."""

PREP_B01 = '''
# 🧰 Preparación del Bloque 1
from pyspark.sql import functions as F


def listar_archivos(ruta):
    """Lista una carpeta: dbutils.fs.ls en Databricks; os.scandir en local. Devuelve (nombre, bytes, es_carpeta)."""
    if EN_DATABRICKS:
        return [(f.name.rstrip("/"), f.size, f.isDir()) for f in dbutils.fs.ls(ruta)]  # noqa: F821
    return sorted((e.name, e.stat().st_size if e.is_file() else 0, e.is_dir()) for e in os.scandir(ruta))


print("✅ Bloque 1 listo. Carpetas de la landing:", [n for n, _, d in listar_archivos(RUTA_LANDING) if d])
'''

PREP_B02 = '''
# 🧰 Preparación del Bloque 2
import json
import math


def leer_conf(clave, defecto="(no disponible)"):
    """Lee una configuración de Spark sin fallar si el cómputo no la expone (serverless limita muchas)."""
    try:
        return spark.conf.get(clave)
    except Exception:
        return defecto


# Tarifas FICTICIAS en USD por DBU, solo para practicar cálculos (las reales dependen de la nube, la región y el
# plan; consulta https://www.databricks.com/product/pricing).
TARIFA_DBU = {"all_purpose": 0.55, "jobs": 0.15, "sql_pro": 0.55, "sql_serverless": 0.70,
              "serverless_jobs": 0.35, "serverless_notebooks": 0.75}
print("✅ Bloque 2 listo. Tarifas de práctica (USD/DBU, ficticias):", TARIFA_DBU)
'''

DATOS_EJ_B02 = r"""
# 🧰 Datos de los ejercicios del Bloque 2 (no modificar)
COSTO_VM_USD_HORA = 4.0     # costo ficticio de las máquinas virtuales de un cluster clásico (pagado a la nube)

CONFIGS = [(2, 16, 128), (8, 4, 32), (4, 8, 64), (16, 4, 16), (1, 64, 512)]   # (workers, cores c/u, GB c/u)

ONDAS = [(200, 2, 4), (8, 4, 2), (1000, 10, 8), (64, 4, 16), (9, 2, 4)]        # (particiones, workers, cores c/u)

CLUSTERS = [
    {"spark_version": "18.0.x-scala2.13", "autoscale": {"min_workers": 1, "max_workers": 4},
     "autotermination_minutes": 20, "data_security_mode": "USER_ISOLATION"},
    {"spark_version": "18.0.x-cpu-ml-scala2.13", "num_workers": 8, "autotermination_minutes": 0,
     "data_security_mode": "SINGLE_USER"},
    {"spark_version": "18.0.x-scala2.13", "num_workers": 2, "data_security_mode": "NONE",
     "spark_conf": {"spark.executor.memory": "20g"}},
    {"spark_version": "17.3.x-scala2.13", "autoscale": {"min_workers": 2, "max_workers": 6},
     "autotermination_minutes": 60, "data_security_mode": "NONE"},
    {"spark_version": "18.0.x-gpu-ml-scala2.13", "autoscale": {"min_workers": 1, "max_workers": 2},
     "spark_conf": {"spark.executor.memory": "8g", "spark.sql.shuffle.partitions": "64"}},
]

CARGAS = [
    {"tipo": "interactivo"},
    {"tipo": "job", "puede_esperar": True},
    {"tipo": "job", "puede_esperar": False},
    {"tipo": "bi"},
    {"tipo": "pipeline"},
    {"tipo": "interactivo", "necesita_rdd_o_r": True},
    {"tipo": "job", "puede_esperar": True, "necesita_rdd_o_r": True},
    {"tipo": "bi", "necesita_rdd_o_r": False},
]

PENDIENTES = [3, 10, 30, 40, 40, 12, 4, 0, 0, 22, 5, 0]    # tareas pendientes en cada minuto

JOB_JSON = '''
{"name": "ventas_diarias",
 "job_clusters": [{"job_cluster_key": "etl", "new_cluster": {"spark_version": "18.0.x-scala2.13", "num_workers": 4}}],
 "environments": [{"environment_key": "default", "spec": {"environment_version": "4"}}],
 "tasks": [
   {"task_key": "ingestar", "notebook_task": {"notebook_path": "/etl/ingestar"}, "job_cluster_key": "etl"},
   {"task_key": "limpiar", "depends_on": [{"task_key": "ingestar"}],
    "notebook_task": {"notebook_path": "/etl/limpiar"}, "existing_cluster_id": "0101-abc"},
   {"task_key": "agregar", "depends_on": [{"task_key": "limpiar"}],
    "notebook_task": {"notebook_path": "/etl/agregar"}},
   {"task_key": "exportar", "depends_on": [{"task_key": "agregar"}],
    "spark_python_task": {"python_file": "/etl/exportar.py"}, "environment_key": "default"},
   {"task_key": "reporte", "depends_on": [{"task_key": "agregar"}],
    "notebook_task": {"notebook_path": "/etl/reporte"}, "existing_cluster_id": "0202-xyz"},
   {"task_key": "refrescar_dashboard", "depends_on": [{"task_key": "agregar"}],
    "sql_task": {"warehouse_id": "wh-1", "query": {"query_id": "q-9"}}}
 ]}
'''
print("Listo: COSTO_VM_USD_HORA, CONFIGS, ONDAS, CLUSTERS, CARGAS, PENDIENTES, JOB_JSON")
"""

PREP_B03 = '''
# 🧰 Preparación del Bloque 3: pedidos (una fila por pedido) y utilidades
import time
from pathlib import Path
from pyspark.sql import functions as F

pedidos = (spark.read.json(f"{RUTA_LANDING}/pedidos/")
           .dropDuplicates(["id_pedido"])
           .select("id_pedido",
                   F.to_timestamp("fecha_hora").alias("fecha_hora"),
                   "id_cliente", F.lower("canal").alias("canal"), "estado", "metodo_pago", "descuento",
                   # total del pedido: suma de cantidad * precio de sus ítems (funciones de orden superior, Bloque 9)
                   F.round(F.aggregate("items", F.lit(0.0),
                                       lambda acc, x: acc + x["cantidad"] * x["precio_unitario"]), 2).alias("total")))

RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/b03"   # carpeta de trabajo (en el volumen del curso)
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(RUTA_SALIDA).mkdir(parents=True, exist_ok=True)


def con_reintentos(sql, intentos=5):
    """Ejecuta una sentencia SQL reintentando si coincide con una optimización automática (serverless)."""
    for i in range(1, intentos + 1):
        try:
            return spark.sql(sql)
        except Exception as e:
            if "CONCURRENT" not in str(e).upper() or i == intentos:
                raise
            print(f"   ↻ escritura concurrente (intento {i}); reintentando en 3 s...")
            time.sleep(3)


def historial(nombre_tabla, n=20):
    """Versiones y operaciones de una tabla Delta, de la más antigua a la más reciente."""
    return (spark.sql(f"DESCRIBE HISTORY {nombre_tabla}")
            .select("version", "operation", "operationParameters", "operationMetrics")
            .orderBy("version").limit(n))


print("✅ Bloque 3 listo | pedidos:", pedidos.count(), "| RUTA_SALIDA =", RUTA_SALIDA)
'''

PREP_B04 = '''
# 🧰 Preparación del Bloque 4: tablas de referencia como vistas temporales y utilidades
from pyspark.sql import functions as F


def esquema(nombre):
    """Nombre completo de un esquema: catalogo.esquema en Databricks; solo el nombre en local."""
    return f"{CATALOGO}.{nombre}" if EN_DATABRICKS else nombre


(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
      .dropDuplicates().createOrReplaceTempView("src_clientes"))
spark.read.json(f"{RUTA_LANDING}/productos/productos.json").createOrReplaceTempView("src_productos")
(spark.read.json(f"{RUTA_LANDING}/pedidos/").dropDuplicates(["id_pedido"])
      .withColumn("fecha_hora", F.to_timestamp("fecha_hora")).withColumn("canal", F.lower("canal"))
      .createOrReplaceTempView("src_pedidos"))
print("✅ Bloque 4 listo. Vistas temporales: src_clientes, src_productos, src_pedidos")
'''

PREP_B05 = '''
# 🧰 Preparación del Bloque 5: carpeta de trabajo y utilidades para mover archivos
import shutil
from pathlib import Path
from pyspark.sql import functions as F

RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/b05"   # carpeta de trabajo (en el volumen del curso)
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(RUTA_SALIDA).mkdir(parents=True, exist_ok=True)


def llegan_archivos(origen, destino, patron="*"):
    """Simula la llegada de archivos: copia los de `origen` que cumplen `patron` a `destino`."""
    Path(destino).mkdir(parents=True, exist_ok=True)
    nuevos = sorted(Path(origen).glob(patron))
    for f in nuevos:
        shutil.copy(f, Path(destino) / f.name)
    return [f.name for f in nuevos]


print("✅ Bloque 5 listo | RUTA_LANDING =", RUTA_LANDING, "| RUTA_SALIDA =", RUTA_SALIDA)
'''

PREP_B06 = '''
# 🧰 Preparación del Bloque 6: esquema de los pedidos, carpetas de trabajo y utilidades
import shutil
from pathlib import Path
from pyspark.sql import functions as F

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/b06"      # carpeta de trabajo (en el volumen del curso)
ENTRADA = f"{RUTA_SALIDA}/entrada"              # aquí "llegan" los archivos que leerá el stream
CHECKPOINTS = f"{RUTA_SALIDA}/checkpoints"      # un subdirectorio por consulta de streaming
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(ENTRADA).mkdir(parents=True, exist_ok=True)


def llegan_archivos(patron, origen=f"{RUTA_LANDING}/pedidos", destino=ENTRADA):
    """Simula la llegada de archivos: copia los de `origen` que cumplen `patron` a `destino`."""
    Path(destino).mkdir(parents=True, exist_ok=True)
    nuevos = sorted(Path(origen).glob(patron))
    for f in nuevos:
        shutil.copy(f, Path(destino) / f.name)
    return [f.name for f in nuevos]


def filas_por_lote(query):
    """Filas leídas en cada micro-lote de una consulta de streaming ya terminada."""
    return [p["numInputRows"] for p in query.recentProgress if p["numInputRows"] > 0]


print("✅ Bloque 6 listo | ENTRADA =", ENTRADA, "| CHECKPOINTS =", CHECKPOINTS)
'''

PREP_B07 = '''
# 🧰 Preparación del Bloque 7: carpetas de trabajo y utilidades
import shutil
from pathlib import Path
from pyspark.sql import functions as F

RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/b07"      # carpeta de trabajo (en el volumen del curso)
ENTRADA = f"{RUTA_SALIDA}/entrada"              # aquí "llegan" los archivos
CHECKPOINTS = f"{RUTA_SALIDA}/checkpoints"      # un checkpoint por consulta
ESQUEMAS = f"{RUTA_SALIDA}/esquemas"            # cloudFiles.schemaLocation: un subdirectorio por consulta
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(ENTRADA).mkdir(parents=True, exist_ok=True)


def llegan_archivos(carpeta, patron, destino=None):
    """Simula la llegada de archivos: copia los de RUTA_LANDING/carpeta que cumplen `patron` a ENTRADA/carpeta."""
    destino = Path(destino or f"{ENTRADA}/{carpeta}")
    destino.mkdir(parents=True, exist_ok=True)
    nuevos = sorted(Path(f"{RUTA_LANDING}/{carpeta}").glob(patron))
    for f in nuevos:
        shutil.copy(f, destino / f.name)
    return [f.name for f in nuevos]


def filas_por_lote(query):
    """Filas leídas en cada micro-lote de una consulta de streaming ya terminada."""
    return [p["numInputRows"] for p in query.recentProgress if p["numInputRows"] > 0]


print("✅ Bloque 7 listo | ENTRADA =", ENTRADA)
'''

PREP_B08 = '''
# 🧰 Preparación del Bloque 8: APIs simuladas, carpeta de trabajo y utilidades
import csv
import glob
import json
import shutil
import time
from pathlib import Path
from pyspark.sql import functions as F

RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/b08"      # carpeta de trabajo (en el volumen del curso)
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(RUTA_SALIDA).mkdir(parents=True, exist_ok=True)

# --- Datos que "sirven" las APIs simuladas (en la vida real estarían en otro sistema) ---
_TIENDAS = [dict(r, id_tienda=int(r["id_tienda"]), metros_cuadrados=int(r["metros_cuadrados"]))
            for r in csv.DictReader(open(f"{RUTA_LANDING}/tiendas/tiendas.csv", encoding="utf-8"))]
_PEDIDOS = {}
for _f in sorted(glob.glob(f"{RUTA_LANDING}/pedidos/*.json")):
    for _linea in open(_f, encoding="utf-8"):
        if _linea.strip():
            _p = json.loads(_linea)
            _PEDIDOS.setdefault(_p["id_pedido"], {k: _p[k] for k in ["id_pedido", "fecha_hora", "canal", "estado"]})
_PEDIDOS = [_PEDIDOS[k] for k in sorted(_PEDIDOS)]


def api_tiendas(pagina=1, tamano=5):
    """API REST simulada con paginación por número de página: GET /tiendas?page=N&size=M."""
    inicio = (pagina - 1) * tamano
    datos = _TIENDAS[inicio:inicio + tamano]
    siguiente = pagina + 1 if inicio + tamano < len(_TIENDAS) else None
    return {"data": datos, "page": pagina, "next_page": siguiente, "total": len(_TIENDAS)}


def api_pedidos(desde_id=0, limite=500):
    """API REST simulada con paginación por cursor: GET /pedidos?since_id=X&limit=N (orden por id)."""
    return {"data": [p for p in _PEDIDOS if p["id_pedido"] > desde_id][:limite]}


class ApiInestable:
    """API simulada que falla (HTTP 503) las primeras `fallos` llamadas y luego responde."""
    def __init__(self, fallos=2):
        self.fallos, self.llamadas = fallos, 0

    def get(self):
        self.llamadas += 1
        if self.llamadas <= self.fallos:
            raise ConnectionError("503 Service Unavailable")
        return {"status": 200, "data": ["ok"]}


print("✅ Bloque 8 listo | api_tiendas(), api_pedidos(), ApiInestable | RUTA_SALIDA =", RUTA_SALIDA)
'''

PREP_B09 = '''
# 🧰 Preparación del Bloque 9: tablas con datos semiestructurados
from pyspark.sql import functions as F

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
TE = tabla("b09_eventos_json")   # eventos web guardados como TEXTO JSON (una columna `json`)
TP = tabla("b09_pedidos")        # pedidos (sin repetidos) con el array anidado `items`
TPR = tabla("b09_productos")     # productos con el struct `proveedor` y el array `etiquetas`


def guardar(df, nombre):
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(nombre)


guardar(spark.read.text(f"{RUTA_LANDING}/eventos_web").withColumnRenamed("value", "json"), TE)
guardar(spark.read.schema(ESQUEMA_PEDIDOS).json(f"{RUTA_LANDING}/pedidos").dropDuplicates(), TP)
guardar(spark.read.json(f"{RUTA_LANDING}/productos"), TPR)
print("✅ Bloque 9 listo |", TE, spark.table(TE).count(), "|", TP, spark.table(TP).count(), "|", TPR,
      spark.table(TPR).count())
'''

PREP_B10 = '''
# 🧰 Preparación del Bloque 10: tablas bronce (datos crudos, tal como llegan)
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
CB = tabla("b10_clientes_bronce")   # clientes.csv con TODAS las columnas como texto (bronce)
PB = tabla("b10_pedidos_bronce")    # pedidos tal como llegan (con repetidos entre archivos)
TT = tabla("b10_tiendas")           # tiendas físicas (referencia)
TPA = tabla("b10_paises")           # países (referencia)


def guardar(df, nombre):
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(nombre)


guardar(spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
        .withColumn("_archivo", F.col("_metadata.file_name")), CB)
guardar(spark.read.schema(ESQUEMA_PEDIDOS).json(f"{RUTA_LANDING}/pedidos")
        .withColumn("_archivo", F.col("_metadata.file_name")), PB)
guardar(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/tiendas"), TT)
guardar(spark.read.option("header", True).csv(f"{RUTA_DATOS}/referencia/paises.csv"), TPA)
for t in [CB, PB, TT, TPA]:
    print(f"✅ {t}: {spark.table(t).count()} filas")
'''

PREP_B11 = '''
# 🧰 Preparación del Bloque 11: tablas plata ya limpias (resultado de un flujo como el del Bloque 10)
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
TPE = tabla("b11_pedidos")     # un pedido por fila, con total
TIT = tabla("b11_items")       # un ítem por fila, con importe (solo cantidades positivas)
TCL = tabla("b11_clientes")    # clientes sin duplicados
TPR = tabla("b11_productos")   # productos
TTI = tabla("b11_tiendas")     # tiendas


def guardar(df, nombre):
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(nombre)


_ped = (spark.read.schema(ESQUEMA_PEDIDOS).json(f"{RUTA_LANDING}/pedidos").dropDuplicates()
        .withColumn("canal", F.lower(F.trim("canal")))
        .withColumn("fecha", F.to_date("fecha_hora")))
_items = (_ped.select("id_pedido", "fecha", "descuento", F.explode("items").alias("i"))
          .filter("i.cantidad > 0")
          .select("id_pedido", "fecha", F.col("i.id_producto").alias("id_producto"),
                  F.col("i.cantidad").alias("cantidad"), F.col("i.precio_unitario").alias("precio_unitario"),
                  F.round(F.col("i.cantidad") * F.col("i.precio_unitario") * (1 - F.col("descuento")), 2)
                  .alias("importe")))
guardar(_items, TIT)
guardar(_ped.drop("items").join(_items.groupBy("id_pedido").agg(F.round(F.sum("importe"), 2).alias("total")),
                                "id_pedido", "left"), TPE)
guardar(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/clientes")
        .dropDuplicates(["id_cliente"]).select("id_cliente", "nombre", "ciudad", "codigo_pais", "segmento"), TCL)
guardar(spark.read.json(f"{RUTA_LANDING}/productos")
        .select("id_producto", "nombre", "categoria", "precio_lista"), TPR)
guardar(spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_LANDING}/tiendas"), TTI)
for t in [TPE, TIT, TCL, TPR, TTI]:
    print(f"✅ {t}: {spark.table(t).count()} filas")
'''

PREP_B12 = PREP_B11.replace("b11_", "b12_").replace("Bloque 11", "Bloque 12")

PREP_B13 = '''
# 🧰 Preparación del Bloque 13: carpetas de llegada, checkpoints y utilidades
import shutil
from pathlib import Path
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
ESQUEMA_CDC = """id_cliente BIGINT, nombre STRING, email STRING, ciudad STRING, operacion STRING,
                 secuencia BIGINT, fecha_cambio TIMESTAMP"""
RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/{PREFIJO}"
ENTRADA = f"{RUTA_SALIDA}/entrada"            # aquí "llegan" los archivos (subcarpetas pedidos/ y cdc/)
CHECKPOINTS = f"{RUTA_SALIDA}/checkpoints"
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
for sub in ["pedidos", "cdc"]:
    Path(f"{ENTRADA}/{sub}").mkdir(parents=True, exist_ok=True)


def llegan_archivos(origen, patron):
    """Copia a ENTRADA/<pedidos|cdc> los archivos de la landing que cumplen el patrón."""
    carpeta = {"pedidos": "pedidos", "clientes_cdc": "cdc"}[origen]
    nuevos = sorted(Path(f"{RUTA_LANDING}/{origen}").glob(patron))
    for f in nuevos:
        shutil.copy(f, f"{ENTRADA}/{carpeta}/{f.name}")
    return [f.name for f in nuevos]


def filas_leidas(query):
    """Filas leídas por una consulta de streaming ya terminada."""
    return sum(p["numInputRows"] for p in query.recentProgress)


PB = tabla(f"{PREFIJO}_pedidos_bronce")
PS = tabla(f"{PREFIJO}_pedidos_plata")
CDB = tabla(f"{PREFIJO}_clientes_cdc_bronce")
CS = tabla(f"{PREFIJO}_clientes_plata")
GV = tabla(f"{PREFIJO}_oro_ventas_diarias")
GS = tabla(f"{PREFIJO}_oro_ventas_segmento")
for t in [PB, PS, CDB, CS, GV, GS]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("✅ Preparación lista | ENTRADA =", ENTRADA)
'''

PREP_B14 = '''
# 🧰 Preparación del Bloque 14: carpetas de llegada, código del pipeline y utilidades para ejecutarlo
import shutil
import time
from pathlib import Path
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ESQUEMA_PEDIDOS = ("id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT, "
                   "estado STRING, metodo_pago STRING, descuento DOUBLE, "
                   "items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>")
ESQUEMA_CDC = ("id_cliente BIGINT, nombre STRING, email STRING, ciudad STRING, operacion STRING, "
               "secuencia BIGINT, fecha_cambio TIMESTAMP")
RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/{PREFIJO}"
ENTRADA = f"{RUTA_SALIDA}/entrada"            # aquí "llegan" los archivos (subcarpetas pedidos/ y cdc/)
NOMBRE_PIPELINE = f"curso_de_{PREFIJO}"
TABLAS = ["pedidos_bronce", "clientes_cdc_bronce", "pedidos_plata", "clientes_scd1", "clientes_scd2",
          "oro_ventas_diarias", "oro_clientes_ciudad"]
T = {n: tabla(f"{PREFIJO}_{n}") for n in TABLAS}   # T["pedidos_plata"] -> nombre completo de la tabla


def llegan_archivos(origen, patron):
    """Copia a ENTRADA/<pedidos|cdc> los archivos de la landing que cumplen el patrón."""
    carpeta = {"pedidos": "pedidos", "clientes_cdc": "cdc"}[origen]
    nuevos = sorted(Path(f"{RUTA_LANDING}/{origen}").glob(patron))
    for f in nuevos:
        shutil.copy(f, f"{ENTRADA}/{carpeta}/{f.name}")
    return [f.name for f in nuevos]


def codigo_pipeline():
    """Código SQL del pipeline declarativo (lo que escribirías en el editor de pipelines)."""
    p = PREFIJO
    return f"""
-- Bronce: ingesta incremental de archivos (streaming tables)
CREATE OR REFRESH STREAMING TABLE {p}_pedidos_bronce
COMMENT 'Pedidos crudos tal como llegan'
AS SELECT *, _metadata.file_name AS _archivo
FROM STREAM read_files('{ENTRADA}/pedidos', format => 'json', schema => '{ESQUEMA_PEDIDOS}');

CREATE OR REFRESH STREAMING TABLE {p}_clientes_cdc_bronce
COMMENT 'Cambios CDC de clientes tal como llegan'
AS SELECT *, _metadata.file_name AS _archivo
FROM STREAM read_files('{ENTRADA}/cdc', format => 'csv', header => true, schema => '{ESQUEMA_CDC}');

-- Plata: pedidos limpios y sin duplicados, con expectativas (vista materializada)
CREATE OR REFRESH MATERIALIZED VIEW {p}_pedidos_plata (
  CONSTRAINT cliente_informado EXPECT (id_cliente IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT total_positivo EXPECT (total > 0)
)
COMMENT 'Pedidos limpios: sin duplicados y con cliente'
AS SELECT DISTINCT id_pedido, to_date(fecha_hora) AS fecha, id_cliente, lower(trim(canal)) AS canal,
          estado, metodo_pago,
          round(aggregate(filter(items, x -> x.cantidad > 0), 0D,
                          (acc, x) -> acc + x.cantidad * x.precio_unitario) * (1 - descuento), 2) AS total
FROM {p}_pedidos_bronce;

-- Plata: clientes con AUTO CDC, como SCD tipo 1 y como SCD tipo 2
CREATE OR REFRESH STREAMING TABLE {p}_clientes_scd1;
CREATE FLOW {p}_flujo_scd1 AS AUTO CDC INTO {p}_clientes_scd1
FROM STREAM({p}_clientes_cdc_bronce)
KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia
COLUMNS * EXCEPT (operacion, _archivo)
STORED AS SCD TYPE 1;

CREATE OR REFRESH STREAMING TABLE {p}_clientes_scd2;
CREATE FLOW {p}_flujo_scd2 AS AUTO CDC INTO {p}_clientes_scd2
FROM STREAM({p}_clientes_cdc_bronce)
KEYS (id_cliente)
APPLY AS DELETE WHEN operacion = 'DELETE'
SEQUENCE BY secuencia
COLUMNS * EXCEPT (operacion, _archivo)
STORED AS SCD TYPE 2;

-- Oro: agregados (vistas materializadas)
CREATE OR REFRESH MATERIALIZED VIEW {p}_oro_ventas_diarias
COMMENT 'Ventas completadas por día y canal'
AS SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
FROM {p}_pedidos_plata WHERE estado = 'completado' GROUP BY ALL;

CREATE OR REFRESH MATERIALIZED VIEW {p}_oro_clientes_ciudad
COMMENT 'Clientes vigentes con cambios CDC por ciudad'
AS SELECT ciudad, count(*) AS clientes FROM {p}_clientes_scd1 GROUP BY ciudad;
"""


def _emular_pipeline():
    """Solo en local: calcula con Spark las mismas tablas que produce el pipeline (que solo corre en Databricks)."""
    def escribir(df, n):
        df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(T[n])
    pb = (spark.read.schema(ESQUEMA_PEDIDOS).json(f"{ENTRADA}/pedidos")
          .withColumn("_archivo", F.col("_metadata.file_name")))
    cdc = (spark.read.schema(ESQUEMA_CDC).option("header", True).csv(f"{ENTRADA}/cdc")
           .withColumn("_archivo", F.col("_metadata.file_name")))
    escribir(pb, "pedidos_bronce")
    escribir(cdc, "clientes_cdc_bronce")
    total = F.round(F.aggregate(F.filter("items", lambda x: x["cantidad"] > 0), F.lit(0.0),
                                lambda a, x: a + x["cantidad"] * x["precio_unitario"]) * (1 - F.col("descuento")), 2)
    plata = (pb.select("id_pedido", F.to_date("fecha_hora").alias("fecha"), "id_cliente",
                       F.lower(F.trim("canal")).alias("canal"), "estado", "metodo_pago", total.alias("total"))
             .distinct().filter("id_cliente IS NOT NULL"))
    escribir(plata, "pedidos_plata")
    columnas = ["id_cliente", "nombre", "email", "ciudad", "secuencia", "fecha_cambio"]
    ultimo = Window.partitionBy("id_cliente").orderBy(F.desc("secuencia"))
    scd1 = (cdc.withColumn("rn", F.row_number().over(ultimo)).filter("rn = 1 AND operacion <> 'DELETE'")
            .select(*columnas))
    escribir(scd1, "clientes_scd1")
    orden = Window.partitionBy("id_cliente").orderBy("secuencia")
    scd2 = (cdc.withColumn("__END_AT", F.lead("secuencia").over(orden)).filter("operacion <> 'DELETE'")
            .select(*columnas, F.col("secuencia").alias("__START_AT"), "__END_AT"))
    escribir(scd2, "clientes_scd2")
    escribir(spark.sql(f"""SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
                           FROM {T['pedidos_plata']} WHERE estado = 'completado' GROUP BY ALL"""),
             "oro_ventas_diarias")
    escribir(spark.sql(f"SELECT ciudad, count(*) AS clientes FROM {T['clientes_scd1']} GROUP BY ciudad"),
             "oro_clientes_ciudad")
    return {"estado": "COMPLETED (emulación local)"}


def ejecutar_pipeline(full_refresh=False):
    """Crea (si no existe) y ejecuta el pipeline; espera a que termine. En local lo emula."""
    global ID_PIPELINE
    if not EN_DATABRICKS:
        return _emular_pipeline()
    import io
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.service.pipelines import FileLibrary, PipelineLibrary
    from databricks.sdk.service.workspace import ImportFormat
    w = WorkspaceClient()
    carpeta = f"/Workspace/Users/{w.current_user.me().user_name}/curso_de_pipelines/{PREFIJO}"
    w.workspace.mkdirs(carpeta)
    archivo = f"{carpeta}/transformaciones.sql"
    w.workspace.upload(archivo, io.BytesIO(codigo_pipeline().encode()), format=ImportFormat.RAW, overwrite=True)
    existentes = [p for p in w.pipelines.list_pipelines(filter=f"name LIKE '{NOMBRE_PIPELINE}'")]
    if existentes:
        ID_PIPELINE = existentes[0].pipeline_id
    else:
        ID_PIPELINE = w.pipelines.create(
            name=NOMBRE_PIPELINE, catalog=CATALOGO, schema=ESQUEMA, serverless=True, development=True,
            continuous=False, libraries=[PipelineLibrary(file=FileLibrary(path=archivo))]).pipeline_id
    id_update = w.pipelines.start_update(ID_PIPELINE, full_refresh=full_refresh).update_id
    print(f"▶️ Pipeline {NOMBRE_PIPELINE} ({ID_PIPELINE}) | actualización {id_update}")
    inicio = time.time()
    while True:
        estado = w.pipelines.get_update(ID_PIPELINE, id_update).update.state.value
        if estado in ("COMPLETED", "FAILED", "CANCELED"):
            break
        time.sleep(15)
    print(f"⏹️ {estado} en {time.time() - inicio:.0f} s")
    if estado != "COMPLETED":
        for e in w.pipelines.list_pipeline_events(ID_PIPELINE, filter="level='ERROR'", max_results=5):
            print("❌", e.message)
        raise RuntimeError(f"La actualización del pipeline terminó en {estado}")
    return {"estado": estado, "id_pipeline": ID_PIPELINE, "id_update": id_update}


def borrar_pipeline():
    """Borra el pipeline (y con él sus tablas) y la carpeta de trabajo."""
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
    shutil.rmtree(RUTA_SALIDA, ignore_errors=True)


ID_PIPELINE = None
borrar_pipeline()
for sub in ["pedidos", "cdc"]:
    Path(f"{ENTRADA}/{sub}").mkdir(parents=True, exist_ok=True)
print("✅ Preparación lista | ENTRADA =", ENTRADA, "| pipeline:", NOMBRE_PIPELINE)
'''

PREP_B15 = '''
# 🧰 Preparación del Bloque 15: tablas bronce con problemas de calidad (tal como llegan)
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ESQUEMA_PEDIDOS = """
    id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT,
    estado STRING, metodo_pago STRING, descuento DOUBLE,
    items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>
"""
CB = tabla(f"{PREFIJO}_clientes_bronce")   # clientes.csv con todas las columnas como texto
PB = tabla(f"{PREFIJO}_pedidos_bronce")    # pedidos tal como llegan (repetidos, sin cliente, cantidades <= 0)
PGB = tabla(f"{PREFIJO}_pagos_bronce")     # pagos.csv (formato europeo) como texto
CP = tabla(f"{PREFIJO}_clientes_plata")    # destinos que crearás en el bloque
CQ = tabla(f"{PREFIJO}_clientes_cuarentena")
PP = tabla(f"{PREFIJO}_pedidos_plata")


def guardar(df, nombre):
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(nombre)


for t in [CP, CQ, PP]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
guardar(spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
        .withColumn("_archivo", F.col("_metadata.file_name")), CB)
guardar(spark.read.schema(ESQUEMA_PEDIDOS).json(f"{RUTA_LANDING}/pedidos")
        .withColumn("_archivo", F.col("_metadata.file_name")), PB)
guardar(spark.read.option("header", True).option("sep", ";").csv(f"{RUTA_LANDING}/pagos/pagos.csv"), PGB)
for t in [CB, PB, PGB]:
    print(f"✅ {t}: {spark.table(t).count()} filas")
'''

PREP_JOBS = '''
# 🧰 Preparación de los Bloques 16 y 17: código de las tareas, simulador y utilidades para Lakeflow Jobs
import json
import time
from pyspark.sql import functions as F

NOMBRE_JOB = f"curso_de_{PREFIJO}"

# Código de cada tarea. En Databricks cada uno se sube como un notebook y una tarea del job lo ejecuta;
# en local, ejecutar_local() lo ejecuta aquí mismo. param("x") lee el parámetro x del job.
CABECERA_TAREA = """
from pyspark.sql import functions as F
def param(nombre):
    return dbutils.widgets.get(nombre)
spark.sql(f"USE CATALOG {param('catalogo')}")
spark.sql(f"USE SCHEMA {param('esquema')}")
"""
CODIGO_TAREAS = {
    "bronce_pedidos": """
p = param("prefijo")
esquema = ("id_pedido BIGINT, fecha_hora TIMESTAMP, id_cliente BIGINT, canal STRING, id_tienda BIGINT, "
           "estado STRING, metodo_pago STRING, descuento DOUBLE, "
           "items ARRAY<STRUCT<id_producto: BIGINT, cantidad: BIGINT, precio_unitario: DOUBLE>>")
(spark.read.schema(esquema).json(param("ruta_landing") + "/pedidos")
 .withColumn("_archivo", F.col("_metadata.file_name"))
 .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{p}_pedidos_bronce"))
print("bronce_pedidos:", spark.table(f"{p}_pedidos_bronce").count())
""",
    "clientes_plata": """
p = param("prefijo")
(spark.read.option("header", True).option("inferSchema", True).csv(param("ruta_landing") + "/clientes")
 .dropDuplicates(["id_cliente"]).withColumn("email", F.lower(F.trim("email")))
 .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{p}_clientes_plata"))
print("clientes_plata:", spark.table(f"{p}_clientes_plata").count())
""",
    "pedidos_plata": """
p = param("prefijo")
total = F.round(F.aggregate(F.filter("items", lambda x: x["cantidad"] > 0), F.lit(0.0),
                            lambda a, x: a + x["cantidad"] * x["precio_unitario"]) * (1 - F.col("descuento")), 2)
(spark.table(f"{p}_pedidos_bronce").dropDuplicates(["id_pedido"]).filter("id_cliente IS NOT NULL")
 .select("id_pedido", F.to_date("fecha_hora").alias("fecha"), "id_cliente", F.lower(F.trim("canal")).alias("canal"),
         "estado", total.alias("total"))
 .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{p}_pedidos_plata"))
print("pedidos_plata:", spark.table(f"{p}_pedidos_plata").count())
""",
    "oro_ventas": """
p = param("prefijo")
spark.sql(f\\"\\"\\"CREATE OR REPLACE TABLE {p}_oro_ventas AS
    SELECT c.segmento, p.canal, count(*) AS pedidos, round(sum(p.total), 2) AS ventas
    FROM {p}_pedidos_plata p JOIN {p}_clientes_plata c USING (id_cliente)
    WHERE p.estado = 'completado' GROUP BY ALL\\"\\"\\")
print("oro_ventas:", spark.table(f"{p}_oro_ventas").count())
""",
    "validar": """
p = param("prefijo")
filas = spark.table(f"{p}_oro_ventas").count()
if filas == 0 or param("forzar_fallo") == "si":
    raise ValueError(f"Validación fallida: {filas} filas en oro (forzar_fallo={param('forzar_fallo')})")
print("validar: OK")
""",
    "avisar_fallo": """
print("⚠️ El flujo falló: aquí se enviaría un aviso o se registraría el incidente")
""",
    "revisar_volumen": """
p = param("prefijo")
pedidos = spark.table(f"{p}_pedidos_bronce").filter(f"to_date(fecha_hora) >= '{param('desde')}'")
canales = sorted(r.c for r in pedidos.select(F.lower(F.trim("canal")).alias("c")).distinct().collect())
dbutils.jobs.taskValues.set(key="filas", value=pedidos.count())
dbutils.jobs.taskValues.set(key="canales", value=canales)
print("revisar_volumen:", pedidos.count(), canales)
""",
    "oro_canal": """
p, canal = param("prefijo"), param("canal")
spark.sql(f\\"\\"\\"CREATE OR REPLACE TABLE {p}_oro_canal_{canal} AS
    SELECT fecha, count(*) AS pedidos, round(sum(total), 2) AS ventas FROM {p}_pedidos_plata
    WHERE canal = '{canal}' AND estado = 'completado' AND fecha >= '{param("desde")}'
    GROUP BY fecha\\"\\"\\")
print("oro_canal:", canal, spark.table(f"{p}_oro_canal_{canal}").count())
""",
    "avisar_sin_datos": """
print("ℹ️ No hay pedidos nuevos desde", param("desde"), ": no se procesa nada")
""",
    "inestable": """
from pathlib import Path
marca = Path(param("ruta_salidas")) / (param("prefijo") + "_marca_reintento")
if not marca.exists():
    marca.parent.mkdir(parents=True, exist_ok=True)
    marca.write_text("1")
    raise RuntimeError("Fallo transitorio simulado (el siguiente intento funcionará)")
print("inestable: OK en el reintento")
""",
}


def _cumple(run_if, estados):
    """¿Se ejecuta una tarea según su run_if y los estados de sus dependencias?"""
    ok = [e == "EXITOSA" for e in estados]
    ko = [e == "FALLIDA" for e in estados]
    return {"ALL_SUCCESS": all(ok), "AT_LEAST_ONE_SUCCESS": any(ok), "NONE_FAILED": not any(ko) and any(ok),
            "ALL_DONE": True, "AT_LEAST_ONE_FAILED": any(ko), "ALL_FAILED": all(ko)}[run_if or "ALL_SUCCESS"]


def orden_topologico(spec):
    """Lista de niveles: cada nivel tiene las tareas que pueden ejecutarse a la vez (sus dependencias ya acabaron)."""
    deps = {t["task_key"]: {d["task_key"] for d in t.get("depends_on", [])} for t in spec["tasks"]}
    niveles, hechas = [], set()
    while len(hechas) < len(deps):
        nivel = sorted(k for k, d in deps.items() if k not in hechas and d <= hechas)
        if not nivel:
            raise ValueError("El grafo tiene un ciclo: " + str(sorted(set(deps) - hechas)))
        niveles.append(nivel)
        hechas |= set(nivel)
    return niveles


def simular(spec, duraciones, fallos=None):
    """Simula una ejecución sin ejecutar nada. duraciones: minutos por tarea; fallos: intentos fallidos por tarea.
    Devuelve una lista de diccionarios (tarea, inicio, fin, intentos, estado)."""
    fallos = fallos or {}
    tareas = {t["task_key"]: t for t in spec["tasks"]}
    res = {}
    for nivel in orden_topologico(spec):
        for k in nivel:
            t = tareas[k]
            deps = [d["task_key"] for d in t.get("depends_on", [])]
            inicio = float(max([res[d]["fin"] for d in deps], default=0))
            if deps and not _cumple(t.get("run_if"), [res[d]["estado"] for d in deps]):
                res[k] = {"tarea": k, "inicio": inicio, "fin": inicio, "intentos": 0, "estado": "OMITIDA"}
                continue
            reintentos = t.get("max_retries", 0)
            espera = t.get("min_retry_interval_millis", 0) / 60000
            intentos = min(fallos.get(k, 0), reintentos) + 1
            fin = float(inicio + intentos * duraciones.get(k, 1) + (intentos - 1) * espera)
            estado = "FALLIDA" if fallos.get(k, 0) > reintentos else "EXITOSA"
            res[k] = {"tarea": k, "inicio": inicio, "fin": fin, "intentos": intentos, "estado": estado}
    return sorted(res.values(), key=lambda r: (r["inicio"], r["tarea"]))


def ver_simulacion(resultado):
    """DataFrame con el resultado de simular(), en un orden de columnas legible."""
    return spark.createDataFrame(resultado).select("tarea", "inicio", "fin", "intentos", "estado")


class _ValoresTarea:
    """Imitación local de dbutils.jobs.taskValues (en Databricks existe de verdad)."""
    def __init__(self):
        self.valores, self.actual = {}, None

    def set(self, key, value):
        self.valores.setdefault(self.actual, {})[key] = value

    def get(self, taskKey, key, default=None, debugValue=None):
        return self.valores.get(taskKey, {}).get(key, default)


class _DbutilsLocal:
    def __init__(self):
        self.jobs = type("jobs", (), {})()
        self.jobs.taskValues = _ValoresTarea()


def _resolver(texto, contexto):
    """Sustituye las referencias dinámicas {{...}} que entiende el emulador local."""
    import re

    def valor(m):
        ref = m.group(1).strip()
        if ref == "input":
            return str(contexto["input"])
        if ref.startswith("job.parameters."):
            return str(contexto["parametros"][ref.split(".", 2)[2]])
        if ref.startswith("tasks.") and ".values." in ref:
            tarea, clave = ref[len("tasks."):].split(".values.")
            v = contexto["dbutils"].jobs.taskValues.get(tarea, clave)
            return json.dumps(v) if isinstance(v, (list, dict)) else str(v)
        if ref.startswith("tasks.") and ref.endswith(".result_state"):
            return {"EXITOSA": "success", "FALLIDA": "failed", "OMITIDA": "excluded"}[
                contexto["estados"][ref.split(".")[1]]]
        if ref == "job.run_id":
            return "0"
        if ref == "job.start_time.iso_date":
            import datetime
            return datetime.date.today().isoformat()
        return m.group(0)
    return re.sub(r"\\{\\{([^}]+)\\}\\}", valor, texto) if isinstance(texto, str) else texto


def _comparar(op, izq, der):
    try:
        izq, der = float(izq), float(der)
    except ValueError:
        pass
    return {"EQUAL_TO": izq == der, "NOT_EQUAL": izq != der, "GREATER_THAN": izq > der,
            "GREATER_THAN_OR_EQUAL": izq >= der, "LESS_THAN": izq < der, "LESS_THAN_OR_EQUAL": izq <= der}[op]


def ejecutar_local(spec, parametros, previos=None):
    """Ejecuta el job aquí mismo (sin Databricks): tareas en orden, run_if, reintentos, valores de tarea,
    referencias dinámicas, condiciones if/else y bucles for each. Con previos (estados de una ejecución anterior)
    hace una reparación: solo vuelve a ejecutar lo que no fue EXITOSA."""
    valores = {p["name"]: p["default"] for p in spec.get("parameters", [])}
    valores.update(parametros)
    dbutils_local = _DbutilsLocal()
    if previos is not None:
        dbutils_local.jobs.taskValues.valores = previos.get("_valores", {})
    tareas = {t["task_key"]: t for t in spec["tasks"]}
    estados, salidas = {}, {}
    ctx = {"parametros": valores, "dbutils": dbutils_local, "estados": estados}

    def correr_notebook(t, extra):
        dbutils_local.jobs.taskValues.actual = t["task_key"]
        base = {k: _resolver(v, {**ctx, **extra}) for k, v in t["notebook_task"].get("base_parameters", {}).items()}
        todos = {**valores, **base}
        codigo = CODIGO_TAREAS[t["notebook_task"]["notebook_path"]]
        for intento in range(t.get("max_retries", 0) + 1):
            try:
                exec(codigo, {"spark": spark, "F": F, "dbutils": dbutils_local, "param": lambda n: str(todos[n])})
                return "EXITOSA"
            except Exception as e:
                print(f"   ❌ {t['task_key']} (intento {intento + 1}): {str(e).splitlines()[0][:120]}")
        return "FALLIDA"

    repetidas = set()
    for nivel in orden_topologico(spec):
        for k in nivel:
            t = tareas[k]
            deps = t.get("depends_on", [])
            if previos is not None and previos.get(k) == "EXITOSA" and \\
                    not any(d["task_key"] in repetidas for d in deps):
                estados[k] = "EXITOSA"          # reparación: se conserva el resultado anterior
                salidas[k] = previos.get("_salidas", {}).get(k)
                continue
            repetidas.add(k)
            ver = [estados[d["task_key"]] if "outcome" not in d or salidas.get(d["task_key"]) == d["outcome"]
                   else "OMITIDA" for d in deps]
            if deps and not _cumple(t.get("run_if"), ver):
                estados[k] = "OMITIDA"
                continue
            if "condition_task" in t:
                c = t["condition_task"]
                salidas[k] = str(_comparar(c["op"], _resolver(c["left"], ctx), _resolver(c["right"], ctx))).lower()
                estados[k] = "EXITOSA"
                print(f"   🔀 {k}: {salidas[k]}")
            elif "for_each_task" in t:
                elementos = json.loads(_resolver(t["for_each_task"]["inputs"], ctx))
                res = [correr_notebook(t["for_each_task"]["task"], {"input": x}) for x in elementos]
                estados[k] = "EXITOSA" if all(r == "EXITOSA" for r in res) else "FALLIDA"
                print(f"   🔁 {k}: {len(elementos)} iteraciones -> {res}")
            else:
                estados[k] = correr_notebook(t, {})
    estados_publicos = dict(estados)
    estados["_valores"] = dbutils_local.jobs.taskValues.valores
    estados["_salidas"] = salidas
    ejecutar_local.ultima = estados
    return estados_publicos


def _cliente():
    from databricks.sdk import WorkspaceClient
    return WorkspaceClient()


def crear_job(spec):
    """En Databricks: sube los notebooks de las tareas y crea (o reemplaza) el job. Devuelve su id."""
    import base64
    w = _cliente()
    carpeta = f"/Workspace/Users/{w.current_user.me().user_name}/curso_de_jobs/{PREFIJO}"
    w.workspace.mkdirs(carpeta)
    spec = json.loads(json.dumps(spec))
    for t in spec["tasks"] + [x["for_each_task"]["task"] for x in spec["tasks"] if "for_each_task" in x]:
        if "notebook_task" in t:
            nombre = t["notebook_task"]["notebook_path"]
            fuente = "# Databricks notebook source\\n" + CABECERA_TAREA + CODIGO_TAREAS[nombre]
            w.api_client.do("POST", "/api/2.0/workspace/import", body={
                "path": f"{carpeta}/{nombre}", "format": "SOURCE", "language": "PYTHON", "overwrite": True,
                "content": base64.b64encode(fuente.encode()).decode()})
            t["notebook_task"]["notebook_path"] = f"{carpeta}/{nombre}"
    borrar_job()
    return w.api_client.do("POST", "/api/2.2/jobs/create", body=spec)["job_id"]


def _esperar(run_id):
    """Espera a que termine una ejecución (o su reparación) y devuelve el estado de cada tarea."""
    w = _cliente()
    while True:
        run = w.api_client.do("GET", "/api/2.2/jobs/runs/get", query={"run_id": run_id})
        if run["status"]["state"] == "TERMINATED":
            break
        time.sleep(15)
    print("⏹️", run["status"].get("termination_details", {}).get("code"), "|", run.get("run_page_url"))
    ultimas = {}
    for t in sorted(run["tasks"], key=lambda t: t.get("start_time") or 0):
        ultimas[t["task_key"]] = t           # si se reparó, queda la ejecución más reciente de cada tarea
    return {k: _estado_tarea(t) for k, t in ultimas.items()}


ULTIMO_RUN_ID = None


def ejecutar_job(job_id, parametros=None):
    """En Databricks: lanza el job (run now), espera a que termine y devuelve el estado de cada tarea."""
    global ULTIMO_RUN_ID
    ULTIMO_RUN_ID = _cliente().api_client.do("POST", "/api/2.2/jobs/run-now", body={
        "job_id": job_id, "job_parameters": parametros or {}})["run_id"]
    print(f"▶️ Ejecución {ULTIMO_RUN_ID} lanzada; espera unos minutos...")
    return _esperar(ULTIMO_RUN_ID)


def reparar_job(parametros=None):
    """En Databricks: repara la última ejecución (vuelve a ejecutar las tareas fallidas y sus dependientes)."""
    cuerpo = {"run_id": ULTIMO_RUN_ID, "rerun_all_failed_tasks": True, "rerun_dependent_tasks": True}
    if parametros:
        cuerpo["job_parameters"] = parametros
    _cliente().api_client.do("POST", "/api/2.2/jobs/runs/repair", body=cuerpo)
    print(f"🔧 Reparando la ejecución {ULTIMO_RUN_ID}...")
    return _esperar(ULTIMO_RUN_ID)


def _estado_tarea(t):
    """Traduce el estado de una tarea de la API a EXITOSA / FALLIDA / OMITIDA (como ejecutar_local)."""
    r = t.get("state", {}).get("result_state") or t.get("status", {}).get("termination_details", {}).get("code")
    if r == "SUCCESS":
        return "EXITOSA"
    if r in ("UPSTREAM_FAILED", "UPSTREAM_CANCELED", "EXCLUDED", "SKIPPED") or \\
            t.get("status", {}).get("state") in ("SKIPPED", "BLOCKED"):
        return "OMITIDA"
    return "FALLIDA"


def borrar_job():
    """Borra los jobs del curso con este nombre (en Databricks)."""
    if EN_DATABRICKS:
        w = _cliente()
        for j in w.jobs.list(name=NOMBRE_JOB):
            w.jobs.delete(j.job_id)


PARAMETROS = {"catalogo": CATALOGO, "esquema": ESQUEMA, "prefijo": PREFIJO, "ruta_landing": RUTA_LANDING,
              "ruta_salidas": f"{RUTA_DATOS}/_salidas", "forzar_fallo": "no", "desde": "2025-01-01"}
print("✅ Preparación lista | job:", NOMBRE_JOB, "| tareas disponibles:", ", ".join(CODIGO_TAREAS))
'''

SPEC_B17 = '''
def nt(clave, notebook=None, *deps, **extra):
    """Tarea de notebook; deps puede incluir (tarea, outcome) para depender de una rama de un if/else."""
    dep = [{"task_key": d} if isinstance(d, str) else {"task_key": d[0], "outcome": d[1]} for d in deps]
    tarea = {"task_key": clave, "notebook_task": {"notebook_path": notebook or clave}, **extra}
    if dep:
        tarea["depends_on"] = dep
    return tarea


SPEC = {
    "name": NOMBRE_JOB,
    "max_concurrent_runs": 1,
    "parameters": [{"name": k, "default": v} for k, v in PARAMETROS.items()],
    "tasks": [
        nt("bronce_pedidos"),
        nt("clientes_plata"),
        nt("revisar_volumen", None, "bronce_pedidos"),
        {"task_key": "hay_datos", "depends_on": [{"task_key": "revisar_volumen"}],
         "condition_task": {"op": "GREATER_THAN", "left": "{{tasks.revisar_volumen.values.filas}}", "right": "0"}},
        nt("pedidos_plata", None, ("hay_datos", "true")),
        nt("sin_datos", "avisar_sin_datos", ("hay_datos", "false")),
        {"task_key": "oro_por_canal", "depends_on": [{"task_key": "pedidos_plata"}],
         "for_each_task": {"inputs": "{{tasks.revisar_volumen.values.canales}}", "concurrency": 3,
                           "task": nt("oro_por_canal_iteracion", "oro_canal",
                                      **{"notebook_task": {"notebook_path": "oro_canal",
                                                           "base_parameters": {"canal": "{{input}}"}}})}},
        nt("oro_ventas", None, "pedidos_plata", "clientes_plata"),
        nt("inestable", None, "oro_por_canal", max_retries=2, min_retry_interval_millis=10000),
        nt("validar", None, "oro_ventas", "inestable", timeout_seconds=600),
        nt("avisar_fallo", None, "validar", run_if="AT_LEAST_ONE_FAILED"),
    ],
}
for i, nivel in enumerate(orden_topologico(SPEC), 1):
    print(f"Nivel {i}: {nivel}")
'''

PREP_B18 = '''
# 🧰 Preparación del Bloque 18: un "laboratorio" de Git en una carpeta temporal
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

LAB = Path(tempfile.gettempdir()) / f"curso_de_{PREFIJO}_git"
shutil.rmtree(LAB, ignore_errors=True)
LAB.mkdir(parents=True)
_HOME = LAB / "_home"          # configuración de Git aislada (no toca la tuya)
_HOME.mkdir()
GIT_DISPONIBLE = shutil.which("git") is not None


def git(*args, carpeta=None, autor="Ana", check=True):
    """Ejecuta un comando git en `carpeta` (por defecto LAB) como el autor indicado. Devuelve la salida."""
    env = {**os.environ, "HOME": str(_HOME), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(_HOME / "gitconfig"),
           "GIT_AUTHOR_NAME": autor, "GIT_AUTHOR_EMAIL": f"{autor.lower()}@empresa.example",
           "GIT_COMMITTER_NAME": autor, "GIT_COMMITTER_EMAIL": f"{autor.lower()}@empresa.example",
           "GIT_TERMINAL_PROMPT": "0"}
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main",
                        "-c", "pull.rebase=false", "-c", "advice.detachedHead=false", *args],
                       cwd=str(carpeta or LAB), env=env, capture_output=True, text=True)
    salida = (r.stdout + r.stderr).strip()
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} falló:\\n{salida}")
    return salida


def escribir(ruta, texto):
    """Crea o reemplaza un archivo de texto (creando sus carpetas)."""
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    Path(ruta).write_text(texto, encoding="utf-8")


def leer(ruta):
    return Path(ruta).read_text(encoding="utf-8")


print("✅ Laboratorio de Git en", LAB, "| git:", git("--version") if GIT_DISPONIBLE else "NO disponible")
'''

PREP_B19 = '''
# 🧰 Preparación del Bloque 19: carpeta del bundle y un "mini validate" para ver la configuración resuelta
import copy
import glob
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

import yaml   # PyYAML viene instalado en Databricks; en local: pip install pyyaml

if EN_DATABRICKS:   # en tu carpeta de usuario, para poder abrirlo y desplegarlo desde la interfaz
    from databricks.sdk import WorkspaceClient
    USUARIO = WorkspaceClient().current_user.me().user_name
    CARPETA_BUNDLES = Path(f"/Workspace/Users/{USUARIO}/curso_de_bundles")
else:
    USUARIO = "ana@empresa.example"
    CARPETA_BUNDLES = Path(tempfile.gettempdir()) / "curso_de_bundles"


def escribir_bundle(carpeta, archivos):
    """Crea un proyecto de bundle: archivos = {ruta_relativa: contenido}. Borra la carpeta antes."""
    carpeta = Path(carpeta)
    shutil.rmtree(carpeta, ignore_errors=True)
    for ruta, texto in archivos.items():
        (carpeta / ruta).parent.mkdir(parents=True, exist_ok=True)
        (carpeta / ruta).write_text(texto.lstrip("\\n"), encoding="utf-8")
    return sorted(str(p.relative_to(carpeta)) for p in carpeta.rglob("*") if p.is_file())


def _fusionar(base, extra):
    """Fusión profunda de diccionarios (lo de extra gana), como hacen los targets."""
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _fusionar(base[k], v)
        else:
            base[k] = copy.deepcopy(v)
    return base


def validar_bundle(carpeta, target=None, variables=None, entorno=None, usuario=None):
    """Imitación didáctica de `databricks bundle validate`: devuelve la configuración resuelta para un target.
    Aplica include, targets, variables (con su precedencia), sustituciones ${...} y el modo development.
    usuario: quién despliega (por defecto, tú)."""
    usuario = usuario or USUARIO
    carpeta = Path(carpeta)
    conf = yaml.safe_load((carpeta / "databricks.yml").read_text())
    for patron in conf.get("include", []):
        for archivo in sorted(glob.glob(str(carpeta / patron))):
            parcial = yaml.safe_load(Path(archivo).read_text()) or {}
            rel = Path(archivo).parent.relative_to(carpeta)
            for tipo, recursos in parcial.get("resources", {}).items():   # rutas relativas al archivo
                for r in recursos.values():
                    for t in r.get("tasks", []):
                        if "notebook_task" in t:
                            t["notebook_task"]["notebook_path"] = os.path.normpath(
                                str(rel / t["notebook_task"]["notebook_path"]))
            _fusionar(conf, parcial)
    targets = conf.get("targets", {})
    target = target or next((k for k, v in targets.items() if v.get("default")), None)
    if target not in targets:
        raise ValueError(f"El target {target!r} no existe. Targets: {sorted(targets)}")
    t = targets[target]
    _fusionar(conf.setdefault("resources", {}), t.get("resources"))
    _fusionar(conf.setdefault("workspace", {}), t.get("workspace"))
    for clave in ("run_as", "permissions", "presets"):
        if clave in t:
            conf[clave] = copy.deepcopy(t[clave])
    # Variables: --var > BUNDLE_VAR_x > variable-overrides.json > variables del target > default
    archivo_sobrescritas = carpeta / ".databricks" / "bundle" / target / "variable-overrides.json"
    sobrescritas = json.loads(archivo_sobrescritas.read_text()) if archivo_sobrescritas.exists() else {}
    valores = {}
    for nombre, definicion in conf.get("variables", {}).items():
        valor = definicion.get("default") if isinstance(definicion, dict) else definicion
        valor = t.get("variables", {}).get(nombre, valor)
        valor = sobrescritas.get(nombre, valor)
        valor = (entorno or {}).get(f"BUNDLE_VAR_{nombre}", valor)
        valor = (variables or {}).get(nombre, valor)
        if valor is None:
            raise ValueError(f"La variable {nombre!r} no tiene valor (ni default ni en el target)")
        valores[nombre] = valor
    nombre_corto = usuario.split("@")[0].replace(".", "_")
    raiz = conf["workspace"].get("root_path", "/Workspace/Users/${workspace.current_user.userName}/.bundle/"
                                               "${bundle.name}/${bundle.target}")
    contexto = {"bundle.name": conf["bundle"]["name"], "bundle.target": target,
                "workspace.current_user.userName": usuario, "workspace.current_user.short_name": nombre_corto,
                **{f"var.{k}": v for k, v in valores.items()}}

    def sustituir(x):
        if isinstance(x, dict):
            return {k: sustituir(v) for k, v in x.items()}
        if isinstance(x, list):
            return [sustituir(v) for v in x]
        if isinstance(x, str):
            for _ in range(3):   # sustituciones anidadas
                x = re.sub(r"\\$\\{([^}]+)\\}", lambda m: str(contexto.get(m.group(1), m.group(0))), x)
        return x
    contexto["workspace.root_path"] = sustituir(raiz)
    conf = sustituir(conf)
    conf["workspace"]["root_path"] = contexto["workspace.root_path"]
    for r in conf["resources"].get("jobs", {}).values():
        for tarea in r.get("tasks", []):
            if "notebook_task" in tarea:
                ruta = tarea["notebook_task"]["notebook_path"]
                tarea["notebook_task"]["notebook_path"] = contexto["workspace.root_path"] + "/files/" + \\
                    re.sub(r"\\.(py|ipynb|sql)$", "", ruta)
    modo = t.get("mode")
    if modo == "development":    # lo que hace el modo development
        for tipo in ("jobs", "pipelines"):
            for r in conf["resources"].get(tipo, {}).values():
                r["name"] = f"[dev {nombre_corto}] {r.get('name', '')}"
                if tipo == "jobs":
                    r.setdefault("tags", {})["dev"] = nombre_corto
                if tipo == "pipelines":
                    r["development"] = True
                for clave in ("schedule", "trigger", "continuous"):
                    if clave in r:
                        r[clave]["pause_status"] = "PAUSED"
    conf["bundle"]["target"], conf["bundle"]["mode"] = target, modo
    conf.pop("targets", None)
    conf.pop("include", None)
    conf["variables"] = valores
    return conf


def cli_disponible():
    return shutil.which("databricks") is not None


print("✅ Preparación lista | bundles en:", CARPETA_BUNDLES, "| CLI de Databricks:",
      "sí" if cli_disponible() else "no (usa la interfaz o tu computador)")
'''

PREP_B20 = '''
# 🧰 Preparación del Bloque 20: historial de ejecuciones de jobs (como las tablas del sistema) y datos con sesgo
import random
import re
from datetime import datetime, timedelta
from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark.conf.set("spark.sql.session.timeZone", "UTC")   # las horas del historial están en UTC

JOBS = tabla(f"{PREFIJO}_jobs")                        # como system.lakeflow.jobs
RUNS = tabla(f"{PREFIJO}_job_run_timeline")            # como system.lakeflow.job_run_timeline
TAREAS = tabla(f"{PREFIJO}_job_task_run_timeline")     # como system.lakeflow.job_task_run_timeline (+ error_message)
VENTAS_SESGO = tabla(f"{PREFIJO}_ventas_sesgo")        # ventas con un cliente que concentra la mitad de las filas

ERRORES = {
    "oom": ["java.lang.OutOfMemoryError: Java heap space",
            "[DRIVER_OUT_OF_MEMORY] The driver ran out of memory while collecting results"],
    "libreria": ["ModuleNotFoundError: No module named 'openpyxl'"],
    "arranque": ["CLUSTER_ERROR: Cluster failed to start: CLOUD_PROVIDER_LAUNCH_FAILURE"],
    "permisos": ["[INSUFFICIENT_PERMISSIONS] User does not have SELECT on Table 'ventas.clientes'"],
    "esquema": ["[UNRESOLVED_COLUMN.WITH_SUGGESTION] A column with name `cliente_id` cannot be resolved"],
}


def _generar_historial():
    rnd = random.Random(20)
    jobs = [(101, "ventas_diario"), (102, "inventario_horario"), (103, "clientes_cdc"), (104, "reporte_semanal")]
    runs, tareas = [], []
    inicio_mes = datetime(2025, 3, 1)
    run_id = [5000]

    def fmt(t):
        return t.strftime("%Y-%m-%d %H:%M:%S")

    def ejecutar(job_id, inicio, disparador, plan):
        """plan: lista de (task_key, minutos, error o None, reintentos). Las tareas van en serie."""
        run_id[0] += 1
        rid = run_id[0]
        t = inicio
        estado_run, codigo = "SUCCEEDED", "SUCCESS"
        for task_key, minutos, error, reintentos in plan:
            if estado_run != "SUCCEEDED":
                break
            for intento in range(reintentos + 1):
                fin = t + timedelta(minutes=minutos, seconds=rnd.randint(0, 59))
                transitorio = error in ERRORES["oom"] + ERRORES["arranque"]   # un reintento puede arreglarlo
                falla = error is not None and (intento == 0 or not transitorio or rnd.random() < 0.5)
                if error == "TIMEOUT":
                    tareas.append((job_id, rid, task_key, intento + 1, fmt(t), fmt(fin), "TIMED_OUT",
                                   "Task timed out after 3600 seconds"))
                    estado_run, codigo = "TIMED_OUT", "RUN_EXECUTION_ERROR"
                    break
                if falla:
                    tareas.append((job_id, rid, task_key, intento + 1, fmt(t), fmt(fin), "FAILED", error))
                    t = fin + timedelta(seconds=30)
                    if intento == reintentos:
                        estado_run = "FAILED"
                        codigo = "CLUSTER_ERROR" if error.startswith("CLUSTER_ERROR") else "RUN_EXECUTION_ERROR"
                    continue
                tareas.append((job_id, rid, task_key, intento + 1, fmt(t), fmt(fin), "SUCCEEDED", None))
                t = fin
                break
        runs.append((job_id, rid, fmt(inicio), fmt(t), disparador, estado_run, codigo))

    for dia in range(31):
        d = inicio_mes + timedelta(days=dia)
        # 101 · ventas_diario: 06:00, tres tareas; desde el día 22 los datos crecen y plata tarda el triple
        lento = 3 if dia >= 21 else 1
        error_plata = rnd.choice(ERRORES["oom"]) if dia >= 21 and rnd.random() < 0.5 else None
        error_bronce = ERRORES["permisos"][0] if dia == 9 else None
        ejecutar(101, d + timedelta(hours=6), "CRON",
                 [("bronce", 5, error_bronce, 0), ("plata", 8 * lento, error_plata, 1), ("oro", 3, None, 0)])
        # 102 · inventario_horario: cada hora; el día 15 de 10:00 a 17:00 falla por una librería que se quitó
        for hora in range(24):
            ini = d + timedelta(hours=hora, minutes=5)
            error = ERRORES["libreria"][0] if dia == 14 and 10 <= hora <= 17 else None
            if dia == 3 and hora == 2:
                error = ERRORES["arranque"][0]
            ejecutar(102, ini, "CRON", [("carga", 2, error, 0)])
        # 103 · clientes_cdc: llega un archivo 3 veces al día; el día 26 cambió el esquema de origen
        for hora in (8, 13, 19):
            ini = d + timedelta(hours=hora, minutes=rnd.randint(0, 40))
            error = ERRORES["esquema"][0] if dia >= 25 and hora == 19 else None
            espera = "TIMEOUT" if dia == 11 and hora == 13 else None
            ejecutar(103, ini, "FILE_ARRIVAL", [("ingesta", 3, espera, 0), ("merge", 4, error, 2)])
        # 104 · reporte_semanal: los lunes; una ejecución manual extra
        if d.weekday() == 0:
            ejecutar(104, d + timedelta(hours=7), "CRON", [("reporte", 12, None, 0)])
    ejecutar(104, datetime(2025, 3, 19, 15, 30), "ONETIME", [("reporte", 11, None, 0)])
    return jobs, runs, tareas


_jobs, _runs, _tareas = _generar_historial()
spark.createDataFrame(_jobs, "job_id BIGINT, name STRING").write.mode("overwrite").saveAsTable(JOBS)
(spark.createDataFrame(_runs, "job_id BIGINT, run_id BIGINT, inicio STRING, fin STRING, trigger_type STRING, "
                              "result_state STRING, termination_code STRING")
 .select("job_id", "run_id", F.to_timestamp("inicio").alias("period_start_time"),
         F.to_timestamp("fin").alias("period_end_time"), "trigger_type", "result_state", "termination_code")
 .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(RUNS))
(spark.createDataFrame(_tareas, "job_id BIGINT, job_run_id BIGINT, task_key STRING, attempt_number INT, "
                                "inicio STRING, fin STRING, result_state STRING, error_message STRING")
 .select("job_id", "job_run_id", "task_key", "attempt_number", F.to_timestamp("inicio").alias("period_start_time"),
         F.to_timestamp("fin").alias("period_end_time"), "result_state", "error_message")
 .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(TAREAS))

# 400 000 ventas: el cliente 1 tiene la mitad de las filas (sesgo); el resto se reparte entre 1 000 clientes
(spark.range(400_000)
 .select(F.col("id").alias("id_venta"),
         F.when(F.col("id") % 2 == 0, F.lit(1)).otherwise(F.col("id") % 1000 + 2).alias("id_cliente"),
         ((F.col("id") * 7919) % 10000 / 100).alias("monto"))
 .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(VENTAS_SESGO))


def plan(df):
    """Devuelve como texto el plan físico de un DataFrame (lo que muestra df.explain())."""
    import contextlib
    import io
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        df.explain()
    return salida.getvalue()


for t in (JOBS, RUNS, TAREAS, VENTAS_SESGO):
    print(f"✅ {t}: {spark.table(t).count()} filas")
'''

PREP_B21 = '''
# 🧰 Preparación del Bloque 21: datos de ventas de un año y utilidades para medir archivos y "data skipping"
from pyspark.sql import functions as F

SIN_AUTO = ("TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'false', "
            "'delta.autoOptimize.autoCompact' = 'false')")   # así controlamos cuántos archivos se escriben


def ventas_df(n=120_000):
    """n ventas de 2025, deterministas: fecha, id_cliente (1..1000), canal y monto."""
    return (spark.range(n).select(
        F.col("id").alias("id_venta"),
        F.date_add(F.lit("2025-01-01").cast("date"), (F.col("id") % 365).cast("int")).alias("fecha"),
        ((F.col("id") * 7919) % 1000 + 1).alias("id_cliente"),
        F.element_at(F.array(F.lit("tienda"), F.lit("web"), F.lit("app")), (F.col("id") % 3 + 1).cast("int"))
         .alias("canal"),
        ((F.col("id") * 104729) % 100000 / 100).alias("monto")))


def crear_vacia(nombre, extra=""):
    """Crea (o reemplaza) una tabla Delta vacía con el esquema de ventas, sin optimizaciones automáticas."""
    spark.sql(f"DROP TABLE IF EXISTS {nombre}")
    spark.sql(f"""CREATE TABLE {nombre} (id_venta BIGINT, fecha DATE, id_cliente BIGINT, canal STRING,
                  monto DOUBLE) {extra} {SIN_AUTO}""")


def escribir_por_lotes(df, nombre, columna_lote):
    """Escribe un archivo por cada valor distinto de columna_lote (como cargas sucesivas)."""
    for (valor,) in df.select(columna_lote).distinct().orderBy(columna_lote).collect():
        df.filter(F.col(columna_lote) == valor).drop(*[c for c in df.columns if c.startswith("_")]) \\
          .coalesce(1).write.mode("append").saveAsTable(nombre)


def archivos(nombre):
    """Número de archivos de datos de la tabla (DESCRIBE DETAIL)."""
    return spark.sql(f"DESCRIBE DETAIL {nombre}").first()["numFiles"]


def candidatos(nombre, columna, desde, hasta=None):
    """Cuántos archivos tendría que leer un filtro `columna BETWEEN desde AND hasta`: Delta guarda el mínimo y el
    máximo de cada columna por archivo y salta los archivos cuyo rango no se cruza con el filtro."""
    hasta = desde if hasta is None else hasta
    rangos = (spark.table(nombre).groupBy(F.col("_metadata.file_name").alias("archivo"))
              .agg(F.min(columna).alias("minimo"), F.max(columna).alias("maximo")))
    return rangos.filter((F.col("minimo") <= F.lit(hasta)) & (F.col("maximo") >= F.lit(desde))).count()


print("✅ Preparación lista: ventas_df(), crear_vacia(), escribir_por_lotes(), archivos(), candidatos()")
'''

PREP_B22 = '''
# 🧰 Preparación del Bloque 22: un esquema propio para el bloque y utilidades para inspeccionar objetos
import os
import tempfile

ESQ = f"{ESQUEMA}_{PREFIJO}"                                     # esquema del bloque (se crea de cero)
ESQ_COMPLETO = f"{CATALOGO}.{ESQ}" if EN_DATABRICKS else ESQ     # en local no hay catálogos de Unity Catalog
EXTERNAS_DISPONIBLES = not EN_DATABRICKS   # Free Edition no permite ubicaciones externas; en local usamos carpetas
RUTA_EXTERNA = os.path.join(tempfile.gettempdir(), f"curso_de_externas_{PREFIJO}")


def n(objeto):
    """Nombre completo de un objeto del esquema del bloque."""
    return f"{ESQ_COMPLETO}.{objeto}"


def info(nombre, fila):
    """Valor de una fila de DESCRIBE TABLE EXTENDED (p. ej. 'Type', 'Location', 'Comment', 'Owner')."""
    for r in spark.sql(f"DESCRIBE TABLE EXTENDED {nombre}").collect():
        if r["col_name"] == fila:
            return r["data_type"]
    return None


def tipo(nombre):
    return info(nombre, "Type")


def existe(nombre):
    return spark.catalog.tableExists(nombre)


spark.sql(f"DROP SCHEMA IF EXISTS {ESQ_COMPLETO} CASCADE")
spark.sql(f"CREATE SCHEMA {ESQ_COMPLETO} COMMENT 'Esquema de práctica del bloque 22'")
import shutil
shutil.rmtree(RUTA_EXTERNA, ignore_errors=True)
spark.createDataFrame(
    [(1, "Ana", " bogotá "), (2, "Luis", "MEDELLÍN"), (3, "Marta", "cali"), (4, "Jorge", "Bogotá"),
     (5, "Sofía", "medellín ")], "id BIGINT, nombre STRING, ciudad STRING").createOrReplaceTempView("clientes_origen")
print(f"✅ Esquema {ESQ_COMPLETO} creado | vista temporal clientes_origen (5 filas) | "
      f"tablas externas: {'sí (carpeta local)' if EXTERNAS_DISPONIBLES else 'no en Free Edition'}")
'''

PREP_B23 = r'''
# 🧰 Preparación del Bloque 23: un simulador del modelo de permisos de Unity Catalog
# (para practicar con varios usuarios y grupos, que en Free Edition no tienes). Acepta SQL real de GRANT/REVOKE.
import re

PRIVILEGIOS_POR_TIPO = {
    "CATALOG": {"USE CATALOG", "USE SCHEMA", "BROWSE", "CREATE SCHEMA", "CREATE TABLE", "CREATE VOLUME",
                "CREATE FUNCTION", "SELECT", "MODIFY", "READ VOLUME", "WRITE VOLUME", "EXECUTE", "APPLY TAG",
                "MANAGE", "ALL PRIVILEGES"},
    "SCHEMA": {"USE SCHEMA", "CREATE TABLE", "CREATE VOLUME", "CREATE FUNCTION", "SELECT", "MODIFY",
               "READ VOLUME", "WRITE VOLUME", "EXECUTE", "APPLY TAG", "MANAGE", "ALL PRIVILEGES"},
    "TABLE": {"SELECT", "MODIFY", "APPLY TAG", "MANAGE", "ALL PRIVILEGES"},
    "VIEW": {"SELECT", "APPLY TAG", "MANAGE", "ALL PRIVILEGES"},
    "VOLUME": {"READ VOLUME", "WRITE VOLUME", "APPLY TAG", "MANAGE", "ALL PRIVILEGES"},
    "FUNCTION": {"EXECUTE", "APPLY TAG", "MANAGE", "ALL PRIVILEGES"},
}


class SimuladorUC:
    """Modelo simplificado de permisos de Unity Catalog:
    * herencia: lo concedido en un catálogo o esquema vale para todo lo que contiene (actual y futuro);
    * para tocar un objeto hacen falta USE CATALOG y USE SCHEMA en sus padres, además del privilegio;
    * el dueño tiene todos los privilegios sobre su objeto y puede gestionar sus permisos;
    * ALL PRIVILEGES incluye todo menos MANAGE; MANAGE permite gestionar permisos, dueño, renombrar y borrar;
    * DENY solo existe en el catálogo heredado hive_metastore (permisos antiguos de tablas) y gana a GRANT."""

    def __init__(self):
        self.objetos = {}       # nombre → {"tipo": ..., "dueno": ...}
        self.grupos = {"account users": set()}
        self.permisos = set()   # (principal, privilegio, objeto)
        self.denegados = set()  # (principal, privilegio, objeto) solo hive_metastore

    # --- Estructura -------------------------------------------------------------------------------------------
    def crear(self, tipo, nombre, dueno):
        tipo, nombre = tipo.upper(), nombre.lower()
        partes = nombre.split(".")
        esperado = {"CATALOG": 1, "SCHEMA": 2}.get(tipo, 3)
        if len(partes) != esperado:
            raise ValueError(f"{tipo} necesita un nombre de {esperado} partes: {nombre}")
        if len(partes) > 1 and ".".join(partes[:-1]) not in self.objetos:
            raise ValueError(f"No existe el padre de {nombre}")
        self.objetos[nombre] = {"tipo": tipo, "dueno": dueno}
        self._usuario(dueno)
        return self

    def grupo(self, nombre, miembros):
        self.grupos.setdefault(nombre, set()).update(miembros)
        for m in miembros:
            self._usuario(m)
        return self

    def _usuario(self, p):
        if p not in self.grupos and "@" in p:
            self.grupos["account users"].add(p)

    def identidades(self, principal):
        """El principal y todos los grupos a los que pertenece (también grupos dentro de grupos)."""
        res, cambio = {principal}, True
        while cambio:
            cambio = False
            for g, miembros in self.grupos.items():
                if g not in res and res & miembros:
                    res.add(g)
                    cambio = True
        return res

    @staticmethod
    def ancestros(nombre):
        partes = nombre.split(".")
        return [".".join(partes[:i]) for i in range(len(partes), 0, -1)]   # el objeto, su esquema, su catálogo

    # --- SQL ----------------------------------------------------------------------------------------------------
    def sql(self, sentencia):
        s = " ".join(sentencia.strip().rstrip(";").split())
        m = re.match(r"(?i)^(GRANT|REVOKE|DENY)\s+(.+?)\s+ON\s+(CATALOG|SCHEMA|TABLE|VIEW|VOLUME|FUNCTION)\s+"
                     r"(\S+)\s+(TO|FROM)\s+(.+)$", s)
        if m:
            accion, privs, tipo, objeto, _, quienes = m.groups()
            objeto = objeto.strip("`").lower()
            tipo = tipo.upper()
            if objeto not in self.objetos:
                raise ValueError(f"[TABLE_OR_VIEW_NOT_FOUND] No existe {objeto}")
            privs = [p.strip().upper() for p in privs.split(",")]
            invalidos = [p for p in privs if p not in PRIVILEGIOS_POR_TIPO[self.objetos[objeto]["tipo"]]]
            if invalidos:
                raise ValueError(f"[INVALID_PRIVILEGE] {invalidos} no se aplica a {self.objetos[objeto]['tipo']}")
            principales = [p.strip().strip("`") for p in quienes.split(",")]
            if accion.upper() == "DENY" and not objeto.startswith("hive_metastore"):
                raise ValueError("[DENY_NOT_SUPPORTED] DENY no existe en Unity Catalog (solo en hive_metastore)")
            for p in principales:
                for pr in privs:
                    t = (p, pr, objeto)
                    if accion.upper() == "GRANT":
                        self.permisos.add(t)
                    elif accion.upper() == "DENY":
                        self.denegados.add(t)
                    else:                       # REVOKE quita el GRANT y también el DENY
                        self.permisos.discard(t)
                        self.denegados.discard(t)
            return f"OK: {accion.upper()} {', '.join(privs)} ON {tipo} {objeto}"
        m = re.match(r"(?i)^ALTER\s+(CATALOG|SCHEMA|TABLE|VIEW|VOLUME|FUNCTION)\s+(\S+)\s+OWNER\s+TO\s+(.+)$", s)
        if m:
            objeto = m.group(2).strip("`").lower()
            self.objetos[objeto]["dueno"] = m.group(3).strip().strip("`")
            return f"OK: nuevo dueño de {objeto}"
        raise ValueError(f"Sentencia no reconocida por el simulador: {sentencia}")

    # --- Comprobaciones -----------------------------------------------------------------------------------------
    def _tiene(self, ids, privilegio, nombre, heredado=True):
        """¿Alguna identidad tiene el privilegio en el objeto (o, si heredado, en un ancestro)?"""
        lugares = self.ancestros(nombre) if heredado else [nombre]
        for o in lugares:
            if self.objetos[o]["dueno"] in ids and o == nombre and privilegio != "MANAGE":
                return f"dueño de {o}"
            for i in ids:
                if (i, privilegio, o) in self.permisos:
                    return f"{privilegio} en {o} (a {i})"
                if privilegio != "MANAGE" and (i, "ALL PRIVILEGES", o) in self.permisos:
                    return f"ALL PRIVILEGES en {o} (a {i})"
        return None

    def _denegado(self, ids, privilegio, nombre):
        for o in self.ancestros(nombre):
            for i in ids:
                if (i, privilegio, o) in self.denegados or (i, "ALL PRIVILEGES", o) in self.denegados:
                    return f"DENY {privilegio} en {o} (a {i})"
        return None

    def puede(self, principal, accion, objeto):
        """accion: SELECT, MODIFY, READ VOLUME, WRITE VOLUME, EXECUTE, CREATE TABLE/VOLUME/FUNCTION (sobre un
        esquema), CREATE SCHEMA (sobre un catálogo), MANAGE (gestionar permisos) o BROWSE (ver metadatos).
        Devuelve (True/False, motivo)."""
        objeto, accion = objeto.lower(), accion.upper()
        if objeto not in self.objetos:
            return False, f"no existe {objeto}"
        ids = self.identidades(principal)
        partes = objeto.split(".")
        catalogo, esquema = partes[0], ".".join(partes[:2]) if len(partes) > 1 else None
        if accion == "MANAGE":
            for o in self.ancestros(objeto):
                if self.objetos[o]["dueno"] in ids:
                    return True, f"dueño de {o}"
            r = self._tiene(ids, "MANAGE", objeto)
            return (True, r) if r else (False, "no es dueño ni tiene MANAGE")
        if accion == "BROWSE":
            r = self._tiene(ids, "BROWSE", catalogo)
            if r:
                return True, r
        d = self._denegado(ids, accion, objeto)
        if d:
            return False, d
        if self.objetos[catalogo]["dueno"] not in ids and not self._tiene(ids, "USE CATALOG", catalogo):
            return False, f"falta USE CATALOG en {catalogo}"
        if esquema and objeto != catalogo and self.objetos[esquema]["dueno"] not in ids \
                and not self._tiene(ids, "USE SCHEMA", esquema):
            return False, f"falta USE SCHEMA en {esquema}"
        if accion == "BROWSE":   # con USE CATALOG/SCHEMA y cualquier privilegio sobre el objeto se ven sus metadatos
            privs = PRIVILEGIOS_POR_TIPO[self.objetos[objeto]["tipo"]] - {"MANAGE"}
            r = next((x for x in (self._tiene(ids, p, objeto) for p in privs) if x), None)
            return (True, r) if r else (False, "sin BROWSE ni privilegios sobre el objeto")
        r = self._tiene(ids, accion, objeto)
        return (True, r) if r else (False, f"falta {accion} en {objeto} (ni heredado)")

    def show_grants(self, objeto):
        """Como SHOW GRANTS ON <objeto>: permisos del objeto y los heredados de sus padres."""
        objeto = objeto.lower()
        filas = [(p, pr, self.objetos[o]["tipo"], o) for o in self.ancestros(objeto)
                 for (p, pr, oo) in sorted(self.permisos) if oo == o]
        return filas

    def explicar(self, principal, accion, objeto):
        ok, motivo = self.puede(principal, accion, objeto)
        print(f"{'✅' if ok else '❌'} {principal} · {accion} · {objeto} → {motivo}")
        return ok


def escenario_ventas():
    """Escenario de ejemplo: catálogo ventas con bronce/plata/oro, un volumen, una función y una vista."""
    uc = SimuladorUC()
    uc.crear("CATALOG", "ventas", "admin_datos")
    for e in ("bronce", "plata", "oro"):
        uc.crear("SCHEMA", f"ventas.{e}", "admin_datos")
    uc.crear("TABLE", "ventas.bronce.pedidos_raw", "ingenieria")
    uc.crear("TABLE", "ventas.plata.pedidos", "ingenieria")
    uc.crear("TABLE", "ventas.plata.clientes", "ingenieria")
    uc.crear("VIEW", "ventas.oro.ventas_diarias", "ingenieria")
    uc.crear("VOLUME", "ventas.bronce.llegadas", "ingenieria")
    uc.crear("FUNCTION", "ventas.plata.normalizar_ciudad", "ingenieria")
    uc.crear("CATALOG", "hive_metastore", "admin_workspace")        # catálogo heredado (permisos antiguos)
    uc.crear("SCHEMA", "hive_metastore.default", "admin_workspace")
    uc.crear("TABLE", "hive_metastore.default.ventas_antiguas", "admin_workspace")
    uc.grupo("ingenieria", ["ana@empresa.example", "luis@empresa.example"])
    uc.grupo("analistas", ["marta@empresa.example", "jorge@empresa.example"])
    uc.grupo("finanzas", ["sofia@empresa.example"])
    uc.grupo("analistas_senior", ["jorge@empresa.example"])
    uc.grupos["analistas"].add("analistas_senior")   # grupo dentro de grupo
    return uc


print("✅ Simulador listo: SimuladorUC(), escenario_ventas(); métodos sql(), puede(), explicar(), show_grants()")
'''

PREP_B24 = r'''
# 🧰 Preparación del Bloque 24: datos con información personal y un simulador de filtros de filas, máscaras y ABAC
import re
from pyspark.sql import functions as F

CLIENTES = tabla(f"{PREFIJO}_clientes")
VENTAS = tabla(f"{PREFIJO}_ventas")
LINAJE = tabla(f"{PREFIJO}_table_lineage")      # como system.access.table_lineage (simplificada)
AUDITORIA = tabla(f"{PREFIJO}_audit")           # como system.access.audit (simplificada)

spark.createDataFrame([
    (1, "Ana Pérez", "ana.perez@correo.example", "3001112233", "CO", "oro"),
    (2, "Luis Gómez", "luis.gomez@correo.example", "3002223344", "CO", "plata"),
    (3, "Marta Ruiz", "marta.ruiz@correo.example", "5512345678", "MX", "oro"),
    (4, "Jorge Díaz", "jorge.diaz@correo.example", "5598765432", "MX", "bronce"),
    (5, "Sofía León", "sofia.leon@correo.example", "987654321", "PE", "plata"),
    (6, "Pablo Soto", "pablo.soto@correo.example", "912345678", "PE", "oro"),
    (7, "Lucía Vega", "lucia.vega@correo.example", "3105556677", "CO", "bronce"),
], "id BIGINT, nombre STRING, email STRING, telefono STRING, pais STRING, segmento STRING") \
    .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(CLIENTES)
spark.createDataFrame([(i, (i % 7) + 1, ["CO", "MX", "PE"][i % 3], float(100 + (i * 37) % 900))
                       for i in range(1, 31)], "id BIGINT, id_cliente BIGINT, pais STRING, monto DOUBLE") \
    .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(VENTAS)

# Linaje y auditoría simulados (en Databricks: system.access.table_lineage y system.access.audit)
spark.createDataFrame([
    ("ventas.bronce.pedidos_raw", "ventas.plata.pedidos", "JOB"),
    ("ventas.bronce.clientes_raw", "ventas.plata.clientes", "JOB"),
    ("ventas.plata.pedidos", "ventas.oro.ventas_diarias", "PIPELINE"),
    ("ventas.plata.clientes", "ventas.oro.ventas_diarias", "PIPELINE"),
    ("ventas.plata.productos", "ventas.oro.margen", "NOTEBOOK"),
    ("ventas.plata.pedidos", "ventas.oro.margen", "NOTEBOOK"),
    ("ventas.oro.ventas_diarias", "ventas.oro.resumen_ejecutivo", "DASHBOARD"),
    ("ventas.oro.margen", "ventas.oro.resumen_ejecutivo", "DASHBOARD"),
    ("ventas.oro.resumen_ejecutivo", None, "DASHBOARD"),
], "source_table_full_name STRING, target_table_full_name STRING, entity_type STRING") \
    .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(LINAJE)
_eventos = []
for i in range(60):
    usuario = ["marta", "jorge", "ana", "sofia", "pablo"][i % 5] + "@empresa.example"
    tabla_ = ["ventas.plata.clientes", "ventas.oro.ventas_diarias", "ventas.plata.pedidos"][i % 3]
    accion = ["getTable", "commandSubmit", "getTable", "updatePermissions"][i % 4]
    codigo = 403 if (usuario.startswith("pablo") and tabla_.endswith("clientes")) or i % 17 == 0 else 200
    _eventos.append((f"2025-04-{1 + i % 28:02d} {8 + i % 10:02d}:00:00", usuario, "unityCatalog", accion,
                     tabla_, codigo))
(spark.createDataFrame(_eventos, "t STRING, email STRING, service_name STRING, action_name STRING, "
                                 "full_name_arg STRING, status_code INT")
 .select(F.to_timestamp("t").alias("event_time"), F.struct(F.col("email")).alias("user_identity"),
         "service_name", "action_name", F.create_map(F.lit("full_name_arg"), F.col("full_name_arg"))
         .alias("request_params"), F.struct(F.col("status_code")).alias("response"))
 .write.mode("overwrite").option("overwriteSchema", True).saveAsTable(AUDITORIA))


class SeguridadFina:
    """Simulador de seguridad fina de Unity Catalog. Acepta SQL real de:
    CREATE FUNCTION, ALTER TABLE ... SET/DROP ROW FILTER, ALTER COLUMN ... SET/DROP MASK, SET TAGS,
    CREATE/DROP POLICY (ABAC). consultar(tabla, usuario) devuelve lo que vería ese usuario.
    Dentro de las funciones, is_account_group_member('g') e is_member('g') se evalúan según los grupos del
    simulador y current_user() devuelve el usuario que consulta."""

    def __init__(self, tablas, grupos):
        self.tablas = dict(tablas)          # nombre lógico (esquema.tabla) → tabla real
        self.grupos = grupos                # usuario → conjunto de grupos
        self.funciones, self.filtros, self.mascaras = {}, {}, {}
        self.tags_tabla, self.tags_col, self.politicas = {}, {}, {}

    # --- SQL ----------------------------------------------------------------------------------------------------
    def sql(self, sentencia):
        s = " ".join(sentencia.strip().rstrip(";").split())
        m = re.match(r"(?i)^CREATE (?:OR REPLACE )?FUNCTION (\S+?)\s*\((.*?)\) RETURNS \S+ RETURN (.+)$", s)
        if m:
            params = [p.split()[0] for p in m.group(2).split(",") if p.strip()]
            self.funciones[m.group(1).lower()] = (params, m.group(3))
            return f"OK: función {m.group(1)}"
        m = re.match(r"(?i)^ALTER TABLE (\S+) SET ROW FILTER (\S+) ON \((.*?)\)$", s)
        if m:
            self._tabla(m.group(1))
            self.filtros[m.group(1).lower()] = (m.group(2).lower(), self._lista(m.group(3)))
            return "OK: filtro de filas"
        m = re.match(r"(?i)^ALTER TABLE (\S+) DROP ROW FILTER$", s)
        if m:
            self.filtros.pop(m.group(1).lower(), None)
            return "OK: filtro quitado"
        m = re.match(r"(?i)^ALTER TABLE (\S+) ALTER COLUMN (\S+) SET MASK (\S+)(?: USING COLUMNS \((.*?)\))?$", s)
        if m:
            self._tabla(m.group(1))
            self.mascaras[(m.group(1).lower(), m.group(2).lower())] = (m.group(3).lower(), self._lista(m.group(4)))
            return "OK: máscara"
        m = re.match(r"(?i)^ALTER TABLE (\S+) ALTER COLUMN (\S+) DROP MASK$", s)
        if m:
            self.mascaras.pop((m.group(1).lower(), m.group(2).lower()), None)
            return "OK: máscara quitada"
        m = re.match(r"(?i)^ALTER TABLE (\S+) (?:ALTER COLUMN (\S+) )?SET TAGS \((.*)\)$", s)
        if m:
            t = m.group(1).lower()
            self._tabla(t)
            tags = dict(re.findall(r"'([^']+)'\s*=\s*'([^']*)'", m.group(3)))
            destino = self.tags_col.setdefault((t, m.group(2).lower()), {}) if m.group(2) \
                else self.tags_tabla.setdefault(t, {})
            destino.update(tags)
            return "OK: etiquetas"
        m = re.match(r"(?i)^CREATE (?:OR REPLACE )?POLICY (\S+) ON (CATALOG|SCHEMA|TABLE) (\S+)"
                     r"(?: COMMENT '[^']*')? (ROW FILTER|COLUMN MASK) (\S+) TO (.+?)(?: EXCEPT (.+?))? FOR TABLES"
                     r"(?: WHEN (.+?))?(?: MATCH COLUMNS (.+?))?(?: ON COLUMN (\S+))?(?: USING COLUMNS \((.*?)\))?$", s)
        if m:
            nombre, tipo_obj, obj, clase, fn, to, exc, when, match, on_col, using = m.groups()
            coincidencias = []
            for parte in re.split(r",\s*(?=has_tag)", match or ""):
                if parte.strip():
                    cond, alias = re.match(r"(.+?) AS (\S+)$", parte.strip()).groups()
                    coincidencias.append((cond, alias.lower()))
            self.politicas[nombre.lower()] = dict(
                clase=clase.upper(), alcance=obj.lower(), funcion=fn.lower(), to=self._lista(to),
                excepto=self._lista(exc), when=when, match=coincidencias, on_column=(on_col or "").lower(),
                using=self._lista(using))
            return f"OK: política {nombre}"
        m = re.match(r"(?i)^DROP POLICY (\S+)(?: ON .*)?$", s)
        if m:
            self.politicas.pop(m.group(1).lower(), None)
            return "OK: política borrada"
        raise ValueError(f"Sentencia no reconocida por el simulador: {sentencia}")

    @staticmethod
    def _lista(texto):
        return [x.strip().strip("`") for x in (texto or "").split(",") if x.strip()]

    def _tabla(self, t):
        if t.lower() not in self.tablas:
            raise ValueError(f"[TABLE_OR_VIEW_NOT_FOUND] {t}")

    # --- Evaluación ---------------------------------------------------------------------------------------------
    def _identidades(self, usuario):
        return {usuario, "account users"} | set(self.grupos.get(usuario, set()))

    def _cond_tags(self, cond, tags):
        if not cond:
            return True
        expr = re.sub(r"has_tag_value\('([^']+)',\s*'([^']*)'\)",
                      lambda m: str(tags.get(m.group(1)) == m.group(2)), cond)
        expr = re.sub(r"has_tag\('([^']+)'\)", lambda m: str(m.group(1) in tags), expr)
        expr = re.sub(r"(?i)\bAND\b", "and", re.sub(r"(?i)\bOR\b", "or", re.sub(r"(?i)\bNOT\b", "not", expr)))
        return bool(eval(expr, {"__builtins__": {}}))

    def _llamada(self, fn, args, usuario):
        """Expresión SQL de la función con sus parámetros sustituidos por los argumentos."""
        if fn not in self.funciones:
            raise ValueError(f"[ROUTINE_NOT_FOUND] {fn}")
        params, cuerpo = self.funciones[fn]
        ids = self._identidades(usuario)
        cuerpo = re.sub(r"(?i)(is_account_group_member|is_member)\('([^']+)'\)",
                        lambda m: "TRUE" if m.group(2) in ids else "FALSE", cuerpo)
        cuerpo = re.sub(r"(?i)current_user\(\)", f"'{usuario}'", cuerpo)
        for p, a in zip(params, args):
            cuerpo = re.sub(rf"(?<!['\w]){re.escape(p)}(?![\w'])", a, cuerpo)
        return f"({cuerpo})"

    def _aplica(self, pol, tabla, usuario):
        ids = self._identidades(usuario)
        dentro = tabla == pol["alcance"] or tabla.startswith(pol["alcance"] + ".")
        return dentro and bool(ids & set(pol["to"])) and not (ids & set(pol["excepto"])) \
            and self._cond_tags(pol["when"], self.tags_tabla.get(tabla, {}))

    def _columnas_que_cumplen(self, tabla, cond, columnas):
        return [c for c in columnas if self._cond_tags(cond, self.tags_col.get((tabla, c), {}))]

    def consultar(self, tabla, usuario):
        tabla = tabla.lower()
        self._tabla(tabla)
        df = spark.table(self.tablas[tabla])
        columnas = [c.lower() for c in df.columns]
        filtros = []
        if tabla in self.filtros:
            fn, cols = self.filtros[tabla]
            filtros.append(self._llamada(fn, [f"`{c}`" for c in cols], usuario))
        exprs = {c: f"`{c}`" for c in columnas}
        for (t, c), (fn, extra) in self.mascaras.items():
            if t == tabla:
                exprs[c] = self._llamada(fn, [f"`{c}`"] + [x if not x.isidentifier() else f"`{x}`" for x in extra],
                                         usuario)
        for pol in self.politicas.values():
            if not self._aplica(pol, tabla, usuario):
                continue
            alias_cols = {a: self._columnas_que_cumplen(tabla, cond, columnas) for cond, a in pol["match"]}
            if any(not v for v in alias_cols.values()):
                continue                       # la tabla no tiene columnas con esas etiquetas
            def arg(x, col=None):
                if x.lower() in alias_cols:
                    return f"`{col or alias_cols[x.lower()][0]}`"
                return x
            if pol["clase"] == "ROW FILTER":
                filtros.append(self._llamada(pol["funcion"], [arg(x) for x in pol["using"]], usuario))
            else:
                for c in alias_cols.get(pol["on_column"], []):
                    exprs[c] = self._llamada(pol["funcion"], [f"`{c}`"] + [arg(x) for x in pol["using"]], usuario)
        res = df.selectExpr(*[f"{e} AS `{c}`" for c, e in exprs.items()]) if not filtros else \
            df.filter(" AND ".join(filtros)).selectExpr(*[f"{e} AS `{c}`" for c, e in exprs.items()])
        return res


GRUPOS = {
    "admin@empresa.example": {"admins"},
    "marta@empresa.example": {"analistas", "analistas_co"},
    "jorge@empresa.example": {"analistas", "analistas_mx"},
    "luis@empresa.example": {"soporte"},
    "sofia@empresa.example": {"finanzas"},
}
print(f"✅ Tablas: {CLIENTES} (7), {VENTAS} (30), {LINAJE}, {AUDITORIA} | simulador: SeguridadFina | "
      f"usuarios: {sorted(GRUPOS)}")
'''
