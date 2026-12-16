"""
Construye el cuaderno de ejercicios del Bloque 24 (seguridad fina, ABAC, linaje y auditoría): niveles medio, difícil
y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B24
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_24_seguridad_fina" / "B24_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b24.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (7, 3, 2, 0),
    'm2': ('***@correo.example', 1, 0),
    'm3': (7, 0),
    'd1': (('admin', ()), ('jorge', ('email', 'telefono')), ('luis', ()), ('marta', ()), ('sofia', ())),
    'd2': (10, 30, 7),
    's1': (('ventas.bronce.clientes_raw', 'ventas.bronce.pedidos_raw', 'ventas.oro.margen', 'ventas.oro.ventas_diarias',
  'ventas.plata.clientes', 'ventas.plata.pedidos', 'ventas.plata.productos'),
 ('ventas.oro.margen', 'ventas.oro.resumen_ejecutivo', 'ventas.oro.ventas_diarias', 'ventas.plata.pedidos')),
    's2': ((('pablo@empresa.example', 5), ('ana@empresa.example', 1), ('jorge@empresa.example', 1),
  ('marta@empresa.example', 1)),
 'ventas.plata.pedidos'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 24 · Cuaderno de ejercicios: seguridad fina, ABAC, linaje y auditoría

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación: crean `seg`, el simulador de seguridad fina de la teoría, con las tablas
   lógicas `crm.clientes` y `crm.ventas`. Usa `seg.sql("...")` con SQL real (`CREATE FUNCTION`, `ALTER TABLE ...
   SET ROW FILTER`, `SET MASK`, `SET TAGS`, `CREATE POLICY`, `DROP POLICY`) y `seg.consultar(tabla, usuario)`
   para ver el DataFrame que recibiría ese usuario.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B24_teoria_seguridad_fina`.

> ⚠️ Los ejercicios van en orden y cambian el mismo `seg`. Si te equivocas, vuelve a ejecutar la celda que crea
> `seg` y repite desde M1.

Usuarios (en `U`): admin (admins), marta (analistas, analistas_co), jorge (analistas, analistas_mx), luis
(soporte), sofia (finanzas). Tablas reales: `CLIENTES`, `VENTAS`, `LINAJE` (como `system.access.table_lineage`) y
`AUDITORIA` (como `system.access.audit`).
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b24e"')
nb.code(PREP_B24)
nb.code('''
seg = SeguridadFina({"crm.clientes": CLIENTES, "crm.ventas": VENTAS}, GRUPOS)
U = {u.split("@")[0]: u for u in GRUPOS}
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Filtro de filas por grupo", """
Crea la función `solo_pais_del_grupo(p STRING)` que deje ver todo a `admins`, solo `CO` a `analistas_co`, solo
`MX` a `analistas_mx` y **nada** al resto, y asígnala como filtro de filas de `crm.clientes` sobre `pais`.

Guarda `resultado_m1 = (filas_admin, filas_marta, filas_jorge, filas_luis)`.
""", ["`RETURN is_account_group_member('admins') OR (p = 'CO' AND is_account_group_member('analistas_co')) OR ...`",
      "`seg.sql(\"ALTER TABLE crm.clientes SET ROW FILTER solo_pais_del_grupo ON (pais)\")`.",
      "`seg.consultar(\"crm.clientes\", U[\"marta\"]).count()`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Máscara de correo", """
Crea `email_mascara(e STRING)` que devuelva el correo completo a `soporte` y, al resto, solo el dominio precedido
de `***@`. Asígnala a la columna `email` de `crm.clientes`.

Guarda `resultado_m2 = (correo_del_id_1_visto_por_admin, correos_distintos_que_ve_marta, filas_que_ve_luis)`.
¿Por qué Luis, que sí puede ver correos completos, no ve ninguno?
""", ["`concat('***@', split(e, '@')[1])`.",
      "`ALTER TABLE crm.clientes ALTER COLUMN email SET MASK email_mascara`.",
      "Para el id 1: `.filter(\"id = 1\").first()[\"email\"]`. Para distintos: `.select(\"email\").distinct().count()`.",
      "El filtro de filas de M1 sigue activo: la máscara y el filtro se combinan."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Quitar filtro y máscara", """
Quita el filtro de filas y la máscara de `crm.clientes`.

Guarda `resultado_m3 = (filas_luis, correos_que_empiezan_por_***_para_marta)`.
""", ["`ALTER TABLE ... DROP ROW FILTER` y `ALTER TABLE ... ALTER COLUMN email DROP MASK`.",
      "`.filter(\"email LIKE '***%'\").count()`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Política ABAC de PII", """
1. Etiqueta en `crm.clientes` las columnas `email` y `telefono` con `pii` (valores `email` y `telefono`).
2. Crea `anonimo(v STRING)` que devuelva `'[oculto]'`.
3. Crea en el esquema `crm` la política `pii_analistas` que aplique esa máscara a **todas** las columnas con la
   etiqueta `pii`, para `analistas` **excepto** `analistas_co`.

Guarda `resultado_d1` como una tupla **ordenada** de `(usuario, columnas_ocultas)` para los 5 usuarios, donde
`columnas_ocultas` es la tupla ordenada de columnas en las que **todas** las filas valen `'[oculto]'`.
""", ["`CREATE POLICY pii_analistas ON SCHEMA crm COLUMN MASK anonimo TO analistas EXCEPT analistas_co FOR TABLES "
      "MATCH COLUMNS has_tag('pii') AS c ON COLUMN c`.",
      "Una columna está oculta si `df.filter(f\"{c} <> '[oculto]'\").count() == 0`; revisa solo columnas de tipo texto."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Filtro ABAC con parámetro constante", """
1. Etiqueta la columna `pais` de **ambas** tablas con `geo = pais` y **solo** `crm.ventas` con la etiqueta de tabla
   `sensibilidad = alta`.
2. Crea `pais_es(p STRING, valor STRING)` → `p = valor`.
3. Crea la política `solo_mx` en el esquema `crm`: filtro de filas para `analistas_mx`, solo en tablas con
   `sensibilidad = alta`, sobre la columna con `geo = pais` y con la constante `'MX'`.

Guarda `resultado_d2 = (ventas_jorge, ventas_marta, clientes_jorge)`.
""", ["`WHEN has_tag_value('sensibilidad', 'alta') MATCH COLUMNS has_tag_value('geo', 'pais') AS r USING COLUMNS (r, 'MX')`.",
      "`crm.clientes` no tiene la etiqueta de tabla: la política no la toca."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Análisis de impacto con linaje", """
Con la tabla `LINAJE` (columnas `source_table_full_name` y `target_table_full_name`; las filas con destino nulo son
lecturas sin escritura):

1. Lista, ordenadas, todas las tablas de las que depende **directa o indirectamente**
   `ventas.oro.resumen_ejecutivo`.
2. Lista, ordenadas, todas las tablas que dependen directa o indirectamente de `ventas.bronce.pedidos_raw`.

Guarda `resultado_s1 = (tupla_aguas_arriba, tupla_aguas_abajo)`.
""", ["Recoge las aristas `(origen, destino)` con destino no nulo y haz un recorrido (BFS o DFS) con un conjunto de "
      "visitados.", "Aguas arriba: busca aristas cuyo destino sea la tabla; aguas abajo: cuyo origen sea la tabla."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Auditoría de accesos denegados", """
Con `AUDITORIA` (como `system.access.audit`):

1. Cuenta los eventos de `unityCatalog` con `response.status_code = 403` por usuario
   (`user_identity.email`), como tupla de `(usuario, n)` ordenada por `n` descendente y usuario.
2. Encuentra el objeto (`request_params['full_name_arg']`) con **más** eventos `getTable` exitosos (código 200);
   en empate, el primero alfabéticamente.

Guarda `resultado_s2 = (tupla_de_denegados, objeto_mas_leido)`.
""", ["`spark.sql(f\"SELECT user_identity.email AS u, COUNT(*) AS n FROM {AUDITORIA} WHERE ... GROUP BY 1 ORDER BY n DESC, u\")`.",
      "Convierte filas a tuplas: `tuple((r.u, r.n) for r in df.collect())`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B24_evaluacion.pdf`).
""")

if __name__ == "__main__":
    nb.guardar(DESTINO)
