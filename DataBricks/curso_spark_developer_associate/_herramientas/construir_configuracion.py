"""Construye 00_inicio/00_configuracion.ipynb (el notebook que todos los bloques ejecutan con %run)."""
from pathlib import Path

from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]

nb = Notebook()
nb.md("""
# 00 · Configuración del curso

Este notebook **prepara el entorno** para todos los bloques del curso. No tienes que modificarlo:
cada notebook de teoría lo ejecuta automáticamente con la instrucción mágica:

```
%run ../00_inicio/00_configuracion
```

¿Qué hace?

1. Detecta si estás en **Databricks** (Free Edition, Azure, AWS, GCP) o en tu **computador local**.
2. Copia la carpeta `datos/` del repositorio a un lugar donde Spark pueda leerla:
   * Con **Unity Catalog** (Free Edition y la mayoría de workspaces nuevos): un *Volume* en
     `/Volumes/<catalogo>/curso_spark/datos`.
   * Sin Unity Catalog (workspaces antiguos): `dbfs:/FileStore/curso_spark/datos`.
   * En local: usa la carpeta `datos/` directamente.
3. Deja disponible la variable **`RUTA_DATOS`**, que usaremos en todos los notebooks, por ejemplo:
   `spark.read.csv(f"{RUTA_DATOS}/csv/ventas.csv", header=True)`.

> 💡 Si tu catálogo no se llama `workspace`, cambia la variable `CATALOGO` en la celda de abajo.
""")
nb.code('''
# ---------------------------------------------------------------
# Parámetros (puedes cambiarlos si tu workspace lo requiere)
# ---------------------------------------------------------------
CATALOGO = "workspace"      # Catálogo por defecto en Databricks Free Edition
ESQUEMA = "curso_spark"
VOLUMEN = "datos"

import os
import shutil
from pathlib import Path

EN_DATABRICKS = "DATABRICKS_RUNTIME_VERSION" in os.environ


def _ruta_notebook_actual():
    """Ruta (en el Workspace) del notebook que se está ejecutando."""
    ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()  # noqa: F821
    ruta = ctx.notebookPath().get()
    return ruta if ruta.startswith("/Workspace") else "/Workspace" + ruta


def _buscar_raiz_curso(desde):
    """Sube por las carpetas hasta encontrar la que contiene datos/ y 00_inicio/."""
    p = Path(desde)
    for carpeta in [p] + list(p.parents):
        if (carpeta / "datos").is_dir() and (carpeta / "00_inicio").is_dir():
            return carpeta
    raise FileNotFoundError(
        "No encontré la carpeta del curso. ¿Clonaste el repositorio completo en un Git folder?")


if EN_DATABRICKS:
    RAIZ_CURSO = _buscar_raiz_curso(_ruta_notebook_actual())
    origen = RAIZ_CURSO / "datos"
    try:
        spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOGO}.{ESQUEMA}")
        spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.{VOLUMEN}")
        RUTA_DATOS = f"/Volumes/{CATALOGO}/{ESQUEMA}/{VOLUMEN}"
        if not Path(RUTA_DATOS, "csv", "ventas.csv").exists():
            shutil.copytree(origen, RUTA_DATOS, dirs_exist_ok=True)
            print("📦 Datos copiados al Volume por primera vez.")
    except Exception as error:  # Workspace sin Unity Catalog
        print(f"Unity Catalog no disponible ({type(error).__name__}). Uso DBFS.")
        RUTA_DATOS = "dbfs:/FileStore/curso_spark/datos"
        dbutils.fs.cp(f"file:{origen}", RUTA_DATOS, recurse=True)  # noqa: F821
else:
    # Ejecución local (por ejemplo, con `pip install pyspark`)
    from pyspark.sql import SparkSession

    spark = (SparkSession.builder
             .appName("curso-spark-local")
             .master("local[*]")
             .config("spark.sql.shuffle.partitions", "8")
             .getOrCreate())
    RAIZ_CURSO = _buscar_raiz_curso(Path.cwd())
    RUTA_DATOS = str(RAIZ_CURSO / "datos")

    def display(df, n=20):  # En local no existe display(); lo imitamos con show()
        df.show(n, truncate=False)

print(f"✅ Entorno listo | Databricks: {EN_DATABRICKS} | Spark {spark.version}")
print(f"📁 RUTA_DATOS = {RUTA_DATOS}")
''')
nb.code('''
# Comprobación rápida: listamos los archivos disponibles
for carpeta in ["csv", "json", "parquet", "texto", "excel"]:
    ruta = str(RUTA_DATOS).replace("dbfs:", "/dbfs") + "/" + carpeta
    try:
        print(carpeta.ljust(8), "→", sorted(os.listdir(ruta)))
    except Exception:
        print(carpeta.ljust(8), "→ (no se pudo listar con os; usa dbutils.fs.ls)")
''')
nb.guardar(RAIZ / "00_inicio" / "00_configuracion.ipynb")
