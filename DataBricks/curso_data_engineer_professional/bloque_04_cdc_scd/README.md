# Bloque 4 · CDC y dimensiones lentamente cambiantes con MERGE

**Objetivo:** Procesar un feed de captura de cambios (CDC) con `MERGE`: quedarse con el último cambio por clave, aplicar inserciones, actualizaciones y borrados, y mantener historia con SCD tipo 2.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B04_teoria_cdc_scd.ipynb`](B04_teoria_cdc_scd.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B04_guia_teorica.pdf`](B04_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B04_ejercicios.ipynb`](B04_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B04_evaluacion.pdf`](B04_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B04_evaluacion_solucionario.pdf`](B04_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Qué es CDC y cómo llega un feed (operación, secuencia, antes y después).
* Último registro por clave con `row_number()` o `max_by`.
* `MERGE` con `WHEN MATCHED ... DELETE`, `UPDATE` e `INSERT` en `foreachBatch`.
* SCD tipo 1 y tipo 2 a mano: el truco de la clave de *merge* nula.
* Por qué existen las APIs AUTO CDC (Bloque 10).

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.7.
* *Data Ingestion & Acquisition* (12 %): objetivos 2.2.
* *Data Manipulation* (12 %): objetivos 3.1.

**Siguiente:** Bloque 5 · Change Data Feed, propagación de borrados y purga.
