# Bloque 13 · Arquitectura multi-hop de punta a punta

**Objetivo:** construir un flujo incremental completo archivos → bronce → plata → oro, aplicar cambios CDC como SCD
tipo 1 (y ver el tipo 2), y propagar cambios con Change Data Feed.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B13_teoria_multi_hop.ipynb`](B13_teoria_multi_hop.ipynb): teoría, flujo ejecutable de punta a punta y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B13_guia_teorica.pdf`](B13_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 40 min |
| 3 | 🏋️ [`B13_ejercicios.ipynb`](B13_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1,5 h |
| 4 | 📝 [`B13_evaluacion.pdf`](B13_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B13_evaluacion_solucionario.pdf`](B13_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Saltos incrementales e idempotentes con checkpoints y `availableNow`.
* Upsert desde streaming con `foreachBatch` + `MERGE`.
* CDC: último cambio por clave, control de orden por secuencia, borrados; SCD tipo 1 y tipo 2.
* Change Data Feed: `delta.enableChangeDataFeed`, `table_changes`, `readChangeFeed`.
* Capa oro recalculada o incremental; reprocesamiento y orquestación.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): objetivo 2.1.
* *Data Transformation and Modeling* (22 %): objetivos 3.1, 3.4 y 3.6.

**Siguiente:** Bloque 14 · Lakeflow Spark Declarative Pipelines.
