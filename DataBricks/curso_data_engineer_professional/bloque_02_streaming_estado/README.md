# Bloque 2 · Structured Streaming con estado

**Objetivo:** Dominar la semántica de Structured Streaming con estado: checkpoints, watermarks, modos de salida, agregaciones por ventana, `foreachBatch`, joins stream-stream y stream-static, y estado personalizado.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B02_teoria_streaming_estado.ipynb`](B02_teoria_streaming_estado.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B02_guia_teorica.pdf`](B02_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B02_ejercicios.ipynb`](B02_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B02_evaluacion.pdf`](B02_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B02_evaluacion_solucionario.pdf`](B02_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Checkpoints y garantías *exactly-once*; triggers (`availableNow`, `processingTime`, `realTime`).
* Watermarks y ventanas (*tumbling*, *sliding*, *session*); modos `append`, `update` y `complete`.
* `foreachBatch` para escribir con `MERGE` o en varios destinos (idempotencia con `txnVersion`).
* Joins stream-static y stream-stream (con watermark y condición de tiempo).
* Estado personalizado con `transformWithState`.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.12.

**Siguiente:** Bloque 3 · Calidad y deduplicación en plata.
