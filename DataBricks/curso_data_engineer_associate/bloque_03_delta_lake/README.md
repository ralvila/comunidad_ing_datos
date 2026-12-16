# Bloque 3 · Delta Lake a fondo

**Objetivo:** dominar el formato de todas las tablas del *lakehouse*: el registro de transacciones, las operaciones
DML y `MERGE`, el historial y el *time travel*, el esquema y las restricciones, la distribución de archivos y el
mantenimiento.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B03_teoria_delta_lake.ipynb`](B03_teoria_delta_lake.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B03_guia_teorica.pdf`](B03_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B03_ejercicios.ipynb`](B03_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B03_evaluacion.pdf`](B03_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B03_evaluacion_solucionario.pdf`](B03_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* El registro de transacciones (`_delta_log`) y las garantías ACID.
* Crear tablas: CTAS, definición explícita, PySpark, tablas por ruta.
* `INSERT`, `UPDATE`, `DELETE`, `MERGE` (upsert, `WHEN NOT MATCHED BY SOURCE`) y cargas idempotentes.
* `DESCRIBE HISTORY`, *time travel* (`VERSION AS OF`, `TIMESTAMP AS OF`) y `RESTORE`.
* *Schema enforcement*, `mergeSchema`, `overwriteSchema`, restricciones `NOT NULL` y `CHECK`.
* `OPTIMIZE`, Z-order, **liquid clustering** (`CLUSTER BY`, `AUTO`) y particionado.
* `VACUUM`, *deletion vectors* y optimización predictiva.
* `DEEP CLONE` y `SHALLOW CLONE`.

## Secciones del examen relacionadas

* *Databricks Intelligence Platform* (6 %): Delta Lake como base del *lakehouse*.
* *Data Transformation and Modeling* (22 %): DML y `MERGE`.
* *Troubleshooting, Monitoring and Optimization* (10 %): liquid clustering y optimización predictiva (se amplía en el Bloque 21).

**Siguiente:** Bloque 4 · Bases de datos, tablas y vistas.
