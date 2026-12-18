# Bloque 4 · Bases de datos, tablas y vistas (+ Spark SQL y PySpark esencial)

**Objetivo:** saber dónde viven los datos en Unity Catalog, crear esquemas, tablas gestionadas y externas y todos
los tipos de vistas, y escribir la misma lógica en SQL y en PySpark de forma segura (consultas parametrizadas).

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B04_teoria_tablas_vistas.ipynb`](B04_teoria_tablas_vistas.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B04_guia_teorica.pdf`](B04_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B04_ejercicios.ipynb`](B04_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B04_evaluacion.pdf`](B04_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B04_evaluacion_solucionario.pdf`](B04_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Espacio de nombres de tres niveles (`catalogo.esquema.objeto`), `USE CATALOG`, `USE SCHEMA`.
* Esquemas: crear, comentar, `MANAGED LOCATION`, `DROP SCHEMA ... CASCADE`.
* Tablas gestionadas y externas: qué borra `DROP TABLE`, `UNDROP`.
* Opciones al crear tablas: comentarios, columnas generadas e identidad, `DEFAULT`, `TBLPROPERTIES`, `INSERT ... BY NAME`.
* Vistas persistentes, temporales, temporales globales y materializadas.
* Spark SQL y la API de DataFrames: el mismo plan, cómo pasar de uno a otro.
* Consultas parametrizadas (`:param`, `args=`) e `IDENTIFIER`; inyección de SQL.
* Metadatos: `SHOW`, `DESCRIBE`, `information_schema` y Catalog Explorer.

## Secciones del examen relacionadas

* *Data Transformation and Modeling* (22 %): crear tablas y vistas, SQL y PySpark.
* *Data Governance and Security* (15 %): tablas gestionadas y externas (se amplía en el Bloque 22).

**Siguiente:** Bloque 5 · Consultar archivos e ingesta por lotes.
