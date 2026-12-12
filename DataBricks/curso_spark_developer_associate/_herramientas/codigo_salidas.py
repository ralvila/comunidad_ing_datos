"""Celda que define RUTA_SALIDA: carpeta de escritura de cada bloque (Volume en Databricks, temporal en local).

Requiere que antes se defina BLOQUE (por ejemplo, BLOQUE = "b08").
"""

CODIGO_SALIDA = '''
# Carpeta de trabajo para lo que escribimos en este bloque
import shutil, tempfile
from pathlib import Path

if EN_DATABRICKS:
    RUTA_SALIDA = f"{RUTA_DATOS}/_salidas/{BLOQUE}"      # dentro del Volume del curso
else:
    RUTA_SALIDA = str(Path(tempfile.gettempdir()) / "curso_spark_salidas" / BLOQUE)
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
Path(RUTA_SALIDA).mkdir(parents=True, exist_ok=True)


def listar(ruta, nivel=0, max_archivos=6):
    """Muestra el árbol de carpetas y archivos (sin los archivos ocultos de control)."""
    p = Path(ruta)
    hijos = sorted(h for h in p.iterdir() if not h.name.startswith((".", "_")) or h.name == "_delta_log")
    for i, h in enumerate(hijos):
        if i == max_archivos:
            print("   " * nivel + f"... ({len(hijos) - max_archivos} más)")
            break
        print("   " * nivel + ("📁 " if h.is_dir() else "📄 ") + h.name)
        if h.is_dir() and nivel < 1:
            listar(h, nivel + 1, max_archivos=3)


def archivos_de_datos(ruta, extension):
    return sorted(p.name for p in Path(ruta).rglob(f"*{extension}") if not p.name.startswith((".", "_")))


print("📁 RUTA_SALIDA =", RUTA_SALIDA)
'''
