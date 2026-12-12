"""
Código de configuración que se incrusta como PRIMERA celda de cada notebook del curso.

Va incrustado (y no con %run) para que cada notebook sea autosuficiente: así RUTA_DATOS
siempre queda definida, aunque el notebook se haya importado suelto.
"""

CODIGO_CONFIG = r'''
# ════════════════════════════════════════════════════════════════════
# ⚙️ CONFIGURACIÓN DEL CURSO: ejecuta esta celda primero (Shift + Enter)
# Define la variable RUTA_DATOS con la ubicación de los datos del curso.
# ════════════════════════════════════════════════════════════════════
CATALOGO = "workspace"   # Catálogo por defecto en Databricks Free Edition. Cámbialo si no tienes permisos.
ESQUEMA = "curso_spark"
VOLUMEN = "datos"
URL_REPO_RAW = "https://raw.githubusercontent.com/ralvila/comunidad_ing_datos"
RAMAS = ["main", "curso-spark-developer-associate"]   # se prueba en este orden
RUTA_EN_REPO = "DataBricks/curso_spark_developer_associate/datos"
ARCHIVOS_DATOS = ["csv/clientes.csv", "csv/tiendas.csv", "csv/ventas.csv", "json/productos.json",
                  "parquet/ventas.parquet", "excel/tiendas.xlsx", "texto/spark_frases.txt"]

import os
import shutil
from pathlib import Path

EN_DATABRICKS = "DATABRICKS_RUNTIME_VERSION" in os.environ


def _buscar_carpeta_datos():
    """Busca la carpeta datos/ del curso subiendo desde la carpeta del notebook."""
    candidatos = [Path.cwd()]
    if EN_DATABRICKS:
        try:  # Ruta del notebook según el contexto de Databricks (respaldo)
            ruta = (dbutils.notebook.entry_point.getDbutils().notebook()  # noqa: F821
                    .getContext().notebookPath().get())
            candidatos.append(Path(ruta if ruta.startswith("/Workspace") else "/Workspace" + ruta).parent)
        except Exception:
            pass
    for inicio in candidatos:
        for carpeta in [inicio] + list(inicio.parents):
            if (carpeta / "datos" / "csv" / "ventas.csv").is_file():
                return carpeta / "datos"
    return None


def _descargar_datos(destino):
    """Plan B: descarga los datos desde GitHub si el notebook se importó suelto."""
    import urllib.request
    for rama in RAMAS:
        try:
            for rel in ARCHIVOS_DATOS:
                Path(destino, rel).parent.mkdir(parents=True, exist_ok=True)
                urllib.request.urlretrieve(f"{URL_REPO_RAW}/{rama}/{RUTA_EN_REPO}/{rel}",
                                           str(Path(destino, rel)))
            return
        except Exception as error:
            ultimo_error = error
    raise RuntimeError("No pude descargar los datos desde GitHub. Importa el repositorio completo "
                       f"como Git folder (ver 00_inicio). Detalle: {ultimo_error}")


if EN_DATABRICKS:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOGO}.{ESQUEMA}")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.{VOLUMEN}")
    RUTA_DATOS = f"/Volumes/{CATALOGO}/{ESQUEMA}/{VOLUMEN}"
    if not Path(RUTA_DATOS, "csv", "ventas.csv").exists():
        origen = _buscar_carpeta_datos()
        if origen is not None:
            shutil.copytree(origen, RUTA_DATOS, dirs_exist_ok=True)
            print(f"📦 Datos copiados desde {origen}")
        else:
            print("No encontré la carpeta datos/ del repositorio; descargando desde GitHub...")
            _descargar_datos(RUTA_DATOS)
            print("📦 Datos descargados desde GitHub")
else:
    # Ejecución local: pip install pyspark (requiere Java 17+)
    from pyspark.sql import SparkSession

    spark = (SparkSession.builder.appName("curso-spark-local").master("local[*]")
             .config("spark.sql.shuffle.partitions", "8").getOrCreate())
    _origen = _buscar_carpeta_datos()
    if _origen is None:
        _origen = Path.cwd() / "datos_curso"
        _descargar_datos(_origen)
    RUTA_DATOS = str(_origen)

    def display(df, n=20):  # display() solo existe en Databricks; en local usamos show()
        df.show(n, truncate=False)

print(f"✅ Entorno listo | Databricks: {EN_DATABRICKS} | Spark {spark.version}")
print(f"📁 RUTA_DATOS = {RUTA_DATOS}")
print("   Contenido:", sorted(p.name for p in Path(RUTA_DATOS).iterdir()))
'''

MD_CONFIG = """
## ⚙️ Configuración (ejecuta la siguiente celda primero)

La siguiente celda prepara el entorno y define la variable **`RUTA_DATOS`**, que usan todos los
ejemplos. Funciona en **Databricks Free Edition**, en otros workspaces de Databricks y en tu
computador con PySpark.

* En Databricks crea (si no existe) el Volume `workspace.curso_spark.datos` y copia allí los datos
  del repositorio. Si importaste el notebook suelto, los descarga desde GitHub.
* Si ves un error de permisos, cambia `CATALOGO` por un catálogo donde puedas crear esquemas.

> ⚠️ Si reinicias el cómputo o vuelves otro día, **ejecuta otra vez esta celda**: las variables
> de Python se pierden al desconectarse.
"""
