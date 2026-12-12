# Bloque 21 · Buenas prácticas de desarrollo

**Objetivo:** aplicar estándares profesionales en proyectos PySpark: código limpio, organización, modularidad,
logging, pruebas, documentación y convenciones.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B21_teoria_buenas_practicas.ipynb`](B21_teoria_buenas_practicas.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 2,5 h |
| 2 | 📘 [`B21_guia_teorica.pdf`](B21_guia_teorica.pdf): guía con diagramas (capas del proyecto, `transform`), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B21_ejercicios.ipynb`](B21_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B21_evaluacion.pdf`](B21_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B21_evaluacion_solucionario.pdf`](B21_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Código limpio: alias `F`, nombres, constantes, estilo encadenado.
* Organización de un proyecto: módulos, notebooks que orquestan, configuración, pruebas.
* Modularidad: funciones puras, fábricas de transformaciones, `DataFrame.transform`, `withColumns`.
* Logging con niveles y sin coste oculto; pruebas con `assertDataFrameEqual`; docstrings y tipos.
* Convenciones (PEP 8, `ruff`, `snake_case`, Git) y catálogo de antipatrones.

## Secciones del examen relacionadas

* Transversal: muchas preguntas piden elegir el código correcto o más eficiente (*Developing Apache Spark DataFrame
  API Applications*, *Troubleshooting and Tuning*).

**Siguiente:** Bloque 22 · Simulacros adicionales.
