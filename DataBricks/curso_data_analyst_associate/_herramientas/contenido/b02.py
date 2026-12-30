from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

UC = DBX + "data-governance/unity-catalog/"
b = Bloque(2, "unity_catalog", "Unity Catalog: encontrar, certificar, etiquetar y seguir los datos",
    "Espacio de nombres de tres niveles, Catalog Explorer, tablas gestionadas y externas, datos certificados, governed tags y linaje",
    "encontrar los datos correctos, saber si son confiables y entender de dónde vienen.",
    ["Usar el **espacio de nombres de tres niveles** (`catálogo.esquema.objeto`).",
     "Distinguir tablas **gestionadas** y **externas**, vistas, volúmenes y metric views en Catalog Explorer.",
     "Descubrir y administrar conjuntos de datos **certificados**.",
     "Aplicar **governed tags** y comentarios.",
     "Leer el **linaje** de una tabla, incluido el linaje externo."],
    ["Metastore, catálogo, esquema y objetos.", "Catalog Explorer.", "Tablas gestionadas y externas.",
     "Datos certificados y obsoletos.", "Etiquetas y governed tags.", "Linaje interno y externo."],
    {1: "catálogos, esquemas, tablas, vistas, metric views, certificación y linaje en Catalog Explorer",
     2: "conjuntos certificados, governed tags y linaje", 9: "espacio de nombres de tres niveles"})

b.sec("El espacio de nombres de tres niveles", """
En Unity Catalog cada objeto tiene un nombre con tres partes{{What is Unity Catalog?|https://docs.databricks.com/aws/en/data-governance/unity-catalog/}}:

`catálogo.esquema.objeto` → `workspace.curso_analista.ventas`

| Nivel | Qué es | Ejemplo de uso |
|---|---|---|
| **Metastore** | Contenedor principal de metadatos, uno por región. No se escribe en el nombre | Lo administra la cuenta |
| **Catálogo** | Primer nivel: separa entornos o áreas | `prod`, `dev`, `finanzas` |
| **Esquema** (*schema* o *database*) | Segundo nivel: agrupa objetos de un tema | `ventas`, `rrhh` |
| **Objeto** | Tabla, vista, vista materializada, metric view, **volumen**, función o modelo | `ventas`, `clientes` |

* **Volumen** (*volume*): guarda archivos (CSV, PDF, imágenes). Se accede por ruta: `/Volumes/catálogo/esquema/volumen/archivo.csv`.
* Si no escribes las tres partes, se usan el catálogo y el esquema **activos**, que se cambian con `USE CATALOG` y `USE SCHEMA`.
""")
b.fig(columnas, "Jerarquía de objetos en Unity Catalog.", [
    ("Catálogo", ["Primer nivel del nombre", "Entorno o área: prod, dev, finanzas"]),
    ("Esquema", ["Segundo nivel", "Agrupa por tema: ventas, inventario"]),
    ("Datos en tablas", ["Tablas gestionadas y externas", "Vistas y vistas materializadas", "Metric views"]),
    ("Otros objetos", ["Volúmenes (archivos)", "Funciones", "Modelos"])], alto=2.6)
b.sql("SELECT current_catalog() AS catalogo, current_schema() AS esquema")
b.sql("""
-- Nombre completo y nombre corto: es la misma tabla
SELECT 'completo' AS nombre, COUNT(*) AS filas FROM workspace.curso_analista.pedidos
UNION ALL
SELECT 'corto', COUNT(*) FROM pedidos""")
b.casos("¿escribo el nombre completo?",
    ("Una consulta para un dashboard que usarán varios equipos.", "si",
     "Con el nombre completo la consulta no depende del catálogo o esquema activo de cada sesión."),
    ("Una prueba rápida en tu notebook después de `USE SCHEMA`.", "depende",
     "Funciona con el nombre corto. Si la vas a guardar o compartir, escribe los tres niveles."),
    ("Dices que `ventas` es el catálogo en `prod.ventas.pedidos`.", "no",
     "El orden es catálogo.esquema.objeto: `prod` es el catálogo y `ventas`, el esquema."))

b.sec("Catalog Explorer: todo sobre una tabla en un solo lugar", """
**Catalog Explorer** (menú **Catalog**) es la interfaz de Unity Catalog. Al abrir una tabla encuentras estas pestañas:

| Pestaña | Qué responde |
|---|---|
| **Overview** | Columnas, tipos, comentarios, etiquetas, dueño |
| **Sample Data** | Filas de ejemplo (requiere cómputo y permiso `SELECT`) |
| **Details** | Tipo (gestionada o externa), ubicación, tamaño, fecha de creación |
| **Permissions** | Quién tiene qué privilegio |
| **History** | Versiones de la tabla Delta y operaciones |
| **Lineage** | De dónde viene y quién la usa |
| **Insights** | Usuarios, consultas y tableros más frecuentes sobre la tabla |

### Tablas gestionadas y externas

| | Gestionada (*managed*) | Externa (*external*) |
|---|---|---|
| Dónde están los archivos | Donde decide Unity Catalog | En la ruta que indicas con `LOCATION` |
| `DROP TABLE` | Elimina tabla **y datos** (con un plazo para recuperar) | Elimina solo el registro; **los archivos quedan** |
| Optimización automática | Sí, *predictive optimization* | No |
| Recomendación | Por defecto, casi siempre | Cuando otro sistema escribe en esos archivos |

Verás cómo se crean en el Bloque 9. Con SQL se consulta la misma información de la pestaña **Details**:
""")
b.sql("DESCRIBE TABLE EXTENDED productos")
b.md("""
Las **metric views** también aparecen aquí: definen métricas de negocio (por ejemplo `ingresos`) una sola vez para que todos
calculen igual. Las practicarás en el Bloque 13.

También puedes consultar los metadatos con SQL en `information_schema`, un esquema de solo lectura que existe en cada catálogo:
""")
b.sql("""
SELECT table_name, table_type, comment
FROM workspace.information_schema.tables
WHERE table_schema = 'curso_analista'
ORDER BY table_name""", dbx=True)

b.sec("Descubrir datos y saber si son confiables", """
Si buscas "ventas" aparecerán diez tablas. ¿Cuál usas? Señales de confianza, de más a menos fuerte:

1. **Certificada**: alguien autorizado respondió por ella. Verás una marca de verificación junto al nombre{{Flag data as certified or deprecated|https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data}}.
2. Tiene **dueño** (*owner*), comentarios claros y uso reciente (pestaña **Insights**).
3. Su **linaje** muestra que viene de fuentes conocidas.

La certificación es una etiqueta del sistema, `system.certification_status`, con dos valores: `certified` y `deprecated`
(obsoleta: no la uses en trabajos nuevos).

**En la interfaz:** abre la tabla → menú de tres puntos → **Assign certification** → **Certified**, **Deprecated** o **None** → **Save**.

**Con SQL:**

```sql
SET TAG ON TABLE workspace.curso_analista.ventas `system.certification_status` = `certified`;
SET TAG ON TABLE workspace.curso_analista.ventas_2023 `system.certification_status` = `deprecated`;
```

**Para buscar:** `type:table certificationStatus:certified` en la barra de búsqueda, o el filtro **Certification status**.

Para certificar necesitas el permiso **ASSIGN** sobre esa etiqueta y ser dueño del objeto, o tener `APPLY TAG` junto con
`USE SCHEMA` y `USE CATALOG`. Se pueden certificar tablas, vistas, metric views, dashboards, Genie Agents y otros objetos.
""")
b.casos("¿qué conjunto de datos uso?",
    ("Hay `ventas` certificada y `ventas_final_v2` sin comentarios. Preparas un informe para gerencia.", "si",
     "Usa la certificada: tiene un responsable y es la versión acordada."),
    ("Encuentras una tabla marcada como `deprecated` que tiene justo la columna que buscas.", "no",
     "Obsoleta significa que será retirada o que ya no se mantiene. Pregunta al dueño cuál la reemplaza."),
    ("Una tabla no está certificada, pero la carga diaria funciona y tiene dueño.", "depende",
     "La falta de certificación no la hace errónea. Valídala, o pide al dueño que la certifique."))

b.sec("Comentarios, etiquetas y governed tags", """
**Comentarios** y **etiquetas** (*tags*) hacen que los datos se encuentren y que Genie los entienda.

```sql
COMMENT ON TABLE ventas IS 'Ventas válidas, una fila por línea de pedido';
ALTER TABLE ventas ALTER COLUMN importe COMMENT 'Valor cobrado en pesos, con descuento';
ALTER TABLE clientes SET TAGS ('area' = 'comercial');
ALTER TABLE clientes ALTER COLUMN email SET TAGS ('pii' = 'correo');
```

Una etiqueta corriente la escribe cualquiera con permiso, y así nacen `PII`, `pii` y `dato_personal`. Una **governed tag**
es una etiqueta de la cuenta con reglas{{Governed tags|https://docs.databricks.com/aws/en/admin/governed-tags/}}:

| | Etiqueta corriente | Governed tag |
|---|---|---|
| Quién la define | Cualquiera con permiso de etiquetar | Administración, a nivel de cuenta |
| Valores | Texto libre | Solo la lista permitida |
| Quién la asigna | Quien tenga `APPLY TAG` | Además necesita permiso **ASSIGN** sobre la etiqueta |
| Herencia | No | De catálogo y esquema hacia sus objetos (no llega a las columnas) |
| Cómo se reconoce | Sin icono | Con un candado |

Sirven para clasificar datos sensibles, asignar costos y aplicar políticas de acceso por atributos (Bloque 19).

**En la interfaz:** Catalog Explorer → abre la tabla → **Overview** → **Add tags** → elige la clave en **Governed** y uno de los
valores permitidos → **Save**.
""")
b.sql("COMMENT ON TABLE tiendas IS 'Tiendas físicas y canal en línea. Una fila por tienda. Dueño: equipo comercial'")
b.sql("ALTER TABLE tiendas SET TAGS ('area' = 'comercial')", dbx=True)
b.casos("¿governed tag?",
    ("Seguridad exige que toda columna con datos personales use exactamente `pii = alto` o `pii = bajo`.", "si",
     "Una governed tag obliga a usar los valores permitidos y controla quién puede asignarlos."),
    ("Quieres dejar una nota larga sobre cómo se calcula una columna.", "no",
     "Para explicar usa un **comentario**. Las etiquetas son claves y valores cortos para clasificar."),
    ("Un analista con `APPLY TAG` no puede asignar la governed tag `costo`.", "depende",
     "Le falta el permiso **ASSIGN** sobre esa etiqueta; `APPLY TAG` en el objeto no basta."))

b.sec("Linaje: de dónde viene y a quién afecta", """
El **linaje** (*lineage*) muestra el recorrido de los datos. Unity Catalog lo captura solo, al ejecutar consultas, a nivel de
**tabla y de columna**, e incluye notebooks, jobs, pipelines y dashboards{{Lineage in Unity Catalog|https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage}}.

* **Hacia arriba** (*upstream*): ¿de dónde sale esta cifra? Sirve para investigar un error.
* **Hacia abajo** (*downstream*): ¿qué se rompe si cambio esta columna? Sirve para medir el impacto.

**Para verlo:** Catalog Explorer → tabla → **Lineage** → **See lineage graph**. Las tablas a las que no tienes acceso aparecen
ocultas (*masked*). Con SQL está en `system.access.table_lineage` y `system.access.column_lineage`.

**Linaje externo** (*external lineage*): lo que ocurre fuera de Databricks no se captura solo. Se registra creando un **objeto de
metadatos externo** (por ejemplo, un tablero de Tableau o una tabla de MySQL) y relacionándolo con un objeto de Unity Catalog,
desde Catalog Explorer o por API{{External lineage|https://docs.databricks.com/aws/en/data-governance/unity-catalog/external-lineage}}.
Lakeflow Connect y algunas conexiones de Power BI lo agregan de forma automática.
""")
b.fig(flujo, "Linaje de la tabla ventas, con un consumidor externo.",
      ["MySQL (origen)", "pedidos + detalle_pedidos", "ventas", "Dashboard y Genie", "Tablero de Power BI"],
      detalle=["linaje externo", "capturado solo", "capturado solo", "capturado solo", "linaje externo"])
b.md("La tabla `ventas` se creó con una consulta sobre otras cinco. Ese es justo el linaje que verás en Catalog Explorer:")
b.sql("""
SELECT * FROM VALUES
  ('detalle_pedidos', 'ventas', 'importe, costo, cantidad'), ('pedidos', 'ventas', 'fecha, id_cliente'),
  ('clientes', 'ventas', 'segmento'), ('tiendas', 'ventas', 'tienda, region'),
  ('productos', 'ventas', 'producto, categoria, costo')
  AS linaje(origen, destino, columnas_que_aporta)""")
b.casos("¿el linaje responde la pregunta?",
    ("Vas a eliminar `productos.categoria` y quieres saber qué tableros la usan.", "si",
     "El linaje hacia abajo por columna muestra tablas, notebooks y dashboards afectados."),
    ("Quieres saber quién cambió el precio del producto P05 ayer.", "no",
     "Eso está en el **historial** de la tabla (`DESCRIBE HISTORY`) o en los registros de auditoría."),
    ("Quieres ver en el grafo un tablero de Tableau.", "depende",
     "No aparece solo: hay que registrarlo como linaje externo."))

b.consejos(
    ["Busca primero datos certificados y revisa el dueño y los comentarios.",
     "Escribe los tres niveles del nombre en consultas compartidas.",
     "Usa tablas gestionadas salvo que otro sistema necesite los archivos.",
     "Antes de cambiar o borrar una columna, mira el linaje hacia abajo."],
    ["Decir que el metastore es parte del nombre: el nombre tiene tres niveles, no cuatro.",
     "Creer que borrar una tabla externa borra sus archivos.",
     "Usar etiquetas de texto libre para datos sensibles, con variantes distintas en cada equipo.",
     "Confundir historial (qué cambió) con linaje (de dónde viene)."],
    ["*Three-level namespace* = `catalog.schema.table`; un **volumen** también va en el tercer nivel.",
     "*Impact analysis* = linaje **downstream**; *root cause* = linaje **upstream**.",
     "*Certified* y *deprecated* son valores de `system.certification_status`.",
     "Una *governed tag* controla valores y quién la asigna (**ASSIGN**).",
     "Fuera de Databricks (Tableau, Salesforce) el linaje se registra como **external lineage**."])

b.resuelto("🟢", "Contexto activo", "Muestra las columnas de `workspace.curso_analista.tiendas` usando su nombre completo.",
    "Con los tres niveles, la sentencia funciona sin importar el esquema activo.",
    "DESCRIBE TABLE workspace.curso_analista.tiendas")
b.resuelto("🟡", "Documentar una columna", "Agrega un comentario a `productos.costo` y compruébalo.",
    "`ALTER TABLE ... ALTER COLUMN ... COMMENT` cambia solo los metadatos: no reescribe datos.",
    "ALTER TABLE productos ALTER COLUMN costo COMMENT 'Costo unitario en pesos, sin transporte';\nDESCRIBE TABLE productos")
b.resuelto("🔴", "¿Gestionada o externa?", "Muestra el detalle técnico de la tabla `ventas`: formato, número de archivos y tamaño.",
    "`DESCRIBE DETAIL` devuelve una fila con el formato, la ubicación, el número de archivos y el tamaño en bytes. "
    "Para saber si es gestionada o externa, usa `DESCRIBE TABLE EXTENDED` y mira la fila `Type`.",
    "DESCRIBE DETAIL ventas")
b.resuelto("🟣", "Impacto de un cambio", """Con este linaje de columnas, lista todo lo que se afecta, directa o indirectamente, si cambia
`productos.categoria`.""",
    "Primero se buscan los destinos directos y luego los destinos de esos destinos. En el grafo de linaje lo harías pulsando **+** en cada nodo.",
    """
WITH linaje AS (
  SELECT * FROM VALUES ('productos.categoria', 'ventas.categoria'), ('ventas.categoria', 'oro_mes.categoria'),
    ('ventas.importe', 'oro_mes.importe'), ('oro_mes.categoria', 'Dashboard comercial') AS t(origen, destino)
), nivel1 AS (SELECT destino, 1 AS nivel FROM linaje WHERE origen = 'productos.categoria'),
nivel2 AS (SELECT l.destino, 2 AS nivel FROM linaje l JOIN nivel1 n ON l.origen = n.destino),
nivel3 AS (SELECT l.destino, 3 AS nivel FROM linaje l JOIN nivel2 n ON l.origen = n.destino)
SELECT * FROM nivel1 UNION ALL SELECT * FROM nivel2 UNION ALL SELECT * FROM nivel3
ORDER BY nivel""")

CAT = """SELECT * FROM VALUES
  ('prod.ventas.pedidos', 'MANAGED', 'certified', 'ana', 120), ('prod.ventas.pedidos_2023', 'MANAGED', 'deprecated', 'ana', 4),
  ('prod.ventas.pedidos_v2', 'EXTERNAL', NULL, NULL, 2), ('prod.rrhh.empleados', 'MANAGED', 'certified', 'luis', 35),
  ('dev.ventas.pedidos', 'MANAGED', NULL, 'marta', 15), ('prod.ventas.clientes', 'EXTERNAL', 'certified', 'ana', 80)
  AS t(nombre, tipo, certificacion, dueno, consultas_30d)"""
b.prep("Creamos `b02_inventario`, un inventario de tablas como el que obtendrías de `information_schema` y las etiquetas, y "
       "`b02_linaje`, un linaje de tablas.", sql=f"""
CREATE OR REPLACE TABLE b02_inventario AS {CAT};
CREATE OR REPLACE TABLE b02_linaje AS SELECT * FROM VALUES
  ('mysql.erp.pedidos', 'bronce.pedidos', 'externo'), ('bronce.pedidos', 'plata.pedidos', 'interno'),
  ('bronce.clientes', 'plata.clientes', 'interno'), ('plata.pedidos', 'oro.ventas_mes', 'interno'),
  ('plata.clientes', 'oro.ventas_mes', 'interno'), ('oro.ventas_mes', 'Dashboard gerencia', 'interno'),
  ('oro.ventas_mes', 'Power BI finanzas', 'externo') AS t(origen, destino, clase)""")
b.limpiar("DROP TABLE IF EXISTS b02_inventario", "DROP TABLE IF EXISTS b02_linaje")
b.ejercicio("m1", "Partes del nombre", """De `b02_inventario`, separa `nombre` en sus tres niveles. Columnas: `catalogo`, `esquema`,
`tabla`. Una fila por tabla.""", ["`split_part(nombre, '.', 1)` devuelve la primera parte."],
"""
CREATE OR REPLACE TEMP VIEW r_m1 AS
SELECT split_part(nombre, '.', 1) AS catalogo, split_part(nombre, '.', 2) AS esquema,
       split_part(nombre, '.', 3) AS tabla
FROM b02_inventario""")
b.ejercicio("m2", "Solo lo confiable", "Lista las tablas certificadas del catálogo `prod`. Columnas: `nombre`, `dueno`.",
["Filtra por `certificacion = 'certified'` y por el inicio del nombre.", "`nombre LIKE 'prod.%'`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT nombre, dueno FROM b02_inventario\nWHERE certificacion = 'certified' AND nombre LIKE 'prod.%'")
b.ejercicio("m3", "Qué queda al borrar", """Para cada tabla de `b02_inventario` indica si los archivos de datos **permanecen** en su
ubicación después de `DROP TABLE`. Columnas: `nombre`, `archivos_permanecen` (texto `si` o `no`).""",
["Solo las externas conservan los archivos bajo tu control.", "`CASE WHEN tipo = 'EXTERNAL' THEN 'si' ELSE 'no' END`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT nombre, CASE WHEN tipo = 'EXTERNAL' THEN 'si' ELSE 'no' END AS archivos_permanecen\nFROM b02_inventario")
b.ejercicio("d1", "Candidatas a revisar", """Lista las tablas sin certificación (valor nulo) y clasifícalas: `asignar dueño` si no tienen
dueño, `evaluar certificación` si tienen dueño. Columnas: `nombre`, `accion`.""",
["Los nulos se comparan con `IS NULL`, nunca con `= NULL`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT nombre, CASE WHEN dueno IS NULL THEN 'asignar dueño' ELSE 'evaluar certificación' END AS accion\nFROM b02_inventario WHERE certificacion IS NULL")
b.ejercicio("d2", "Linaje hacia arriba", """En `b02_linaje`, encuentra los orígenes **directos** de `oro.ventas_mes` y los orígenes de
esos orígenes. Columnas: `origen`, `nivel` (1 o 2).""", ["El nivel 1 son las filas con `destino = 'oro.ventas_mes'`.", "Para el nivel 2 une `b02_linaje` consigo misma."],
"""
CREATE OR REPLACE TEMP VIEW r_d2 AS
SELECT origen, 1 AS nivel FROM b02_linaje WHERE destino = 'oro.ventas_mes'
UNION ALL
SELECT a.origen, 2 FROM b02_linaje a JOIN b02_linaje b ON a.destino = b.origen
WHERE b.destino = 'oro.ventas_mes'""")
b.ejercicio("s1", "Duplicadas por nombre", """Encuentra los nombres de tabla (tercer nivel) que existen en más de un catálogo dentro del
mismo esquema. Columnas: `esquema`, `tabla`, `catalogos` (cuántos catálogos distintos).""",
["Agrupa por esquema y tabla.", "`HAVING COUNT(DISTINCT ...) > 1`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
SELECT split_part(nombre, '.', 2) AS esquema, split_part(nombre, '.', 3) AS tabla,
       COUNT(DISTINCT split_part(nombre, '.', 1)) AS catalogos
FROM b02_inventario GROUP BY ALL HAVING COUNT(DISTINCT split_part(nombre, '.', 1)) > 1""")
b.ejercicio("s2", "Impacto completo", """Si `bronce.pedidos` deja de cargarse, ¿qué se afecta en toda la cadena hacia abajo? Columnas:
`afectado`, `nivel`, `clase` (la clase de la última relación).""", ["Repite el salto tres veces: destino directo, destino del destino...",
"También puedes usar `WITH RECURSIVE` en Databricks."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
WITH n1 AS (SELECT destino, 1 AS nivel, clase FROM b02_linaje WHERE origen = 'bronce.pedidos'),
n2 AS (SELECT l.destino, 2 AS nivel, l.clase FROM b02_linaje l JOIN n1 ON l.origen = n1.destino),
n3 AS (SELECT l.destino, 3 AS nivel, l.clase FROM b02_linaje l JOIN n2 ON l.origen = n2.destino)
SELECT destino AS afectado, nivel, clase FROM n1
UNION ALL SELECT * FROM n2 UNION ALL SELECT * FROM n3""")

q = b.q
q("Nombres", "En `finanzas.pagos.facturas`, ¿qué es `pagos`?", ("El esquema", "El orden es catálogo.esquema.objeto."),
  ("El catálogo", "El catálogo es `finanzas`."), ("El metastore", "El metastore no aparece en el nombre."), ("El volumen", "El tercer nivel, `facturas`, es la tabla."))
q("Nombres", "¿Qué objeto de Unity Catalog guarda archivos como PDF o CSV?", ("Volumen", "Se accede con rutas `/Volumes/...`."),
  ("Metric view", "Define métricas."), ("Metastore", "Es el contenedor de metadatos."), ("Vista dinámica", "Es una consulta guardada."))
q("Nombres", "¿Cuál es la ruta correcta de un archivo en un volumen?", ("/Volumes/prod/ventas/entrada/enero.csv", "Es /Volumes/catálogo/esquema/volumen/archivo."),
  ("prod.ventas.entrada.enero.csv", "Los puntos son para tablas, no para rutas de archivo."), ("/Tables/prod/ventas/enero.csv", "No existe ese prefijo."), ("/Volumes/entrada/enero.csv", "Faltan el catálogo y el esquema."))
q("Nombres", "Un usuario ejecuta `SELECT * FROM clientes` y recibe un error de tabla inexistente, pero la tabla sí existe. ¿Qué revisa primero?",
  ("El catálogo y el esquema activos", "Un nombre corto se busca en el contexto activo."),
  ("El tamaño del SQL warehouse", "No afecta la resolución de nombres."), ("La caché de resultados", "No produce ese error."), ("La versión de Delta de la tabla", "No tiene relación."))
q("Catalog Explorer", "¿En qué pestaña de Catalog Explorer ves qué dashboards usan una tabla?", ("Lineage", "Muestra lo que está hacia abajo, incluidos dashboards."),
  ("Sample Data", "Muestra filas."), ("Permissions", "Muestra privilegios."), ("History", "Muestra versiones de la tabla."))
q("Catalog Explorer", "¿Qué necesitas para ver filas en la pestaña Sample Data?", ("Permiso SELECT y un cómputo disponible", "Hay que leer los datos de la tabla."),
  ("Ser administrador del metastore", "No hace falta ese nivel."), ("Ser dueño de la tabla", "Basta poder leerla."), ("Que la tabla esté certificada", "La certificación es informativa."))
q("Catalog Explorer", "¿Dónde confirmas si una tabla es gestionada o externa?", ("En la pestaña Details", "Ambas muestran el tipo y la ubicación."),
  ("En Query History", "Muestra consultas."), ("En la pestaña Insights", "Muestra uso."), ("Con SHOW SCHEMAS", "Lista esquemas."))
q("Tablas", "Ejecutas DROP TABLE sobre una tabla externa. ¿Qué pasa con los archivos?", ("Permanecen en su ubicación.", "Solo se elimina el registro en Unity Catalog."),
  ("Se eliminan de inmediato.", "No se tocan los archivos."), ("Se mueven a un volumen gestionado.", "No hay ningún movimiento."), ("Se convierten a CSV.", "No cambia el formato."))
q("Tablas", "¿Cuándo conviene una tabla externa?", ("Cuando otro sistema lee o escribe directamente esos archivos.", "Tú controlas la ubicación."),
  ("Cuando quieres optimización predictiva automática.", "Eso es de las gestionadas."), ("Siempre que la tabla tenga más de un millón de filas.", "El tamaño no decide."), ("Cuando la usarán varios analistas.", "Las gestionadas se comparten igual."))
q("Certificación", "¿Qué indica una tabla con estado `deprecated`?", ("Que no debe usarse en trabajos nuevos.", "Está obsoleta o será retirada."),
  ("Que fue borrada hace menos de 7 días.", "Sigue existiendo."), ("Que solo los administradores pueden leerla.", "No cambia los permisos."), ("Que tiene errores de esquema.", "No es una validación técnica."))
q("Certificación", "¿Con qué mecanismo se guarda la certificación de un objeto?", ("Una etiqueta del sistema", "Sus valores son certified y deprecated."),
  ("Un comentario con la palabra CERTIFIED", "Los comentarios son texto libre."), ("Un permiso GRANT CERTIFY", "No existe ese privilegio."), ("Una columna adicional en la tabla", "No modifica los datos."))
q("Certificación", "¿Qué búsqueda muestra solo tablas certificadas?", ("type:table certificationStatus:certified", "Combina el tipo y el estado."),
  ("SELECT CERTIFIED TABLES", "No es SQL válido."), ("owner:certified", "Busca por dueño."), ("tag:trusted=true", "Esa no es la etiqueta de certificación."))
q("Certificación", "Quieres certificar una tabla de la que eres dueño, pero la opción falla por permisos. ¿Qué te falta?",
  ("ASSIGN sobre la etiqueta de certificación", "Hay que poder asignar esa etiqueta."), ("SELECT sobre todas las tablas del esquema", "No es un requisito."),
  ("CAN MANAGE sobre el SQL warehouse", "No está relacionado."), ("CREATE CATALOG en el metastore", "No se crea ningún catálogo."))
q("Etiquetas", "¿Qué diferencia a una governed tag de una etiqueta corriente?", ("Tiene valores permitidos y controla quién la asigna.", "Se administra a nivel de cuenta."),
  ("Cifra la columna donde se aplica.", "Una etiqueta no cifra."), ("Solo se aplica a SQL warehouses.", "No se aplica al cómputo."), ("Se borra al terminar la sesión.", "Es permanente."))
q("Etiquetas", "Tres equipos marcan datos personales como `PII`, `pii` y `personal`. ¿Cómo lo ordenas?", ("Con una governed tag y valores fijos.", "Impone un vocabulario único."),
  ("Con una vista materializada por equipo.", "No estandariza etiquetas."), ("Pidiendo que usen comentarios más largos.", "Siguen siendo texto libre."), ("Cambiando las tablas a externas.", "No tiene relación."))
q("Etiquetas", "Aplicas una governed tag a un esquema. ¿Qué sucede con sus tablas?", ("Heredan la etiqueta.", "La herencia va de catálogo y esquema a sus objetos."),
  ("Hay que etiquetarlas una por una.", "La herencia lo evita."), ("Se bloquean para escritura.", "La etiqueta por sí sola no bloquea."), ("Solo la heredan sus columnas.", "Las columnas no la heredan."))
q("Etiquetas", "¿Qué sentencia documenta el significado de una columna?", ("ALTER TABLE t ALTER COLUMN c COMMENT '...'", "Agrega el comentario a la columna."),
  ("COMMENT COLUMN t.c = '...'", "Sintaxis inválida."), ("GRANT COMMENT ON t.c", "No es un privilegio."), ("DESCRIBE COLUMN t c '...'", "DESCRIBE solo lee."))
q("Etiquetas", "¿Por qué los comentarios de tablas y columnas ayudan a Genie?", ("Porque Genie usa los metadatos para entender los datos.", "Los nombres y las descripciones forman parte de su contexto."),
  ("Porque aceleran la lectura de los archivos.", "No cambian el rendimiento."), ("Porque otorgan permisos de lectura.", "No otorgan nada."), ("Porque reemplazan al SQL warehouse.", "Genie necesita cómputo."))
q("Linaje", "Vas a renombrar una columna y quieres saber qué se romperá. ¿Qué consultas?", ("El linaje downstream", "Muestra los consumidores."),
  ("El linaje upstream", "Muestra los orígenes."), ("La pestaña Sample Data", "Muestra filas."), ("El tamaño de la tabla", "No indica dependencias."))
q("Linaje", "Una cifra del tablero parece incorrecta. ¿Qué dirección del linaje te ayuda a encontrar el origen?", ("Upstream", "Va hacia las fuentes."),
  ("Downstream", "Va hacia los consumidores."), ("Ninguna, el linaje solo muestra permisos", "El linaje muestra dependencias."), ("La que indique el dueño de la tabla", "La dirección depende de tu pregunta."))
q("Linaje", "¿A qué nivel captura el linaje Unity Catalog?", ("Tabla y columna", "Captura ambos niveles de forma automática."),
  ("Solo catálogo", "Es más detallado."), ("Solo fila", "No sigue filas individuales."), ("Solo notebook", "Los notebooks aparecen, pero no son el nivel."))
q("Linaje", "¿Cómo aparece un tablero de Tableau en el grafo de linaje?", ("Registrándolo como linaje externo", "Lo que ocurre fuera de Databricks se agrega aparte."),
  ("Se captura solo, sin configurar nada", "Solo se captura lo que corre en Databricks."), ("Ejecutando OPTIMIZE sobre la tabla", "Eso compacta archivos."), ("Convirtiendo la tabla en externa", "Externa se refiere a la ubicación."))
q("Linaje", "¿Qué permiso mínimo necesita un usuario para ver el linaje de una tabla?", ("BROWSE sobre el catálogo", "Permite descubrir objetos sin leer datos."),
  ("MODIFY sobre la tabla", "Permite escribir."), ("Ser dueño del metastore", "Es excesivo."), ("CREATE TABLE en el esquema", "Es para crear tablas."))
q("Linaje", "En el grafo, una tabla aparece como oculta (masked). ¿Por qué?", ("No tienes acceso a esa tabla.", "El linaje respeta los permisos."),
  ("La tabla está vacía.", "Se mostraría igual."), ("La tabla está certificada.", "La certificación no oculta."), ("La tabla es Delta.", "El formato no la oculta."))
q("Metadatos", "¿Qué esquema de solo lectura permite listar con SQL las tablas de un catálogo?", ("information_schema", "Existe en cada catálogo."),
  ("default", "Es un esquema normal."), ("samples", "Es un catálogo de ejemplo."), ("_delta_log", "Es una carpeta interna de cada tabla Delta."))

b.glosario(("Espacio de nombres de tres niveles", "Three-level namespace", "catálogo.esquema.objeto"),
    ("Tabla gestionada", "Managed table", "Unity Catalog administra metadatos y archivos"), ("Tabla externa", "External table", "Los archivos están en una ruta que tú controlas"),
    ("Certificado / obsoleto", "Certified / deprecated", "Estados de confianza de un objeto"), ("Etiqueta gobernada", "Governed tag", "Etiqueta con valores y permisos definidos por la cuenta"),
    ("Linaje hacia arriba / abajo", "Upstream / downstream lineage", "Orígenes / consumidores"), ("Linaje externo", "External lineage", "Relaciones con sistemas fuera de Databricks"))
b.resumen("El nombre completo es catálogo.esquema.objeto; los volúmenes guardan archivos.",
    "Borrar una tabla gestionada elimina los datos; borrar una externa deja los archivos.",
    "La certificación usa la etiqueta system.certification_status: certified o deprecated.",
    "Las governed tags fijan valores permitidos y exigen el permiso ASSIGN.",
    "Upstream para buscar la causa, downstream para medir el impacto; lo externo se registra aparte.")
