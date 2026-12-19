# 00 · Cómo empezar

> 📘 Versión completa paso a paso: [**Tutorial_Databricks_Free_Edition.pdf**](Tutorial_Databricks_Free_Edition.pdf).

Este curso es la continuación del [curso Associate](../../curso_data_engineer_associate/). Si ya lo hiciste, ya
tienes la cuenta y el Git folder: salta al paso 3.

## 1. Crea tu cuenta gratuita de Databricks

1. Entra a [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) y regístrate
   (con correo, Google o Microsoft).
2. Free Edition usa cómputo **serverless**, un **SQL warehouse** y **Unity Catalog** (catálogo por defecto:
   `workspace`). Sirve para casi todo el curso; lo que no está disponible (funciones de cuenta, conectores de bases
   de datos, Clean Rooms…) se practica con emuladores.

> Si trabajas en Azure Databricks u otro workspace de tu empresa, también sirve. Revisa el nombre del catálogo donde
> tienes permisos y cámbialo en la celda de configuración (variable `CATALOGO`).

## 2. Importa este repositorio como *Git folder*

1. En el menú lateral, entra a **Workspace** → tu carpeta de usuario.
2. Haz clic en **Create → Git folder**.
3. En *Git repository URL* pega: `https://github.com/ralvila/comunidad_ing_datos`
4. Proveedor: **GitHub**. Haz clic en **Create Git folder**.
5. Navega a `DataBricks/curso_data_engineer_professional/`.

Para traer actualizaciones del curso más adelante: abre el Git folder y pulsa **Pull**.

## 3. Ejecuta el primer notebook

1. Abre `bloque_01_ingesta_bronce/B01_teoria_ingesta_bronce`.
2. Arriba a la derecha, en **Connect**, elige **Serverless**.
3. Ejecuta la primera celda de código (**Configuración**): crea el esquema `workspace.curso_dep` y el volumen
   `/Volumes/workspace/curso_dep/datos`, y define `RUTA_DATOS`, `RUTA_LANDING`, `RUTA_CHECKPOINTS` y `tabla()`.
4. Ejecuta la segunda celda (**Preparación**): genera los datos sintéticos del bloque y sus funciones de apoyo.
5. Continúa celda por celda con **Shift + Enter**.

Si quieres probar solo la configuración, abre [`00_configuracion.ipynb`](00_configuracion.ipynb).

## 4. ¿Prefieres practicar en tu computador? (opcional)

```bash
# Requiere Java 17 o superior y Python 3.10+
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 delta-spark==4.0.0 jupyter "pandas>=2.2,<3" pyarrow pytest setuptools wheel pyyaml
jupyter notebook
```

* `pytest` lo usa el Bloque 19 (pruebas); `setuptools` y `wheel`, el Bloque 20 (wheels); `pyyaml`, los Bloques 21
  y 24 (bundles y metric views).
* La celda de configuración detecta que no está en Databricks, crea una `SparkSession` local con Delta Lake y
  reemplaza `display()` por `show()`.
* Lo exclusivo de Databricks (Unity Catalog, ABAC, bundles, tablas del sistema, columnas `IDENTITY`, vistas
  materializadas, metric views…) se explica con su sintaxis real y se practica con **emuladores** en Python. Las
  celdas que usan la función real están protegidas con `EN_DATABRICKS` y una variable `USAR_...` en `False`.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `NameError: RUTA_DATOS is not defined` | No se ejecutó la celda de configuración (o el cómputo se reinició). Ejecuta la primera celda de código. |
| `NameError: T is not defined` | Falta la celda de preparación del bloque. Ejecuta la segunda celda de código. |
| `PERMISSION_DENIED` al crear el esquema o el volumen | Cambia `CATALOGO` en la celda de configuración por uno donde tengas permisos. |
| Una celda dice que solo corre en Databricks | Si tu workspace tiene esa función, cambia a `True` la variable `USAR_...` de la celda. |
| `spark.sparkContext` no está disponible | Es normal en serverless (usa Spark Connect). |
