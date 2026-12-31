# Bloque 9 · Tablas gestionadas y externas, historial y time travel

**Propósito:** crear tablas gobernadas y recuperar o comparar datos de versiones anteriores.

## Orden de estudio

| Paso | Material |
|---|---|
| 1 | 📓 [Notebook de teoría](B09_teoria_tablas_historial.ipynb): conceptos, ejemplos ejecutables y casos «¿aplica o no?» |
| 2 | 📘 [Guía teórica](B09_guia_teorica.pdf): la misma teoría para leer y repasar |
| 3 | 🏋️ [Cuaderno de ejercicios](B09_ejercicios.ipynb): 7 retos con pistas y comprobación automática |
| 4 | 📝 [Evaluación](B09_evaluacion.pdf): 25 preguntas |
| 5 | ✅ [Solucionario](B09_evaluacion_solucionario.pdf): por qué cada opción es correcta o no |

## Al terminar podrás

* Crear tablas **gestionadas** y **externas** desde CSV, Parquet o Delta.
* Usar `CREATE OR REPLACE`, CTAS, `INSERT`, `UPDATE`, `DELETE` y `MERGE`.
* Leer el **historial** de una tabla Delta para auditar y validar.
* Consultar versiones con **time travel** y volver con `RESTORE`.
* Explicar qué hace **VACUUM** con las versiones antiguas.

## Relación con el examen

* **4. Executing Queries Using Databricks SQL and SQL Warehouses** (20 %): creación de tablas gestionadas y externas desde CSV, Parquet y Delta; time travel
* **5. Analyzing Queries** (15 %): auditar, validar y comparar versiones con el historial de Delta
* **9. Securing Data** (8 %): elección del almacenamiento

Siguiente: [Bloque 10](../bloque_10_vistas/) · [Volver al curso](../README.md)
