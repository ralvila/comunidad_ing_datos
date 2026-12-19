# Bloque 18 · Optimización II: Query Profile, Spark UI y caché

**Objetivo:** Encontrar y resolver cuellos de botella con Query Profile, Spark UI, logs y tablas del sistema, y aprovechar la caché de disco.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B18_teoria_optimizacion_consultas.ipynb`](B18_teoria_optimizacion_consultas.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B18_guia_teorica.pdf`](B18_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B18_ejercicios.ipynb`](B18_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B18_evaluacion.pdf`](B18_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B18_evaluacion_solucionario.pdf`](B18_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Leer un plan: `EXPLAIN`, Query Profile, métricas de *pruning*.
* Joins (broadcast, sort-merge, shuffle hash), AQE, *skew* y *spill*.
* Caché de disco (Delta cache) frente a la caché de Spark.
* Diagnóstico: Spark UI, logs del cluster, tablas del sistema.

## Secciones del examen relacionadas

* *Cost & Performance Optimization* (15 %): objetivos 5.3, 5.5.
* *Debugging and Deploying* (10 %): objetivos 8.1.

**Siguiente:** Bloque 19 · Pruebas de pipelines de datos.
