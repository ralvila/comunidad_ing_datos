# Bloque 16 · Lakeflow Jobs I: tareas, dependencias, programación y disparadores

**Objetivo:** orquestar un flujo con un Lakeflow Job: tipos de tarea, dependencias (DAG), definición como JSON,
cómputo, programación con cron de Quartz y disparadores por datos.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B16_teoria_lakeflow_jobs.ipynb`](B16_teoria_lakeflow_jobs.ipynb): teoría, un job real creado y ejecutado desde el notebook, simulador de ejecuciones y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B16_guia_teorica.pdf`](B16_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 40 min |
| 3 | 🏋️ [`B16_ejercicios.ipynb`](B16_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1,5 h |
| 4 | 📝 [`B16_evaluacion.pdf`](B16_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B16_evaluacion_solucionario.pdf`](B16_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ En Databricks el notebook crea un job con la API de Jobs y lo ejecuta (unos minutos). En local ejecuta el mismo
> código de las tareas en orden.

## Temas

* Job, tarea, dependencia, ejecución y disparador; tipos de tarea.
* El job como JSON (API 2.2); parámetros del job; `max_concurrent_runs`.
* DAG, paralelismo y camino crítico.
* Cómputo: serverless, job clusters, all-purpose y SQL warehouses.
* Cron de Quartz; llegada de archivos, actualización de tablas, continuo; tiempo frente a datos.

## Secciones del examen relacionadas

* *Lakeflow Jobs* (16 %): objetivos 4.2, 4.3 y 4.4.

**Siguiente:** Bloque 17 · Lakeflow Jobs II.
