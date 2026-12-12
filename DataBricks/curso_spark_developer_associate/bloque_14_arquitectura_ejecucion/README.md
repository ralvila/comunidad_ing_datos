# Bloque 14 · Arquitectura de ejecución

**Objetivo:** entender qué hace Spark con tu consulta antes y durante la ejecución: Catalyst, planes lógicos y
físicos, shuffles, particiones y Adaptive Query Execution.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B14_teoria_arquitectura_ejecucion.ipynb`](B14_teoria_arquitectura_ejecucion.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B14_guia_teorica.pdf`](B14_guia_teorica.pdf): guía con diagramas (fases de Catalyst, repartition frente a coalesce), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B14_ejercicios.ipynb`](B14_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B14_evaluacion.pdf`](B14_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B14_evaluacion_solucionario.pdf`](B14_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Catalyst: plan sin resolver, analizado, optimizado y físico; generación de código y Photon.
* Reglas de optimización: combinar filtros, plegar constantes, podar columnas, empujar predicados.
* Leer un plan físico: `FileScan`, `HashAggregate` parcial y final, `Exchange`, `Sort`, joins.
* Modos de `explain()`: `simple`, `extended`, `formatted`, `cost`, `codegen`.
* Particiones: `maxPartitionBytes`, `shuffle.partitions`, `spark_partition_id`.
* `repartition`, `coalesce`, `repartitionByRange`.
* Adaptive Query Execution y optimización basada en costes.

## Secciones del examen relacionadas

* *Apache Spark Architecture and Components* (20 %).
* *Troubleshooting and Tuning Apache Spark DataFrame API Applications* (10 %).

**Siguiente:** Bloque 15 · Optimización de rendimiento.
