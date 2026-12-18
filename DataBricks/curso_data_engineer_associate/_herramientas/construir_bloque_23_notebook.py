"""Construye el notebook de teoría del Bloque 23 · Permisos en Unity Catalog."""
from pathlib import Path

from codigo_bloques import PREP_B23
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_23_permisos" / "B23_teoria_permisos.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 23 · Permisos: `GRANT`, `REVOKE`, `DENY` y propiedad

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Principiante-intermedio
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Conocer los **principales** (usuarios, grupos, service principals) y los **objetos asegurables**.
2. Entender la **cadena de acceso**: `USE CATALOG` + `USE SCHEMA` + el privilegio del objeto.
3. Aplicar la **herencia** de privilegios desde catálogos y esquemas.
4. Escribir `GRANT`, `REVOKE` y `SHOW GRANTS`, y gestionar la **propiedad** (`OWNER`, `MANAGE`).
5. Saber qué es `DENY`, dónde existe (y dónde no) y qué lo reemplaza en Unity Catalog.

## 🧭 Relación con el examen

* Sección **7 · Data Governance and Security (15 %)**: `GRANT`, `REVOKE` y `DENY` (7.2). Máscaras, filtros y ABAC
  están en el Bloque 24.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Principales y objetos asegurables
3. Privilegios
4. La cadena de acceso
5. Herencia
6. `GRANT`, `REVOKE` y `SHOW GRANTS`
7. Propiedad y `MANAGE`
8. `DENY`: dónde existe y qué lo reemplaza
9. Permisos reales en tu workspace
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
En Free Edition eres el único usuario, así que no puedes ver qué pasa cuando **otra** persona intenta leer una
tabla. Por eso la preparación define un **simulador** del modelo de permisos de Unity Catalog, `SimuladorUC`, que
acepta las mismas sentencias SQL (`GRANT`, `REVOKE`, `DENY`, `ALTER ... OWNER TO`) y responde si un usuario puede
hacer algo y **por qué**. `escenario_ventas()` crea este escenario:

```
ventas (dueño: admin_datos)
├── bronce: pedidos_raw (tabla), llegadas (volumen)
├── plata:  pedidos, clientes (tablas), normalizar_ciudad (función)
└── oro:    ventas_diarias (vista)
hive_metastore.default.ventas_antiguas (catálogo heredado)
Grupos: ingenieria (ana, luis) · analistas (marta, jorge y el grupo analistas_senior) · finanzas (sofia)
Las tablas, el volumen, la función y la vista son de ingenieria.
```

En la sección 9 aplicamos permisos **reales** en tu workspace.
""")
nb.code('PREFIJO = "b23"')
nb.code(PREP_B23)
nb.code('''
uc = escenario_ventas()
print(sorted(uc.objetos))
''')

# 2
nb.md(f"""
## 2. Principales y objetos asegurables

**Principales** (a quién se conceden permisos){sup(1)}:

| Principal | Ejemplo | Nota |
|---|---|---|
| Usuario | `` `ana@empresa.example` `` | Persona |
| Service principal | `` `7f3e...-id-de-aplicacion` `` | Identidad para jobs y CI/CD (Bloque 19) |
| Grupo | `` `analistas` `` | **Lo recomendado**: conceder a grupos, no a personas |
| `account users` | Todos los usuarios de la cuenta | Grupo especial |

Los grupos se definen a nivel de **cuenta** (o se sincronizan desde el proveedor de identidad con SCIM) y pueden
contener otros grupos.

**Objetos asegurables** (*securables*): metastore, catálogo, esquema, tabla, vista, vista materializada, volumen,
función, modelo, conexión, credencial de almacenamiento, ubicación externa, *share*... Los nombres llevan comillas
invertidas si tienen caracteres especiales.
""" + refs([(1, "Manage privileges in Unity Catalog", DBX + "data-governance/unity-catalog/manage-privileges/")]))

# 3
nb.md(f"""
## 3. Privilegios

| Privilegio | Sobre | Permite |
|---|---|---|
| `USE CATALOG` / `USE SCHEMA` | Catálogo / esquema | "Entrar"; **no** da acceso a datos por sí solo |
| `BROWSE` | Catálogo | Ver metadatos (nombres, columnas) sin leer datos |
| `SELECT` | Tabla, vista (o esquema/catálogo para heredar) | Leer |
| `MODIFY` | Tabla | Insertar, actualizar, borrar, `MERGE` |
| `CREATE SCHEMA` | Catálogo | Crear esquemas |
| `CREATE TABLE`, `CREATE VOLUME`, `CREATE FUNCTION`, `CREATE MATERIALIZED VIEW` | Esquema (o catálogo) | Crear objetos |
| `READ VOLUME` / `WRITE VOLUME` | Volumen | Leer / escribir archivos |
| `EXECUTE` | Función, modelo | Ejecutar |
| `APPLY TAG` | Cualquiera | Poner etiquetas |
| `MANAGE` | Cualquiera | Gestionar permisos, cambiar dueño, renombrar y borrar (sin ser dueño) |
| `ALL PRIVILEGES` | Cualquiera | Todos los privilegios aplicables **menos** `MANAGE` (y algunos externos) |

Nota: `ALL PRIVILEGES` se evalúa en el momento de usarlo, así que incluye privilegios nuevos que aparezcan{sup(2)}.
`SHOW GRANTS` muestra `ALL PRIVILEGES`, no la lista de privilegios que implica.
""" + refs([(2, "Unity Catalog privileges and securable objects", DBX + "data-governance/unity-catalog/manage-privileges/privileges")]))

# 4
nb.md("""
## 4. La cadena de acceso

Para leer `ventas.plata.pedidos` un usuario necesita **las tres cosas**:

1. `USE CATALOG` en `ventas`
2. `USE SCHEMA` en `ventas.plata`
3. `SELECT` en la tabla (o heredado de `ventas.plata` o de `ventas`)

Ni siquiera el dueño de la tabla puede leerla sin `USE CATALOG` y `USE SCHEMA` en los padres. Comprobémoslo:
""")
nb.code('''
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.sql("GRANT USE CATALOG ON CATALOG ventas TO `analistas`")
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.sql("GRANT USE SCHEMA ON SCHEMA ventas.plata TO `analistas`")
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.sql("GRANT SELECT ON TABLE ventas.plata.pedidos TO `analistas`")
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
''')
nb.md("""
Y como `jorge` está en `analistas_senior`, que está dentro de `analistas`, también puede (grupos anidados). Ana es
de `ingenieria`, el grupo dueño de la tabla, pero le falta "entrar" al catálogo:
""")
nb.code('''
uc.explicar("jorge@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.explicar("ana@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.explicar("marta@empresa.example", "MODIFY", "ventas.plata.pedidos")
''')

# 5
nb.md(f"""
## 5. Herencia

Un privilegio concedido en un **catálogo** o **esquema** vale para todos los objetos que contiene, **también los
que se creen después**{sup(3)}. Es la forma recomendada: conceder `SELECT` en el esquema de oro en vez de tabla por
tabla.
""" + refs([(3, "Inheritance model", DBX + "data-governance/unity-catalog/manage-privileges/privileges#inheritance-model")]))
nb.code('''
uc.sql("GRANT USE CATALOG ON CATALOG ventas TO `finanzas`")
uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `finanzas`")
uc.explicar("sofia@empresa.example", "SELECT", "ventas.oro.ventas_diarias")
uc.crear("TABLE", "ventas.oro.margen_mensual", "ingenieria")          # una tabla nueva
uc.explicar("sofia@empresa.example", "SELECT", "ventas.oro.margen_mensual")
uc.explicar("sofia@empresa.example", "SELECT", "ventas.plata.clientes")  # otro esquema: no
''')

# 6
nb.md(f"""
## 6. `GRANT`, `REVOKE` y `SHOW GRANTS`

```sql
GRANT USE CATALOG ON CATALOG ventas TO `analistas`;
GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `finanzas`;
GRANT SELECT, MODIFY ON TABLE ventas.plata.pedidos TO `ingenieria`;
GRANT READ VOLUME ON VOLUME ventas.bronce.llegadas TO `analistas`;
GRANT EXECUTE ON FUNCTION ventas.plata.normalizar_ciudad TO `analistas`;
GRANT CREATE TABLE ON SCHEMA ventas.plata TO `ingenieria`;

REVOKE SELECT ON TABLE ventas.plata.pedidos FROM `analistas`;

SHOW GRANTS ON TABLE ventas.plata.pedidos;              -- incluye lo heredado de esquema y catálogo
SHOW GRANTS `analistas` ON SCHEMA ventas.oro;            -- solo lo de un principal
```

Puntos clave{sup(4)}:

* `GRANT ... TO`, `REVOKE ... FROM`.
* `REVOKE` solo quita **lo concedido en ese objeto**: si el permiso viene heredado del esquema o de otro grupo del
  usuario, el acceso sigue.
* Un privilegio que no aplica al objeto da error (p. ej., `MODIFY` sobre una vista).
""" + refs([(4, "GRANT", DBX + "sql/language-manual/security-grant")]))
nb.code('''
for fila in uc.show_grants("ventas.plata.pedidos"):
    print(fila)
uc.sql("REVOKE SELECT ON TABLE ventas.plata.pedidos FROM `analistas`")
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
''')
nb.md("Revocar en la tabla no sirve si el permiso se hereda del esquema:")
nb.code('''
uc.sql("GRANT SELECT ON SCHEMA ventas.plata TO `analistas`")
uc.sql("REVOKE SELECT ON TABLE ventas.plata.pedidos FROM `analistas`")   # no había nada en la tabla
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
uc.sql("REVOKE SELECT ON SCHEMA ventas.plata FROM `analistas`")
uc.explicar("marta@empresa.example", "SELECT", "ventas.plata.pedidos")
try:
    uc.sql("GRANT MODIFY ON VIEW ventas.oro.ventas_diarias TO `finanzas`")
except ValueError as e:
    print("❌", e)
''')

# 7
nb.md(f"""
## 7. Propiedad y `MANAGE`

Cada objeto tiene un **dueño** (*owner*), por defecto quien lo creó{sup(5)}. El dueño:

* tiene todos los privilegios sobre el objeto,
* puede conceder y revocar permisos sobre él, renombrarlo, borrarlo y transferir la propiedad.

```sql
ALTER TABLE ventas.plata.pedidos OWNER TO `ingenieria`;   -- buena práctica: dueño = grupo
ALTER SCHEMA ventas.oro OWNER TO `equipo_bi`;
GRANT MANAGE ON SCHEMA ventas.oro TO `lideres_bi`;          -- gestionar sin ser dueño
```

Si el dueño es una persona y se va de la empresa, nadie más puede gestionar el objeto (salvo administradores): por
eso se recomienda que los dueños sean **grupos**. Los **administradores del metastore** pueden cambiar dueños y
conceder permisos en todo el metastore.
""" + refs([(5, "Manage Unity Catalog object ownership", DBX + "data-governance/unity-catalog/manage-privileges/ownership")]))
nb.code('''
uc.explicar("marta@empresa.example", "MANAGE", "ventas.plata.clientes")
uc.sql("GRANT MANAGE ON TABLE ventas.plata.clientes TO `analistas_senior`")
uc.explicar("jorge@empresa.example", "MANAGE", "ventas.plata.clientes")
uc.sql("ALTER TABLE ventas.plata.clientes OWNER TO `analistas`")
uc.explicar("marta@empresa.example", "MANAGE", "ventas.plata.clientes")
''')

# 8
nb.md(f"""
## 8. `DENY`: dónde existe y qué lo reemplaza

`DENY` niega explícitamente un privilegio y **gana a cualquier `GRANT`**, incluso heredado o de otro grupo. Pero
solo existe en el **catálogo heredado `hive_metastore`** (control de acceso a tablas antiguo){sup(6)}: **Unity
Catalog no admite la sentencia `DENY`**. Para deshacer un `DENY` se usa `REVOKE`.

```sql
-- hive_metastore (heredado):
DENY SELECT ON TABLE hive_metastore.default.ventas_antiguas TO `becarios`;
REVOKE SELECT ON TABLE hive_metastore.default.ventas_antiguas FROM `becarios`;   -- quita el DENY
```

En Unity Catalog el modelo es de **mínimo privilegio**: nadie tiene acceso hasta que se le concede, y se restringe
con:

* no conceder (o `REVOKE`),
* **máscaras de columna** y **filtros de fila**, y **políticas ABAC** basadas en etiquetas (Bloque 24),
* **políticas DENY de ABAC** (Beta): `CREATE POLICY ... DENY MANAGE ACCESS CONTROL ...` impide que ciertos
  principales gestionen permisos de objetos con una etiqueta, aunque sean dueños{sup(7)}.
""" + refs([(6, "DENY", DBX + "sql/language-manual/security-deny"),
            (7, "ABAC DENY policies", DBX + "data-governance/unity-catalog/abac/deny-policies")]))
nb.code('''
try:
    uc.sql("DENY SELECT ON TABLE ventas.plata.pedidos TO `finanzas`")
except ValueError as e:
    print("Unity Catalog →", e)

uc.grupo("becarios", ["pablo@empresa.example"])
uc.sql("GRANT USE CATALOG ON CATALOG hive_metastore TO `account users`")
uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA hive_metastore.default TO `account users`")
uc.explicar("pablo@empresa.example", "SELECT", "hive_metastore.default.ventas_antiguas")
uc.sql("DENY SELECT ON TABLE hive_metastore.default.ventas_antiguas TO `becarios`")
uc.explicar("pablo@empresa.example", "SELECT", "hive_metastore.default.ventas_antiguas")
uc.sql("REVOKE SELECT ON TABLE hive_metastore.default.ventas_antiguas FROM `becarios`")
uc.explicar("pablo@empresa.example", "SELECT", "hive_metastore.default.ventas_antiguas")
''')
nb.md("""
> ℹ️ El simulador usa los mismos nombres de privilegio en `hive_metastore` para simplificar; el control de acceso
> antiguo usa `USAGE` en lugar de `USE CATALOG`/`USE SCHEMA`.

Otras piezas del control de acceso que conviene conocer:

* **Vinculación de catálogos a workspaces** (*workspace-catalog binding*): un catálogo puede limitarse a ciertos
  workspaces (p. ej., `prod` solo visible desde el workspace de producción).
* **Modo de acceso del cómputo**: para usar Unity Catalog, el clúster debe estar en modo *standard* (compartido) o
  *dedicated*; serverless y los SQL warehouses lo cumplen siempre.
* **Vistas** como capa de acceso: dar `SELECT` en una vista sin dar acceso a la tabla base (el dueño de la vista
  necesita acceso a la base).
""")

# 9
nb.md("""
## 9. Permisos reales en tu workspace

En Databricks, concedemos permisos sobre un esquema de práctica al grupo `account users` (existe siempre) y los
consultamos con `SHOW GRANTS`. Eres dueño del esquema, así que puedes hacerlo.
""")
nb.code('''
if EN_DATABRICKS:
    ESQ = f"{CATALOGO}.{ESQUEMA}_b23"
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {ESQ}")
    spark.sql(f"CREATE OR REPLACE TABLE {ESQ}.tarifas AS SELECT 'basica' AS plan, 10 AS precio")
    try:
        spark.sql(f"GRANT USE SCHEMA, SELECT ON SCHEMA {ESQ} TO `account users`")
        spark.sql(f"SHOW GRANTS ON TABLE {ESQ}.tarifas").show(truncate=False)
        spark.sql(f"REVOKE SELECT ON SCHEMA {ESQ} FROM `account users`")
        spark.sql(f"SHOW GRANTS ON SCHEMA {ESQ}").show(truncate=False)
        print("Dueño:", spark.sql(f"DESCRIBE SCHEMA EXTENDED {ESQ}").filter("info_name = 'Owner'").first()[1])
    except Exception as e:
        print("No se pudieron cambiar permisos aquí:", type(e).__name__, str(e)[:200])
    spark.sql(f"DROP SCHEMA {ESQ} CASCADE")
else:
    print("En local (Spark de código abierto) no hay Unity Catalog: GRANT no está disponible. "
          "En Databricks esta celda concede, muestra y revoca permisos reales.")
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Conceder a **grupos**; los dueños también, grupos.
* Conceder en el **esquema** (o catálogo) para que la herencia cubra las tablas futuras.
* Mínimo privilegio: `USE` + `SELECT` para consumir; `MODIFY` y `CREATE` solo a quien escribe.
* Jobs de producción con **service principals** y permisos propios.

**❌ Malas prácticas**

* `ALL PRIVILEGES` a todo el mundo; conceder tabla a tabla a personas.
* Dueños individuales en objetos de producción.
* Creer que `REVOKE` en una tabla quita un permiso heredado del esquema.

**🎯 Tips para el examen**

* Leer una tabla = `USE CATALOG` + `USE SCHEMA` + `SELECT`.
* Lo concedido en catálogo o esquema se hereda (también a objetos futuros).
* `GRANT ... TO`, `REVOKE ... FROM`, `SHOW GRANTS ON`.
* Dueño = todos los privilegios + gestionar permisos; `ALTER ... OWNER TO`; `MANAGE` sin ser dueño.
* `ALL PRIVILEGES` no incluye `MANAGE`.
* `DENY` solo en `hive_metastore` (gana a GRANT; se quita con REVOKE); en UC no existe la sentencia (políticas
  ABAC DENY en Beta solo para `MANAGE ACCESS CONTROL`).
* Volúmenes: `READ VOLUME`/`WRITE VOLUME`; funciones: `EXECUTE`.
""")

# 11
nb.md("""
## 11. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · Leer archivos de un volumen

Marta (analistas) debe poder leer los archivos de `ventas.bronce.llegadas`. ¿Qué concedes?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`USE CATALOG` ya lo tiene analistas; falta `USE SCHEMA` en bronce y `READ VOLUME` en el volumen. No hace falta
`SELECT`: los volúmenes tienen sus propios privilegios.
</details>""")
nb.code('''
uc.sql("GRANT USE SCHEMA ON SCHEMA ventas.bronce TO `analistas`")
uc.sql("GRANT READ VOLUME ON VOLUME ventas.bronce.llegadas TO `analistas`")
uc.explicar("marta@empresa.example", "READ VOLUME", "ventas.bronce.llegadas")
uc.explicar("marta@empresa.example", "WRITE VOLUME", "ventas.bronce.llegadas")
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Crear tablas en plata

El grupo `ingenieria` debe poder crear tablas en `ventas.plata`. ¿Qué concedes?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`USE CATALOG` en ventas, `USE SCHEMA` y `CREATE TABLE` en el esquema.
</details>""")
nb.code('''
uc.sql("GRANT USE CATALOG ON CATALOG ventas TO `ingenieria`")
uc.sql("GRANT USE SCHEMA, CREATE TABLE ON SCHEMA ventas.plata TO `ingenieria`")
uc.explicar("luis@empresa.example", "CREATE TABLE", "ventas.plata")
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · ¿Por qué sigue leyendo?

Quitas a Jorge de los lectores de la vista `ventas.oro.ventas_diarias` con un `REVOKE SELECT ... FROM` a su
usuario, pero sigue leyendo. ¿Por qué?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Nunca se le concedió nada a él directamente: su acceso viene de un **grupo** o de la **herencia** del esquema. En
Unity Catalog no hay `DENY`; para quitarle el acceso hay que sacarlo del grupo o cambiar cómo se concede.
</details>""")
nb.code('''
uc.sql("GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `analistas`")
uc.sql("REVOKE SELECT ON VIEW ventas.oro.ventas_diarias FROM `jorge@empresa.example`")
uc.explicar("jorge@empresa.example", "SELECT", "ventas.oro.ventas_diarias")
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Matriz de acceso

Construye una tabla con quién puede leer (`SELECT`) cada tabla o vista del catálogo `ventas`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Recorremos usuarios y objetos y preguntamos al simulador. En Databricks, la información equivalente sale de
`information_schema.table_privileges` (y de `SHOW GRANTS`), sumando lo heredado.
</details>""")
nb.code('''
usuarios = sorted(u for u in uc.grupos["account users"])
tablas = sorted(o for o, d in uc.objetos.items() if d["tipo"] in ("TABLE", "VIEW") and o.startswith("ventas."))
filas = [(t, *["✅" if uc.puede(u, "SELECT", t)[0] else "·" for u in usuarios]) for t in tablas]
spark.createDataFrame(filas, ["objeto"] + [u.split("@")[0] for u in usuarios]).show(truncate=False)
''')

nb.md("""
## 12. Resumen

* Principales: usuarios, service principals, grupos (recomendado). Objetos asegurables en jerarquía.
* Cadena de acceso: `USE CATALOG` + `USE SCHEMA` + privilegio; herencia desde catálogo y esquema.
* `GRANT`/`REVOKE`/`SHOW GRANTS`; `REVOKE` no quita lo heredado ni lo de otros grupos.
* Dueño y `MANAGE`; dueños = grupos.
* `DENY` solo en `hive_metastore`; en UC, mínimo privilegio + seguridad fina (Bloque 24).

**Siguiente:** `B23_guia_teorica.pdf` → `B23_ejercicios.ipynb` → `B23_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
