"""
Código de configuración que se incrusta como PRIMERA celda de cada notebook del curso.

Va incrustado (y no con %run) para que cada notebook sea autosuficiente: así RUTA_DATOS
siempre queda definida, aunque el notebook se haya importado suelto.
"""
from pathlib import Path

_DATOS = Path(__file__).resolve().parents[1] / "datos"
ARCHIVOS = sorted(str(p.relative_to(_DATOS)) for p in _DATOS.rglob("*")
                  if p.is_file() and p.name != "README.md")

CODIGO_CONFIG = r'''
# ════════════════════════════════════════════════════════════════════
# ⚙️ CONFIGURACIÓN DEL CURSO: ejecuta esta celda primero (Shift + Enter)
# Define RUTA_DATOS (archivos del curso), RUTA_LANDING (zona de aterrizaje)
# y deja activo el esquema del curso para que las tablas se creen allí.
# ════════════════════════════════════════════════════════════════════
CATALOGO = "workspace"   # Catálogo por defecto en Databricks Free Edition. Cámbialo si no tienes permisos.
ESQUEMA = "curso_de"
VOLUMEN = "datos"
URL_REPO_RAW = "https://raw.githubusercontent.com/ralvila/comunidad_ing_datos"
RAMAS = ["main", "claude/project-thread-shfgne"]   # se prueba en este orden
RUTA_EN_REPO = "DataBricks/curso_data_engineer_associate/datos"
ARCHIVOS_DATOS = __ARCHIVOS__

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
            if (carpeta / "datos" / "landing" / "clientes" / "clientes.csv").is_file():
                return carpeta / "datos"
    return None


def _descargar_datos(destino):
    """Plan B: descarga los datos desde GitHub si el notebook se importó suelto."""
    import urllib.request
    ultimo_error = None
    for rama in RAMAS:
        try:
            for rel in ARCHIVOS_DATOS:
                Path(destino, rel).parent.mkdir(parents=True, exist_ok=True)
                urllib.request.urlretrieve(f"{URL_REPO_RAW}/{rama}/{RUTA_EN_REPO}/{rel}", str(Path(destino, rel)))
            return
        except Exception as error:
            ultimo_error = error
    raise RuntimeError("No pude descargar los datos desde GitHub. Importa el repositorio completo "
                       f"como Git folder (ver 00_inicio). Detalle: {ultimo_error}")


if EN_DATABRICKS:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOGO}.{ESQUEMA}")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.{VOLUMEN}")
    spark.sql(f"USE CATALOG {CATALOGO}")
    spark.sql(f"USE SCHEMA {ESQUEMA}")
    RUTA_DATOS = f"/Volumes/{CATALOGO}/{ESQUEMA}/{VOLUMEN}"
    if not all(Path(RUTA_DATOS, rel).exists() for rel in ARCHIVOS_DATOS):
        origen = _buscar_carpeta_datos()
        if origen is not None:
            shutil.copytree(origen, RUTA_DATOS, dirs_exist_ok=True)
            print(f"📦 Datos copiados desde {origen}")
        else:
            print("No encontré la carpeta datos/ del repositorio; descargando desde GitHub...")
            _descargar_datos(RUTA_DATOS)
            print("📦 Datos descargados desde GitHub")
else:
    # Ejecución local: pip install pyspark==4.0.1 delta-spark==4.0.0 (requiere Java 17+)
    import tempfile
    from pyspark.sql import SparkSession

    _constructor = (SparkSession.builder.appName("curso-de-local").master("local[*]")
                    .config("spark.sql.shuffle.partitions", "8")
                    .config("spark.sql.warehouse.dir", str(Path(tempfile.gettempdir()) / "curso_de_warehouse"))
                    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
                    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
                    .config("spark.sql.sources.default", "delta")   # como en Databricks
                    .config("spark.databricks.delta.retentionDurationCheck.enabled", "false"))
    try:
        from delta import configure_spark_with_delta_pip
        spark = configure_spark_with_delta_pip(_constructor).getOrCreate()
    except ImportError:
        raise ImportError("En local este curso necesita Delta Lake: pip install delta-spark==4.0.0")
    spark.sql(f"CREATE DATABASE IF NOT EXISTS {ESQUEMA}")
    spark.sql(f"USE {ESQUEMA}")
    _origen = _buscar_carpeta_datos()
    if _origen is None:
        _origen = Path.cwd() / "datos_curso"
        _descargar_datos(_origen)
    RUTA_DATOS = str(_origen)

    def display(df, n=20):  # display() solo existe en Databricks; en local usamos show()
        df.show(n, truncate=False)

RUTA_LANDING = f"{RUTA_DATOS}/landing"


def tabla(nombre):
    """Nombre completo de una tabla del curso: catalogo.esquema.tabla en Databricks; esquema.tabla en local."""
    return f"{CATALOGO}.{ESQUEMA}.{nombre}" if EN_DATABRICKS else f"{ESQUEMA}.{nombre}"


print(f"✅ Entorno listo | Databricks: {EN_DATABRICKS} | Spark {spark.version}")
print(f"📁 RUTA_DATOS   = {RUTA_DATOS}")
print(f"🛬 RUTA_LANDING = {RUTA_LANDING}")
print(f"🗂️ Las tablas se crean en: {tabla('<nombre>').rsplit('.', 1)[0]}")
'''.replace("__ARCHIVOS__", repr(ARCHIVOS))

MD_CONFIG = """
## ⚙️ Configuración (ejecuta la siguiente celda primero)

La siguiente celda prepara el entorno. Funciona en **Databricks Free Edition**, en otros workspaces de Databricks y
en tu computador con PySpark + Delta Lake.

* En Databricks crea (si no existen) el esquema `workspace.curso_de` y el volumen `datos`, copia allí los archivos
  del repositorio y deja `workspace.curso_de` como esquema activo: las tablas que crees quedarán ahí.
* Define **`RUTA_DATOS`** (`/Volumes/workspace/curso_de/datos`), **`RUTA_LANDING`** (la "zona de aterrizaje" con los
  archivos crudos) y la función **`tabla("nombre")`**, que devuelve el nombre completo de una tabla.
* Si ves un error de permisos, cambia `CATALOGO` por un catálogo donde puedas crear esquemas.

> ⚠️ Si el cómputo se reinicia o vuelves otro día, **ejecuta otra vez esta celda**: las variables de Python se
> pierden al desconectarse.
"""
