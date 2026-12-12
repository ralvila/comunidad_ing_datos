# Bloque 9 · Funciones de Spark SQL

**Objetivo:** dominar las funciones integradas de Spark: texto, expresiones regulares, fechas y horas,
matemáticas, nulos, arrays (con funciones de orden superior), maps, structs y JSON.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B09_teoria_funciones_sql.ipynb`](B09_teoria_funciones_sql.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 4 h |
| 2 | 📘 [`B09_guia_teorica.pdf`](B09_guia_teorica.pdf): guía de consulta rápida con diagramas, notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B09_ejercicios.ipynb`](B09_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B09_evaluacion.pdf`](B09_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B09_evaluacion_solucionario.pdf`](B09_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Funciones integradas frente a UDF; `F.expr` y `selectExpr`.
* Texto: `concat` / `concat_ws`, `substring`, `split`, `lpad`, `instr`, `translate`, `initcap`.
* Expresiones regulares: `rlike`, `regexp_extract`, `regexp_replace`.
* Fechas: `to_date`, `to_timestamp`, `try_to_timestamp`, `date_format`, patrones, `dayofweek`, `datediff`,
  `add_months`, `trunc` / `date_trunc`, zonas horarias.
* Matemáticas y nulos: `round` / `bround`, `ceil`, `floor`, `coalesce`, `nvl`, `nullif`, `try_divide`.
* Arrays: `transform`, `filter`, `exists`, `aggregate`, `flatten`, `array_distinct`, `element_at`.
* Maps y structs: `map_from_entries`, `map_keys`, `element_at`, `withField`.
* JSON: `from_json`, `to_json`, `get_json_object`, `schema_of_json`.

## Secciones del examen relacionadas

* *Using Spark SQL* (20 %).
* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).

**Siguiente:** Bloque 10 · Window functions.
