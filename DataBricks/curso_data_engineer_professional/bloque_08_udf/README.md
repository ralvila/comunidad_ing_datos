# Bloque 8 · UDF: Python, Pandas y Unity Catalog

**Objetivo:** Escribir UDF solo cuando hacen falta y en su forma más eficiente: UDF de Python, Pandas UDF (vectorizadas), `applyInPandas` por grupos y funciones SQL y Python registradas en Unity Catalog.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B08_teoria_udf.ipynb`](B08_teoria_udf.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B08_guia_teorica.pdf`](B08_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B08_ejercicios.ipynb`](B08_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B08_evaluacion.pdf`](B08_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B08_evaluacion_solucionario.pdf`](B08_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Por qué las UDF de Python son lentas y cuándo evitarlas.
* UDF de Python con Arrow, Pandas UDF (Series → Series, iterador, agregación).
* `applyInPandas` y `mapInPandas`.
* Funciones en Unity Catalog: `CREATE FUNCTION ... RETURN` (SQL) y `LANGUAGE PYTHON`, permisos `EXECUTE`.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.3.

**Siguiente:** Bloque 9 · Lakeflow Spark Declarative Pipelines para producción.
