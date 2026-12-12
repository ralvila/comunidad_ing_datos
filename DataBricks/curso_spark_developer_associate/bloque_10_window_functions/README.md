# Bloque 10 · Window functions

**Objetivo:** calcular valores por fila sobre grupos de filas relacionadas: rankings, top-N por grupo,
comparaciones con el periodo anterior, acumulados, medias móviles y rachas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B10_teoria_window_functions.ipynb`](B10_teoria_window_functions.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B10_guia_teorica.pdf`](B10_guia_teorica.pdf): guía con diagramas (ventana frente a groupBy, marcos), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B10_ejercicios.ipynb`](B10_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B10_evaluacion.pdf`](B10_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B10_evaluacion_solucionario.pdf`](B10_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `Window.partitionBy(...).orderBy(...)` y `F.funcion().over(w)`; SQL `OVER (...)`.
* Ranking: `row_number`, `rank`, `dense_rank`, `percent_rank`, `ntile`, `cume_dist`.
* Analíticas: `lag`, `lead`, `first`, `last`, `nth_value`.
* Marcos: `rowsBetween`, `rangeBetween`, `unboundedPreceding`, `currentRow`, `unboundedFollowing`.
* Marco por defecto (acumulado con `orderBy`) y la trampa de `last`.
* Patrones: top-N por grupo, último registro, crecimiento mensual, media móvil, gaps and islands.
* `QUALIFY` en Databricks y rendimiento (Exchange + Sort + Window).

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).
* *Using Spark SQL* (20 %).

**Siguiente:** Bloque 11 · Spark SQL.
