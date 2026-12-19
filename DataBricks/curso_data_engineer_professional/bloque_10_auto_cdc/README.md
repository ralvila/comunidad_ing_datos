# Bloque 10 · AUTO CDC: SCD tipo 1 y 2 declarativo

**Objetivo:** Implementar CDC con las APIs AUTO CDC de los pipelines declarativos: SCD tipo 1 y 2, borrados, eventos desordenados y CDC a partir de *snapshots*.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B10_teoria_auto_cdc.ipynb`](B10_teoria_auto_cdc.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B10_guia_teorica.pdf`](B10_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B10_ejercicios.ipynb`](B10_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B10_evaluacion.pdf`](B10_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B10_evaluacion_solucionario.pdf`](B10_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `AUTO CDC INTO` (SQL) y `dp.create_auto_cdc_flow` (Python).
* `KEYS`, `SEQUENCE BY`, `APPLY AS DELETE WHEN`, `COLUMNS * EXCEPT`, `STORED AS SCD TYPE 2`.
* `TRACK HISTORY ON`, columnas `__START_AT` y `__END_AT`.
* `create_auto_cdc_from_snapshot_flow` y destinos Delta o Iceberg.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.7.
* *Data Ingestion & Acquisition* (12 %): objetivos 2.2.

**Siguiente:** Bloque 11 · Expectations, cuarentena y event log.
