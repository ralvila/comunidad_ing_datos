"""Construye 00_inicio/00_configuracion.ipynb (muestra y prueba la celda de configuración del curso)."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]

nb = Notebook()
nb.md("""
# 00 · Configuración del curso

Este notebook muestra y prueba la **configuración** que usa todo el curso. No es obligatorio ejecutarlo: **cada
notebook del curso trae esta misma celda al inicio**, para que `RUTA_DATOS`, `RUTA_LANDING`, `RUTA_CHECKPOINTS` y la
función `tabla()` siempre queden definidas.

¿Qué hace la celda?

1. Detecta si estás en **Databricks** (Free Edition, Azure, AWS, GCP) o en tu **computador local**.
2. En Databricks crea (si no existen) el esquema `workspace.curso_dep` y el volumen
   `/Volumes/workspace/curso_dep/datos`, y deja el esquema activo.
3. En local crea una `SparkSession` con **Delta Lake** y guarda las tablas en una carpeta temporal.
4. Define **`tabla(nombre)`**, que devuelve el nombre completo de una tabla del curso (`workspace.curso_dep.nombre`).

Después de esta celda, cada bloque trae una **celda de preparación** que genera sus datos sintéticos (deterministas).

> 💡 Si tu catálogo no se llama `workspace`, cambia la variable `CATALOGO`.
""")
nb.code(CODIGO_CONFIG)
nb.code('''
# Comprobación rápida: una tabla Delta de prueba en el esquema del curso
t = tabla("prueba_configuracion")
spark.range(5).write.mode("overwrite").saveAsTable(t)
print("Tabla creada:", t, "| filas:", spark.table(t).count())
spark.sql(f"DROP TABLE {t}")
print("Ejemplo de nombre de tabla:", tabla("pedidos_bronce"))
''')
nb.guardar(RAIZ / "00_inicio" / "00_configuracion.ipynb")
