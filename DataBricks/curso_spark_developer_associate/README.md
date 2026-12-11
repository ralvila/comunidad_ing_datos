# Curso: Databricks Certified Associate Developer for Apache Spark

Material de estudio, en español, para preparar desde cero la certificación
**Databricks Certified Associate Developer for Apache Spark**. Está pensado para personas que
nunca han usado Spark ni Databricks.

Cada bloque trae tres piezas:

| Pieza | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** (`.ipynb`) | Explicación detallada, ejemplos ejecutables, buenas y malas prácticas, tips y ejercicios de 4 niveles (🟢 fácil, 🟡 medio, 🔴 difícil, 🟣 súper difícil) con soluciones explicadas. Se ejecuta en Databricks. |
| 📘 **Guía teórica** (`.pdf`) | La misma teoría para leer y repasar, con diagramas, glosario y bibliografía para profundizar. |
| 📝 **Evaluación** (`.pdf` y/o notebook) | Preguntas tipo examen con hoja de respuestas y solucionario explicado. |

## 🚀 Cómo empezar

1. Lee [`00_inicio/README.md`](00_inicio/README.md): explica cómo crear tu cuenta gratuita de
   Databricks e importar este repositorio.
2. Sigue los bloques **en orden**. Dentro de cada bloque: notebook → guía PDF → evaluación.
3. Al final, presenta los simulacros completos del Bloque 22.

## 📋 Sobre el examen (guía oficial de agosto de 2026)

* 45 preguntas puntuadas de opción múltiple (puede haber hasta 10 adicionales sin puntaje).
* 90 minutos · 200 USD · en inglés · **todo el código está en Python**.
* Vigencia de 2 años. Se recomiendan 6 meses de experiencia con Spark.

| Sección del examen | Peso | Bloques del curso |
|---|---|---|
| Apache Spark Architecture and Components | 20 % | 1, 2, 13, 14 |
| Using Spark SQL | 20 % | 8, 11 |
| Developing Apache Spark DataFrame/Dataset API Applications | 30 % | 4, 5, 6, 7, 8, 9, 10, 12, 13 |
| Troubleshooting and Tuning | 10 % | 14, 15, 16 |
| Structured Streaming | 10 % | 17 |
| Using Spark Connect to Deploy Applications | 5 % | 3, 18 |
| Using Pandas API on Spark | 5 % | 12, 19 |

Fuente: [Exam Guide, agosto 2026](https://www.databricks.com/sites/default/files/2026-10/databricks-certified-associate-developer-apache-spark-exam-guide-august-2026.pdf).

## 🗺️ Plan de estudios

El plan original de 18 bloques se reorganizó para cubrir **toda** la guía oficial vigente.
Los cambios principales:

* ➕ **Nuevo Bloque 17 · Structured Streaming** (10 % del examen; no estaba en el plan original).
* ➕ **Nuevo Bloque 18 · Spark Connect y modos de despliegue** (5 %).
* ➕ **Nuevo Bloque 19 · Pandas API on Spark** (5 %).
* ➕ **Nuevo Bloque 22 · Simulacros de examen** completos (45 preguntas, 90 minutos).
* 🔀 El Bloque 8 (lectura/escritura) incorpora JDBC, SQL directo sobre archivos y tablas
  persistentes con `partitionBy`, `bucketBy` y `sortBy`, que la guía pide explícitamente.
* 🔀 El Bloque 12 (UDF) incluye UDF con estado y Pandas UDF; el Bloque 13 incluye *garbage collection*.

| # | Bloque | Estado |
|---|---|---|
| 01 | [Fundamentos de Big Data y Apache Spark](bloque_01_fundamentos_big_data_spark/) | ✅ Disponible |
| 02 | Arquitectura de Apache Spark (driver, executors, jobs, stages, tasks, DAG, shuffle, Spark UI) | 🔜 |
| 03 | Entorno de desarrollo (Spark local, Databricks Free Edition, SparkSession, notebooks) | 🔜 |
| 04 | DataFrames y datos distribuidos (schemas, tipos, filas, columnas, estructuras complejas) | 🔜 |
| 05 | Transformaciones básicas (select, filtros, tipos, nulos, ordenamiento, estadísticas) | 🔜 |
| 06 | Transformaciones avanzadas (groupBy, agregaciones, union, distinct, expresiones) | 🔜 |
| 07 | Joins (todos los tipos, broadcast join, optimización) | 🔜 |
| 08 | Lectura y escritura de datos (CSV, JSON, Parquet, Delta, ORC, Avro, JDBC, particionado, bucketing) | 🔜 |
| 09 | Funciones de Spark SQL (texto, fechas, condicionales, arrays, structs, maps, JSON) | 🔜 |
| 10 | Window functions | 🔜 |
| 11 | Spark SQL (vistas temporales y globales, SQL sobre archivos, integración con PySpark) | 🔜 |
| 12 | UDF, Pandas UDF y Apache Arrow | 🔜 |
| 13 | Caché, persistencia, broadcast variables, accumulators y garbage collection | 🔜 |
| 14 | Arquitectura de ejecución (Catalyst, planes, AQE, repartition, coalesce) | 🔜 |
| 15 | Optimización de rendimiento (shuffle, skew, pushdown, small files) | 🔜 |
| 16 | Debugging y resolución de problemas (logs, Spark UI, errores comunes) | 🔜 |
| 17 | **Structured Streaming** (micro-batch, output modes, sinks, watermarks, ventanas) | 🔜 Nuevo |
| 18 | **Spark Connect** y modos de despliegue (client, cluster, local) | 🔜 Nuevo |
| 19 | **Pandas API on Spark** | 🔜 Nuevo |
| 20 | Desarrollo en Databricks (workspace, jobs, Git folders, widgets, Unity Catalog, Delta) | 🔜 |
| 21 | Buenas prácticas de desarrollo (clean code, modularidad, logging, testing) | 🔜 |
| 22 | **Simulacros de examen** | 🔜 Nuevo |

## 📁 Estructura de carpetas

```
curso_spark_developer_associate/
├── README.md                  ← estás aquí
├── 00_inicio/                 ← cómo empezar + notebook de configuración (se ejecuta con %run)
├── datos/                     ← datasets del curso (CSV, JSON, Parquet, Excel, texto)
├── bloque_01_fundamentos_big_data_spark/
│   ├── README.md
│   ├── B01_teoria_fundamentos.ipynb
│   ├── B01_guia_teorica.pdf
│   └── B01_evaluacion.pdf
├── bloque_02_.../             ← (próximamente)
└── _herramientas/             ← scripts que generan datos, notebooks y PDF (para mantenedores)
```

## ℹ️ Notas

* Las preguntas de evaluación son **originales**: siguen los objetivos de la guía oficial y el
  estilo de los simuladores públicos, pero no reproducen preguntas reales del examen.
* Los datos son **sintéticos** (empresa ficticia *TiendaDatos*); no contienen información real.
* Los notebooks se probaron con Apache Spark 4.0 y están escritos para funcionar tanto en
  cómputo **serverless** (Free Edition) como en clusters clásicos. Cuando algo solo funciona
  en clusters clásicos, el notebook lo indica.
