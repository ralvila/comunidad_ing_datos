# Bloque 13 · Caché, persistencia y variables compartidas

**Objetivo:** saber cuándo y cómo guardar resultados intermedios (`cache`, `persist`, `CACHE TABLE`, checkpoint), qué
son las variables broadcast y los acumuladores, y cómo se reparte la memoria de un ejecutor.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B13_teoria_cache_persistencia.ipynb`](B13_teoria_cache_persistencia.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B13_guia_teorica.pdf`](B13_guia_teorica.pdf): guía con diagramas (caché frente a checkpoint, modelo de memoria), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B13_ejercicios.ipynb`](B13_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B13_evaluacion.pdf`](B13_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B13_evaluacion_solucionario.pdf`](B13_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ⚠️ **Databricks Free Edition (serverless)** no permite `cache()`, `persist()`, `checkpoint()` ni `SparkContext`.
> Los notebooks lo detectan y siguen funcionando; para ver la caché en acción, ejecútalos en local
> (`pip install pyspark`) o en un clúster clásico.

## Temas

* Evaluación perezosa y linaje: por qué cada acción recalcula.
* `cache()`, `persist(StorageLevel)`, `unpersist()`, `storageLevel`, `is_cached`; niveles por defecto.
* `CACHE TABLE`, `CACHE LAZY TABLE`, `UNCACHE TABLE`, `spark.catalog.isCached` y `clearCache`.
* Caché de disco de Databricks.
* `checkpoint()` y `localCheckpoint()`.
* Variables broadcast y acumuladores; alternativas con DataFrames (`F.broadcast`, `create_map`, agregaciones).
* Modelo de memoria unificado, overhead y recolección de basura (GC).

## Secciones del examen relacionadas

* *Apache Spark Architecture and Components* (20 %).
* *Troubleshooting and Tuning Apache Spark DataFrame API Applications* (10 %).

**Siguiente:** Bloque 14 · Arquitectura de ejecución.
