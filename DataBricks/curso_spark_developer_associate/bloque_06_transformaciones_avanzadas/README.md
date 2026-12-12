# Bloque 6 · Transformaciones avanzadas

**Objetivo:** resumir y combinar datos: agrupaciones, funciones de agregación, agregaciones condicionales, tablas
dinámicas, subtotales, uniones de DataFrames, distintos, estadísticas y expresiones condicionales.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B06_teoria_transformaciones_avanzadas.ipynb`](B06_teoria_transformaciones_avanzadas.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B06_guia_teorica.pdf`](B06_guia_teorica.pdf): guía con diagramas de union y rollup/cube, notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B06_ejercicios.ipynb`](B06_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B06_evaluacion.pdf`](B06_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B06_evaluacion_solucionario.pdf`](B06_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `groupBy` → `GroupedData` → `agg` (con columnas o con diccionario).
* Funciones de agregación: `count`, `sum`, `avg`, `max_by`, `collect_list`/`collect_set`, `percentile_approx`.
* Agregaciones condicionales con `sum(when(...))`, `count(when(...))` y `count_if`.
* `pivot`, `rollup`, `cube` y `grouping`.
* `union`, `unionByName(allowMissingColumns)`, `intersect`, `subtract`, `exceptAll`.
* `distinct`, `countDistinct`, `approx_count_distinct`.
* Estadísticas: `stddev`, `variance`, `corr`, `skewness`.
* Expresiones: `when`/`otherwise`, `expr` con `CASE`, `greatest`, `least`, `try_divide`.
* `DataFrame.transform` para pipelines reutilizables.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).

**Siguiente:** Bloque 7 · Joins.
