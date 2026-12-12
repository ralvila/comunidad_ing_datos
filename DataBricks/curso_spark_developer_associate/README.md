# Curso: Databricks Certified Associate Developer for Apache Spark

Material de estudio, en español, para preparar desde cero la certificación
**Databricks Certified Associate Developer for Apache Spark**. Está pensado para personas que
nunca han usado Spark ni Databricks.

Cada bloque trae estas piezas:

| Pieza | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** (`Bxx_teoria_*.ipynb`) | Explicación detallada, ejemplos ejecutables, buenas y malas prácticas, tips, referencias para profundizar y ejercicios de 4 niveles (🟢 fácil, 🟡 medio, 🔴 difícil, 🟣 súper difícil) **con** soluciones explicadas. |
| 📘 **Guía teórica** (`Bxx_guia_teorica.pdf`) | La misma teoría para leer y repasar, con diagramas, glosario, notas al pie con enlaces y bibliografía. |
| 🏋️ **Cuaderno de ejercicios** (`Bxx_ejercicios.ipynb`) | Solo ejercicios de nivel medio, difícil y súper difícil, con pistas y comprobación automática, **sin** soluciones. |
| 📝 **Evaluación** (`Bxx_evaluacion.pdf`) | Preguntas tipo examen con hoja de respuestas. |
| ✅ **Solucionario** (`Bxx_evaluacion_solucionario.pdf`) | La misma evaluación con la respuesta correcta y la explicación de por qué es correcta y por qué cada opción incorrecta no lo es. |

Al final del curso hay un **examen final** (simulacro de certificación) de 45 preguntas en **inglés
con traducción al español**, con su solucionario explicado.

## 🚀 Cómo empezar

1. Sigue el [**Tutorial de Databricks Free Edition**](00_inicio/Tutorial_Databricks_Free_Edition.pdf)
   (resumen en [`00_inicio/README.md`](00_inicio/README.md)): crear la cuenta gratuita e importar este repositorio.
2. Sigue los bloques **en orden**. Dentro de cada bloque:
   notebook de teoría → guía PDF → cuaderno de ejercicios → evaluación → solucionario.
3. Al terminar todos los bloques, presenta el [**examen final**](examen_final/) (45 preguntas, 90 minutos).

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
* ➕ **Examen final** (simulacro de 45 preguntas en inglés con traducción, ya disponible) y
  **Bloque 22 · Simulacros adicionales**.
* 🔀 El Bloque 8 (lectura/escritura) incorpora JDBC, SQL directo sobre archivos y tablas
  persistentes con `partitionBy`, `bucketBy` y `sortBy`, que la guía pide explícitamente.
* 🔀 El Bloque 12 (UDF) incluye UDF con estado y Pandas UDF; el Bloque 13 incluye *garbage collection*.

| # | Bloque | Estado |
|---|---|---|
| 01 | [Fundamentos de Big Data y Apache Spark](bloque_01_fundamentos_big_data_spark/) | ✅ Disponible |
| 02 | [Arquitectura de Apache Spark](bloque_02_arquitectura_spark/) (driver, executors, jobs, stages, tasks, DAG, shuffle, Spark UI) | ✅ Disponible |
| 03 | [Entorno de desarrollo](bloque_03_entorno_desarrollo/) (Spark local, Databricks Free Edition, SparkSession, notebooks) | ✅ Disponible |
| 04 | [DataFrames y datos distribuidos](bloque_04_dataframes/) (schemas, tipos, filas, columnas, estructuras complejas) | ✅ Disponible |
| 05 | [Transformaciones básicas](bloque_05_transformaciones_basicas/) (select, filtros, tipos, nulos, ordenamiento, estadísticas) | ✅ Disponible |
| 06 | [Transformaciones avanzadas](bloque_06_transformaciones_avanzadas/) (groupBy, agregaciones, union, distinct, expresiones) | ✅ Disponible |
| 07 | [Joins](bloque_07_joins/) (todos los tipos, broadcast join, optimización) | ✅ Disponible |
| 08 | [Lectura y escritura de datos](bloque_08_lectura_escritura/) (CSV, JSON, Parquet, Delta, ORC, Avro, JDBC, particionado, bucketing) | ✅ Disponible |
| 09 | [Funciones de Spark SQL](bloque_09_funciones_sql/) (texto, fechas, condicionales, arrays, structs, maps, JSON) | ✅ Disponible |
| 10 | [Window functions](bloque_10_window_functions/) | ✅ Disponible |
| 11 | [Spark SQL](bloque_11_spark_sql/) (vistas temporales y globales, SQL sobre archivos, integración con PySpark) | ✅ Disponible |
| 12 | [UDF, Pandas UDF y Arrow](bloque_12_udf_pandas_udf/) (UDF de Python, funciones SQL, Pandas UDF, Apache Arrow) | ✅ Disponible |
| 13 | [Caché, persistencia y variables compartidas](bloque_13_cache_persistencia/) (cache, persist, checkpoint, broadcast variables, accumulators, memoria y GC) | ✅ Disponible |
| 14 | [Arquitectura de ejecución](bloque_14_arquitectura_ejecucion/) (Catalyst, planes, AQE, repartition, coalesce) | ✅ Disponible |
| 15 | [Optimización de rendimiento](bloque_15_optimizacion/) (shuffle, skew, pushdown, small files) | ✅ Disponible |
| 16 | [Debugging y resolución de problemas](bloque_16_depuracion/) (logs, Spark UI, errores comunes) | ✅ Disponible |
| 17 | [Structured Streaming](bloque_17_structured_streaming/) (micro-batch, output modes, sinks, watermarks, ventanas) | ✅ Disponible |
| 18 | [Spark Connect](bloque_18_spark_connect_despliegue/) y modos de despliegue (client, cluster, local) | ✅ Disponible |
| 19 | [Pandas API on Spark](bloque_19_pandas_api_spark/) | ✅ Disponible |
| 20 | [Desarrollo en Databricks](bloque_20_desarrollo_databricks/) (workspace, jobs, Git folders, widgets, Unity Catalog, Delta) | ✅ Disponible |
| 21 | [Buenas prácticas de desarrollo](bloque_21_buenas_practicas/) (clean code, modularidad, logging, testing) | ✅ Disponible |
| 22 | [Simulacros adicionales](bloque_22_simulacros/) (2 simulacros de 45 preguntas, verificación en Spark, estrategia de examen) | ✅ Disponible |
| 🏁 | [**Examen final del curso**](examen_final/): 45 preguntas en inglés con traducción y solucionario | ✅ Disponible |

## 📁 Estructura de carpetas

```
curso_spark_developer_associate/
├── README.md                  ← estás aquí
├── 00_inicio/                 ← tutorial de Databricks Free Edition + notebook de configuración
├── datos/                     ← datasets del curso (CSV, JSON, Parquet, Excel, texto)
├── bloque_01_fundamentos_big_data_spark/
│   ├── README.md
│   ├── B01_teoria_fundamentos.ipynb
│   ├── B01_guia_teorica.pdf
│   ├── B01_ejercicios.ipynb
│   ├── B01_evaluacion.pdf
│   └── B01_evaluacion_solucionario.pdf
├── bloque_02_arquitectura_spark/  ← Bloque 2
├── bloque_03_entorno_desarrollo/  ← Bloque 3
├── bloque_04_dataframes/          ← Bloque 4
├── bloque_05_transformaciones_basicas/ ← Bloque 5
├── bloque_06_transformaciones_avanzadas/ ← Bloque 6
├── bloque_07_joins/ ← Bloque 7
├── bloque_08_lectura_escritura/ ← Bloque 8
├── bloque_09_funciones_sql/ ← Bloque 9
├── bloque_10_window_functions/ ← Bloque 10
├── bloque_11_spark_sql/ ← Bloque 11
├── bloque_12_udf_pandas_udf/ ← Bloque 12
├── bloque_13_cache_persistencia/ ← Bloque 13
├── bloque_14_arquitectura_ejecucion/ ← Bloque 14
├── bloque_15_optimizacion/ ← Bloque 15
├── bloque_16_depuracion/ ← Bloque 16
├── bloque_17_structured_streaming/ ← Bloque 17
├── bloque_18_spark_connect_despliegue/ ← Bloque 18
├── bloque_19_pandas_api_spark/ ← Bloque 19
├── bloque_20_desarrollo_databricks/ ← Bloque 20
├── bloque_21_buenas_practicas/ ← Bloque 21
├── bloque_22_simulacros/ ← Bloque 22
├── examen_final/              ← simulacro final en inglés con traducción + solucionario
└── _herramientas/             ← scripts que generan datos, notebooks y PDF (para mantenedores)
```

## ℹ️ Notas

* Las preguntas de evaluación son **originales**: siguen los objetivos de la guía oficial y el
  estilo de los simuladores públicos, pero no reproducen preguntas reales del examen.
* Los datos son **sintéticos** (empresa ficticia *TiendaDatos*); no contienen información real.
* Cada notebook trae al inicio su **celda de configuración**, que define `RUTA_DATOS`; así funciona
  aunque el notebook se importe suelto (en ese caso descarga los datos desde GitHub).
* Los notebooks se probaron con Apache Spark 4.0 (local) y en Databricks Free Edition (serverless), y están escritos para funcionar tanto en
  cómputo **serverless** (Free Edition) como en clusters clásicos. Cuando algo solo funciona
  en clusters clásicos, el notebook lo indica.
