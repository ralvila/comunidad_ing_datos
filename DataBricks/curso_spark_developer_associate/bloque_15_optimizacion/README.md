# Bloque 15 · Optimización de rendimiento

**Objetivo:** diagnosticar y corregir los problemas de rendimiento más comunes: leer de más, barajar de más, sesgo,
archivos pequeños, derrames a disco y UDF.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B15_teoria_optimizacion.ipynb`](B15_teoria_optimizacion.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B15_guia_teorica.pdf`](B15_guia_teorica.pdf): guía con diagramas (poda de particiones, sesgo y salting), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B15_ejercicios.ipynb`](B15_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B15_evaluacion.pdf`](B15_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B15_evaluacion_solucionario.pdf`](B15_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Método de optimización y las cinco S: spill, skew, shuffle, storage, serialization.
* Poda de columnas, empuje de predicados (`PushedFilters`) y poda de particiones (`PartitionFilters`).
* Menos shuffles: filtrar antes, broadcast joins, evitar `repartition` innecesarios, agregar antes de unir.
* Sesgo: medirlo, AQE skew join, salting (también para medias), filtrar claves nulas.
* Archivos pequeños: `coalesce`, `repartition` antes de `partitionBy`, `maxRecordsPerFile`, `OPTIMIZE`.
* Funciones de Databricks: data skipping, Z-ORDER, liquid clustering, Photon.

## Secciones del examen relacionadas

* *Troubleshooting and Tuning Apache Spark DataFrame API Applications* (10 %).
* *Apache Spark Architecture and Components* (20 %).

**Siguiente:** Bloque 16 · Depuración y resolución de problemas.
