# Bloque 14 · Lakeflow Spark Declarative Pipelines

**Objetivo:** construir y ejecutar un pipeline declarativo con streaming tables, vistas materializadas, expectativas
y AUTO CDC (SCD tipo 1 y 2), y saber configurarlo, actualizarlo y monitorizarlo.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B14_teoria_pipelines_declarativos.ipynb`](B14_teoria_pipelines_declarativos.ipynb): teoría, un pipeline real creado y ejecutado desde el notebook, guía de la interfaz y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B14_guia_teorica.pdf`](B14_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 40 min |
| 3 | 🏋️ [`B14_ejercicios.ipynb`](B14_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1,5 h |
| 4 | 📝 [`B14_evaluacion.pdf`](B14_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B14_evaluacion_solucionario.pdf`](B14_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ En Databricks el notebook crea un pipeline serverless con el SDK (cada actualización tarda unos minutos). En local
> no hay pipelines: el notebook emula sus tablas con Spark para que puedas seguirlo.

## Temas

* Declarativo frente a imperativo; pipeline, actualización, dataset y flujo.
* Streaming tables, vistas materializadas, vistas temporales y vistas.
* `STREAM read_files`, expectativas (warn, `DROP ROW`, `FAIL UPDATE`) y `AUTO CDC` (SCD 1 y 2).
* API de Python (`from pyspark import pipelines as dp`).
* Triggered y continuous, development y production, refresh y full refresh, event log.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): objetivos 2.1 y 2.3.
* *Data Transformation and Modeling* (22 %): objetivos 3.1, 3.6 y 3.7.

**Siguiente:** Bloque 15 · Calidad de datos.
