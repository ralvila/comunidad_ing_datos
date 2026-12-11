# Bloque 1 · Fundamentos de Big Data y Apache Spark

**Objetivo:** comprender los conceptos fundamentales del ecosistema moderno de datos y el
contexto en el que se usan Apache Spark y Databricks.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B01_teoria_fundamentos.ipynb`](B01_teoria_fundamentos.ipynb): teoría, ejemplos y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B01_guia_teorica.pdf`](B01_guia_teorica.pdf): guía de lectura con diagramas, glosario y bibliografía | 1 h |
| 3 | 📝 [`B01_evaluacion.pdf`](B01_evaluacion.pdf): 25 preguntas tipo examen con solucionario | 50 min |

## Temas

* Ecosistema de datos: roles, OLTP/OLAP, Data Warehouse, Data Lake, Lakehouse, ETL/ELT, batch/streaming, Medallion.
* Big Data: las 5 V, tipos de datos, escalado vertical vs horizontal.
* Computación distribuida: cluster, nodos, particiones, tareas, paralelismo, tolerancia a fallos, de MapReduce a Spark.
* ¿Por qué Spark? Ventajas y **retos** (tema explícito del examen).
* Ecosistema Spark: Core, SQL/DataFrames, Structured Streaming, MLlib, GraphX, Pandas API on Spark, Spark Connect. RDD vs DataFrame vs Dataset.
* Introducción a Databricks: workspace, compute, runtime, Delta Lake, Unity Catalog, Free Edition, `display()` vs `show()`.
* Primer contacto con PySpark: transformaciones vs acciones, lazy evaluation, `explain()`.

## Secciones del examen relacionadas

* *Apache Spark Architecture and Components* (20 %): ventajas y retos, componentes, módulos, lazy evaluation.
* Introduce conceptos que se profundizan en los Bloques 2, 14 y 15.

**Siguiente:** Bloque 2 · Arquitectura de Apache Spark.
