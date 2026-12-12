"""Construye 00_inicio/00_configuracion.ipynb (el notebook que todos los bloques ejecutan con %run)."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]

nb = Notebook()
nb.md("""
# 00 · Configuración del curso

Este notebook muestra y prueba la **configuración** que usa todo el curso. No es obligatorio
ejecutarlo: **cada notebook del curso trae esta misma celda al inicio**, para que la variable
`RUTA_DATOS` siempre quede definida.

¿Qué hace la celda?

1. Detecta si estás en **Databricks** (Free Edition, Azure, AWS, GCP) o en tu **computador local**.
2. En Databricks crea el Volume `/Volumes/workspace/curso_spark/datos` y copia allí la carpeta
   `datos/` del repositorio (o la descarga desde GitHub si importaste el notebook suelto).
3. En local crea una `SparkSession` y usa la carpeta `datos/` del repositorio.
4. Define **`RUTA_DATOS`**, por ejemplo: `spark.read.csv(f"{RUTA_DATOS}/csv/ventas.csv", header=True)`.

> 💡 Si tu catálogo no se llama `workspace`, cambia la variable `CATALOGO`.
""")

nb.code(CODIGO_CONFIG)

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
