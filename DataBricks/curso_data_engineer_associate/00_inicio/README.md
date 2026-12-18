# 00 · Cómo empezar

> 📘 Versión completa paso a paso: [**Tutorial_Databricks_Free_Edition.pdf**](Tutorial_Databricks_Free_Edition.pdf).

## 1. Crea tu cuenta gratuita de Databricks

1. Entra a [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) y regístrate
   (con correo, Google o Microsoft).
2. Free Edition es gratuita y suficiente para todo el curso: usa cómputo **serverless**, un **SQL warehouse** y
   **Unity Catalog** (catálogo por defecto: `workspace`).

> Si trabajas en Azure Databricks u otro workspace de tu empresa, también sirve. Solo revisa el
> nombre del catálogo donde tienes permisos y cámbialo en la celda de configuración (variable `CATALOGO`).

## 2. Importa este repositorio como *Git folder*

1. En el menú lateral, entra a **Workspace** → tu carpeta de usuario.
2. Haz clic en **Create → Git folder**.
3. En *Git repository URL* pega: `https://github.com/ralvila/comunidad_ing_datos`
4. Proveedor: **GitHub**. Haz clic en **Create Git folder**.
5. Navega a `DataBricks/curso_data_engineer_associate/`.

Para traer actualizaciones del curso más adelante: abre el Git folder y pulsa **Pull**.

## 3. Ejecuta el primer notebook

1. Abre `bloque_01_plataforma_workspace/B01_teoria_plataforma`.
2. Arriba a la derecha, en **Connect**, elige **Serverless**.
3. Ejecuta la primera celda de código (**Configuración**). La primera vez crea el esquema `workspace.curso_de`,
   copia los datos del curso al volumen `/Volumes/workspace/curso_de/datos` y define `RUTA_DATOS`,
   `RUTA_LANDING` y `tabla()`. Cada notebook del curso trae esta misma celda al inicio.
4. Continúa celda por celda con **Shift + Enter**.

Si quieres probar solo la configuración, abre [`00_configuracion.ipynb`](00_configuracion.ipynb).

## 4. ¿Prefieres practicar en tu computador? (opcional)

```bash
# Requiere Java 17 o superior y Python 3.10+
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 delta-spark==4.0.0 jupyter pandas pyarrow
jupyter notebook
```

La celda de configuración detecta que no está en Databricks, crea una `SparkSession` local con Delta Lake
y apunta `RUTA_DATOS` a la carpeta `datos/` del repositorio. La función `display()` se reemplaza por `show()`.
Las funciones exclusivas de Databricks (Auto Loader, pipelines declarativos, Jobs, Unity Catalog) solo se
pueden practicar en Databricks.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `NameError: RUTA_DATOS is not defined` | No se ejecutó la celda de configuración (o el cómputo se reinició). Ejecuta la primera celda de código. |
| Importé un notebook suelto, sin el repositorio | La celda de configuración descarga los datos desde GitHub. Lo recomendado es importar el repositorio completo como Git folder. |
| `PERMISSION_DENIED` al crear el esquema o el volumen | Cambia `CATALOGO` en la celda de configuración por uno donde tengas permisos. |
| `spark.sparkContext` no está disponible | Es normal en serverless (usa Spark Connect). |
| Los datos no aparecen | Borra el volumen `curso_de.datos` y vuelve a ejecutar la configuración. |
