# Curso: Databricks Certified Data Engineer Associate

Material de estudio, en español, para preparar desde cero la certificación
**Databricks Certified Data Engineer Associate**. Está pensado para personas que empiezan en Databricks, y
todo se practica gratis en **Databricks Free Edition**.

Cada bloque trae estas piezas:

| Pieza | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** (`Bxx_teoria_*.ipynb`) | Explicación detallada, ejemplos ejecutables, buenas y malas prácticas, tips, referencias para profundizar y ejercicios de 4 niveles (🟢 fácil, 🟡 medio, 🔴 difícil, 🟣 súper difícil) **con** soluciones explicadas. |
| 📘 **Guía teórica** (`Bxx_guia_teorica.pdf`) | La misma teoría para leer y repasar, con diagramas, glosario, notas al pie con enlaces y bibliografía. |
| 🏋️ **Cuaderno de ejercicios** (`Bxx_ejercicios.ipynb`) | Solo ejercicios de nivel medio, difícil y súper difícil, con pistas y comprobación automática, **sin** soluciones. |
| 📝 **Evaluación** (`Bxx_evaluacion.pdf`) | 25 preguntas tipo examen con hoja de respuestas. |
| ✅ **Solucionario** (`Bxx_evaluacion_solucionario.pdf`) | La misma evaluación con la respuesta correcta y la explicación de por qué es correcta y por qué cada opción incorrecta no lo es. |

Al final del curso hay tres **simulacros** de 45 preguntas en **inglés con traducción al español**, con su
solucionario explicado; el último es el examen final.

## 🚀 Cómo empezar

1. Sigue el [**Tutorial de Databricks Free Edition**](00_inicio/Tutorial_Databricks_Free_Edition.pdf)
   (resumen en [`00_inicio/README.md`](00_inicio/README.md)): crear la cuenta gratuita e importar este repositorio.
2. Sigue los bloques **en orden**. Dentro de cada bloque:
   notebook de teoría → guía PDF → cuaderno de ejercicios → evaluación → solucionario.
3. Al terminar todos los bloques, presenta los simulacros del **Bloque 25**.

## 📋 Sobre el examen (guía oficial de agosto de 2026)

* 45 preguntas puntuadas de opción múltiple (puede haber preguntas adicionales sin puntaje).
* 90 minutos · 200 USD · en inglés · el código aparece en **SQL y Python**.
* Vigencia de 2 años. Se recomiendan 6 meses de experiencia práctica con Databricks.

| Sección del examen | Peso | Bloques del curso |
|---|---|---|
| 1. Databricks Intelligence Platform | 6 % | 1, 2, 3 |
| 2. Data Ingestion and Loading | 21 % | 5, 6, 7, 8, 9 |
| 3. Data Transformation and Modeling | 22 % | 4, 9, 10, 11, 12, 13, 14, 15, 21 |
| 4. Working with Lakeflow Jobs | 16 % | 16, 17 |
| 5. Implementing CI/CD | 10 % | 18, 19 |
| 6. Troubleshooting, Monitoring and Optimization | 10 % | 2, 20, 21 |
| 7. Data Governance and Security | 15 % | 22, 23, 24 |

Fuente: [Exam Guide, agosto 2026](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Associate-Exam-Guide-August-2026.pdf).

## 🗺️ Plan de estudios

Los bloques se definieron a partir de la guía oficial vigente, y se completaron con los temas prácticos que suelen
aparecer en los cursos de preparación (Structured Streaming, arquitectura multi-hop, Databricks SQL, funciones de
orden superior, UDF de SQL, `_metadata`, *joins* seguros con nulos, sintaxis `:` para JSON, tipos de vistas).

| # | Bloque | Estado |
|---|---|---|
| 01 | [Plataforma Databricks y workspace](bloque_01_plataforma_workspace/) (lakehouse, medallion, notebooks, dbutils, Free Edition) | ✅ Disponible |
| 02 | [Cómputo](bloque_02_computo/) (serverless, clusters, SQL warehouses, pools, políticas, costos) | ✅ Disponible |
| 03 | [Delta Lake a fondo](bloque_03_delta_lake/) (log, MERGE, time travel, esquema, liquid clustering, VACUUM, CLONE) | ✅ Disponible |
| 04 | [Bases de datos, tablas y vistas](bloque_04_tablas_vistas/) (+ Spark SQL y PySpark esencial, consultas parametrizadas) | ✅ Disponible |
| 05 | [Consultar archivos e ingesta por lotes](bloque_05_ingesta_batch/) (`read_files`, `_metadata`, CTAS, `COPY INTO`) | ✅ Disponible |
| 06 | [Structured Streaming](bloque_06_structured_streaming/) (triggers, checkpoints, modos de salida) | ✅ Disponible |
| 07 | [Auto Loader](bloque_07_auto_loader/) (`cloudFiles`, inferencia y evolución del esquema, *rescued data*) | ✅ Disponible |
| 08 | [Lakeflow Connect, JDBC y APIs REST](bloque_08_lakeflow_connect/) | ✅ Disponible |
| 09 | [Datos semiestructurados, funciones de orden superior y UDF de SQL](bloque_09_semiestructurados/) | ✅ Disponible |
| 10 | [Limpieza: de bronce a plata](bloque_10_bronce_plata/) (deduplicación, tipos, *join* seguro con nulos) | ✅ Disponible |
| 11 | [Capa oro: agregados, ventanas y vistas materializadas](bloque_11_capa_oro/) | ✅ Disponible |
| 12 | [Databricks SQL](bloque_12_databricks_sql/) (warehouses, editor, dashboards, alertas) | ✅ Disponible |
| 13 | [Arquitectura multi-hop de punta a punta](bloque_13_multi_hop/) | ✅ Disponible |
| 14 | [Lakeflow Spark Declarative Pipelines](bloque_14_pipelines_declarativos/) (streaming tables, vistas materializadas, AUTO CDC) | ✅ Disponible |
| 15 | [Calidad de datos](bloque_15_calidad_datos/) (*expectations*, restricciones, cuarentena) | ✅ Disponible |
| 16 | [Lakeflow Jobs I](bloque_16_lakeflow_jobs/) (tareas, dependencias, programación, *triggers*) | ✅ Disponible |
| 17 | [Lakeflow Jobs II](bloque_17_jobs_control_flujo/) (parámetros, condiciones, bucles, reparación, notificaciones) | ✅ Disponible |
| 18 | [Git folders y flujo de trabajo con Git](bloque_18_git_folders/) | ✅ Disponible |
| 19 | [Declarative Automation Bundles y Databricks CLI](bloque_19_bundles/) | ✅ Disponible |
| 20 | [Monitoreo y diagnóstico](bloque_20_monitoreo/) (Query Profile, historial de ejecuciones, tablas del sistema) | ✅ Disponible |
| 21 | [Optimización](bloque_21_optimizacion/) (archivos, *skew*, *shuffle*, liquid clustering, optimización predictiva) | ✅ Disponible |
| 22 | [Unity Catalog: objetos, tablas gestionadas y externas, volúmenes](bloque_22_unity_catalog/) | ✅ Disponible |
| 23 | [Permisos: `GRANT`, `REVOKE`, `DENY`, propiedad](bloque_23_permisos/) | ✅ Disponible |
| 24 | [Seguridad fina, ABAC, linaje, auditoría y Delta Sharing](bloque_24_seguridad_fina/) | ✅ Disponible |
| 25 | [Simulacros y examen final](bloque_25_simulacros/) (3 simulacros de 45 preguntas) | ✅ Disponible |

## 📁 Estructura de carpetas

```
curso_data_engineer_associate/
├── README.md                  ← estás aquí
├── 00_inicio/                 ← tutorial de Databricks Free Edition + notebook de configuración
├── datos/                     ← datos sintéticos de TiendaDatos (zona de aterrizaje y referencia)
├── bloque_01_plataforma_workspace/
│   ├── README.md
│   ├── B01_teoria_plataforma.ipynb
│   ├── B01_guia_teorica.pdf
│   ├── B01_ejercicios.ipynb
│   ├── B01_evaluacion.pdf
│   └── B01_evaluacion_solucionario.pdf
├── bloque_02_computo/            ← Bloque 2
├── bloque_03_delta_lake/         ← Bloque 3
├── bloque_04_tablas_vistas/      ← Bloque 4
├── bloque_05_ingesta_batch/      ← Bloque 5
├── bloque_06_structured_streaming/ ← Bloque 6
├── bloque_07_auto_loader/        ← Bloque 7
├── bloque_08_lakeflow_connect/   ← Bloque 8
├── bloque_09_semiestructurados/  ← Bloque 9
├── bloque_10_bronce_plata/       ← Bloque 10
├── bloque_11_capa_oro/           ← Bloque 11
├── bloque_12_databricks_sql/     ← Bloque 12
├── bloque_13_multi_hop/          ← Bloque 13
├── bloque_14_pipelines_declarativos/ ← Bloque 14
├── bloque_15_calidad_datos/      ← Bloque 15
├── bloque_16_lakeflow_jobs/      ← Bloque 16
├── bloque_17_jobs_control_flujo/ ← Bloque 17
├── bloque_18_git_folders/        ← Bloque 18
├── bloque_19_bundles/            ← Bloque 19
├── bloque_20_monitoreo/          ← Bloque 20
├── bloque_21_optimizacion/       ← Bloque 21
├── bloque_22_unity_catalog/      ← Bloque 22
├── bloque_23_permisos/           ← Bloque 23
├── bloque_24_seguridad_fina/     ← Bloque 24
├── bloque_25_simulacros/      ← Bloque 25: simulacros A, B y C (examen final) con solucionarios
└── _herramientas/             ← scripts que generan datos, notebooks y PDF (para mantenedores)
```

## ℹ️ Notas

* Las preguntas de evaluación son **originales**: siguen los objetivos de la guía oficial, pero no reproducen
  preguntas reales del examen.
* Los datos son **sintéticos** (empresa ficticia *TiendaDatos*) y traen errores a propósito (duplicados, nulos,
  formatos mezclados) para practicar la limpieza.
* Cada notebook trae al inicio su **celda de configuración**, que define `RUTA_DATOS`, `RUTA_LANDING` y `tabla()`;
  así funciona aunque el notebook se importe suelto (en ese caso descarga los datos desde GitHub).
* Todo se crea en el esquema `workspace.curso_de`; los ejemplos usan esquemas de prueba que se borran al final.
* Todos los notebooks se probaron con Spark 4.0 + Delta Lake en local, y los de los bloques 1 a 4 también en
  Databricks Free Edition (serverless). Cuando algo solo funciona en Databricks, en clusters clásicos o no está
  disponible en Free Edition, el notebook lo indica y usa una alternativa o un simulador.
