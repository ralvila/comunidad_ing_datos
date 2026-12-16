# Bloque 17 · Lakeflow Jobs II: parámetros, control de flujo, reintentos y reparación

**Objetivo:** construir jobs robustos: parámetros y referencias dinámicas, valores de tarea, If/else, For each,
`run_if`, reintentos, timeouts, notificaciones y reparación de ejecuciones.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B17_teoria_jobs_control_flujo.ipynb`](B17_teoria_jobs_control_flujo.ipynb): teoría, un job real con if/else, for each y reintentos, su reparación y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B17_guia_teorica.pdf`](B17_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 40 min |
| 3 | 🏋️ [`B17_ejercicios.ipynb`](B17_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1,5 h |
| 4 | 📝 [`B17_evaluacion.pdf`](B17_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B17_evaluacion_solucionario.pdf`](B17_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Parámetros del job y de la tarea; referencias dinámicas (`{{job.start_time.iso_date}}`, `{{tasks.x.values.y}}`).
* Valores de tarea (`dbutils.jobs.taskValues`).
* If/else (`condition_task`, `outcome`) y For each (`inputs`, `concurrency`, `{{input}}`).
* `run_if`; reintentos, timeouts, alertas de duración, notificaciones y cola.
* Repair run.

## Secciones del examen relacionadas

* *Lakeflow Jobs* (16 %): objetivos 4.1 y 4.2.
* *Troubleshooting, Monitoring and Optimization* (10 %): objetivos 6.1 y 6.2.

**Siguiente:** Bloque 18 · Git folders.
