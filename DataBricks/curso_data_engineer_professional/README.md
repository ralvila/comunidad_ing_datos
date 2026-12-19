# Curso: Databricks Certified Data Engineer Professional

Material de estudio, en español, para preparar la certificación **Databricks Certified Data Engineer Professional**.
Es la continuación del [curso Associate](../curso_data_engineer_associate/): da por sabidos sus temas (Delta Lake,
Auto Loader, pipelines declarativos, jobs, Unity Catalog básico) y se centra en lo que pide el nivel Professional:
diseño de producción, streaming con estado, CDC, optimización, pruebas, despliegue con bundles, seguridad fina,
privacidad y modelado.

Cada bloque trae estas piezas:

| Pieza | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** (`Bxx_teoria_*.ipynb`) | Explicación detallada, ejemplos ejecutables, **casos hipotéticos** para saber cuándo aplicar cada técnica y cuándo no (✅ sí / ❌ no / ⚠️ depende), buenas y malas prácticas, tips de examen, referencias y ejercicios de 4 niveles (🟢 🟡 🔴 🟣) **con** soluciones explicadas. |
| 📘 **Guía teórica** (`Bxx_guia_teorica.pdf`) | La misma teoría para leer y repasar, con diagramas, la tabla de casos hipotéticos, glosario español-inglés, notas al pie con enlaces y bibliografía. |
| 🏋️ **Cuaderno de ejercicios** (`Bxx_ejercicios.ipynb`) | 7 ejercicios de nivel medio, difícil y súper difícil, con pistas y comprobación automática, **sin** soluciones. |
| 📝 **Evaluación** (`Bxx_evaluacion.pdf`) | 25 preguntas tipo examen con hoja de respuestas. |
| ✅ **Solucionario** (`Bxx_evaluacion_solucionario.pdf`) | La respuesta correcta y por qué cada opción incorrecta no lo es. |

Al final hay tres **simulacros** de 60 preguntas en **inglés con traducción al español**, con solucionario
explicado; el último es el examen final.

## 🚀 Cómo empezar

1. Lee [`00_inicio/README.md`](00_inicio/README.md) y el [tutorial](00_inicio/Tutorial_Databricks_Free_Edition.pdf):
   cuenta gratuita, importar el repositorio y ejecutar el primer notebook.
2. Sigue los bloques **en orden**. Dentro de cada bloque:
   notebook de teoría → guía PDF → cuaderno de ejercicios → evaluación → solucionario.
3. Al terminar, presenta los simulacros del **Bloque 25**.

## 📋 Sobre el examen (guía oficial del 9 de octubre de 2026)

* 60 preguntas puntuadas de opción múltiple (puede haber preguntas sin puntaje) · 120 minutos · 200 USD.
* En inglés, japonés, portugués de Brasil y coreano; el código aparece sobre todo en **Python y SQL**.
* Sin requisitos previos; se recomienda formación relacionada y experiencia práctica. Vigencia de 2 años.

| Sección del examen | Peso | Bloques del curso |
|---|---|---|
| 1. Developing Code for Data Processing using Python and SQL | 23 % | 1, 2, 4, 8, 9, 10, 14, 19, 20 |
| 2. Data Ingestion & Acquisition | 12 % | 1, 4, 10, 12, 13 |
| 3. Data Manipulation | 12 % | 3, 4, 6, 7, 11 |
| 4. Monitoring and Alerting | 10 % | 11, 15, 16 |
| 5. Cost & Performance Optimization | 15 % | 5, 17, 18 |
| 6. Ensuring Data Security and Compliance | 8 % | 5, 22, 23 |
| 7. Data Governance | 5 % | 22, 23 |
| 8. Debugging and Deploying | 10 % | 14, 16, 18, 21 |
| 9. Data Modeling | 5 % | 17, 24 |

Fuente: [página oficial de la certificación](https://www.databricks.com/learn/certification/data-engineer-professional)
y su guía del examen.

## 🗺️ Plan de estudios

| # | Bloque | Temas |
|---|---|---|
| 01 | [Ingesta en bronce: multiplex, Auto Loader y formatos](bloque_01_ingesta_bronce/) | singleplex y multiplex, buses de mensajes, Auto Loader fiable, formatos |
| 02 | [Structured Streaming con estado](bloque_02_streaming_estado/) | watermarks, modos de salida, foreachBatch, joins de streams, transformWithState |
| 03 | [Calidad y deduplicación en plata](bloque_03_calidad_plata/) | restricciones, cuarentena, dropDuplicatesWithinWatermark, MERGE de inserción |
| 04 | [CDC y dimensiones lentamente cambiantes con MERGE](bloque_04_cdc_scd/) | feed CDC, último registro por clave, SCD tipo 1 y tipo 2 |
| 05 | [Change Data Feed, propagación de borrados y purga](bloque_05_cdf_borrados/) | CDF, table_changes, borrados en cascada, VACUUM, REORG |
| 06 | [Ventanas, joins y agregaciones avanzadas](bloque_06_ventanas_joins/) | funciones de ventana, marcos, tipos de join, agregaciones avanzadas |
| 07 | [VARIANT y funciones de IA](bloque_07_variant_ia/) | parse_json, variant_get, sintaxis :, ai_query y funciones de IA |
| 08 | [UDF: Python, Pandas y Unity Catalog](bloque_08_udf/) | UDF de Python, Pandas UDF, applyInPandas, funciones de Unity Catalog |
| 09 | [Lakeflow Spark Declarative Pipelines para producción](bloque_09_pipelines_declarativos/) | streaming tables o vistas materializadas, Auto Loader, flujos, refresco incremental |
| 10 | [AUTO CDC: SCD tipo 1 y 2 declarativo](bloque_10_auto_cdc/) | create_auto_cdc_flow, AUTO CDC INTO, snapshots, secuencias desordenadas |
| 11 | [Expectations, cuarentena y event log](bloque_11_expectations_event_log/) | expect, expect_or_drop, expect_or_fail, cuarentena, event log |
| 12 | [Lakeflow Connect y Lakehouse Federation](bloque_12_connect_federation/) | CDC de SQL Server, MySQL y PostgreSQL; conexiones y catálogos foráneos |
| 13 | [OpenSharing (Delta Sharing) y Clean Rooms](bloque_13_sharing_clean_rooms/) | Databricks-to-Databricks, Databricks-to-Open, shares, recipients, clean rooms |
| 14 | [Lakeflow Jobs para producción](bloque_14_jobs_avanzado/) | UI, API y CLI; If/Else, For Each; cómputo, reintentos; reparación |
| 15 | [Monitoreo de jobs y pipelines y alertas](bloque_15_monitoreo_alertas/) | Jobs UI y API, REST, CLI y SDK, alertas SQL, notificaciones |
| 16 | [Tablas del sistema para costo, auditoría y carga](bloque_16_tablas_sistema/) | system.billing, system.access, system.compute, system.lakeflow |
| 17 | [Optimización I: diseño y mantenimiento de tablas](bloque_17_optimizacion_tablas/) | tablas gestionadas, optimización predictiva, liquid clustering, deletion vectors, log de Delta |
| 18 | [Optimización II: Query Profile, Spark UI y caché](bloque_18_optimizacion_consultas/) | data skipping, joins, shuffle, spill, skew, caché de disco, diagnóstico |
| 19 | [Pruebas de pipelines de datos](bloque_19_pruebas/) | assertDataFrameEqual, assertSchemaEqual, transform, pruebas unitarias e integración |
| 20 | [Proyectos Python y dependencias](bloque_20_proyectos_python/) | estructura de proyectos, imports relativos, wheels en volúmenes, conflictos de librerías |
| 21 | [Despliegue: bundles, CLI, REST API y CI/CD](bloque_21_despliegue/) | Declarative Automation Bundles, targets, CLI, REST API, Git folders |
| 22 | [Seguridad: mínimo privilegio, ABAC y herencia](bloque_22_seguridad_abac/) | privilegios de Unity Catalog, governed tags, políticas ABAC, filtros de filas y máscaras |
| 23 | [Privacidad, PII y gobierno de metadatos](bloque_23_privacidad_pii/) | hash, tokenización, supresión, generalización, detección de PII, tags y comentarios |
| 24 | [Modelado: dimensional, vistas materializadas y metric views](bloque_24_modelado/) | esquema en estrella, claves sustitutas, vistas materializadas, metric views |
| 25 | [Simulacros y examen final](bloque_25_simulacros/) | 3 simulacros de 60 preguntas |

## 📁 Estructura de carpetas

```
curso_data_engineer_professional/
├── README.md                  ← estás aquí
├── 00_inicio/                 ← cómo empezar, tutorial y notebook de configuración
├── bloque_01_ingesta_bronce/
│   ├── README.md
│   ├── B01_teoria_ingesta_bronce.ipynb
│   ├── B01_guia_teorica.pdf
│   ├── B01_ejercicios.ipynb
│   ├── B01_evaluacion.pdf
│   └── B01_evaluacion_solucionario.pdf
├── ...                        ← bloques 02 a 24, con la misma estructura
├── bloque_25_simulacros/      ← simulacros A, B y C (examen final), solucionarios y guía del examen
└── _herramientas/             ← scripts que generan notebooks y PDF (para mantenedores)
```

## ℹ️ Notas

* Las preguntas de evaluación y de los simulacros son **originales**: siguen los objetivos de la guía oficial, pero
  no reproducen preguntas reales del examen.
* El curso **no trae archivos de datos**: cada bloque genera datos sintéticos y deterministas en su celda de
  preparación, así cada notebook funciona aunque se importe suelto.
* Todo se crea en el esquema `workspace.curso_dep`; cada notebook borra al final lo que crea.
* Todos los notebooks y cuadernos de ejercicios se probaron en local con Spark 4.0.1 + Delta Lake 4.0. Las
  funciones exclusivas de Databricks (Unity Catalog, ABAC, bundles, pipelines declarativos, tablas del sistema,
  metric views, vistas materializadas, columnas IDENTITY…) se explican con su sintaxis real y se practican con
  **emuladores** en Python; las celdas que usan la funcionalidad real van protegidas con `EN_DATABRICKS` y una
  variable (`USAR_UC_REAL`, `USAR_API_REAL`…) que por defecto es `False`.
