# Bloque 16 · Depuración y resolución de problemas

**Objetivo:** leer errores de Spark con soltura, reconocer los más frecuentes y aislar la causa de un problema con la
Spark UI, los logs y pruebas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B16_teoria_depuracion.ipynb`](B16_teoria_depuracion.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B16_guia_teorica.pdf`](B16_guia_teorica.pdf): guía con diagramas (anatomía de un error, dividir el pipeline), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B16_ejercicios.ipynb`](B16_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B16_evaluacion.pdf`](B16_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B16_evaluacion_solucionario.pdf`](B16_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Anatomía de un error: traceback de Python, clase de error, SQLSTATE, stack de la JVM; `PySparkException`.
* Errores frecuentes: `UNRESOLVED_COLUMN`, `AMBIGUOUS_REFERENCE`, `PATH_NOT_FOUND`, `NUM_COLUMNS_MISMATCH`...
* Modo ANSI de Spark 4 y funciones `try_cast`, `try_divide`, `try_to_timestamp`...
* Errores en UDF (`PythonException`), memoria del driver y de los ejecutores, serialización.
* Spark UI, logs y `logging`.
* Técnicas de aislamiento y pruebas con `assertDataFrameEqual`.

## Secciones del examen relacionadas

* *Troubleshooting and Tuning Apache Spark DataFrame API Applications* (10 %).

**Siguiente:** Bloque 17 · Structured Streaming.
