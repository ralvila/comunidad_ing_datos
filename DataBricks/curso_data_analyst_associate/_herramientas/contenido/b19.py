from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

UC = DBX + "data-governance/unity-catalog/"
b = Bloque(19, "seguridad", "Asegurar los datos: permisos, propiedad y datos personales",
    "Modelo de privilegios de Unity Catalog, GRANT y REVOKE, filtros de fila, máscaras y buenas prácticas",
    "dar a cada persona el acceso que necesita y proteger los datos personales.",
    ["Usar `GRANT` y `REVOKE` con el **modelo de privilegios** de Unity Catalog.", "Explicar la **herencia** y el papel del **dueño**.", "Proteger datos personales con **filtros de fila** y **máscaras de columna**.",
     "Aplicar buenas prácticas de **almacenamiento, propiedad y PII**."],
    ["Privilegios y jerarquía.", "GRANT y REVOKE.", "Dueños y roles.", "Filtros de fila y máscaras.", "Datos personales y buenas prácticas."],
    {9: "roles y compartición en Unity Catalog, espacio de nombres de tres niveles, almacenamiento seguro, propiedad y PII"})
b.prep("Creamos `b19_permisos` (concesiones por nivel) y `b19_miembros` (personas y grupos) para razonar sobre accesos.", sql="""
CREATE OR REPLACE TABLE b19_permisos AS SELECT * FROM VALUES
  ('analistas', 'CATALOG', 'prod', 'USE CATALOG'), ('analistas', 'SCHEMA', 'prod.ventas', 'USE SCHEMA'),
  ('analistas', 'SCHEMA', 'prod.ventas', 'SELECT'), ('finanzas', 'CATALOG', 'prod', 'USE CATALOG'),
  ('finanzas', 'CATALOG', 'prod', 'USE SCHEMA'), ('finanzas', 'CATALOG', 'prod', 'SELECT'),
  ('practicantes', 'TABLE', 'prod.ventas.pedidos', 'SELECT'), ('practicantes', 'CATALOG', 'prod', 'USE CATALOG'),
  ('ingenieria', 'SCHEMA', 'prod.ventas', 'MODIFY') AS t(grupo, nivel, objeto, privilegio);
CREATE OR REPLACE TABLE b19_miembros AS SELECT * FROM VALUES
  ('ana', 'analistas'), ('luis', 'finanzas'), ('sara', 'practicantes'), ('jorge', 'ingenieria'), ('ana', 'ingenieria')
  AS t(usuario, grupo)""")
b.limpiar("DROP TABLE IF EXISTS b19_permisos", "DROP TABLE IF EXISTS b19_miembros")

b.sec("El modelo de privilegios", """
En Unity Catalog nadie accede a nada hasta que recibe un permiso. Para leer una tabla hacen falta **tres** privilegios{{Manage privileges in Unity Catalog|https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/}}:

1. **`USE CATALOG`** en el catálogo.
2. **`USE SCHEMA`** en el esquema.
3. **`SELECT`** en la tabla.

Piensa en un edificio: entrada, piso y oficina. Tener la llave de la oficina no sirve si no puedes entrar al edificio.

| Privilegio | Permite |
|---|---|
| `BROWSE` | Ver que el objeto existe y sus metadatos, sin leer datos |
| `USE CATALOG`, `USE SCHEMA` | Entrar al catálogo o al esquema |
| `SELECT` | Leer tablas y vistas |
| `MODIFY` | Insertar, actualizar y borrar datos |
| `CREATE TABLE`, `CREATE SCHEMA` | Crear objetos |
| `READ VOLUME`, `WRITE VOLUME` | Leer o escribir archivos |
| `EXECUTE` | Usar una función |
| `APPLY TAG` | Agregar etiquetas |
| `MANAGE` | Administrar permisos y el objeto, sin ser dueño |
| `ALL PRIVILEGES` | Todos los que apliquen al objeto, salvo algunos como `MANAGE` |

**Herencia:** un privilegio en un catálogo o esquema se aplica a **todos los objetos que contiene, actuales y futuros**.
""")
b.fig(flujo, "Los tres permisos para leer una tabla.", ["Catálogo", "Esquema", "Tabla", "Datos"], detalle=["USE CATALOG", "USE SCHEMA", "SELECT", "filtros de fila y máscaras"])

b.sec("GRANT, REVOKE y SHOW GRANTS", """
```sql
-- Acceso de lectura a un esquema completo, para un grupo
GRANT USE CATALOG ON CATALOG prod TO `analistas`;
GRANT USE SCHEMA, SELECT ON SCHEMA prod.ventas TO `analistas`;

-- Solo una tabla
GRANT SELECT ON TABLE prod.ventas.pedidos TO `practicantes`;

-- Quitar y revisar
REVOKE SELECT ON TABLE prod.ventas.pedidos FROM `practicantes`;
SHOW GRANTS ON SCHEMA prod.ventas;
SHOW GRANTS `analistas` ON TABLE prod.ventas.pedidos;
```

**En la interfaz:** Catalog Explorer → objeto → **Permissions** → **Grant**.

* Concede a **grupos**, no a personas.
* Aplica el **mínimo privilegio**: solo lo necesario.
* `REVOKE` quita lo que se concedió **en ese nivel**. Si el grupo heredaba `SELECT` del catálogo, seguirá leyendo. En Unity Catalog no existe `DENY`.
* Compartir **fuera** de la organización se hace con **Delta Sharing**, no con `GRANT` a un correo externo.
""")
b.sql("SHOW GRANTS ON SCHEMA workspace.curso_analista", dbx=True)
b.md("Con las tablas de ejemplo, ¿quién puede leer `prod.ventas.pedidos`? Cada privilegio puede venir de cualquier nivel superior:")
b.sql("""
SELECT m.usuario,
       MAX(p.privilegio = 'USE CATALOG' AND p.objeto = 'prod') AS entra_catalogo,
       MAX(p.privilegio = 'USE SCHEMA' AND p.objeto IN ('prod', 'prod.ventas')) AS entra_esquema,
       MAX(p.privilegio = 'SELECT' AND p.objeto IN ('prod', 'prod.ventas', 'prod.ventas.pedidos')) AS lee_tabla
FROM b19_miembros m JOIN b19_permisos p ON m.grupo = p.grupo
GROUP BY m.usuario ORDER BY m.usuario""")
b.md("Sara tiene `SELECT`, pero no `USE SCHEMA`: **no** puede leer la tabla. Jorge tiene `MODIFY`, pero no puede entrar.")
b.casos("¿puede leer la tabla?",
    ("Pedro tiene `SELECT` en la tabla y `USE SCHEMA`, pero no `USE CATALOG`.", "no", "Le falta el primer nivel."),
    ("El grupo de Laura recibió `SELECT` en el catálogo el mes pasado y hoy crearon una tabla nueva.", "si", "La herencia incluye objetos futuros, si también tiene `USE CATALOG` y `USE SCHEMA`."),
    ("Quitaste a Iván el `SELECT` de la tabla con `REVOKE`.", "depende", "Si lo hereda del esquema o de otro grupo, todavía puede leerla."))

b.sec("Dueños y roles", """
| Rol | Qué hace |
|---|---|
| **Administración de la cuenta** (*account admin*) | Crea metastores, usuarios y grupos de la cuenta |
| **Administración del metastore** | Opcional. Gobierna el metastore: puede transferir la propiedad de objetos |
| **Administración del workspace** | Administra un workspace: usuarios, warehouses |
| **Dueño** (*owner*) | Todos los privilegios sobre su objeto; puede concederlos |

Quien **crea** un objeto es su dueño. En producción, el dueño debería ser un **grupo**: si la persona se va, el objeto no queda sin responsable{{Manage Unity Catalog object ownership|https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ownership}}.

```sql
ALTER TABLE prod.ventas.pedidos SET OWNER TO `equipo_datos`;
```
""")
b.casos("¿quién debe ser el dueño?",
    ("Una tabla de producción que usan tres áreas, propiedad de la persona que la creó.", "no", "Transfiérela a un grupo responsable."),
    ("Una tabla de pruebas en tu esquema personal, a tu nombre.", "si", "Es temporal y solo la usas tú."),
    ("Das `ALL PRIVILEGES` a los analistas para que no pidan permisos.", "no", "Rompe el mínimo privilegio: podrían borrar datos."))

b.sec("Filtros de fila y máscaras de columna", """
Protegen la **propia tabla**: se aplican en el editor, los dashboards, Genie y cualquier otra herramienta{{Row filters and column masks|https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/}}.

```sql
-- Filtro de fila: gerencia ve todo; los demás, solo Centro
CREATE FUNCTION prod.ventas.filtro_region(region STRING) RETURNS BOOLEAN
RETURN is_account_group_member('gerencia') OR region = 'Centro';
ALTER TABLE prod.ventas.pedidos SET ROW FILTER prod.ventas.filtro_region ON (region);

-- Máscara: solo servicio al cliente ve el correo completo
CREATE FUNCTION prod.ventas.mascara_email(email STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('servicio') THEN email ELSE '***' END;
ALTER TABLE prod.ventas.clientes ALTER COLUMN email SET MASK prod.ventas.mascara_email;
```

| | Vista dinámica | Filtro de fila y máscara | Políticas ABAC |
|---|---|---|---|
| Protege | Solo a quien usa la vista | La tabla, siempre | Muchas tablas a la vez |
| Se define en | La consulta de la vista | Cada tabla | Un catálogo o esquema, según **governed tags** |
| Úsalo cuando | Quieres exponer una versión simplificada | Pocas tablas con reglas propias | Una regla para todos los datos con la misma etiqueta |

**ABAC** (*attribute-based access control*) permite reglas como "enmascara toda columna con la etiqueta `pii`"{{Attribute-based access control|https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/}}.
""")
b.sql("""
-- La lógica de la máscara, probada con una columna que simula el grupo
SELECT g.grupo, c.id_cliente,
       CASE WHEN g.grupo = 'servicio' THEN c.email ELSE regexp_replace(c.email, '^[^@]+', '***') END AS email,
       CASE WHEN g.grupo = 'servicio' THEN c.telefono ELSE CONCAT('******', RIGHT(c.telefono, 4)) END AS telefono
FROM (SELECT * FROM clientes ORDER BY id_cliente LIMIT 1) c
CROSS JOIN (SELECT * FROM VALUES ('servicio'), ('marketing') AS t(grupo)) g ORDER BY g.grupo DESC""")
b.casos("¿máscara de columna?",
    ("Marketing necesita contar clientes por ciudad, pero no ver correos.", "si", "La máscara oculta el correo y deja el resto disponible."),
    ("Cada vendedor debe ver solo sus propios clientes.", "no", "Eso es un **filtro de fila**. La máscara cambia valores, no quita filas."),
    ("Hay 200 tablas con columnas de datos personales etiquetadas como `pii`.", "depende", "Funciona, pero configurar 200 máscaras es costoso. Una política ABAC basada en la etiqueta es mejor."))

b.sec("Datos personales y buenas prácticas de almacenamiento", """
**PII** (*personally identifiable information*) es la información que identifica a una persona: nombre, documento, correo, teléfono, dirección.

| Práctica | Cómo |
|---|---|
| **Minimizar** | No copies datos personales a tablas que no los necesitan |
| **Clasificar** | Governed tag en cada columna sensible |
| **Restringir** | Mínimo privilegio, máscaras y filtros de fila |
| **Seudonimizar** | Reemplazar por un código: `sha2(CONCAT(email, 'sal secreta'), 256)` |
| **Agregar** | Compartir totales, no registros. Evita grupos con muy pocas personas |
| **Eliminar** | Un `DELETE` crea una versión nueva; los datos siguen en las versiones anteriores hasta `VACUUM` |
| **Auditar** | `system.access.audit` registra quién accedió |

**Almacenamiento:**

* Prefiere tablas y volúmenes **gestionados**: Unity Catalog controla el acceso a los archivos.
* No des acceso directo al bucket de S3 donde están las tablas: se saltaría Unity Catalog.
* Separa `dev` y `prod` en catálogos distintos.
* Guarda las contraseñas en **secretos**, nunca en una consulta o notebook.
* No publiques datos personales en un dashboard con permisos compartidos.
""")
b.sql("""
-- Seudonimizar: el mismo cliente recibe siempre el mismo código, sin mostrar su correo
SELECT LEFT(sha2(CONCAT(email, 'cambia-esta-sal'), 256), 12) AS codigo, segmento, ciudad
FROM clientes ORDER BY id_cliente LIMIT 3""")
b.fig(arbol, "¿Qué protección uso?", [("Nadie de ese equipo debe leer la tabla", "No conceder SELECT"), ("Debe ver la tabla, pero solo algunas filas", "Filtro de fila"), ("Debe ver la fila, pero no el valor", "Máscara de columna"), ("La misma regla en muchas tablas", "Política ABAC con governed tags"),
    ("Compartir con otra organización", "Delta Sharing"), ("Analizar sin identificar personas", "Seudonimizar o agregar")])

b.consejos(["Concede permisos a grupos y en el nivel más bajo que resuelva la necesidad.", "Haz dueño a un grupo.", "Etiqueta los datos personales al crearlos.", "Revisa los permisos cada cierto tiempo con `SHOW GRANTS`."],
    ["Dar `SELECT` y olvidar `USE CATALOG` o `USE SCHEMA`.", "Usar filtros de dashboard como seguridad.", "Creer que un `DELETE` borra de inmediato los datos personales de los archivos.", "Dar `ALL PRIVILEGES` por comodidad."],
    ["Leer = `USE CATALOG` + `USE SCHEMA` + `SELECT`.", "*Current and future objects* → concede en el esquema o catálogo.", "*Hide values* → **column mask**; *hide rows* → **row filter**.", "*Least privilege* y grupos casi siempre son la respuesta correcta.", "*Discover without reading data* → `BROWSE`."])

b.resuelto("🟢", "Escribe los GRANT", "El grupo `marketing` debe leer solo la tabla `prod.ventas.clientes`. ¿Cuántas sentencias hacen falta?", "Tres privilegios, uno por nivel. `SELECT` se concede solo en la tabla.",
    "SELECT * FROM VALUES (1, 'GRANT USE CATALOG ON CATALOG prod TO `marketing`'), (2, 'GRANT USE SCHEMA ON SCHEMA prod.ventas TO `marketing`'),\n  (3, 'GRANT SELECT ON TABLE prod.ventas.clientes TO `marketing`') AS t(paso, sentencia)")
b.resuelto("🟡", "Un filtro de fila simulado", "Muestra cuántos clientes vería un usuario cuya regla es `segmento = 'Empresa'` y cuántos vería gerencia.", "El filtro es una condición que se agrega a cada consulta, sin que el usuario la escriba.",
    "SELECT 'gerencia' AS usuario, COUNT(*) AS clientes FROM clientes\nUNION ALL SELECT 'ventas_empresa', COUNT(*) FROM clientes WHERE segmento = 'Empresa'")
b.resuelto("🔴", "Encuentra datos personales", "Busca en `clientes` qué columnas de texto parecen contener correos o teléfonos.", "Se comprueba el patrón en los datos, no en el nombre de la columna. El resultado indica qué etiquetar.",
    """
SELECT columna, ROUND(100 * AVG(IF(valor RLIKE '^[^@ ]+@[^@ ]+[.][a-z]{2,}$', 1, 0))) AS pct_correo,
       ROUND(100 * AVG(IF(valor RLIKE '^3[0-9]{9}$', 1, 0))) AS pct_telefono
FROM (SELECT stack(4, 'nombre', nombre, 'email', email, 'telefono', telefono, 'ciudad', ciudad) AS (columna, valor) FROM clientes)
GROUP BY columna ORDER BY columna""")
b.resuelto("🟣", "Grupos demasiado pequeños", "Antes de compartir un resumen por ciudad y segmento, encuentra los grupos con menos de 3 clientes, donde se podría identificar a alguien.", "Agregar no siempre protege: con una sola persona en el grupo, el total es su dato.",
    "SELECT ciudad, segmento, COUNT(*) AS clientes FROM clientes GROUP BY ciudad, segmento HAVING COUNT(*) < 3 ORDER BY clientes, ciudad, segmento")

b.ejercicio("m1", "Privilegios por grupo", "Con `b19_permisos`, número de privilegios distintos de cada grupo. Columnas: `grupo`, `privilegios`.", ["`COUNT(DISTINCT privilegio)`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT grupo, COUNT(DISTINCT privilegio) AS privilegios FROM b19_permisos GROUP BY grupo")
b.ejercicio("m2", "El privilegio mínimo", """Escribe el privilegio con mayúsculas. Columnas: `caso`, `privilegio`.

1. Descubrir tablas sin leer sus datos.
2. Leer una tabla.
3. Insertar y actualizar filas.
4. Usar una función.
5. Leer archivos de un volumen.""", ["Repasa la tabla de privilegios."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'BROWSE'), (2, 'SELECT'), (3, 'MODIFY'), (4, 'EXECUTE'), (5, 'READ VOLUME') AS t(caso, privilegio)")
b.ejercicio("m3", "Una máscara de teléfono", "Muestra de `clientes` el `id_cliente` y el teléfono con los últimos 4 dígitos visibles y el resto como `*` (6 asteriscos). Columnas: `id_cliente`, `telefono`.", ["`CONCAT('******', RIGHT(telefono, 4))`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT id_cliente, CONCAT('******', RIGHT(telefono, 4)) AS telefono FROM clientes")
b.ejercicio("d1", "Quién puede leer", "Con las dos tablas de permisos, lista los usuarios que **sí** pueden leer `prod.ventas.pedidos`. Columna: `usuario`.", ["Necesita los tres privilegios, de cualquiera de sus grupos y niveles superiores.", "`HAVING MAX(...) AND MAX(...) AND MAX(...)`."],
"""
CREATE OR REPLACE TEMP VIEW r_d1 AS
SELECT m.usuario FROM b19_miembros m JOIN b19_permisos p ON m.grupo = p.grupo GROUP BY m.usuario
HAVING MAX(p.privilegio = 'USE CATALOG' AND p.objeto = 'prod')
   AND MAX(p.privilegio = 'USE SCHEMA' AND p.objeto IN ('prod', 'prod.ventas'))
   AND MAX(p.privilegio = 'SELECT' AND p.objeto IN ('prod', 'prod.ventas', 'prod.ventas.pedidos'))""")
b.ejercicio("d2", "Qué falta", "Para `practicantes` e `ingenieria`, indica qué privilegio de los tres necesarios para leer `prod.ventas.pedidos` les falta. Columnas: `grupo`, `falta`. Una fila por privilegio faltante.", ["Crea los requisitos con `VALUES`.", "`LEFT ANTI JOIN` con los permisos del grupo."],
"""
CREATE OR REPLACE TEMP VIEW r_d2 AS
WITH req AS (SELECT * FROM VALUES ('USE CATALOG'), ('USE SCHEMA'), ('SELECT') AS t(falta)),
g AS (SELECT * FROM VALUES ('practicantes'), ('ingenieria') AS t(grupo))
SELECT g.grupo, r.falta FROM g CROSS JOIN req r
LEFT ANTI JOIN b19_permisos p ON p.grupo = g.grupo AND p.privilegio = r.falta""")
b.ejercicio("s1", "Resumen que protege", """Entrega clientes por ciudad y segmento, pero reemplaza el conteo por `NULL` si hay menos de 3 personas en el grupo. Columnas: `ciudad`, `segmento`, `clientes`.""", ["`CASE WHEN COUNT(*) >= 3 THEN COUNT(*) END`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT ciudad, segmento, CASE WHEN COUNT(*) >= 3 THEN COUNT(*) END AS clientes FROM clientes GROUP BY ciudad, segmento")
b.ejercicio("s2", "Unir sin exponer", """Une `clientes` y `ventas` sin mostrar datos personales: por cliente, un código seudónimo (primeros 10 caracteres de `sha2(CONCAT(id_cliente, 'sal'), 256)`), su segmento e importe total. Solo clientes con ventas por encima de 10 millones. Columnas: `codigo`, `segmento`, `importe`.""", ["Agrega por `id_cliente` antes de crear el código."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT LEFT(sha2(CONCAT(c.id_cliente, 'sal'), 256), 10) AS codigo, c.segmento, SUM(v.importe) AS importe\nFROM clientes c JOIN ventas v ON c.id_cliente = v.id_cliente GROUP BY c.id_cliente, c.segmento HAVING SUM(v.importe) > 10000000")

q = b.q
q("Privilegios", "¿Qué privilegios mínimos permiten leer la tabla prod.ventas.pedidos?", ("USE CATALOG, USE SCHEMA y SELECT", "Uno por cada nivel."), ("Solo SELECT en la tabla", "Faltan los niveles superiores."), ("ALL PRIVILEGES en el metastore", "Es excesivo."), ("MODIFY en el esquema", "No permite entrar ni leer por sí solo."))
q("Privilegios", "Una persona tiene SELECT en una tabla, pero recibe un error de permisos en el esquema. ¿Qué falta?", ("USE SCHEMA", "Permite entrar al esquema."), ("CREATE TABLE", "Es para crear."), ("APPLY TAG", "Es para etiquetar."), ("EXECUTE", "Es para funciones."))
q("Privilegios", "¿Qué privilegio permite descubrir que una tabla existe sin leer sus datos?", ("BROWSE", "Muestra metadatos."), ("SELECT", "Permite leer."), ("MODIFY", "Permite escribir."), ("MANAGE", "Permite administrar."))
q("Privilegios", "¿Qué privilegio permite insertar y borrar filas?", ("MODIFY", "Cubre INSERT, UPDATE y DELETE."), ("SELECT", "Solo lectura."), ("USE SCHEMA", "Solo permite entrar."), ("CREATE TABLE", "Crea tablas nuevas."))
q("Herencia", "Concedes SELECT en un esquema. Mañana se crea una tabla nueva allí. ¿El grupo puede leerla?", ("Sí, la herencia incluye objetos futuros", "También necesita USE CATALOG y USE SCHEMA."), ("No, hay que volver a conceder", "La herencia lo evita."), ("Solo si la tabla es externa", "El tipo no influye."), ("Solo el dueño puede leerla", "El grupo hereda."))
q("Herencia", "Ejecutas REVOKE SELECT en una tabla y el grupo todavía la lee. ¿Por qué?", ("Hereda SELECT del esquema o del catálogo", "Hay que revocarlo en ese nivel."), ("REVOKE tarda 24 horas", "Es casi inmediato."), ("REVOKE solo funciona con personas", "Funciona con grupos."), ("La tabla está en caché para siempre", "Los permisos se comprueban."))
q("GRANT", "¿Qué sentencia da lectura de una tabla al grupo analistas?", ("GRANT SELECT ON TABLE t TO `analistas`", "Es la sintaxis correcta."), ("ALLOW SELECT ON t FOR analistas", "No existe ALLOW."), ("GRANT READ TO t FOR analistas", "Sintaxis inválida."), ("SHARE TABLE t WITH analistas", "No es la sentencia."))
q("GRANT", "¿Qué sentencia muestra los permisos de una tabla?", ("SHOW GRANTS ON TABLE t", "Lista concesiones."), ("DESCRIBE HISTORY t", "Muestra versiones."), ("SHOW TABLES", "Lista tablas."), ("EXPLAIN t", "Muestra planes."))
q("GRANT", "¿Por qué conceder a grupos en vez de a personas?", ("Los cambios de personal se gestionan en el grupo", "Es más simple y seguro."), ("Las personas no pueden recibir permisos", "Sí pueden."), ("Los grupos leen más rápido", "No influye."), ("Es obligatorio en Delta", "No es obligatorio."))
q("GRANT", "¿Qué significa mínimo privilegio?", ("Dar solo el acceso necesario para la tarea", "Reduce riesgos."), ("Dar acceso a todos por un día", "No es eso."), ("Dar ALL PRIVILEGES y revisar después", "Es lo contrario."), ("No dar acceso a nadie", "Impide trabajar."))
q("Dueños", "¿Quién es el dueño inicial de una tabla?", ("Quien la crea", "Después se puede transferir."), ("El administrador de la cuenta", "No automáticamente."), ("El primer usuario que la lee", "No tiene relación."), ("El SQL warehouse", "No es una identidad."))
q("Dueños", "¿Quién debería ser dueño de una tabla crítica de producción?", ("Un grupo responsable", "No depende de una persona."), ("La persona que la creó, siempre", "Si se va, queda sin responsable."), ("Todos los usuarios", "Rompe el control."), ("Nadie", "Siempre hay un dueño."))
q("Dueños", "¿Qué sentencia transfiere la propiedad de una tabla?", ("ALTER TABLE t SET OWNER TO `grupo`", "Cambia el dueño."), ("GRANT OWNER ON t TO `grupo`", "No es un privilegio que se conceda."), ("UPDATE t SET owner = 'grupo'", "Cambia datos, no metadatos."), ("MOVE TABLE t TO `grupo`", "No existe."))
q("Filas y columnas", "Cada gerente debe ver solo las filas de su región en la tabla, desde cualquier herramienta. ¿Qué usas?", ("Un filtro de fila en la tabla", "Se aplica siempre."), ("Un filtro del dashboard", "No es seguridad."), ("Una máscara de columna", "Cambia valores, no quita filas."), ("Una carpeta por gerente", "Duplica datos."))
q("Filas y columnas", "Marketing debe consultar la tabla de clientes sin ver los correos. ¿Qué usas?", ("Una máscara en la columna email", "Muestra un valor oculto."), ("Un filtro de fila", "Quita filas completas."), ("REVOKE USE CATALOG", "Impide toda consulta."), ("VACUUM", "Borra archivos antiguos."))
q("Filas y columnas", "¿Qué hace esta sentencia?", ("Aplica una función que oculta valores de email", "Es una máscara de columna."), ("Elimina la columna email", "No la elimina."), ("Quita las filas sin email", "Eso sería un filtro."), ("Cifra el archivo Parquet", "No cifra archivos."),
  codigo="ALTER TABLE clientes\nALTER COLUMN email SET MASK prod.seg.mascara_email;")
q("Filas y columnas", "Quieres enmascarar toda columna etiquetada como pii en 300 tablas. ¿Qué es más práctico?", ("Una política ABAC basada en la etiqueta", "Una regla cubre todas las tablas."), ("300 vistas dinámicas", "Es difícil de mantener."), ("300 copias de las tablas", "Duplica datos."), ("Un correo recordando no mirar", "No es un control."))
q("Filas y columnas", "¿Qué ventaja tiene un filtro de fila sobre una vista dinámica?", ("Protege la tabla en toda consulta", "La vista solo protege a quien la usa."), ("Es más rápido siempre", "No es la razón."), ("No necesita Unity Catalog", "Lo necesita."), ("Permite escribir en la tabla", "No es su función."))
q("PII", "¿Cuál de estos datos es PII?", ("El número de teléfono de un cliente", "Identifica a una persona."), ("El total de ventas por país", "Es un agregado."), ("La categoría de un producto", "No identifica personas."), ("La versión de una tabla", "Es un metadato."))
q("PII", "Borras con DELETE los datos de un cliente que pidió su eliminación. ¿Qué falta para que desaparezcan de los archivos?", ("VACUUM, pasada la retención", "Las versiones anteriores conservan los datos."), ("OPTIMIZE", "Reescribe, pero deja los archivos viejos."), ("ANALYZE", "Calcula estadísticas."), ("Nada, DELETE borra los archivos", "Quedan por time travel."))
q("PII", "¿Qué técnica reemplaza un identificador por un código estable para poder unir tablas?", ("Seudonimización con un hash y sal", "El mismo valor produce el mismo código."), ("Redondeo", "No sirve para textos."), ("UNION ALL", "Une filas."), ("Particionar", "Organiza archivos."))
q("Almacenamiento", "¿Por qué evitar acceso directo de los usuarios al bucket de S3 de las tablas?", ("Se saltarían los permisos de Unity Catalog", "No se aplicarían filtros ni auditoría."), ("S3 no admite lectura", "La admite."), ("Aumenta el tamaño de las tablas", "No es la razón."), ("Los archivos se borran al leerlos", "No ocurre."))
q("Almacenamiento", "¿Dónde guardas la contraseña de una base externa?", ("En un secreto de Databricks", "No queda visible en el código."), ("En un comentario de la tabla", "Lo ven otros usuarios."), ("En la primera celda del notebook", "Queda expuesta."), ("En una columna de texto", "Queda expuesta."))
q("Compartir", "Otra empresa necesita leer una de tus tablas. ¿Cuál es la forma segura?", ("Delta Sharing", "Acceso de solo lectura, controlado y sin copias."), ("Compartir tu usuario y clave", "Es inseguro."), ("GRANT SELECT a su correo externo", "No pertenece a tu cuenta."), ("Hacer público el bucket", "Expone los datos."))
q("Auditoría", "¿Dónde consultas quién accedió a una tabla?", ("system.access.audit", "Es el registro de auditoría."), ("information_schema.columns", "Lista columnas."), ("DESCRIBE DETAIL", "Muestra tamaño y formato."), ("La pestaña Sample Data", "Muestra filas."))
b.glosario(("Privilegio", "Privilege", "Permiso sobre un objeto"), ("Mínimo privilegio", "Least privilege", "Dar solo lo necesario"), ("Dueño", "Owner", "Responsable del objeto"), ("Filtro de fila", "Row filter", "Función que decide qué filas se ven"), ("Máscara de columna", "Column mask", "Función que oculta valores"),
    ("Datos personales", "PII", "Información que identifica a una persona"), ("Control por atributos", "ABAC", "Reglas basadas en etiquetas"))
b.resumen("Leer exige USE CATALOG, USE SCHEMA y SELECT.", "Los privilegios se heredan hacia abajo, incluidos objetos futuros; no existe DENY.", "Grupos como dueños y receptores de permisos.", "Filtro de fila quita filas; máscara oculta valores; ABAC aplica reglas por etiqueta.",
    "DELETE no elimina los datos de los archivos hasta VACUUM.")
