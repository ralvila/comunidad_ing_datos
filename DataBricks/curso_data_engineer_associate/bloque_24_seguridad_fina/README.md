# Bloque 24 · Seguridad fina, ABAC, linaje, auditoría y Delta Sharing

**Objetivo:** mostrar a cada persona solo las filas y valores que le corresponden (vistas dinámicas, filtros de
filas, máscaras de columna), gobernar a escala con ABAC, consultar linaje y auditoría, y compartir datos con Delta
Sharing.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B24_teoria_seguridad_fina.ipynb`](B24_teoria_seguridad_fina.ipynb): teoría con un simulador de seguridad fina (varios usuarios y grupos), filtros y máscaras reales en tu workspace y 4 ejercicios resueltos | 1,5 h |
| 2 | 📘 [`B24_guia_teorica.pdf`](B24_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B24_ejercicios.ipynb`](B24_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B24_evaluacion.pdf`](B24_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B24_evaluacion_solucionario.pdf`](B24_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ En Free Edition eres el único usuario, así que el bloque usa `SeguridadFina`, un simulador que acepta el SQL
> real de `CREATE FUNCTION`, `SET ROW FILTER`, `SET MASK`, `SET TAGS` y `CREATE POLICY` y muestra lo que vería cada
> usuario. En Databricks, la teoría también aplica un filtro y una máscara reales y prueba a crear un share.
> Linaje y auditoría se practican con copias simplificadas de `system.access.table_lineage` y `system.access.audit`.

## Temas

* Vistas dinámicas con `current_user()` e `is_account_group_member()`.
* Filtros de filas (`SET ROW FILTER ... ON (...)`) y máscaras de columna (`SET MASK ... [USING COLUMNS]`).
* Etiquetas gobernadas y políticas ABAC (`CREATE POLICY ... TO ... EXCEPT ... FOR TABLES WHEN ... MATCH COLUMNS`).
* Linaje (Catalog Explorer, `system.access.table_lineage` y `column_lineage`) y auditoría (`system.access.audit`).
* Delta Sharing (share, recipient, D2D y open sharing) y Lakehouse Federation.

## Secciones del examen relacionadas

* *Data Governance and Security* (15 %): objetivos 7.3 y 7.4.

**Siguiente:** Bloque 25 · Simulacros de examen.
