# Bloque 17 · Structured Streaming

**Objetivo:** procesar datos que llegan continuamente con la misma API de DataFrames: leer y escribir flujos, elegir
modos de salida y triggers, usar checkpoints, ventanas de tiempo y watermarks.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B17_teoria_structured_streaming.ipynb`](B17_teoria_structured_streaming.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3,5 h |
| 2 | 📘 [`B17_guia_teorica.pdf`](B17_guia_teorica.pdf): guía con diagramas (tabla sin final, watermark), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B17_ejercicios.ipynb`](B17_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2,5 h |
| 4 | 📝 [`B17_evaluacion.pdf`](B17_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B17_evaluacion_solucionario.pdf`](B17_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Modelo de tabla sin final y micro-lotes; `readStream`, `writeStream`, `StreamingQuery`.
* Fuentes (archivos, Kafka, tablas Delta) y sinks (archivos, Delta, Kafka, `memory`, `console`, `foreachBatch`).
* Modos de salida `append`, `update`, `complete`; triggers `availableNow`, `processingTime`, `once`, `continuous`.
* Checkpoints, reinicio incremental y garantías *exactly-once*.
* Ventanas fijas, deslizantes y de sesión; watermarks y datos atrasados.
* Join flujo-tabla estática, `dropDuplicates`, `foreachBatch`.

> ⚠️ En Databricks Free Edition (serverless) solo se admiten triggers que terminan. Todo el bloque usa
> `trigger(availableNow=True)` y simula la llegada de archivos con la función `llegar()`, así que no necesitas Kafka.

## Secciones del examen relacionadas

* *Structured Streaming* (10 %).

**Siguiente:** Bloque 18 · Spark Connect y modos de despliegue.
