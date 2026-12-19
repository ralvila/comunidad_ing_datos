# Bloque 7 · VARIANT y funciones de IA

**Objetivo:** Modelar y consultar datos semiestructurados con el tipo VARIANT y enriquecer pipelines con funciones de IA como `ai_query`.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B07_teoria_variant_ia.ipynb`](B07_teoria_variant_ia.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B07_guia_teorica.pdf`](B07_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B07_ejercicios.ipynb`](B07_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B07_evaluacion.pdf`](B07_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B07_evaluacion_solucionario.pdf`](B07_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* El tipo `VARIANT`: `parse_json`, `try_parse_json`, `variant_get`, `try_variant_get`, sintaxis `:`.
* VARIANT frente a STRING JSON y a STRUCT: rendimiento, evolución, *shredding*.
* `schema_of_variant`, `variant_explode` y conversión a columnas.
* Funciones de IA: `ai_query`, `ai_classify`, `ai_extract`, `ai_mask` en lotes y pipelines.

## Secciones del examen relacionadas

* *Data Manipulation* (12 %): objetivos 3.2, 3.3.

**Siguiente:** Bloque 8 · UDF: Python, Pandas y Unity Catalog.
