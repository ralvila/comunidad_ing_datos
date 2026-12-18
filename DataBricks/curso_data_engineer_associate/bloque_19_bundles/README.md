# Bloque 19 · Declarative Automation Bundles y la CLI de Databricks

**Objetivo:** describir jobs y pipelines como código con bundles, parametrizarlos con variables, desplegarlos en
varios entornos con targets y modos, y manejar el ciclo de vida con la CLI (`validate`, `deploy`, `run`, `destroy`).

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B19_teoria_bundles.ipynb`](B19_teoria_bundles.ipynb): teoría, un bundle real con su configuración resuelta por target y 4 ejercicios resueltos | 2 h |
| 2 | 📘 [`B19_guia_teorica.pdf`](B19_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B19_ejercicios.ipynb`](B19_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B19_evaluacion.pdf`](B19_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B19_evaluacion_solucionario.pdf`](B19_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ La CLI de Databricks se instala en tu computador o en el servidor de CI/CD. En el notebook, `validar_bundle`
> imita `databricks bundle validate` para ver la configuración resuelta sin salir de Databricks, y el proyecto queda
> en tu carpeta de usuario para desplegarlo (opcional) desde el panel de bundles del workspace.

## Temas

* Bundles (antes Databricks Asset Bundles): estructura, `databricks.yml`, `include`, recursos y rutas.
* Variables, sustituciones, `lookup` y precedencia (`--var` > `BUNDLE_VAR_` > overrides > target > default).
* Targets, fusión de configuración, modos *development* y *production*, `run_as` y `permissions`.
* CLI: `init`, `validate`, `deploy`, `run`, `summary`, `destroy`, `generate`; CI/CD con GitHub Actions.

## Secciones del examen relacionadas

* *CI/CD* (10 %): objetivos 5.2, 5.3 y 5.4.

**Siguiente:** Bloque 20 · Monitoreo y diagnóstico de jobs.
