# 00 · Cómo empezar

📘 Versión con más detalle: [Tutorial_Databricks_Free_Edition.pdf](Tutorial_Databricks_Free_Edition.pdf)

1. Crea una cuenta gratuita en [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition).
2. En **Workspace → Create → Git folder**, pega `https://github.com/ralvila/comunidad_ing_datos`.
3. Abre `DataBricks/curso_data_analyst_associate/00_inicio/00_configuracion` y conéctate a **Serverless**.
4. Ejecuta las celdas con **Shift + Enter**. Si ves una tabla con cinco categorías, ya puedes ir al
   [Bloque 1](../bloque_01_plataforma/).

Cada notebook trae sus propias celdas de configuración y datos, así que puedes abrir cualquiera por separado.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `TABLE_OR_VIEW_NOT_FOUND` | Ejecuta las dos primeras celdas de código del notebook. |
| `PERMISSION_DENIED` al crear el esquema | Cambia `CATALOGO` en la primera celda por un catálogo donde tengas permisos. |
| Una celda con 🧱 falla | Usa una función que tu cuenta no tiene. Lee el código y continúa. |

## Opcional: en tu computador

Con Python 3.10 o superior y Java 17 o 21:

```bash
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
pip install pyspark==4.0.1 delta-spark==4.0.0 jupyter
jupyter notebook                   # abre los notebooks del repositorio clonado
```
