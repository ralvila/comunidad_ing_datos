# Bloque 4 · DataFrames y datos distribuidos

**Objetivo:** comprender el modelo de datos de Spark: DataFrames, filas, columnas, tipos, schemas, creación,
lectura, exploración y estructuras complejas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B04_teoria_dataframes.ipynb`](B04_teoria_dataframes.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B04_guia_teorica.pdf`](B04_guia_teorica.pdf): guía con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B04_ejercicios.ipynb`](B04_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B04_evaluacion.pdf`](B04_evaluacion.pdf): 24 preguntas tipo examen | 50 min |
| 5 | ✅ [`B04_evaluacion_solucionario.pdf`](B04_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* DataFrame: distribuido, inmutable, perezoso y con schema; comparación con pandas y RDD.
* `Row` y `Column`: formas de referenciar columnas y sus trampas (`df.count`).
* Tipos de datos: enteros, decimales, fechas, timestamps, complejos; inferencia desde Python.
* Schemas con `StructType`/`StructField` y DDL; `printSchema`, `schema`, `dtypes`, `columns`.
* Crear DataFrames desde tuplas, diccionarios, `Row`, pandas y `spark.range`.
* Leer con `inferSchema` o con schema explícito.
* Explorar: `show`, `describe`, `summary`, `count`, `take`, `limit`.
* Estructuras complejas: `struct`, `array`, `map`, `explode`, modo ANSI.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).

**Siguiente:** Bloque 5 · Transformaciones básicas.
