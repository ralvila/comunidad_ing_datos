# Bloque 20 · Desarrollo en Databricks

**Objetivo:** usar las herramientas de Databricks para desarrollar soluciones profesionales: notebooks, cómputo,
bibliotecas, widgets, Git folders, Jobs, Unity Catalog y Delta Lake.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B20_teoria_desarrollo_databricks.ipynb`](B20_teoria_desarrollo_databricks.ipynb): teoría, demos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B20_guia_teorica.pdf`](B20_guia_teorica.pdf): guía con diagramas (Unity Catalog, tabla Delta), notas al pie, glosario | 1 h |
| 3 | 🏋️ [`B20_ejercicios.ipynb`](B20_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B20_evaluacion.pdf`](B20_evaluacion.pdf): 22 preguntas tipo examen | 45 min |
| 5 | ✅ [`B20_evaluacion_solucionario.pdf`](B20_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Workspace y notebooks: comandos mágicos (`%sql`, `%run`, `%pip`...), `dbutils`, `display`.
* Cómputo: serverless, all-purpose, job compute, SQL warehouses; runtime, modos de acceso, autoescalado.
* Bibliotecas, widgets y parámetros de Jobs.
* Git folders y Jobs (tareas, dependencias, disparadores, bundles).
* Unity Catalog: catálogo, esquema, tablas gestionadas y externas, volúmenes, permisos.
* Delta Lake: ACID, `UPDATE`, `DELETE`, `MERGE`, esquema, historial, *time travel*, `RESTORE`, `replaceWhere`.

> ℹ️ Pensado para Databricks Free Edition. En local, las partes de Delta Lake necesitan `pip install delta-spark==4.0.0`
> (la primera celda arranca Spark con Delta); widgets, Jobs y Unity Catalog solo se explican.

## Secciones del examen relacionadas

* *Using Spark SQL* y *Developing Apache Spark DataFrame API Applications* (lectura y escritura de tablas Delta en
  Unity Catalog), además del contexto de trabajo diario en Databricks.

**Siguiente:** Bloque 21 · Buenas prácticas de desarrollo.
