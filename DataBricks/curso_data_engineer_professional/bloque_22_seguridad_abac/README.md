# Bloque 22 · Seguridad: mínimo privilegio, ABAC y herencia

**Objetivo:** Aplicar el mínimo privilegio en Unity Catalog y en el workspace, y proteger datos con políticas ABAC, filtros de filas y máscaras de columnas.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B22_teoria_seguridad_abac.ipynb`](B22_teoria_seguridad_abac.ipynb): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B22_guia_teorica.pdf`](B22_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B22_ejercicios.ipynb`](B22_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B22_evaluacion.pdf`](B22_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B22_evaluacion_solucionario.pdf`](B22_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Modelo de privilegios y herencia: catálogo → esquema → objeto; propiedad; `BROWSE`.
* ACL del workspace: jobs, clusters, warehouses, notebooks.
* Filtros de filas y máscaras de columnas; vistas dinámicas.
* *Governed tags* y políticas ABAC (`CREATE POLICY ... ROW FILTER / COLUMN MASK`).

## Secciones del examen relacionadas

* *Ensuring Data Security and Compliance* (8 %): objetivos 6.1, 6.2.
* *Data Governance* (5 %): objetivos 7.2.

**Siguiente:** Bloque 23 · Privacidad, PII y gobierno de metadatos.
