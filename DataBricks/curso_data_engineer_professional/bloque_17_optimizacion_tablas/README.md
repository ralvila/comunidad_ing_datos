# Bloque 17 · Optimización I: diseño y mantenimiento de tablas

**Objetivo:** Reducir el mantenimiento y el costo con tablas gestionadas, optimización predictiva y liquid clustering, y elegir la distribución física adecuada para cada patrón de acceso.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B17_teoria_optimizacion_tablas.ipynb`](B17_teoria_optimizacion_tablas.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B17_guia_teorica.pdf`](B17_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B17_ejercicios.ipynb`](B17_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B17_evaluacion.pdf`](B17_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B17_evaluacion_solucionario.pdf`](B17_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* El registro de transacciones: commits, checkpoints, estadísticas.
* Particiones, ZORDER y liquid clustering (`CLUSTER BY`, `AUTO`, `FULL`).
* Deletion vectors, *auto optimize*, compactación, tamaño de archivo.
* Tablas gestionadas y optimización predictiva; Delta e Iceberg.

## Secciones del examen relacionadas

* *Cost & Performance Optimization* (15 %): objetivos 5.1, 5.2, 5.6.
* *Data Modeling* (5 %): objetivos 9.1.

**Siguiente:** Bloque 18 · Optimización II: Query Profile, Spark UI y caché.
