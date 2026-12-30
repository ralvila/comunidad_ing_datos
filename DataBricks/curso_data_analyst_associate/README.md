# Curso: Databricks Certified Data Analyst Associate

Material en español para preparar la certificación **Databricks Certified Data Analyst Associate**. No necesitas saber
Python ni haber hecho otro curso: se trabaja en **SQL**, con la interfaz de Databricks y los datos de una tienda ficticia,
**Tienda Andina**.

| Pieza de cada bloque | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** | Explicación sencilla, ejemplos ejecutables, casos «¿aplica o no, y por qué?», ejercicios resueltos |
| 📘 **Guía teórica (PDF)** | La misma teoría para leer, con diagramas, resultados, glosario y notas al pie con enlaces oficiales |
| 🏋️ **Cuaderno de ejercicios** | 7 retos (medio, difícil y súper difícil) con pistas y comprobación automática, sin soluciones |
| 📝 **Evaluación (PDF)** | Preguntas tipo examen |
| ✅ **Solucionario (PDF)** | Por qué cada opción es correcta o incorrecta |

En total: 475 preguntas en los bloques y 135 en tres simulacros en inglés con traducción.

## 🚀 Cómo empezar

1. Sigue [`00_inicio`](00_inicio/): cuenta gratuita, importar el curso y primera consulta.
2. Estudia los bloques **en orden**: notebook, guía, ejercicios, evaluación y solucionario.
3. Termina con el [Bloque 20](bloque_20_simulacros/): simulacros A y B, y el C como **examen final**.

## 📋 Sobre el examen

45 preguntas puntuadas (puede haber hasta 10 sin puntaje) · 90 minutos · 200 USD · solo en inglés · vigencia de 2 años ·
se recomiendan 6 meses de experiencia. Datos de la [página oficial](https://www.databricks.com/learn/certification/data-analyst-associate) y de la
[guía del examen](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Analyst-Associate-Exam-Guide-August-2026.pdf), actualizada el 8 de octubre de 2026.

| Sección | Peso | Bloques |
|---|---|---|
| 1. Understanding of Databricks Data Intelligence Platform | 11 % | 1, 2, 13 |
| 2. Managing Data | 8 % | 2, 7 |
| 3. Importing Data | 5 % | 3 |
| 4. Executing Queries Using Databricks SQL and SQL Warehouses | 20 % | 4, 5, 6, 7, 8, 9, 10 |
| 5. Analyzing Queries | 15 % | 5, 7, 8, 9, 11, 12 |
| 6. Working with Dashboards and Visualizations | 16 % | 14, 15, 16 |
| 7. Developing, Sharing, and Maintaining AI/BI Genie Agents (Genie Spaces) | 12 % | 17, 18 |
| 8. Data Modeling with Databricks SQL | 5 % | 13 |
| 9. Securing Data | 8 % | 2, 9, 10, 19 |

## 🗺️ Bloques

| # | Bloque | Temas |
|---|---|---|
| 01 | [La plataforma Databricks y el Marketplace](bloque_01_plataforma/) | Lakehouse, componentes de la plataforma, primer recorrido por la interfaz y Databricks Marketplace |
| 02 | [Unity Catalog: encontrar, certificar, etiquetar y seguir los datos](bloque_02_unity_catalog/) | Espacio de nombres de tres niveles, Catalog Explorer, tablas gestionadas y externas, datos certificados, governed tags y linaje |
| 03 | [Importar datos al lakehouse](bloque_03_importar_datos/) | Carga desde la interfaz, volúmenes, read_files, COPY INTO, Auto Loader, Lakeflow Connect, API, Delta Sharing y Marketplace |
| 04 | [SQL warehouses, editor SQL y Genie Code](bloque_04_sql_warehouses/) | Tipos y tamaños de warehouse, escalado, apagado automático, editor SQL y asistente de código |
| 05 | [Consultar: filtrar, ordenar y agregar](bloque_05_filtrar_agregar/) | SELECT, WHERE, GROUP BY, HAVING, ORDER BY, conteos exactos y aproximados, estadísticas de resumen, PIVOT y ROLLUP |
| 06 | [Combinar datos: joins, UNION y consultas federadas](bloque_06_joins_federacion/) | INNER, LEFT, RIGHT, FULL, SEMI, ANTI y CROSS JOIN, operaciones de conjuntos y Lakehouse Federation |
| 07 | [Limpiar y transformar datos con SQL](bloque_07_limpieza/) | Nulos, texto, tipos, fechas, duplicados, valores inconsistentes y datos JSON |
| 08 | [Consultas avanzadas: CTE, subconsultas, ventanas y corrección de errores](bloque_08_cte_ventanas/) | CTE, subconsultas, funciones de ventana, CASE, expresiones y método para depurar consultas |
| 09 | [Tablas gestionadas y externas, historial y time travel](bloque_09_tablas_historial/) | Crear tablas desde CSV, Parquet y Delta, modificar datos, consultar el historial y volver a versiones anteriores |
| 10 | [Vistas, vistas dinámicas, vistas materializadas y streaming tables](bloque_10_vistas/) | Elegir el objeto adecuado para reutilizar lógica, proteger datos, acelerar tableros y procesar datos que llegan |
| 11 | [Analizar consultas: Photon, Query Profile, historial y caché](bloque_11_analizar_consultas/) | Cómo se ejecuta una consulta, cómo encontrar lo que la hace lenta y cómo aprovechar la caché |
| 12 | [Optimizar tablas: predictive optimization, liquid clustering, OPTIMIZE y Z-ORDER](bloque_12_optimizacion/) | Archivos pequeños, organización de los datos y mantenimiento automático |
| 13 | [Modelar datos: estrella, copo de nieve, data vault y medallón](bloque_13_modelado/) | Hechos y dimensiones, arquitectura medallón, dimensiones que cambian y metric views |
| 14 | [Visualizaciones: elegir, crear y leer gráficos](bloque_14_visualizaciones/) | Gráficos en notebooks y en el editor SQL, qué tipo usar según la pregunta y errores que confunden |
| 15 | [Dashboards AI/BI: páginas, datasets, widgets y parámetros](bloque_15_dashboards/) | Construir un dashboard de varias páginas con filtros, parámetros y datos bien preparados |
| 16 | [Compartir, programar y crear alertas](bloque_16_compartir_alertas/) | Publicación con credenciales, permisos, usuarios externos, insertar dashboards, suscripciones y alertas SQL |
| 17 | [Genie I: crear y configurar un Genie Agent](bloque_17_genie_crear/) | Qué es Genie, qué necesita, cómo se construye y cómo se le enseña el lenguaje del negocio |
| 18 | [Genie II: compartir, medir y mejorar](bloque_18_genie_operar/) | Permisos y distribución, inserción en otras aplicaciones, benchmarks, seguimiento y ciclo de mejora |
| 19 | [Asegurar los datos: permisos, propiedad y datos personales](bloque_19_seguridad/) | Modelo de privilegios de Unity Catalog, GRANT y REVOKE, filtros de fila, máscaras y buenas prácticas |
| 20 | [Simulacros y examen final](bloque_20_simulacros/) | 3 simulacros de 45 preguntas, guía del examen y comprobación de trampas |

## 🗓️ Plan sugerido (8 semanas, unas 6 horas por semana)

| Semana | Bloques | Enfoque |
|---|---|---|
| 1 | 1, 2 y 3 | Plataforma, gobierno e ingesta |
| 2 | 4, 5 y 6 | Consultas y joins |
| 3 | 7 y 8 | Limpieza y consultas avanzadas |
| 4 | 9 y 10 | Tablas, historial y vistas |
| 5 | 11, 12 y 13 | Rendimiento y modelado |
| 6 | 14, 15 y 16 | Visualizaciones, dashboards y alertas |
| 7 | 17, 18 y 19 | Genie y seguridad |
| 8 | 20 | Simulacros y repaso |

## ℹ️ Notas

* Las preguntas son **originales** y siguen los objetivos oficiales. No reproducen preguntas reales del examen.
* Los datos son sintéticos. Cada notebook los crea en `workspace.curso_analista` y funciona aunque lo abras suelto.
* Los ejemplos y ejercicios se ejecutaron en local con Spark 4.0.1 y Delta Lake 4.0. Las celdas con 🧱 usan funciones
  exclusivas de Databricks: se escribieron según la documentación oficial y **no se ejecutaron** en esa prueba.
* Lo que se hace en la interfaz (dashboards, alertas, Genie) se explica con pasos. Databricks cambia sus pantallas con
  frecuencia: si un botón se movió, busca el mismo nombre en la documentación enlazada.
* `_herramientas/` contiene el código que genera el material. No lo necesitas para estudiar.
