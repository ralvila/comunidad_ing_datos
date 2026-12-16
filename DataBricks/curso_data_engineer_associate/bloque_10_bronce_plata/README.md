# Bloque 10 · Limpieza bronce → plata: tipos, nulos, duplicados, *joins* y uniones

**Objetivo:** convertir datos crudos (bronce) en datos limpios y confiables (plata): perfilar, tipar, tratar nulos y
duplicados, unir y apilar tablas, y separar los registros inválidos en cuarentena.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B10_teoria_bronce_plata.ipynb`](B10_teoria_bronce_plata.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B10_guia_teorica.pdf`](B10_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 45 min |
| 3 | 🏋️ [`B10_ejercicios.ipynb`](B10_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B10_evaluacion.pdf`](B10_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B10_evaluacion_solucionario.pdf`](B10_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Bronce, plata y oro: qué cambia en cada capa.
* Perfilado: `summary`, `count_if`, nulos por columna.
* Texto, tipos y fechas: `trim`, `lower`, `try_cast`, `try_to_timestamp`, varios formatos con `coalesce`.
* Nulos: `IS NULL`, `coalesce`, `nullif`, `fillna`, `dropna`.
* Duplicados: `distinct`, `dropDuplicates`, `row_number`, `QUALIFY`.
* *Joins*: `inner`, `left`, `full`, `semi`, `anti`, `cross`, *broadcast* e igualdad *null-safe* (`<=>`).
* Uniones: `UNION`, `UNION ALL`, `unionByName`, `INTERSECT`, `EXCEPT`.
* `ALTER TABLE` (añadir, renombrar y borrar columnas) y cuarentena.

## Secciones del examen relacionadas

* *Data Transformation and Modeling* (22 %): objetivos 3.1, 3.2, 3.3 y 3.4.

**Siguiente:** Bloque 11 · Capa oro: agregaciones, ventanas y vistas materializadas.
