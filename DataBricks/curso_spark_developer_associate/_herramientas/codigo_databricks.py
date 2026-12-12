"""Celdas comunes del Bloque 20: Delta Lake en local (si está instalado), nombres de tabla y parámetros."""

CODIGO_DELTA_LOCAL = '''
# 🔺 Solo en local: arranca Spark con Delta Lake ANTES de la configuración del curso
# (en Databricks esta celda no hace nada). Requiere: pip install delta-spark==4.0.0
import os, tempfile
from pathlib import Path

if "DATABRICKS_RUNTIME_VERSION" not in os.environ:
    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession
        constructor = (SparkSession.builder.appName("curso-spark-local").master("local[*]")
                       .config("spark.sql.shuffle.partitions", "8")
                       .config("spark.sql.warehouse.dir", str(Path(tempfile.gettempdir()) / "curso_spark_warehouse"))
                       .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
                       .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"))
        spark = configure_spark_with_delta_pip(constructor).getOrCreate()
        print("🔺 Spark local con Delta Lake")
    except ImportError:
        print("⚠️ delta-spark no está instalado: las celdas de Delta Lake se saltarán.")
'''

CODIGO_B20 = '''
# 🧰 Preparación del Bloque 20: nombres de tabla y parámetros
from pyspark.sql import functions as F

if EN_DATABRICKS:
    DELTA = True
else:
    DELTA = "DeltaSparkSessionExtension" in spark.conf.get("spark.sql.extensions", "")


def tabla(nombre):
    """Nombre completo de una tabla: catalogo.esquema.tabla en Databricks; solo el nombre en local."""
    return f"{CATALOGO}.{ESQUEMA}.{nombre}" if EN_DATABRICKS else nombre


def obtener_parametro(nombre, defecto):
    """Lee un widget (o parámetro de Job) si existe; si no, devuelve el valor por defecto."""
    try:
        return dbutils.widgets.get(nombre)  # noqa: F821
    except Exception:
        return defecto


ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
print("✅ Listo | Delta disponible:", DELTA, "| ejemplo de nombre:", tabla("b20_ventas"))
'''
