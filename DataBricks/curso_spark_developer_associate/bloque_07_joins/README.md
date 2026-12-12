# Bloque 7 · Joins

**Objetivo:** combinar DataFrames con joins: tipos de join, columnas ambiguas, claves nulas, semi y anti joins,
joins por rangos y self joins, estrategias de ejecución (broadcast, sort-merge) y sesgo de datos.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B07_teoria_joins.ipynb`](B07_teoria_joins.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B07_guia_teorica.pdf`](B07_guia_teorica.pdf): guía con diagramas de Venn y de estrategias, notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B07_ejercicios.ipynb`](B07_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B07_evaluacion.pdf`](B07_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B07_evaluacion_solucionario.pdf`](B07_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `join(otro, on, how)`: clave por nombre, lista de nombres o expresión.
* `inner`, `left`, `right`, `full`, `left_semi`, `left_anti`, `cross` / `crossJoin`.
* Columnas ambiguas: alias de DataFrame, `df["col"]`, renombrar antes.
* Claves nulas, `eqNullSafe` (`<=>`) y la trampa de `NOT IN`.
* Varias claves, joins no equi (rangos) y self joins.
* Estrategias: broadcast hash, sort-merge, shuffled hash, nested loop; `F.broadcast` y hints.
* Sesgo de datos: AQE skew join y salting.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).
* *Troubleshooting and Tuning Apache Spark DataFrame API Applications* (10 %).

**Siguiente:** Bloque 8 · Lectura y escritura de datos.
