# Bloque 12 · Lakeflow Connect y Lakehouse Federation

**Objetivo:** Traer datos de bases relacionales con los conectores CDC de Lakeflow Connect y consultarlos sin copiarlos con Lakehouse Federation, con los permisos correctos de Unity Catalog.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B12_teoria_connect_federation.ipynb`](B12_teoria_connect_federation.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B12_guia_teorica.pdf`](B12_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B12_ejercicios.ipynb`](B12_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B12_evaluacion.pdf`](B12_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B12_evaluacion_solucionario.pdf`](B12_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Conectores gestionados: *ingestion gateway*, *ingestion pipeline*, *staging*, requisitos de CDC.
* SQL Server (change tracking/CDC), MySQL (binlog), PostgreSQL (replicación lógica).
* Lakehouse Federation: `CREATE CONNECTION`, `CREATE FOREIGN CATALOG`, *pushdown*.
* Permisos: `CREATE CONNECTION`, `USE CONNECTION`, credenciales en secretos.

## Secciones del examen relacionadas

* *Data Ingestion & Acquisition* (12 %): objetivos 2.3, 2.5.

**Siguiente:** Bloque 13 · OpenSharing (Delta Sharing) y Clean Rooms.
