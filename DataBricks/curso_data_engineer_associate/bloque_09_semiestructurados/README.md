# Bloque 9 · Datos semiestructurados, funciones de orden superior y UDF de SQL

**Objetivo:** trabajar con JSON anidado (como texto, `STRUCT` o `VARIANT`), aplanar y transformar arrays, y
encapsular lógica en UDF de SQL gobernadas por Unity Catalog.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B09_teoria_semiestructurados.ipynb`](B09_teoria_semiestructurados.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B09_guia_teorica.pdf`](B09_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 45 min |
| 3 | 🏋️ [`B09_ejercicios.ipynb`](B09_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B09_evaluacion.pdf`](B09_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B09_evaluacion_solucionario.pdf`](B09_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Tipos complejos: `STRUCT`, `ARRAY`, `MAP`; acceso con punto, índices y `get`.
* JSON como texto: operador `:`, `get_json_object`, `from_json` + `schema_of_json`, `to_json`.
* `VARIANT`: `parse_json`, `variant_get`, `try_variant_get`, `schema_of_variant`.
* `explode`, `explode_outer`, `posexplode`, `inline`; `collect_list` y `collect_set`.
* Funciones de orden superior: `transform`, `filter`, `exists`, `forall`, `aggregate`.
* UDF de SQL escalares y de tabla en Unity Catalog; UDF de Python y *pandas UDF*.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): objetivo 2.7.
* *Data Transformation and Modeling* (22 %): objetivo 3.3.

**Siguiente:** Bloque 10 · Limpieza bronce → plata.
