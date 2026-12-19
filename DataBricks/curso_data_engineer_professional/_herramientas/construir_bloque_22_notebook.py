"""Construye el notebook de teoría del Bloque 22 · Seguridad: mínimo privilegio, ABAC y herencia."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B22
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 22
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Aplicar el **mínimo privilegio** con el modelo de privilegios de Unity Catalog y su **herencia**.",
    "Distinguir **propiedad**, `MANAGE` y `BROWSE`.",
    "Configurar las **ACL del workspace** para jobs, clusters, warehouses y notebooks.",
    "Proteger datos con **vistas dinámicas**, **filtros de filas** y **máscaras de columnas**.",
    "Escalar la protección con **governed tags** y **políticas ABAC**.",
], [
    "Preparación del entorno",
    "Privilegios de Unity Catalog y herencia",
    "Propiedad, MANAGE y BROWSE",
    "ACL del workspace",
    "Vistas dinámicas, filtros de filas y máscaras",
    "Governed tags y políticas ABAC",
    "Evaluación y conflictos",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b22", PREP_B22, """
Los permisos y políticas de Unity Catalog solo existen en Databricks, así que la preparación los **emula** con las
mismas reglas sobre una tabla de clientes (que en el emulador se llama `ventas.crm.clientes`):

* `GRUPOS` y `como(usuario)` definen quién consulta; `es_miembro(grupo)` equivale a `is_account_group_member`.
* `conceder` / `revocar` / `tiene` / `puede_leer` implementan los privilegios con herencia y propiedad.
* `TAGS`, `TAGS_COLUMNA`, `FUNCIONES` y `crear_politica(...)` emulan governed tags, funciones y `CREATE POLICY`;
  `consultar(tabla)` lee la tabla como la vería ese usuario.

El SQL real de cada paso aparece en el texto.
""")

# 2
nb.md(f"""
## 2. Privilegios de Unity Catalog y herencia

Los objetos forman una jerarquía `metastore → catálogo → esquema → tabla / vista / volumen / función / modelo`, y los
privilegios concedidos en un nivel **se heredan** hacia abajo, también en los objetos que se creen después{sup(1)}.

| Privilegio | Permite |
|---|---|
| `USE CATALOG` / `USE SCHEMA` | Entrar en el contenedor (requisito para todo lo de dentro) |
| `SELECT` / `MODIFY` | Leer / escribir (INSERT, UPDATE, DELETE, MERGE) en tablas |
| `CREATE SCHEMA`, `CREATE TABLE`, `CREATE VOLUME`, `CREATE FUNCTION` | Crear objetos dentro |
| `EXECUTE` | Usar funciones y modelos |
| `READ VOLUME` / `WRITE VOLUME` | Archivos de un volumen |
| `BROWSE` | Ver metadatos sin leer datos |
| `APPLY TAG` | Etiquetar el objeto |
| `MANAGE` | Gestionar permisos y el objeto sin ser su dueño |
| `ALL PRIVILEGES` | Todos los anteriores (salvo `MANAGE` y propiedad) |

```sql
GRANT USE CATALOG ON CATALOG ventas TO `analistas`;
GRANT USE SCHEMA, SELECT ON SCHEMA ventas.oro TO `analistas`;   -- todas las tablas, actuales y futuras
REVOKE SELECT ON TABLE ventas.oro.margenes FROM `analistas`;
SHOW GRANTS ON SCHEMA ventas.oro;
```

> 🎯 Leer una tabla exige **los tres**: `USE CATALOG` + `USE SCHEMA` + `SELECT` (en la tabla o heredado).
""" + refs([(1, "Unity Catalog privileges and securable objects", DBX + "data-governance/unity-catalog/manage-privileges/privileges")]))
nb.code('''
conceder("SELECT", "ventas.crm", "analistas_co")
print("Solo SELECT en el esquema:", puede_leer("ana@empresa.com", "ventas.crm.clientes"))
conceder("USE CATALOG", "ventas", "analistas_co")
conceder("USE SCHEMA", "ventas.crm", "analistas_co")
print("Con USE CATALOG + USE SCHEMA:", puede_leer("ana@empresa.com", "ventas.crm.clientes"))
print("¿Y una tabla futura del esquema?", puede_leer("ana@empresa.com", "ventas.crm.contratos_2027"))
print("¿Puede escribir?", tiene("ana@empresa.com", "MODIFY", "ventas.crm.clientes"))
''')
casos(nb, N, "privilegios")

# 3
nb.md("""
## 3. Propiedad, MANAGE y BROWSE

* Cada objeto tiene un **dueño** (quien lo creó, o a quien se transfirió con `ALTER ... OWNER TO`). El dueño tiene
  todos los privilegios sobre él y puede concederlos. Buena práctica: que el dueño sea un **grupo** o un service
  principal, no una persona.
* `MANAGE` permite gestionar permisos, renombrar o borrar el objeto **sin ser el dueño**.
* Los **admins del metastore** pueden transferir la propiedad de cualquier objeto; los **admins del workspace** no
  tienen acceso automático a los datos de Unity Catalog.
* `BROWSE` deja ver que el objeto existe y sus metadatos (para descubrir y pedir acceso) sin leer datos.
""")
nb.code('''
print("Sofía (dueña del catálogo) puede leer sin concesiones:", puede_leer("sofia@empresa.com", "ventas.crm.clientes"))
print("Li (sin nada):", puede_leer("li@empresa.com", "ventas.crm.clientes"))
conceder("BROWSE", "ventas", "account users")
print("Li puede ver metadatos:", tiene("li@empresa.com", "BROWSE", "ventas.crm.clientes"),
      "| ¿y leer?", puede_leer("li@empresa.com", "ventas.crm.clientes")[0])
''')

# 4
nb.md(f"""
## 4. ACL del workspace

Unity Catalog protege los **datos**; las ACL del workspace protegen los **objetos de trabajo**{sup(2)}:

| Objeto | Niveles (de menos a más) |
|---|---|
| Notebooks / carpetas | `CAN READ` → `CAN RUN` → `CAN EDIT` → `CAN MANAGE` |
| Jobs | `CAN VIEW` → `CAN MANAGE RUN` → `IS OWNER` / `CAN MANAGE` |
| Clusters | `CAN ATTACH TO` → `CAN RESTART` → `CAN MANAGE` |
| SQL warehouses | `CAN VIEW` / `CAN MONITOR` → `CAN USE` → `CAN MANAGE` / `IS OWNER` |
| Pipelines | `CAN VIEW` → `CAN RUN` → `CAN MANAGE` / `IS OWNER` |

* El **dueño de un job** define con qué identidad corre (`run_as`): usa un service principal en producción.
* Para que un analista consulte desde un warehouse necesita `CAN USE` en el warehouse **y** privilegios de Unity
  Catalog sobre los datos: son dos capas distintas.
* Las **políticas de cómputo** limitan qué clusters puede crear cada grupo.
""" + refs([(2, "Access control lists", DBX + "security/auth/access-control/")]))

# 5
nb.md(f"""
## 5. Vistas dinámicas, filtros de filas y máscaras

Tres formas de que distintos usuarios vean distintas filas o valores de **la misma** tabla{sup(3)}:

**Vista dinámica**: la lógica va en la vista con `current_user()` e `is_account_group_member()`:

```sql
CREATE VIEW crm.v_clientes AS
SELECT id, nombre,
       CASE WHEN is_account_group_member('soporte') THEN email ELSE '***' END AS email, region
FROM crm.clientes
WHERE is_account_group_member('admins_datos') OR region = 'CO';
```

**Filtro de filas y máscara de columna** en la propia tabla (función SQL + `ALTER TABLE`):

```sql
CREATE FUNCTION crm.solo_co(region STRING) RETURN is_account_group_member('admins_datos') OR region = 'CO';
ALTER TABLE crm.clientes SET ROW FILTER crm.solo_co ON (region);

CREATE FUNCTION crm.ocultar_email(email STRING)
  RETURN CASE WHEN is_account_group_member('soporte') THEN email ELSE '***' END;
ALTER TABLE crm.clientes ALTER COLUMN email SET MASK crm.ocultar_email;
```

Con filtros y máscaras los usuarios consultan la **tabla original** y la protección viaja con ella.
""" + refs([(3, "Row filters and column masks", DBX + "data-governance/unity-catalog/filters-and-masks/")]))
nb.code('''
# La vista dinámica real, en local con es_miembro() en lugar de is_account_group_member()
spark.sql(f"""
CREATE OR REPLACE TEMP VIEW v_clientes_dinamica AS
SELECT id, nombre,
       CASE WHEN es_miembro('admins_datos') THEN email ELSE '***' END AS email, region
FROM {T_CLIENTES}
WHERE es_miembro('admins_datos') OR region = 'CO'
""")
for u in ("ana@empresa.com", "sofia@empresa.com"):
    como(u)
    print("Consulta como", u)
    spark.table("v_clientes_dinamica").orderBy("id").show()
''')

# 6
nb.md(f"""
## 6. Governed tags y políticas ABAC

Con cientos de tablas, poner una máscara a mano en cada columna no escala. **ABAC** (*attribute-based access
control*) aplica la protección según **etiquetas**{sup(4)}:

1. Un admin define **governed tags** a nivel de cuenta (por ejemplo `pii` con valores `email`, `telefono`). Aplicarlas
   exige `ASSIGN` sobre la etiqueta y `APPLY TAG` sobre el objeto. Catálogos, esquemas y tablas **heredan** etiquetas;
   las columnas no.
2. Se crea una **política** en un catálogo, esquema o tabla que dice qué función aplicar, a quién y sobre qué
   columnas, según sus etiquetas:

```sql
CREATE POLICY ocultar_emails
ON CATALOG ventas
COMMENT 'Enmascara toda columna etiquetada pii=email'
COLUMN MASK seguridad.enmascarar_email
TO `account users` EXCEPT `cumplimiento`
FOR TABLES
MATCH COLUMNS has_tag_value('pii', 'email') AS c
ON COLUMN c;

CREATE POLICY solo_mi_region
ON SCHEMA ventas.crm
ROW FILTER seguridad.solo_region
TO `analistas_co`
FOR TABLES
WHEN has_tag_value('sensibilidad', 'alta')
MATCH COLUMNS has_tag('geo_region') AS r
USING COLUMNS (r, 'CO');
```

* Crear una política exige `MANAGE` (o ser dueño) sobre el objeto y `EXECUTE` sobre la función. Cómputo: DBR 16.4+ o
  serverless.
* `WHEN` mira las etiquetas de la **tabla** (incluidas las heredadas); `MATCH COLUMNS` las de cada **columna**.
* Las tablas nuevas que lleguen con las etiquetas quedan protegidas **automáticamente**.
""" + refs([(4, "Create and manage ABAC policies", DBX + "data-governance/unity-catalog/abac/policies")]))
nb.code('''
crear_politica("ocultar_emails", "ventas", "COLUMN MASK", "enmascarar_email", para={"account users"},
               excepto={"admins_datos"}, columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c"])
crear_politica("solo_mi_region", "ventas.crm", "ROW FILTER", "solo_region", para={"analistas_co"},
               cuando="has_tag_value('sensibilidad', 'alta')", columnas={"r": "has_tag('geo_region')"}, usando=["r", "CO"])
for u in ("ana@empresa.com", "sofia@empresa.com"):
    print(u, "→", [p["nombre"] for p in politicas_efectivas(u, "ventas.crm.clientes")])
    consultar("ventas.crm.clientes", usuario=u).orderBy("id").show()
''')
nb.code('''
# Una tabla nueva con una columna etiquetada queda protegida sin tocar la política
TAGS_COLUMNA["ventas.crm.clientes"]["telefono"] = {"pii": "telefono"}
crear_politica("ocultar_telefonos", "ventas", "COLUMN MASK", "ultimos", para={"account users"}, excepto={"admins_datos"},
               columnas={"t": "has_tag_value('pii', 'telefono')"}, sobre="t", usando=["t", 4])
consultar("ventas.crm.clientes", usuario="ana@empresa.com").select("nombre", "email", "telefono").show()
''')
casos(nb, N, "mecanismo")

# 7
nb.md(f"""
## 7. Evaluación y conflictos

* Solo puede resolverse **un filtro de filas distinto** por tabla y usuario, y **una máscara distinta** por columna y
  usuario. Si hay más, la consulta falla (`COLUMN_MASKS_FEATURE_NOT_SUPPORTED.MULTIPLE_MASKS`){sup(5)}.
* Un filtro o máscara aplicado **a mano** en la tabla entra en conflicto con uno de ABAC sobre el mismo objetivo.
* **Nadie está exento por ser dueño o admin**: la exención es estar en `EXCEPT`. Operaciones como clonar o compartir
  la tabla exigen que quien las ejecuta esté exento.
* En **vistas**, el acceso a las tablas de debajo se comprueba con el dueño de la vista, pero las políticas se evalúan
  con la identidad de **quien consulta**.
* `SHOW EFFECTIVE POLICIES ON TABLE t` muestra las políticas que aplican, incluidas las heredadas.
""" + refs([(5, "ABAC policy evaluation", DBX + "data-governance/unity-catalog/abac/policy-evaluation")]))
nb.code('''
crear_politica("otra_mascara_email", "ventas.crm", "COLUMN MASK", "ultimos", para={"analistas_co"},
               columnas={"c": "has_tag_value('pii', 'email')"}, sobre="c", usando=["c", 6])
try:
    consultar("ventas.crm.clientes", usuario="ana@empresa.com").show()
except RuntimeError as e:
    print("❌", e)
POLITICAS[:] = [p for p in POLITICAS if p["nombre"] != "otra_mascara_email"]
''')
casos(nb, N, "abac")

# 8
nb.md("""
## 8. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Conceder a **grupos**, en el nivel más alto que tenga sentido (esquema o catálogo), solo lo necesario.
* Dueños de objetos: grupos o service principals.
* Governed tags + ABAC para PII a escala; `EXCEPT` para los equipos exentos.
* Jobs de producción con `run_as` de un service principal con privilegios mínimos.

**❌ Malas prácticas**

* `ALL PRIVILEGES` para todos; concesiones a personas una a una.
* Copias de tablas filtradas por región o rol.
* Filtros manuales y políticas ABAC sobre la misma tabla.
* Suponer que un admin del workspace ve todos los datos.

**🎯 Tips para el examen**

* Leer = `USE CATALOG` + `USE SCHEMA` + `SELECT`; la herencia baja a objetos actuales y futuros.
* `BROWSE` = metadatos sin datos; `MANAGE` = gestionar sin ser dueño.
* `ALTER TABLE ... SET ROW FILTER f ON (col)` / `ALTER COLUMN c SET MASK f`.
* `CREATE POLICY ... ON CATALOG|SCHEMA|TABLE ... ROW FILTER|COLUMN MASK ... TO ... EXCEPT ... FOR TABLES WHEN ...
  MATCH COLUMNS ... ON COLUMN ... USING COLUMNS`.
* Una máscara distinta por columna y usuario; exención solo con `EXCEPT`.
""")

# 9
nb.md("## 9. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Lo mínimo para leer", """
Concede a `analistas_us` lo mínimo para que Li pueda leer `ventas.crm.clientes`, y solo esa tabla.
""", """
`USE CATALOG` y `USE SCHEMA` no dan acceso a datos; `SELECT` en la tabla limita a esa tabla.
""", '''
conceder("USE CATALOG", "ventas", "analistas_us")
conceder("USE SCHEMA", "ventas.crm", "analistas_us")
conceder("SELECT", "ventas.crm.clientes", "analistas_us")
print(puede_leer("li@empresa.com", "ventas.crm.clientes"), "| otra tabla:", puede_leer("li@empresa.com", "ventas.crm.pedidos"))
''')
resuelto(nb, "🟡", 2, "Vista dinámica por región", """
Cambia la vista dinámica para que los miembros de `analistas_us` vean solo la región `US` y los de `analistas_co` solo
`CO`. Consulta como Li.
""", """
Cada grupo con su condición, unidas por `OR`; los admins ven todo.
""", '''
spark.sql(f"""
CREATE OR REPLACE TEMP VIEW v_clientes_dinamica AS
SELECT id, nombre, region FROM {T_CLIENTES}
WHERE es_miembro('admins_datos') OR (es_miembro('analistas_us') AND region = 'US')
   OR (es_miembro('analistas_co') AND region = 'CO')""")
como("li@empresa.com")
spark.table("v_clientes_dinamica").show()
''')
resuelto(nb, "🔴", 3, "Política para la región US", """
Crea una política de filtro de filas para `analistas_us` que muestre solo `US` en las tablas sensibles del esquema y
consulta como Li.
""", """
La misma función con otro argumento constante en `USING COLUMNS`. Ana sigue con su propia política (`CO`).
""", '''
crear_politica("solo_us", "ventas.crm", "ROW FILTER", "solo_region", para={"analistas_us"},
               cuando="has_tag_value('sensibilidad', 'alta')", columnas={"r": "has_tag('geo_region')"}, usando=["r", "US"])
consultar("ventas.crm.clientes", usuario="li@empresa.com").show()
''')
resuelto(nb, "🟣", 4, "Exención y conflicto", """
Añade a Li al grupo `admins_datos` y explica qué políticas le aplican ahora y por qué la consulta falla o no.
""", """
Li sigue en `analistas_us` (el filtro `solo_us` no tiene `EXCEPT`) pero queda exenta de las máscaras, que tienen
`EXCEPT admins_datos`. Un solo filtro distinto → no hay conflicto.
""", '''
GRUPOS["li@empresa.com"].add("admins_datos")
print([p["nombre"] for p in politicas_efectivas("li@empresa.com", "ventas.crm.clientes")])
consultar("ventas.crm.clientes", usuario="li@empresa.com").show()
GRUPOS["li@empresa.com"].discard("admins_datos")
''')

nb.md("Limpieza:")
nb.code('''
como("ana@empresa.com")
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Leer exige USE CATALOG + USE SCHEMA + SELECT; los privilegios se heredan hacia abajo, también en objetos futuros.",
    "Dueño, MANAGE y BROWSE; las ACL del workspace protegen notebooks, jobs, clusters y warehouses.",
    "Vistas dinámicas, filtros de filas y máscaras protegen distintas filas o valores de la misma tabla.",
    "ABAC: governed tags + CREATE POLICY en catálogo o esquema protege a escala, también tablas nuevas.",
    "Una máscara y un filtro distintos por usuario; exención solo con EXCEPT.",
])
nb.guardar(notebook_teoria(N))
