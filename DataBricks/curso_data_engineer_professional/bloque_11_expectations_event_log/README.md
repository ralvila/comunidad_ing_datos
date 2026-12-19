# Bloque 11 · Expectations, cuarentena y event log

**Objetivo:** Garantizar la calidad dentro de los pipelines declarativos con *expectations* y medirla con el *event log* del pipeline.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B11_teoria_expectations_event_log.ipynb`](B11_teoria_expectations_event_log.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B11_guia_teorica.pdf`](B11_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B11_ejercicios.ipynb`](B11_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B11_evaluacion.pdf`](B11_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B11_evaluacion_solucionario.pdf`](B11_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `EXPECT`, `ON VIOLATION DROP ROW`, `ON VIOLATION FAIL UPDATE`; `expect_all*` en Python.
* Patrón de cuarentena con reglas reutilizables.
* El *event log*: `event_log()`, `flow_progress`, `data_quality`, linaje y errores.
* Seguimiento de la salud del pipeline y de la calidad de datos.

## Secciones del examen relacionadas

* *Data Manipulation* (12 %): objetivos 3.4.
* *Monitoring and Alerting* (10 %): objetivos 4.3.

**Siguiente:** Bloque 12 · Lakeflow Connect y Lakehouse Federation.
