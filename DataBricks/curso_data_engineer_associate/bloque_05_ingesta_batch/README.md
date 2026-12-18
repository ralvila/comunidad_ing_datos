# Bloque 5 · Consultar archivos e ingesta por lotes

**Objetivo:** leer los archivos crudos de la zona de aterrizaje con SQL y PySpark, controlar su esquema y convertirlos
en tablas bronce, con recargas completas (CTAS) o de forma incremental e idempotente (`COPY INTO`).

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B05_teoria_ingesta_batch.ipynb`](B05_teoria_ingesta_batch.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B05_guia_teorica.pdf`](B05_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B05_ejercicios.ipynb`](B05_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B05_evaluacion.pdf`](B05_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B05_evaluacion_solucionario.pdf`](B05_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ⚠️ Este bloque usa funciones exclusivas de Databricks (`read_files`, `COPY INTO`): ejecútalo en Databricks.

## Temas

* Volúmenes de Unity Catalog, `dbutils.fs.ls` y `LIST`.
* Consultas directas: `SELECT * FROM json.\`ruta\``, `text.`, `binaryFile.`; el problema de `csv.`.
* `read_files`: formato, opciones de CSV, `schema`, `schemaHints`, coma decimal y fechas.
* La columna oculta `_metadata` y la columna `_rescued_data`; modos `PERMISSIVE`, `DROPMALFORMED`, `FAILFAST`.
* Capa bronce con CTAS e `INSERT OVERWRITE`.
* `COPY INTO`: idempotencia, `PATTERN`, `FILES`, `force`, `mergeSchema`.
* Datos no estructurados (texto y binarios) y cómo elegir el método de ingesta.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): ingesta por lotes de archivos y metadatos de origen.
* *Data Transformation and Modeling* (22 %): capa bronce.

**Siguiente:** Bloque 6 · Structured Streaming.
