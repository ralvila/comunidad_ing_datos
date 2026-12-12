# Bloque 2 · Arquitectura de Apache Spark

**Objetivo:** entender qué ocurre "por dentro" cuando ejecutas código Spark: quién planifica, quién
ejecuta, cómo se divide el trabajo en jobs, stages y tasks, por qué el shuffle es caro y cómo
observarlo en la Spark UI.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B02_teoria_arquitectura.ipynb`](B02_teoria_arquitectura.ipynb): teoría, demos con `explain()`, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B02_guia_teorica.pdf`](B02_guia_teorica.pdf): guía con 6 diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B02_ejercicios.ipynb`](B02_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B02_evaluacion.pdf`](B02_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B02_evaluacion_solucionario.pdf`](B02_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Componentes: driver, executors, cluster manager, worker nodes; cores, slots y rondas de tareas.
* SparkSession frente a SparkContext (y por qué no hay `sparkContext` en Spark Connect ni en serverless).
* Cluster managers (Standalone, YARN, Kubernetes; Mesos eliminado en 4.0) y modos de despliegue client, cluster y local.
* Ciclo de vida de una aplicación.
* Jobs, stages, tasks y el DAG; cómo leer un plan físico.
* Evaluación perezosa en profundidad: fases de Catalyst y cuándo aparecen los errores.
* Transformaciones narrow y wide; el shuffle, `spark.sql.shuffle.partitions` y AQE.
* Introducción a la Spark UI (Jobs, Stages, Storage, Environment, Executors, SQL) y al Query profile de serverless.

## Secciones del examen relacionadas

* *Apache Spark Architecture and Components* (20 %): componentes, modelo de ejecución, lazy evaluation, shuffle.
* *Troubleshooting and Tuning* (10 %): Spark UI, particiones, AQE, data skew.
* *Using Spark Connect to Deploy Applications* (5 %): modos de despliegue client, cluster y local.

> ℹ️ En Databricks serverless los planes físicos usan operadores de Photon, así que el conteo de
> `Exchange` del notebook puede mostrar nombres distintos. Los conceptos son los mismos.

**Siguiente:** Bloque 3 · Entorno de desarrollo.
