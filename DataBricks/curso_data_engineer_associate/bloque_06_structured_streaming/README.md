# Bloque 6 · Structured Streaming

**Objetivo:** entender y usar el motor de procesamiento incremental de Databricks: leer y escribir flujos, checkpoints,
triggers, modos de salida, agregaciones con *watermark*, *joins* con tablas estáticas y `foreachBatch`.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B06_teoria_streaming.ipynb`](B06_teoria_streaming.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B06_guia_teorica.pdf`](B06_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B06_ejercicios.ipynb`](B06_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B06_evaluacion.pdf`](B06_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B06_evaluacion_solucionario.pdf`](B06_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* El modelo: tabla sin límite, micro-lotes, fuentes y destinos, *exactly-once*.
* `readStream` con archivos (esquema, `maxFilesPerTrigger`) y con tablas Delta (`skipChangeCommits`).
* `writeStream`: `toTable`, `checkpointLocation`, triggers (`availableNow`, `processingTime`, `once`).
* Modos de salida `append`, `complete` y `update`; ventanas y *watermarks*.
* *Stream-static joins* y `foreachBatch` con `MERGE`.
* Monitoreo (`lastProgress`, `recentProgress`) y recuperación desde el checkpoint.
* Qué cambia en serverless.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): ingesta incremental y en streaming.
* *Data Transformation and Modeling* (22 %): procesamiento incremental entre capas.

**Siguiente:** Bloque 7 · Auto Loader.
