# Bloque 5 · Transformaciones básicas de DataFrames

**Objetivo:** dominar las transformaciones de todos los días: seleccionar, renombrar, convertir tipos,
agregar y eliminar columnas, filtrar, ordenar, eliminar duplicados, manejar nulos y calcular estadísticas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B05_teoria_transformaciones_basicas.ipynb`](B05_teoria_transformaciones_basicas.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B05_guia_teorica.pdf`](B05_guia_teorica.pdf): guía con mapa de operaciones, tablas de verdad de nulos, notas al pie | 1 h |
| 3 | 🏋️ [`B05_ejercicios.ipynb`](B05_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B05_evaluacion.pdf`](B05_evaluacion.pdf): 23 preguntas tipo examen | 45 min |
| 5 | ✅ [`B05_evaluacion_solucionario.pdf`](B05_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `select`, `selectExpr`, `alias`, `colRegex`.
* `withColumnRenamed`, `withColumnsRenamed`, `toDF` (y por qué no fallan con columnas inexistentes).
* `cast`, `try_cast` y el modo ANSI de Spark 4.
* `withColumn`, `withColumns`, `lit`, `drop`.
* `filter`/`where`, `&` `|` `~`, `isin`, `between`, `like`, `rlike`, `isNull`.
* `orderBy`/`sort`, nulos primero o al final, `sortWithinPartitions`.
* `distinct`, `dropDuplicates`.
* Nulos: `dropna(how, thresh, subset)`, `fillna`, `na.replace`, `coalesce`, `<=>`.
* Estadísticas: `describe`, `summary`, `approxQuantile`, `corr`, `crosstab`, `sample`.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).

**Siguiente:** Bloque 6 · Transformaciones avanzadas.
