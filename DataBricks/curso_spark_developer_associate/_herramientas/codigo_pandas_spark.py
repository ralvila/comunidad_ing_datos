"""Celda común del Bloque 19: importa la API de pandas en Spark y prepara los datos."""

CODIGO_PS = '''
# 🐼 Pandas API on Spark: importación y ajustes
import os
os.environ.setdefault("PYARROW_IGNORE_TIMEZONE", "1")      # evita un aviso de pyarrow

try:
    import pyspark.pandas as ps
except ImportError as error:
    raise ImportError("pyspark.pandas no se pudo importar. En local, Spark 4.0 necesita pandas 2.x: "
                      "pip install 'pandas>=2.2,<3'. En Databricks ya viene listo.") from error

# Spark 4 activa el modo ANSI por defecto y pandas API on Spark aún no lo admite del todo:
# lo desactivamos en esta sesión (y lo restauramos al final del notebook).
ANSI_ORIGINAL = spark.conf.get("spark.sql.ansi.enabled", "true")
try:
    spark.conf.set("spark.sql.ansi.enabled", "false")
except Exception:
    ps.set_option("compute.fail_on_ansi_mode", False)     # plan B si el entorno no deja cambiar ANSI
print("ANSI:", ANSI_ORIGINAL, "→", spark.conf.get("spark.sql.ansi.enabled", "?"))

# Operar Series o DataFrames de orígenes distintos (sección 7). El valor por defecto depende
# de la versión del cliente: True en Spark 4, False en Spark 3.5 (por ejemplo, Databricks serverless).
ps.set_option("compute.ops_on_diff_frames", True)

from pyspark.sql import functions as F
import warnings
from pyspark.pandas.utils import PandasAPIOnSparkAdviceWarning
warnings.filterwarnings("ignore", category=PandasAPIOnSparkAdviceWarning)   # consejos de rendimiento (ver sección 4)
warnings.filterwarnings("ignore", category=FutureWarning)                    # avisos internos de pandas

ventas_ps = ps.read_parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes_ps = ps.read_csv(f"{RUTA_DATOS}/csv/clientes.csv")
print("✅ Listo: ps, ventas_ps", ventas_ps.shape, "y clientes_ps", clientes_ps.shape)
'''

CODIGO_PS_FIN = '''
try:
    spark.conf.set("spark.sql.ansi.enabled", ANSI_ORIGINAL)
except Exception:
    pass
print("ANSI restaurado:", spark.conf.get("spark.sql.ansi.enabled", "?"))
'''
