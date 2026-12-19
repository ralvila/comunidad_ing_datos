# Bloque 14 · Lakeflow Jobs para producción

**Objetivo:** Automatizar ETL con Lakeflow Jobs desde la UI, la API REST y la CLI, con control de flujo, el cómputo adecuado, reintentos, notificaciones y reparación de ejecuciones fallidas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B14_teoria_jobs_avanzado.ipynb`](B14_teoria_jobs_avanzado.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B14_guia_teorica.pdf`](B14_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B14_ejercicios.ipynb`](B14_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B14_evaluacion.pdf`](B14_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B14_evaluacion_solucionario.pdf`](B14_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Definir jobs por UI, JSON de la API 2.2 y CLI.
* Tareas condicionales If/Else, For Each, `Run if`, valores de tareas.
* Cómputo: serverless (estándar o rendimiento), clusters de jobs, tareas de alta memoria, entornos.
* Reintentos, *timeouts*, notificaciones, *repair run* y *parameter overrides*.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.5, 1.9, 1.10.
* *Debugging and Deploying* (10 %): objetivos 8.2.

**Siguiente:** Bloque 15 · Monitoreo de jobs y pipelines y alertas.
