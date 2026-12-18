# Bloque 23 · Permisos: `GRANT`, `REVOKE`, `DENY` y propiedad

**Objetivo:** controlar quién puede hacer qué en Unity Catalog: principales, privilegios, cadena de acceso,
herencia, `GRANT`/`REVOKE`/`SHOW GRANTS`, propiedad y `MANAGE`, y el papel de `DENY`.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`B23_teoria_permisos.ipynb`](B23_teoria_permisos.ipynb): teoría con un simulador de permisos (varios usuarios y grupos), permisos reales en tu workspace y 4 ejercicios resueltos | 1,5 h |
| 2 | 📘 [`B23_guia_teorica.pdf`](B23_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 30 min |
| 3 | 🏋️ [`B23_ejercicios.ipynb`](B23_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 1 h |
| 4 | 📝 [`B23_evaluacion.pdf`](B23_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B23_evaluacion_solucionario.pdf`](B23_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

> ℹ️ En Free Edition eres el único usuario, así que el bloque usa `SimuladorUC`, un modelo simplificado de los
> permisos de Unity Catalog que acepta sentencias `GRANT`, `REVOKE`, `DENY` y `ALTER ... OWNER TO` reales y explica
> por qué alguien puede o no hacer algo. La sección 9 aplica permisos reales a `account users` en tu workspace.

## Temas

* Usuarios, grupos, service principals; objetos asegurables y privilegios.
* `USE CATALOG` + `USE SCHEMA` + privilegio; herencia desde catálogo y esquema (también a objetos futuros).
* `GRANT`, `REVOKE`, `SHOW GRANTS`; por qué `REVOKE` no quita lo heredado.
* Propiedad, `ALTER ... OWNER TO`, `MANAGE`, `ALL PRIVILEGES`.
* `DENY` (solo `hive_metastore`) y las políticas DENY de ABAC en Unity Catalog.

## Secciones del examen relacionadas

* *Data Governance and Security* (15 %): objetivo 7.2.

**Siguiente:** Bloque 24 · Seguridad fina, ABAC, linaje, auditoría y Delta Sharing.
