# Bloque 3 · Entorno de desarrollo

**Objetivo:** preparar tu entorno de trabajo (Spark local, Databricks Free Edition o Azure Databricks),
dominar la SparkSession y su configuración, y conocer los notebooks y los datasets del curso.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B03_teoria_entorno.ipynb`](B03_teoria_entorno.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B03_guia_teorica.pdf`](B03_guia_teorica.pdf): guía con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B03_ejercicios.ipynb`](B03_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B03_evaluacion.pdf`](B03_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B03_evaluacion_solucionario.pdf`](B03_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Opciones de entorno: Spark local, Databricks Free Edition (Community Edition ya no existe), Azure Databricks.
* Instalación de Apache Spark y PySpark: Java 17/21, Python 3.11+, entornos virtuales, errores frecuentes.
* Spark clásico (Py4J) frente a Spark Connect (cliente-servidor, gRPC, sin `sparkContext`).
* SparkSession: `builder`, `appName`, `master`, `config`, `remote`, `getOrCreate`, `spark.conf`, `spark.catalog`.
* Configuración: prioridad de fuentes, propiedades estáticas y de tiempo de ejecución, `isModifiable`.
* Notebooks de Databricks: comandos mágicos, `display()`, `dbutils`.
* Datasets del curso en CSV, JSON, Parquet, Excel y texto.

## Secciones del examen relacionadas

* *Using Spark Connect to Deploy Applications* (5 %): arquitectura de Spark Connect, modo local.
* *Apache Spark Architecture and Components* (20 %): SparkSession y configuración.

**Siguiente:** Bloque 4 · DataFrames y datos distribuidos.
