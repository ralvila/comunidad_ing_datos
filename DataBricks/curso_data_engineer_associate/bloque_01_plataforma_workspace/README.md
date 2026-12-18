# Bloque 1 · La plataforma Databricks y el workspace

**Objetivo:** entender qué es la Databricks Data Intelligence Platform, cómo se organiza (cuenta, workspace,
*control plane* y *compute plane*), qué es un *lakehouse* y la arquitectura medallion, y moverte con soltura por el
workspace, los notebooks y `dbutils`.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B01_teoria_plataforma.ipynb`](B01_teoria_plataforma.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B01_guia_teorica.pdf`](B01_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B01_ejercicios.ipynb`](B01_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B01_evaluacion.pdf`](B01_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B01_evaluacion_solucionario.pdf`](B01_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Del *data warehouse* y el *data lake* al *lakehouse*.
* La Data Intelligence Platform: Delta Lake, Unity Catalog, Lakeflow (Connect, Declarative Pipelines, Jobs), Databricks SQL, IA.
* Arquitectura: cuenta, workspace, *control plane*, *compute plane* (serverless y clásico), almacenamiento.
* Arquitectura medallion (bronce, plata, oro) con un primer pipeline sobre los datos de *TiendaDatos*.
* El workspace: carpetas, Git folders, Catalog Explorer, SQL Editor, Jobs & Pipelines.
* Notebooks: idiomas, comandos mágicos (`%sql`, `%md`, `%run`, `%pip`), `display()` y `dbutils` (fs, widgets, secrets).
* Databricks Free Edition: qué puedes hacer y qué no.

## Secciones del examen relacionadas

* *Databricks Intelligence Platform* (6 %): componentes, *lakehouse*, medallion, workspace y notebooks.
* Introduce conceptos que se profundizan en los Bloques 2, 3, 13 y 18.

**Siguiente:** Bloque 2 · Cómputo.
