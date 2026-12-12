# Bloque 8 · Lectura y escritura de datos

**Objetivo:** leer y escribir datos con `DataFrameReader` y `DataFrameWriter`: formatos (CSV, JSON, Parquet, ORC,
texto, Delta, Avro, JDBC), esquemas, modos de lectura y escritura, particionado y tablas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B08_teoria_lectura_escritura.ipynb`](B08_teoria_lectura_escritura.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3-4 h |
| 2 | 📘 [`B08_guia_teorica.pdf`](B08_guia_teorica.pdf): guía con diagramas (columnar, particionado), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B08_ejercicios.ipynb`](B08_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B08_evaluacion.pdf`](B08_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B08_evaluacion_solucionario.pdf`](B08_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> 📁 Los notebooks escriben en `RUTA_SALIDA`: una carpeta `_salidas/` dentro del Volume del curso en Databricks, o
> una carpeta temporal en tu computador. Puedes borrarla cuando termines.

## Temas

* `spark.read` / `df.write`: `format`, `option`, `schema`, `load`, `save`, atajos por formato.
* CSV: `header`, `inferSchema`, `sep`, `nullValue`; esquemas DDL y `StructType` (por posición).
* Modos de lectura: `PERMISSIVE`, `DROPMALFORMED`, `FAILFAST`, `columnNameOfCorruptRecord`.
* JSON Lines y `multiLine`; Parquet, ORC y `mergeSchema`; texto; Avro; JDBC.
* Modos de escritura: `errorifexists`, `overwrite`, `append`, `ignore`.
* Número de archivos: `repartition`, `coalesce`, `maxRecordsPerFile`.
* `partitionBy`, descubrimiento y poda de particiones, overwrite dinámico.
* Delta Lake (ACID, schema enforcement, time travel); `saveAsTable`, `insertInto`, `bucketBy`.

## Secciones del examen relacionadas

* *Developing Apache Spark DataFrame/DataSet API Applications* (30 %).

**Siguiente:** Bloque 9 · Funciones SQL de Spark.
