# Bloque 11 · Capa oro: agregaciones, funciones de ventana y vistas materializadas

**Objetivo:** construir la capa oro: agregaciones y subtotales, `PIVOT`/`UNPIVOT`, funciones de ventana y la
elección entre tablas, vistas, vistas materializadas y streaming tables.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B11_teoria_capa_oro.ipynb`](B11_teoria_capa_oro.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B11_guia_teorica.pdf`](B11_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 45 min |
| 3 | 🏋️ [`B11_ejercicios.ipynb`](B11_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B11_evaluacion.pdf`](B11_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B11_evaluacion_solucionario.pdf`](B11_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ Las vistas materializadas solo existen en Databricks. Si tu workspace no permite crearlas desde un notebook,
> el notebook lo indica y puedes probarlas en el editor SQL.

## Temas

* Capa oro: esquema en estrella (hechos y dimensiones) y agregados.
* `GROUP BY ALL`, `HAVING`, `FILTER`, `count_if`, `max_by`, percentiles, distintos aproximados.
* `ROLLUP`, `CUBE`, `GROUPING SETS` y `grouping()`; `PIVOT` y `UNPIVOT`.
* Funciones de ventana: `row_number`, `rank`, `dense_rank`, `lag`, `lead`, acumulados y medias móviles.
* Vistas, tablas, vistas materializadas (`REFRESH`, `SCHEDULE`) y streaming tables.

## Secciones del examen relacionadas

* *Data Transformation and Modeling* (22 %): objetivos 3.4 y 3.6.

**Siguiente:** Bloque 12 · Databricks SQL: warehouses, consultas, dashboards y alertas.
