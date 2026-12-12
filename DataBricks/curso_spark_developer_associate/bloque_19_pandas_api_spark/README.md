# Bloque 19 · Pandas API on Spark

**Objetivo:** usar la API de pandas sobre datos distribuidos con `pyspark.pandas`: leer, transformar, agrupar,
convertir entre pandas, pandas-on-Spark y Spark DataFrame, y conocer el índice, las opciones y las diferencias con
pandas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B19_teoria_pandas_api_spark.ipynb`](B19_teoria_pandas_api_spark.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 2,5 h |
| 2 | 📘 [`B19_guia_teorica.pdf`](B19_guia_teorica.pdf): guía con diagramas (conversiones, tipos de índice), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B19_ejercicios.ipynb`](B19_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B19_evaluacion.pdf`](B19_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B19_evaluacion_solucionario.pdf`](B19_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Qué es `pyspark.pandas` (antes Koalas) y cuándo usarlo.
* Lectura (`ps.read_*`), operaciones habituales, `merge`, `pivot_table`, accesores `.str` y `.spark`, `ps.sql`.
* Tipos de índice por defecto y `index_col`.
* Conversiones `to_spark`, `pandas_api`, `from_pandas`, `to_pandas`.
* Opciones (`compute.default_index_type`, `compute.ops_on_diff_frames`...) y `ps.option_context`.
* `apply_batch`, `transform_batch` y `groupby().apply`.

> ⚠️ **Spark 4:** pandas API on Spark aún no admite bien el modo ANSI (activo por defecto). Los notebooks lo
> desactivan en la sesión y lo restauran al final. En local, Spark 4.0 necesita `pandas>=2.2,<3`.

## Secciones del examen relacionadas

* *Using Pandas API on Spark* (5 %).

**Siguiente:** Bloque 20 · Desarrollo en Databricks.
