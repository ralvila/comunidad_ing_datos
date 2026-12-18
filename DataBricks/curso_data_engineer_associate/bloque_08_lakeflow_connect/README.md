# Bloque 8 · Lakeflow Connect, JDBC y APIs REST

**Objetivo:** elegir el método de ingesta adecuado para cada fuente y conocer los conectores de Lakeflow Connect, la
lectura con JDBC y la ingesta desde APIs REST en notebooks orquestados por Jobs.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B08_teoria_lakeflow_connect.ipynb`](B08_teoria_lakeflow_connect.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B08_guia_teorica.pdf`](B08_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 45 min |
| 3 | 🏋️ [`B08_ejercicios.ipynb`](B08_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B08_evaluacion.pdf`](B08_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B08_evaluacion_solucionario.pdf`](B08_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ Free Edition no permite conectarse a bases de datos externas: la práctica usa APIs simuladas que se comportan
> como las reales, y una llamada real a la API REST de tu workspace.

## Temas

* El mapa de la ingesta y cómo elegir método (objetivo 2.6).
* Lakeflow Connect: conectores gestionados (SaaS y bases de datos), conexiones, gateway, pipeline de ingesta, SCD 1/2.
* Conectores estándar y subida de archivos locales.
* JDBC (opciones, lectura en paralelo, límites y *skew*) y ODBC; *secrets*.
* APIs REST: paginación, reintentos con espera exponencial, marca de agua e ingesta idempotente.
* Lakehouse Federation, Kafka y Zerobus Ingest.

## Secciones del examen relacionadas

* *Data Ingestion and Loading* (21 %): objetivos 2.1, 2.4, 2.5 y 2.6.

**Siguiente:** Bloque 9 · Datos semiestructurados, funciones de orden superior y UDF de SQL.
