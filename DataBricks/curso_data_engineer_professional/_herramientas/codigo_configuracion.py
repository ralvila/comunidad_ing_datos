"""
Código de configuración que se incrusta como PRIMERA celda de cada notebook del curso.

Va incrustado (y no con %run) para que cada notebook sea autosuficiente aunque se importe suelto. A diferencia del
curso Associate, este curso no trae archivos de datos: cada bloque genera los suyos (deterministas) en la celda de
preparación, así el notebook funciona igual en Databricks y en local.
"""

CODIGO_CONFIG = r'''
# ════════════════════════════════════════════════════════════════════
# ⚙️ CONFIGURACIÓN DEL CURSO: ejecuta esta celda primero (Shift + Enter)
# Define RUTA_DATOS (volumen del curso), RUTA_LANDING (zona de aterrizaje),
# RUTA_CHECKPOINTS y tabla(), y deja activo el esquema del curso.
# ════════════════════════════════════════════════════════════════════
CATALOGO = "workspace"   # Catálogo por defecto en Databricks Free Edition. Cámbialo si no tienes permisos.
ESQUEMA = "curso_dep"    # dep = data engineer professional
VOLUMEN = "datos"

import os
import shutil
from pathlib import Path

EN_DATABRICKS = "DATABRICKS_RUNTIME_VERSION" in os.environ

if EN_DATABRICKS:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOGO}.{ESQUEMA}")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.{VOLUMEN}")
    spark.sql(f"USE CATALOG {CATALOGO}")
    spark.sql(f"USE SCHEMA {ESQUEMA}")
    RUTA_DATOS = f"/Volumes/{CATALOGO}/{ESQUEMA}/{VOLUMEN}"
else:
    # Ejecución local: pip install pyspark==4.0.1 delta-spark==4.0.0 (requiere Java 17+)
    import tempfile
    from pyspark.sql import SparkSession

    # El catálogo local vive en memoria: al empezar una sesión nueva, las carpetas de tablas anteriores son basura
    _almacen = Path(tempfile.gettempdir()) / "curso_dep_warehouse"
    if SparkSession.getActiveSession() is None:
        shutil.rmtree(_almacen, ignore_errors=True)
    _constructor = (SparkSession.builder.appName("curso-dep-local").master("local[*]")
                    .config("spark.sql.shuffle.partitions", "8")
                    .config("spark.sql.warehouse.dir", str(_almacen))
                    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
                    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
                    .config("spark.sql.sources.default", "delta")   # como en Databricks
                    .config("spark.sql.session.timeZone", "UTC")
                    .config("spark.databricks.delta.retentionDurationCheck.enabled", "false"))
    try:
        from delta import configure_spark_with_delta_pip
        spark = configure_spark_with_delta_pip(_constructor).getOrCreate()
    except ImportError:
        raise ImportError("En local este curso necesita Delta Lake: pip install delta-spark==4.0.0")
    spark.sql(f"CREATE DATABASE IF NOT EXISTS {ESQUEMA}")
    spark.sql(f"USE {ESQUEMA}")
    RUTA_DATOS = str(Path(tempfile.gettempdir()) / "curso_dep_datos")
    Path(RUTA_DATOS).mkdir(parents=True, exist_ok=True)

    def display(df, n=20):  # display() solo existe en Databricks; en local usamos show()
        df.show(n, truncate=False)

RUTA_LANDING = f"{RUTA_DATOS}/landing"
RUTA_CHECKPOINTS = f"{RUTA_DATOS}/_checkpoints"


def tabla(nombre):
    """Nombre completo de una tabla del curso: catalogo.esquema.tabla en Databricks; esquema.tabla en local."""
    return f"{CATALOGO}.{ESQUEMA}.{nombre}" if EN_DATABRICKS else f"{ESQUEMA}.{nombre}"


def borrar_ruta(ruta):
    """Borra una carpeta del volumen (o de la carpeta local) si existe."""
    shutil.rmtree(ruta, ignore_errors=True)


def escribir_texto(ruta, texto, orden=None):
    """Escribe un archivo de texto (crea las carpetas que falten). Con `orden`, fija su hora de modificación
    (base + orden minutos) para que las fuentes de streaming lo procesen siempre en ese orden."""
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    Path(ruta).write_text(texto, encoding="utf-8")
    if orden is not None:
        try:
            os.utime(ruta, (1_767_225_600 + 60 * orden, 1_767_225_600 + 60 * orden))
        except OSError:
            pass


def error_corto(e):
    """Resumen de una excepción: su clase de error de Spark/Delta (p. ej. DELTA_NOT_NULL_CONSTRAINT_VIOLATED)."""
    import re
    texto = str(e)
    clases = re.findall(r"\[([A-Z][A-Z0-9_.]+)\]", texto)
    return clases[-1] if clases else texto.strip().splitlines()[0][:150]


print(f"✅ Entorno listo | Databricks: {EN_DATABRICKS} | Spark {spark.version}")
print(f"📁 RUTA_DATOS   = {RUTA_DATOS}")
print(f"🗂️ Las tablas se crean en: {tabla('<nombre>').rsplit('.', 1)[0]}")
'''

MD_CONFIG = """
## ⚙️ Configuración (ejecuta la siguiente celda primero)

La siguiente celda prepara el entorno. Funciona en **Databricks Free Edition**, en otros workspaces de Databricks y
en tu computador con PySpark + Delta Lake.

* En Databricks crea (si no existen) el esquema `workspace.curso_dep` y el volumen `datos`, y deja el esquema
  activo: las tablas que crees quedarán ahí.
* Define **`RUTA_DATOS`** (`/Volumes/workspace/curso_dep/datos`), **`RUTA_LANDING`** (zona de aterrizaje para los
  archivos crudos), **`RUTA_CHECKPOINTS`** (checkpoints de streaming) y la función **`tabla("nombre")`**.
* Los datos del bloque los genera la **celda de preparación** que viene después (son sintéticos y deterministas).
* Si ves un error de permisos, cambia `CATALOGO` por un catálogo donde puedas crear esquemas.

> ⚠️ Si el cómputo se reinicia o vuelves otro día, **ejecuta otra vez esta celda y la de preparación**.
"""
