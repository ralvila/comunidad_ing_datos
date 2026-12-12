# Bloque 12 · UDF, Pandas UDF y Apache Arrow

**Objetivo:** saber cuándo escribir tus propias funciones, cómo hacerlo bien (tipos, nulos) y cómo elegir entre UDF
de Python, funciones SQL y Pandas UDF con Apache Arrow.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B12_teoria_udf_pandas_udf.ipynb`](B12_teoria_udf_pandas_udf.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B12_guia_teorica.pdf`](B12_guia_teorica.pdf): guía con diagramas (viaje de los datos, orden de preferencia), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B12_ejercicios.ipynb`](B12_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B12_evaluacion.pdf`](B12_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B12_evaluacion_solucionario.pdf`](B12_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Coste de una UDF: serialización, caja negra para Catalyst, sin Photon.
* `F.udf` y `@F.udf`: tipo de retorno (por defecto `string`), tipo incorrecto → `null`, control de `None`.
* `spark.udf.register` y funciones SQL (`CREATE [TEMPORARY] FUNCTION ... RETURN`).
* Apache Arrow: `toPandas`, `createDataFrame(pandas)`, configuraciones, `useArrow=True`.
* Pandas UDF: Series → Series, Iterator, Series → escalar; la trampa de los lotes.
* `applyInPandas`, `mapInPandas`, `cogroup`; UDTF de Python.
* Plan físico: `BatchEvalPython` y `ArrowEvalPython`; filtros que no se empujan.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).
* *Using Pandas API on Apache Spark* (5 %): Arrow y pandas.

**Siguiente:** Bloque 13 · Caché, persistencia y variables compartidas.
