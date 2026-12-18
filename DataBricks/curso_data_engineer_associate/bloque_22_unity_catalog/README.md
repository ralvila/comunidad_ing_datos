# Bloque 22 · Unity Catalog: objetos, tablas gestionadas y externas, volúmenes

**Objetivo:** conocer la jerarquía de Unity Catalog y sus objetos, diferenciar tablas gestionadas y externas,
convertir de externa a gestionada, usar volúmenes y documentar y descubrir objetos.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B22_teoria_unity_catalog.ipynb`](B22_teoria_unity_catalog.ipynb): teoría, un esquema de práctica con tablas, vistas, funciones y volúmenes, y 4 ejercicios resueltos | 1,5 h |
| 2 | 📘 [`B22_guia_teorica.pdf`](B22_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B22_ejercicios.ipynb`](B22_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B22_evaluacion.pdf`](B22_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B22_evaluacion_solucionario.pdf`](B22_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ Databricks Free Edition no permite crear ubicaciones externas, así que la parte práctica de tablas externas
> solo se ejecuta en local (con una carpeta del equipo). En Databricks esas celdas explican lo que harían.

## Temas

* Metastore, catálogo, esquema y objetos; credenciales de almacenamiento y ubicaciones externas.
* Tablas gestionadas (`DROP` borra datos, `UNDROP`) y externas (`LOCATION`, `DROP` deja los archivos).
* `ALTER TABLE ... SET MANAGED` / `UNSET MANAGED`, CTAS y `DEEP CLONE`.
* Volúmenes gestionados y externos; vistas, funciones, comentarios y etiquetas; `information_schema`.

## Secciones del examen relacionadas

* *Data Governance and Security* (15 %): objetivo 7.1.

**Siguiente:** Bloque 23 · Permisos: `GRANT`, `REVOKE`, `DENY` y propiedad.
