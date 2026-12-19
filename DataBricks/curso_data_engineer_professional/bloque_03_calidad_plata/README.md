# Bloque 3 · Calidad y deduplicación en plata

**Objetivo:** Llevar datos de bronce a plata con calidad garantizada: restricciones de Delta, cuarentena, deduplicación en streaming e inserciones idempotentes.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B03_teoria_calidad_plata.ipynb`](B03_teoria_calidad_plata.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B03_guia_teorica.pdf`](B03_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B03_ejercicios.ipynb`](B03_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B03_evaluacion.pdf`](B03_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B03_evaluacion_solucionario.pdf`](B03_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Restricciones `NOT NULL` y `CHECK`, y qué pasa cuando fallan en streaming.
* Separar registros válidos e inválidos (cuarentena) en un solo `foreachBatch`.
* Deduplicación: `dropDuplicates`, `dropDuplicatesWithinWatermark` e *insert-only merge*.
* Tipos, fechas y normalización al pasar a plata.

## Secciones del examen relacionadas

* *Data Manipulation* (12 %): objetivos 3.1, 3.4.

**Siguiente:** Bloque 4 · CDC y dimensiones lentamente cambiantes con MERGE.
