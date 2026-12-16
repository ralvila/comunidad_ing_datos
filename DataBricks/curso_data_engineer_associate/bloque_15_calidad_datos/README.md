# Bloque 15 · Calidad de datos: reglas, cuarentena, restricciones y expectativas

**Objetivo:** medir y garantizar la calidad de los datos con reglas SQL, cuarentena, restricciones de Delta, schema
enforcement y expectativas de los pipelines declarativos.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B15_teoria_calidad_datos.ipynb`](B15_teoria_calidad_datos.ipynb): teoría, ejemplos ejecutables y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B15_guia_teorica.pdf`](B15_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 40 min |
| 3 | 🏋️ [`B15_ejercicios.ipynb`](B15_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1,5 h |
| 4 | 📝 [`B15_evaluacion.pdf`](B15_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B15_evaluacion_solucionario.pdf`](B15_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Dimensiones de la calidad y perfilado.
* Reglas medibles, patrón de cuarentena e integridad referencial.
* Restricciones de Delta (`NOT NULL`, `CHECK`) y claves informativas de Unity Catalog.
* Schema enforcement y `mergeSchema`.
* Expectativas: warn, `DROP ROW`, `FAIL UPDATE`, `expect_all*`; monitoreo de calidad.

## Secciones del examen relacionadas

* *Data Transformation and Modeling* (22 %): objetivos 3.1 y 3.7.

**Siguiente:** Bloque 16 · Lakeflow Jobs I.
