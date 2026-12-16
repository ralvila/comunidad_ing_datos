"""Construye el notebook de teoría del Bloque 24 · Seguridad fina, ABAC, linaje, auditoría y Delta Sharing."""
from pathlib import Path

from codigo_bloques import PREP_B24
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_24_seguridad_fina" / "B24_teoria_seguridad_fina.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 24 · Seguridad fina, ABAC, linaje, auditoría y Delta Sharing

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Restringir **filas** y **columnas** según quién consulta: vistas dinámicas, **filtros de filas** y **máscaras de
   columna**.
2. Gobernar a escala con **ABAC**: etiquetas gobernadas y políticas que se aplican a todas las tablas etiquetadas.
3. Consultar el **linaje** de tablas y columnas.
4. Auditar accesos con `system.access.audit`.
5. Compartir datos con **Delta Sharing** (y conocer Lakehouse Federation).

## 🧭 Relación con el examen

* Sección **7 · Data Governance and Security (15 %)**: máscaras de columna y filtros de filas (7.3) y ABAC (7.4),
  más linaje, auditoría y Delta Sharing como parte del gobierno.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Opciones de seguridad fina
3. Vistas dinámicas
4. Filtros de filas
5. Máscaras de columna
6. ABAC: políticas basadas en etiquetas
7. Linaje
8. Auditoría
9. Delta Sharing y Lakehouse Federation
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación crea `CLIENTES` (7 clientes con correo y teléfono de Colombia, México y Perú), `VENTAS` (30 ventas),
y versiones simplificadas de `system.access.table_lineage` (`LINAJE`) y `system.access.audit` (`AUDITORIA`).

También define `SeguridadFina`, un **simulador** que acepta el SQL real de funciones, filtros de filas, máscaras,
etiquetas y políticas ABAC, y muestra con `consultar(tabla, usuario)` lo que vería **cada usuario** (en Free Edition
solo existes tú). Usuarios y grupos:

| Usuario | Grupos |
|---|---|
| admin | admins |
| marta | analistas, analistas_co |
| jorge | analistas, analistas_mx |
| luis | soporte |
| sofia | finanzas |
""")
nb.code('PREFIJO = "b24"')
nb.code(PREP_B24)
nb.code('''
seg = SeguridadFina({"crm.clientes": CLIENTES, "crm.ventas": VENTAS}, GRUPOS)
U = {u.split("@")[0]: u for u in GRUPOS}

def ver(tabla, usuario, columnas="*"):
    print(f"— {tabla} vista por {usuario}:")
    seg.consultar(tabla, U[usuario]).selectExpr(*[c.strip() for c in columnas.split(",")]).orderBy("id").show(truncate=False)
''')

# 2
nb.md(f"""
## 2. Opciones de seguridad fina

Los permisos del Bloque 23 son de **todo o nada** sobre una tabla. Para mostrar a cada persona solo ciertas
**filas** o **valores** hay cuatro herramientas{sup(1)}:

| Herramienta | Cómo | Cuándo |
|---|---|---|
| **Vista dinámica** | Vista con `CASE`/`WHERE` que usa `current_user()` o `is_account_group_member()` | Enfoque clásico; requiere dar acceso a la vista y no a la tabla |
| **Filtro de filas** | Función booleana asignada a la tabla (`SET ROW FILTER`) | Mismas filas ocultas para cualquier consulta a la tabla |
| **Máscara de columna** | Función que transforma el valor (`SET MASK`) | Ocultar o anonimizar valores de una columna |
| **ABAC** | Políticas en catálogo/esquema que aplican filtros y máscaras según **etiquetas** | Gobierno a escala: una política para muchas tablas |

Funciones útiles dentro de estas reglas: `current_user()`, `is_account_group_member('grupo')` (grupos de la
cuenta), `is_member('grupo')` (grupos del workspace, heredado).
""" + refs([(1, "Row filters and column masks", DBX + "data-governance/unity-catalog/filters-and-masks/")]))

# 3
nb.md(f"""
## 3. Vistas dinámicas

```sql
CREATE VIEW crm.clientes_seguros AS
SELECT id, nombre,
       CASE WHEN is_account_group_member('soporte') THEN email ELSE '***' END AS email,
       pais
FROM crm.clientes
WHERE is_account_group_member('admins') OR pais = 'CO';

GRANT SELECT ON VIEW crm.clientes_seguros TO `analistas`;   -- y NO sobre crm.clientes
```

Limitaciones{sup(2)}: hay que mantener una vista por tabla, y cualquiera con acceso a la tabla base se la salta.
Los filtros, máscaras y ABAC viven **en la tabla**, así que se aplican a toda consulta.
""" + refs([(2, "Create a dynamic view", DBX + "views/dynamic")]))
nb.code('''
if EN_DATABRICKS:
    spark.sql(f"""CREATE OR REPLACE VIEW {CLIENTES}_vista AS
                  SELECT id, nombre,
                         CASE WHEN is_account_group_member('soporte') THEN email ELSE '***' END AS email, pais
                  FROM {CLIENTES} WHERE is_account_group_member('admins') OR pais = 'CO'""")
    print("Lo que TÚ ves en la vista dinámica:")
    spark.table(f"{CLIENTES}_vista").orderBy("id").show(truncate=False)
else:
    print("is_account_group_member() solo existe en Databricks; en local usamos el simulador.")
''')

# 4
nb.md(f"""
## 4. Filtros de filas

Un **filtro de filas** es una función SQL que devuelve un booleano; se asigna a la tabla indicando qué columnas
recibe{sup(3)}:

```sql
CREATE FUNCTION crm.solo_colombia(p STRING) RETURNS BOOLEAN
RETURN is_account_group_member('admins') OR p = 'CO';

ALTER TABLE crm.clientes SET ROW FILTER crm.solo_colombia ON (pais);
ALTER TABLE crm.clientes DROP ROW FILTER;
-- también al crear: CREATE TABLE ... WITH ROW FILTER crm.solo_colombia ON (pais)
```

* Se aplica a **todas** las consultas a la tabla (también del dueño, salvo que la función lo exceptúe).
* Una tabla tiene **un** filtro de filas; la lógica puede combinar varias condiciones.
* Quien asigna el filtro necesita ser dueño o `MANAGE` en la tabla y `EXECUTE` en la función.
""" + refs([(3, "Filter sensitive table data using row filters and column masks", DBX + "tables/row-and-column-filters")]))
nb.code('''
seg.sql("""CREATE FUNCTION solo_colombia(p STRING) RETURNS BOOLEAN
           RETURN is_account_group_member('admins') OR p = 'CO'""")
seg.sql("ALTER TABLE crm.clientes SET ROW FILTER solo_colombia ON (pais)")
ver("crm.clientes", "marta", "id, nombre, pais")
ver("crm.clientes", "admin", "id, nombre, pais")
''')

# 5
nb.md("""
## 5. Máscaras de columna

Una **máscara** es una función cuyo **primer** parámetro es el valor de la columna; devuelve lo que verá el
usuario. Con `USING COLUMNS` recibe otras columnas de la fila:

```sql
CREATE FUNCTION crm.enmascarar_email(e STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('soporte') THEN e
            ELSE concat('***@', split(e, '@')[1]) END;

ALTER TABLE crm.clientes ALTER COLUMN email SET MASK crm.enmascarar_email;
ALTER TABLE crm.clientes ALTER COLUMN telefono SET MASK crm.ultimos_4 USING COLUMNS (pais);
ALTER TABLE crm.clientes ALTER COLUMN email DROP MASK;
```

El tipo que devuelve la máscara debe coincidir con el de la columna.
""")
nb.code('''
seg.sql("""CREATE FUNCTION enmascarar_email(e STRING) RETURNS STRING
           RETURN CASE WHEN is_account_group_member('soporte') THEN e ELSE concat('***@', split(e, '@')[1]) END""")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN email SET MASK enmascarar_email")
seg.sql("""CREATE FUNCTION ultimos_4(t STRING, p STRING) RETURNS STRING
           RETURN CASE WHEN p = 'CO' AND is_account_group_member('analistas_co') THEN t
                       ELSE concat('******', right(t, 4)) END""")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN telefono SET MASK ultimos_4 USING COLUMNS (pais)")
ver("crm.clientes", "marta", "id, email, telefono, pais")
ver("crm.clientes", "luis", "id, email, telefono, pais")
''')
nb.md("En Databricks, aplicamos de verdad un filtro y una máscara a la tabla del bloque (las ves según tus grupos):")
nb.code('''
if EN_DATABRICKS:
    F_FILTRO, F_MASCARA = f"{CLIENTES}_filtro", f"{CLIENTES}_mascara"
    spark.sql(f"CREATE OR REPLACE FUNCTION {F_FILTRO}(p STRING) RETURNS BOOLEAN RETURN p IN ('CO', 'MX')")
    spark.sql(f"""CREATE OR REPLACE FUNCTION {F_MASCARA}(e STRING) RETURNS STRING
                  RETURN CASE WHEN is_account_group_member('soporte') THEN e ELSE '***' END""")
    try:
        spark.sql(f"ALTER TABLE {CLIENTES} SET ROW FILTER {F_FILTRO} ON (pais)")
        spark.sql(f"ALTER TABLE {CLIENTES} ALTER COLUMN email SET MASK {F_MASCARA}")
        spark.table(CLIENTES).orderBy("id").show(truncate=False)
        spark.sql(f"ALTER TABLE {CLIENTES} DROP ROW FILTER")
        spark.sql(f"ALTER TABLE {CLIENTES} ALTER COLUMN email DROP MASK")
    except Exception as e:
        print("No disponible en este workspace:", type(e).__name__, str(e)[:200])
else:
    print("En Databricks esta celda asigna un filtro y una máscara reales a la tabla del bloque.")
''')

# 6
nb.md(f"""
## 6. ABAC: políticas basadas en etiquetas

Con cientos de tablas, poner filtros y máscaras una a una no escala. **ABAC** (*attribute-based access control*)
separa dos tareas{sup(4)}:

1. **Clasificar**: poner **etiquetas gobernadas** (*governed tags*, con claves y valores permitidos definidos en la
   cuenta) a tablas y columnas: `pii = email`, `geo = pais`, `sensibilidad = alta`. La clasificación de datos
   automática puede sugerirlas.
2. **Proteger**: crear **políticas** en un catálogo, esquema o tabla que digan *a quién* se aplica una función de
   filtro o de máscara y *sobre qué columnas* (las que tengan cierta etiqueta).

```sql
ALTER TABLE crm.clientes ALTER COLUMN email SET TAGS ('pii' = 'email');

CREATE POLICY ocultar_pii ON SCHEMA crm
COLUMN MASK crm.ocultar
TO `analistas` EXCEPT `soporte`
FOR TABLES
MATCH COLUMNS has_tag('pii') AS c
ON COLUMN c;

CREATE POLICY solo_co ON SCHEMA crm
ROW FILTER crm.pais_permitido
TO `analistas_co`
FOR TABLES
WHEN has_tag_value('sensibilidad', 'alta')
MATCH COLUMNS has_tag_value('geo', 'pais') AS r
USING COLUMNS (r, 'CO');
```

* `TO` / `EXCEPT`: a quién se aplica (la función ya no necesita preguntar por grupos).
* `WHEN`: qué **tablas** entran (por sus etiquetas); `MATCH COLUMNS`: qué **columnas**.
* Una tabla **nueva** con las mismas etiquetas queda protegida sin hacer nada más.
* Requiere serverless o Databricks Runtime 16.4+, `MANAGE` (o ser dueño) en el objeto y `EXECUTE` en la función.
""" + refs([(4, "Unity Catalog attribute-based access control (ABAC)", DBX + "data-governance/unity-catalog/abac/")]))
nb.code('''
seg.sql("ALTER TABLE crm.clientes DROP ROW FILTER")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN email DROP MASK")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN telefono DROP MASK")
for col, valor in (("email", "email"), ("telefono", "telefono")):
    seg.sql(f"ALTER TABLE crm.clientes ALTER COLUMN {col} SET TAGS ('pii' = '{valor}')")
for t in ("crm.clientes", "crm.ventas"):
    seg.sql(f"ALTER TABLE {t} ALTER COLUMN pais SET TAGS ('geo' = 'pais')")
    seg.sql(f"ALTER TABLE {t} SET TAGS ('sensibilidad' = 'alta')")

seg.sql("CREATE FUNCTION ocultar(v STRING) RETURNS STRING RETURN '****'")
seg.sql("""CREATE POLICY ocultar_pii ON SCHEMA crm COLUMN MASK ocultar TO analistas EXCEPT soporte
           FOR TABLES MATCH COLUMNS has_tag('pii') AS c ON COLUMN c""")
seg.sql("CREATE FUNCTION pais_permitido(p STRING, permitido STRING) RETURNS BOOLEAN RETURN p = permitido")
seg.sql("""CREATE POLICY solo_co ON SCHEMA crm ROW FILTER pais_permitido TO analistas_co FOR TABLES
           WHEN has_tag_value('sensibilidad', 'alta') MATCH COLUMNS has_tag_value('geo', 'pais') AS r
           USING COLUMNS (r, 'CO')""")
ver("crm.clientes", "marta", "id, email, telefono, pais")
ver("crm.clientes", "jorge", "id, email, telefono, pais")
print("Ventas que ve marta:", seg.consultar("crm.ventas", U["marta"]).count(), "de", spark.table(VENTAS).count())
''')

# 7
nb.md(f"""
## 7. Linaje

Unity Catalog captura **automáticamente** el linaje de las consultas que se ejecutan en Databricks (notebooks,
jobs, pipelines, tableros, SQL): qué tablas y columnas se leyeron para producir cuáles{sup(5)}.

* Interfaz: pestaña **Lineage** de una tabla en Catalog Explorer (grafo de tablas, columnas y notebooks/jobs).
* SQL: `system.access.table_lineage` y `system.access.column_lineage` (se conservan un año).
* Usos: análisis de impacto ("¿qué se rompe si cambio esta columna?"), depuración y cumplimiento.

Con la tabla simulada, buscamos **todo lo que alimenta** el resumen ejecutivo (recorrido hacia arriba):
""" + refs([(5, "View data lineage using Unity Catalog", DBX + "data-governance/unity-catalog/data-lineage")]))
nb.code('''
aristas = [(r[0], r[1]) for r in spark.table(LINAJE).filter("target_table_full_name IS NOT NULL")
           .select("source_table_full_name", "target_table_full_name").collect()]

def aguas_arriba(tabla):
    pendientes, vistos = [tabla], set()
    while pendientes:
        t = pendientes.pop()
        for origen, destino in aristas:
            if destino == t and origen not in vistos:
                vistos.add(origen)
                pendientes.append(origen)
    return sorted(vistos)

for t in aguas_arriba("ventas.oro.resumen_ejecutivo"):
    print("  ←", t)
if EN_DATABRICKS:
    try:
        spark.sql("""SELECT source_table_full_name, target_table_full_name, entity_type, event_time
                     FROM system.access.table_lineage ORDER BY event_time DESC LIMIT 5""").show(truncate=False)
    except Exception as e:
        print("Sin acceso a system.access.table_lineage:", type(e).__name__)
''')

# 8
nb.md(f"""
## 8. Auditoría

`system.access.audit` registra los eventos de la cuenta: quién hizo qué, cuándo y con qué resultado{sup(6)}.
Columnas clave: `event_time`, `user_identity.email`, `service_name` (p. ej. `unityCatalog`), `action_name`
(`getTable`, `commandSubmit`, `updatePermissions`...), `request_params` (mapa con los argumentos) y
`response.status_code`.
""" + refs([(6, "Audit log system table reference", DBX + "admin/system-tables/audit-logs")]))
nb.code('''
spark.sql(f"""
SELECT user_identity.email AS usuario, COUNT(*) AS denegados,
       collect_set(request_params['full_name_arg']) AS objetos
FROM {AUDITORIA}
WHERE service_name = 'unityCatalog' AND response.status_code = 403
GROUP BY 1 ORDER BY denegados DESC
""").show(truncate=False)
spark.sql(f"""
SELECT request_params['full_name_arg'] AS objeto, user_identity.email AS usuario, event_time
FROM {AUDITORIA} WHERE action_name = 'updatePermissions' ORDER BY event_time LIMIT 5
""").show(truncate=False)
''')

# 9
nb.md(f"""
## 9. Delta Sharing y Lakehouse Federation

**Delta Sharing** es un protocolo abierto para compartir datos **sin copiarlos**{sup(7)}:

| Concepto | Qué es |
|---|---|
| **Share** | Conjunto de tablas, vistas, volúmenes, modelos o notebooks que se comparten (solo lectura) |
| **Recipient** | Destinatario: otra cuenta de Databricks o cualquier cliente externo |
| **Provider** | Quien comparte (visto desde el destinatario) |
| Databricks-to-Databricks | El destinatario tiene Unity Catalog; se identifica con su *sharing identifier* |
| Open sharing | Cualquier herramienta (pandas, Power BI, Spark...) con un token o federación OIDC |

```sql
-- Proveedor
CREATE SHARE ventas_socios COMMENT 'Ventas para socios';
ALTER SHARE ventas_socios ADD TABLE ventas.oro.ventas_diarias WITH HISTORY;   -- con time travel y CDF
CREATE RECIPIENT socio_x USING ID 'aws:us-west-2:<metastore-id>';            -- Databricks-to-Databricks
GRANT SELECT ON SHARE ventas_socios TO RECIPIENT socio_x;
-- Destinatario
CREATE CATALOG socio_ventas USING SHARE proveedor_y.ventas_socios;
```

Datos importantes: el destinatario solo **lee**; los cambios del proveedor se ven sin volver a copiar; compartir
entre nubes o regiones genera costos de salida de datos (*egress*).

**Lakehouse Federation** es lo contrario: consultar desde Databricks bases de datos **externas** (PostgreSQL, MySQL,
Snowflake, SQL Server...) sin moverlas, creando una **conexión** y un **catálogo foráneo** gobernados por UC.
""" + refs([(7, "What is Delta Sharing?", DBX + "delta-sharing/")]))
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql("CREATE SHARE IF NOT EXISTS curso_de_b24_share COMMENT 'Prueba del curso'")
        spark.sql(f"ALTER SHARE curso_de_b24_share ADD TABLE {VENTAS}")
        spark.sql("SHOW ALL IN SHARE curso_de_b24_share").show(truncate=False)
        spark.sql("DROP SHARE curso_de_b24_share")
    except Exception as e:
        print("No puedes crear shares en este workspace:", type(e).__name__, str(e)[:150])
else:
    print("En Databricks esta celda crea un share, le añade la tabla de ventas y lo borra.")
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Etiquetar datos sensibles (`pii`, `sensibilidad`) y protegerlos con políticas ABAC en el catálogo o esquema.
* Funciones de filtro y máscara sencillas, deterministas y en un esquema de gobierno con permisos controlados.
* Revisar el linaje antes de cambiar o borrar columnas; auditar los accesos denegados.
* Delta Sharing en lugar de exportar archivos o copiar tablas a terceros.

**❌ Malas prácticas**

* Vistas dinámicas dejando a la vez acceso a la tabla base.
* Duplicar tablas "anonimizadas" para cada equipo.
* Máscaras que cambian el tipo de dato de la columna.
* Compartir por correo extractos con datos personales.

**🎯 Tips para el examen**

* Filtro de filas: función booleana + `ALTER TABLE ... SET ROW FILTER f ON (cols)`.
* Máscara: función con el valor como primer parámetro + `ALTER COLUMN c SET MASK f [USING COLUMNS (...)]`.
* `is_account_group_member()` y `current_user()` dentro de las funciones.
* ABAC: etiquetas gobernadas + `CREATE POLICY ... ROW FILTER | COLUMN MASK ... TO ... EXCEPT ... FOR TABLES
  WHEN ... MATCH COLUMNS ...`; escala a tablas nuevas.
* Linaje automático: Catalog Explorer y `system.access.table_lineage` / `column_lineage`.
* Auditoría: `system.access.audit`.
* Delta Sharing: share → recipient → `GRANT SELECT ON SHARE`; solo lectura, sin copiar; D2D u open sharing.
""")

# 11
nb.md("""
## 11. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · ¿Qué ve cada uno?

Con las políticas ABAC activas, ¿cuántos clientes ve cada usuario y cuántos correos visibles (sin `****`)?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Las políticas aplican solo a quien está en `TO` y no en `EXCEPT`: marta (analistas y analistas_co) ve 3 clientes
con datos ocultos; jorge ve todos con datos ocultos; luis, sofia y admin no están en `analistas`: ven todo.
</details>""")
nb.code('''
for nombre, u in sorted(U.items()):
    df = seg.consultar("crm.clientes", u)
    print(nombre, "→ clientes:", df.count(), "| correos visibles:", df.filter("email <> '****'").count())
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Una tabla nueva queda protegida

Registra en el simulador la tabla `crm.reclamos` (usa `VENTAS` como datos de ejemplo) con la etiqueta de tabla
`sensibilidad = alta` y la columna `pais` etiquetada `geo = pais`. ¿Cuántas filas ve marta?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Sin crear ninguna política nueva, el filtro `solo_co` se aplica porque la tabla y la columna cumplen las
condiciones de etiquetas. Esa es la ventaja de ABAC.
</details>""")
nb.code('''
seg.tablas["crm.reclamos"] = VENTAS
seg.sql("ALTER TABLE crm.reclamos SET TAGS ('sensibilidad' = 'alta')")
seg.sql("ALTER TABLE crm.reclamos ALTER COLUMN pais SET TAGS ('geo' = 'pais')")
print("marta ve", seg.consultar("crm.reclamos", U["marta"]).count(), "reclamos de", spark.table(VENTAS).count())
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Impacto de un cambio

Vas a cambiar una columna de `ventas.plata.pedidos`. ¿Qué tablas **aguas abajo** pueden verse afectadas?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Recorrido en sentido contrario al de la sección 7: de origen a destino. En Databricks, la pestaña *Lineage* lo
muestra en un grafo, y `system.access.column_lineage` lo precisa por columna.
</details>""")
nb.code('''
def aguas_abajo(tabla):
    pendientes, vistos = [tabla], set()
    while pendientes:
        t = pendientes.pop()
        for origen, destino in aristas:
            if origen == t and destino not in vistos:
                vistos.add(destino)
                pendientes.append(destino)
    return sorted(vistos)

print(aguas_abajo("ventas.plata.pedidos"))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Máscara que depende de la fila

Los teléfonos de clientes de segmento `oro` solo los ve completos `soporte`; el resto de teléfonos, cualquiera.
Escribe la función y asígnala (por tabla) con `USING COLUMNS`. Antes, quita la política ABAC de PII.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La máscara recibe el teléfono como primer argumento y `segmento` como segundo gracias a `USING COLUMNS`.
</details>""")
nb.code('''
seg.sql("DROP POLICY ocultar_pii ON SCHEMA crm")
seg.sql("""CREATE FUNCTION telefono_oro(t STRING, s STRING) RETURNS STRING
           RETURN CASE WHEN s = 'oro' AND NOT is_account_group_member('soporte') THEN 'oculto' ELSE t END""")
seg.sql("ALTER TABLE crm.clientes ALTER COLUMN telefono SET MASK telefono_oro USING COLUMNS (segmento)")
ver("crm.clientes", "jorge", "id, segmento, telefono")
''')

nb.md("Limpieza:")
nb.code('''
for t in (CLIENTES, VENTAS, LINAJE, AUDITORIA, f"{CLIENTES}_vista"):
    spark.sql(f"DROP VIEW IF EXISTS {t}") if t.endswith("_vista") else spark.sql(f"DROP TABLE IF EXISTS {t}")
if EN_DATABRICKS:
    for f_ in (f"{CLIENTES}_filtro", f"{CLIENTES}_mascara"):
        spark.sql(f"DROP FUNCTION IF EXISTS {f_}")
print("🧹 Objetos del bloque eliminados")
''')

nb.md("""
## 12. Resumen

* Vistas dinámicas (clásico), filtros de filas y máscaras de columna (en la tabla), ABAC (por etiquetas, a escala).
* Funciones con `is_account_group_member()` y `current_user()`.
* Linaje automático (Catalog Explorer, `system.access.*_lineage`) y auditoría (`system.access.audit`).
* Delta Sharing: compartir sin copiar (shares y recipients); Lakehouse Federation: consultar fuentes externas.

**Siguiente:** `B24_guia_teorica.pdf` → `B24_ejercicios.ipynb` → `B24_evaluacion.pdf`. Después, ¡los simulacros del
Bloque 25!
""")

nb.guardar(DESTINO)
