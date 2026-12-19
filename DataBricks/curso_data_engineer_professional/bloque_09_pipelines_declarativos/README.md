# Bloque 9 · Lakeflow Spark Declarative Pipelines para producción

**Objetivo:** Diseñar pipelines declarativos de producción: elegir entre streaming tables y vistas materializadas, combinar Auto Loader, flujos y vistas, y decidir cuándo usar pipelines o Structured Streaming.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B09_teoria_pipelines_declarativos.ipynb`](B09_teoria_pipelines_declarativos.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B09_guia_teorica.pdf`](B09_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B09_ejercicios.ipynb`](B09_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B09_evaluacion.pdf`](B09_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B09_evaluacion_solucionario.pdf`](B09_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Streaming tables, vistas materializadas y vistas temporales: latencia, costo y refresco.
* Refresco incremental de vistas materializadas (Enzyme) y *full refresh*.
* Auto Loader dentro de un pipeline; `append_flow` y varios orígenes hacia una tabla.
* Pipelines declarativos frente a Structured Streaming; modos *triggered* y *continuous*.
* Parámetros, entornos de desarrollo y producción, `pyspark.pipelines`.

## Secciones del examen relacionadas

* *Developing Code for Data Processing using Python and SQL* (23 %): objetivos 1.4, 1.6, 1.8.

**Siguiente:** Bloque 10 · AUTO CDC: SCD tipo 1 y 2 declarativo.
