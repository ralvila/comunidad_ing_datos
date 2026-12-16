# Bloque 20 · Monitoreo y diagnóstico de jobs y consultas

**Objetivo:** encontrar qué falló, por qué y desde cuándo: historial de ejecuciones con tablas del sistema, estado
del job y grafo de tareas, Spark UI y Query Profile (*skew*, *shuffle*, *spill*), errores de arranque, librerías y
memoria, y notificaciones.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B20_teoria_monitoreo.ipynb`](B20_teoria_monitoreo.ipynb): teoría, análisis de un mes de historial de jobs y del sesgo de una tabla, y 4 ejercicios resueltos | 2 h |
| 2 | 📘 [`B20_guia_teorica.pdf`](B20_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B20_ejercicios.ipynb`](B20_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B20_evaluacion.pdf`](B20_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B20_evaluacion_solucionario.pdf`](B20_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ El historial es simulado con la misma estructura que `system.lakeflow.job_run_timeline` y
> `job_task_run_timeline`, para que los resultados sean iguales para todos. Si tu workspace tiene acceso a las tablas
> del sistema, el notebook también te muestra las reales.

## Temas

* Dónde mirar: Runs, detalle de la ejecución, Query Profile, Spark UI, logs y tablas del sistema.
* Tasa de fallo, códigos de terminación, reintentos, tendencias de duración y rachas de fallos con SQL.
* Errores de OOM, librerías, arranque, permisos y esquema.
* *Skew*, *shuffle* y *spill*: cómo se ven y cómo medirlos.
* Notificaciones, reglas de salud (`RUN_DURATION_SECONDS`) y `timeout_seconds`.

## Secciones del examen relacionadas

* *Troubleshooting, Monitoring and Optimization* (10 %): objetivos 6.1, 6.2, 6.3 y 6.5.

**Siguiente:** Bloque 21 · Optimización.
