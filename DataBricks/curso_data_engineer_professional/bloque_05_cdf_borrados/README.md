# Bloque 5 · Change Data Feed, propagación de borrados y purga

**Objetivo:** Usar el Change Data Feed de Delta para propagar cambios de fila (incluidos borrados) entre capas, y diseñar la purga de datos para cumplir reglas de retención y derecho al olvido.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B05_teoria_cdf_borrados.ipynb`](B05_teoria_cdf_borrados.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B05_guia_teorica.pdf`](B05_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B05_ejercicios.ipynb`](B05_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B05_evaluacion.pdf`](B05_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B05_evaluacion_solucionario.pdf`](B05_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Activar CDF y leerlo: `table_changes`, `readChangeFeed`, `_change_type`, `_commit_version`.
* Propagar actualizaciones y borrados de plata a oro.
* Solicitudes de borrado (derecho al olvido) en cascada.
* Purga física: *deletion vectors*, `REORG TABLE ... APPLY (PURGE)`, `VACUUM` y retención del log.

## Secciones del examen relacionadas

* *Cost & Performance Optimization* (15 %): objetivos 5.4.
* *Ensuring Data Security and Compliance* (8 %): objetivos 6.5.

**Siguiente:** Bloque 6 · Ventanas, joins y agregaciones avanzadas.
