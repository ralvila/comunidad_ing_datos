# Bloque 1 · Ingesta en bronce: multiplex, Auto Loader y formatos

**Objetivo:** Diseñar la capa bronce de un lakehouse de producción: decidir entre singleplex y multiplex, leer de buses de mensajes, configurar Auto Loader para que la ingesta sea fiable y elegir cómo leer cada formato.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B01_teoria_ingesta_bronce.ipynb`](B01_teoria_ingesta_bronce.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B01_guia_teorica.pdf`](B01_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B01_ejercicios.ipynb`](B01_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B01_evaluacion.pdf`](B01_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B01_evaluacion_solucionario.pdf`](B01_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Patrones de ingesta en bronce: singleplex y multiplex.
* Buses de mensajes: Kafka, Kinesis, Event Hubs y Pub/Sub; esquema de la fuente Kafka.
* Auto Loader para producción: `schemaLocation`, *schema hints*, modos de evolución, `_rescued_data`, eventos de archivos, límites por lote.
* Formatos: Delta, Parquet, JSON, CSV, `binaryFile` e Iceberg.
* De bronce multiplex a plata: filtrar por tema y aplicar `from_json` en streaming.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.4.
* *Data Ingestion & Acquisition* (12 %): objetivos 2.1.

**Siguiente:** Bloque 2 · Structured Streaming con estado.
