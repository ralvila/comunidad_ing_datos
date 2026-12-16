"""Construye 00_inicio/00_configuracion.ipynb (muestra y prueba la celda de configuración del curso)."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]

nb = Notebook()
nb.md("""
# 00 · Configuración del curso

Este notebook muestra y prueba la **configuración** que usa todo el curso. No es obligatorio
ejecutarlo: **cada notebook del curso trae esta misma celda al inicio**, para que las variables
`RUTA_DATOS` y `RUTA_LANDING` y la función `tabla()` siempre queden definidas.

¿Qué hace la celda?

1. Detecta si estás en **Databricks** (Free Edition, Azure, AWS, GCP) o en tu **computador local**.
2. En Databricks crea el esquema `workspace.curso_de` y el volumen `/Volumes/workspace/curso_de/datos`, y copia allí
   la carpeta `datos/` del repositorio (o la descarga desde GitHub si importaste el notebook suelto).
3. En local crea una `SparkSession` con **Delta Lake** y usa la carpeta `datos/` del repositorio.
4. Define **`RUTA_DATOS`**, **`RUTA_LANDING`** (la zona de aterrizaje con los archivos crudos) y **`tabla(nombre)`**,
   que devuelve el nombre completo de una tabla del curso (`workspace.curso_de.nombre`).

> 💡 Si tu catálogo no se llama `workspace`, cambia la variable `CATALOGO`.
""")

nb.code(CODIGO_CONFIG)

nb.code('''
# Comprobación rápida: carpetas de la zona de aterrizaje y número de archivos
import os
for carpeta in sorted(os.listdir(RUTA_LANDING)):
    print(carpeta.ljust(14), "→", len(os.listdir(f"{RUTA_LANDING}/{carpeta}")), "archivo(s)")
print("Ejemplo de nombre de tabla:", tabla("pedidos_bronce"))
''')
nb.guardar(RAIZ / "00_inicio" / "00_configuracion.ipynb")
