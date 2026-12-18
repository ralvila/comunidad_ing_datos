# Bloque 7 · Auto Loader

**Objetivo:** ingerir archivos de forma incremental, escalable y con control del esquema usando Auto Loader, la
opción recomendada por Databricks.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B07_teoria_auto_loader.ipynb`](B07_teoria_auto_loader.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B07_guia_teorica.pdf`](B07_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 45 min |
| 3 | 🏋️ [`B07_ejercicios.ipynb`](B07_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B07_evaluacion.pdf`](B07_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B07_evaluacion_solucionario.pdf`](B07_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ⚠️ Auto Loader es exclusivo de Databricks: ejecuta este bloque en Databricks.

## Temas

* `format("cloudFiles")`, `cloudFiles.format`, `cloudFiles.schemaLocation`, checkpoint y `availableNow`.
* Inferencia del esquema: muestra inicial, `inferColumnTypes`, `schemaHints`.
* Evolución del esquema: `addNewColumns`, `rescue`, `failOnNewColumns`, `none`; `mergeSchema` en la escritura.
* `_rescued_data` y `_metadata`.
* Opciones útiles y modos de descubrimiento (listado o eventos de archivo).
* Auto Loader en SQL (`STREAM read_files` en *streaming tables*) y comparación con `COPY INTO`.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): ingesta incremental de archivos y evolución de esquema.

**Siguiente:** Bloque 8 · Lakeflow Connect, JDBC y APIs REST.
