# Bloque 2 · Cómputo en Databricks

**Objetivo:** conocer todos los tipos de cómputo de Databricks (serverless, clusters *all-purpose* y de *jobs*, SQL
warehouses, pools y políticas), saber configurarlos y elegir el adecuado para cada carga por costo y rendimiento.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B02_teoria_computo.ipynb`](B02_teoria_computo.ipynb): teoría, ejemplos, referencias y 4 ejercicios resueltos | 2-3 h |
| 2 | 📘 [`B02_guia_teorica.pdf`](B02_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B02_ejercicios.ipynb`](B02_ejercicios.ipynb): 8 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2 h |
| 4 | 📝 [`B02_evaluacion.pdf`](B02_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B02_evaluacion_solucionario.pdf`](B02_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

* Qué es el cómputo: driver, workers, Databricks Runtime (LTS, ML, Photon).
* Serverless para notebooks, jobs y pipelines: modo *performance optimized* y *standard*.
* Clusters clásicos: *all-purpose* frente a *jobs compute*, modos de acceso (estándar y dedicado), autoescalado, autoterminación.
* SQL warehouses: serverless, pro y clásico; tamaños y escalado.
* Instance pools y políticas de cómputo.
* Costos: DBU, cómo estimarlos y cómo ahorrar.
* Árbol de decisión para elegir el cómputo de cada carga.

## Secciones del examen relacionadas

* *Databricks Intelligence Platform* (6 %): elegir el cómputo adecuado.
* *Troubleshooting, Monitoring and Optimization* (10 %): configuración del cómputo y costos.
* Se retoma en los Bloques 12 (SQL warehouses), 16-17 (cómputo de Jobs) y 21 (optimización).

**Siguiente:** Bloque 3 · Delta Lake a fondo.
