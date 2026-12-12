# Bloque 11 · Spark SQL

**Objetivo:** usar SQL dentro de Spark con soltura: vistas temporales, SQL sobre archivos, CTE, operaciones de
conjuntos, consultas parametrizadas, tablas gestionadas y externas, vistas permanentes y la API del catálogo.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B11_teoria_spark_sql.ipynb`](B11_teoria_spark_sql.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B11_guia_teorica.pdf`](B11_guia_teorica.pdf): guía con diagramas (alcance de vistas, tablas gestionadas y externas), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B11_ejercicios.ipynb`](B11_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B11_evaluacion.pdf`](B11_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B11_evaluacion_solucionario.pdf`](B11_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* `spark.sql`, `createOrReplaceTempView`, vistas temporales globales (`global_temp`).
* SQL directo sobre archivos: ``parquet.`ruta` ``, ``csv.`ruta` ``.
* `HAVING`, CTE (`WITH`), subconsultas escalares, `EXISTS` / `NOT EXISTS` y la trampa de `NOT IN` con nulos.
* `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`.
* Consultas parametrizadas (`:nombre`, `?`) e `IDENTIFIER`.
* `CREATE TABLE AS SELECT`, `INSERT INTO`, `DESCRIBE EXTENDED`, tablas gestionadas frente a externas, `CREATE VIEW`.
* API del catálogo: `spark.catalog.tableExists`, `listTables`, `spark.table`; nombres de tres niveles en Unity Catalog.
* SQL y DataFrames producen el mismo plan (Catalyst).

## Secciones del examen relacionadas

* *Using Spark SQL* (20 %).
* *Apache Spark Architecture and Components* (20 %): catálogo y planes.

**Siguiente:** Bloque 12 · UDF, Pandas UDF y Arrow.
