# Bloque 18 · Spark Connect y modos de despliegue

**Objetivo:** saber dónde corre cada pieza de una aplicación Spark, cómo se lanza con `spark-submit`, cómo se calculan
sus recursos y cómo funciona la arquitectura cliente-servidor de Spark Connect (la que usa Databricks serverless).

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B18_teoria_spark_connect_despliegue.ipynb`](B18_teoria_spark_connect_despliegue.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 2,5 h |
| 2 | 📘 [`B18_guia_teorica.pdf`](B18_guia_teorica.pdf): guía con diagramas (client vs. cluster, Spark Connect), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B18_ejercicios.ipynb`](B18_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B18_evaluacion.pdf`](B18_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B18_evaluacion_solucionario.pdf`](B18_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Modos de despliegue `local`, `client` y `cluster`; gestores Standalone, YARN y Kubernetes.
* `spark-submit`: opciones principales y un ejemplo ejecutable en local.
* Ranuras de tareas, oleadas, memoria con overhead y prioridad de la configuración.
* Spark Connect: cliente ligero, gRPC, Apache Arrow, `sc://host:15002`, análisis diferido.
* Migrar código con RDD/`sparkContext` a DataFrames; Databricks Connect.

## Secciones del examen relacionadas

* *Apache Spark Architecture and Components* (20 %).
* *Using Spark Connect to deploy applications* (5 %).

**Siguiente:** Bloque 19 · Pandas API on Spark.
