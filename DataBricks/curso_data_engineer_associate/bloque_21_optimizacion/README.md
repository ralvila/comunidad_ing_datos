# Bloque 21 · Optimización: archivos, data skipping, liquid clustering y consultas

**Objetivo:** hacer que las tablas y las consultas lean y muevan menos datos: compactar archivos pequeños, entender
el data skipping, elegir entre particiones, Z-ORDER y liquid clustering, aprovechar la optimización predictiva y
corregir el *shuffle* y el sesgo.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B21_teoria_optimizacion.ipynb`](B21_teoria_optimizacion.ipynb): teoría, mediciones de archivos y data skipping en tablas escritas de distintas formas y 4 ejercicios resueltos | 2 h |
| 2 | 📘 [`B21_guia_teorica.pdf`](B21_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B21_ejercicios.ipynb`](B21_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B21_evaluacion.pdf`](B21_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B21_evaluacion_solucionario.pdf`](B21_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ Las tablas del bloque desactivan *optimized writes* y *auto compaction* para que veas el problema de los
> archivos pequeños. Con datos de práctica (miles de filas) `OPTIMIZE` deja un solo archivo; en tablas de producción
> el efecto del clustering se nota en cuántos archivos se saltan.

## Temas

* Archivos pequeños, `OPTIMIZE`, *optimized writes* y *auto compaction*.
* Data skipping con estadísticas por archivo y cómo depende de la organización de los datos.
* Particiones (cuándo sí y cuándo no), Z-ORDER y liquid clustering (`CLUSTER BY`, `AUTO`, `ALTER`, `FULL`).
* Optimización predictiva: `OPTIMIZE`, `VACUUM` y `ANALYZE` automáticos.
* Consultas: filtrar pronto, *broadcast*, AQE, *salting*, funciones nativas; `VACUUM` y `ANALYZE`.

## Secciones del examen relacionadas

* *Troubleshooting, Monitoring and Optimization* (10 %): objetivo 6.4 (y soluciones para 6.3).

**Siguiente:** Bloque 22 · Unity Catalog: objetos, tablas gestionadas y externas, volúmenes.
