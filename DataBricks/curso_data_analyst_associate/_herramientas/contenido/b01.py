from bloque import DBX, Bloque
from figuras import columnas, flujo, arbol

b = Bloque(1, "plataforma", "La plataforma Databricks y el Marketplace",
    "Lakehouse, componentes de la plataforma, primer recorrido por la interfaz y Databricks Marketplace",
    "entender qué hace cada pieza de la plataforma Databricks y cuáles usa un analista en su día a día.",
    ["Explicar qué es un **lakehouse** y qué problema resuelve frente a un data warehouse y un data lake.",
     "Decir para qué sirve cada componente: Unity Catalog, Delta Lake, Databricks SQL, Lakeflow, Mosaic AI, Lakebase y Genie.",
     "Elegir el componente correcto a partir de una necesidad de negocio.",
     "Moverte por la interfaz del workspace y ejecutar tus primeras consultas.",
     "Explicar qué ofrece **Databricks Marketplace** y cómo se obtiene un producto de datos."],
    ["Lakehouse: qué es y qué ventajas tiene.", "Componentes de la Databricks Data Intelligence Platform.",
     "Recorrido por la interfaz.", "Delta Lake: transacciones ACID y registro de transacciones.", "Databricks Marketplace."],
    {1: "componentes principales de la plataforma y Databricks Marketplace"})

b.sec("Del data warehouse al lakehouse", """
Imagina que Tienda Andina guarda las ventas en un *data warehouse* y las fotos, los registros web y los correos en un
*data lake*. Son dos copias, dos sistemas de permisos y dos equipos. Cuando el analista cruza ventas con visitas web,
alguien tiene que mover datos de un lado al otro, y las cifras dejan de coincidir.

Un **lakehouse** junta lo mejor de ambos en un solo lugar{{What is a data lakehouse?|https://docs.databricks.com/aws/en/lakehouse/}}:

| | Data warehouse | Data lake | Lakehouse |
|---|---|---|---|
| Tipos de datos | Tablas | Cualquiera | Cualquiera |
| Transacciones ACID | Sí | No | Sí, con Delta Lake |
| Gobierno de permisos | Por tabla | Por archivo | Unificado con Unity Catalog |
| Usos | BI y reportes | Ciencia de datos | BI, ingeniería e IA sobre la misma copia |

La **Databricks Data Intelligence Platform** es un lakehouse con una capa de inteligencia encima: un motor que usa IA
para entender tus datos (nombres, comentarios, uso) y con eso mejora la búsqueda, el rendimiento y las respuestas en
lenguaje natural.
""")
b.fig(columnas, "Las capas de la plataforma, de los datos a las personas.", [
    ("Personas", ["SQL Editor", "Dashboards AI/BI", "Genie", "Notebooks"]),
    ("Motores", ["Databricks SQL (warehouses)", "Lakeflow (ingesta, pipelines, jobs)", "Mosaic AI"]),
    ("Gobierno", ["Unity Catalog: permisos, linaje, búsqueda, etiquetas"]),
    ("Datos", ["Delta Lake e Iceberg", "Archivos en volúmenes", "Almacenamiento en la nube"])], alto=2.6)

b.sec("Los componentes que debes reconocer", """
El examen pregunta por estos nombres. Lo importante es saber **qué problema resuelve cada uno**:

| Componente | Para qué sirve | Quién lo usa más |
|---|---|---|
| **Delta Lake** | Formato de tabla abierto: ACID, historial de versiones, esquema controlado | Todos, sin notarlo |
| **Unity Catalog** | Gobierno: permisos, búsqueda, linaje, etiquetas y auditoría en un solo sitio | Administradores y analistas |
| **Databricks SQL** | Consultas, SQL warehouses, dashboards y alertas | Analistas |
| **Lakeflow Connect** | Conectores administrados para traer datos de otras aplicaciones y bases de datos | Ingeniería |
| **Lakeflow Spark Declarative Pipelines** (antes Delta Live Tables) | Transformaciones declarativas con controles de calidad | Ingeniería |
| **Lakeflow Jobs** | Programar y orquestar tareas: notebooks, SQL, dashboards, pipelines | Ingeniería y analistas |
| **Mosaic AI** | Crear, evaluar y servir modelos y agentes de IA | Ciencia de datos |
| **Lakebase** | Base de datos Postgres administrada, para aplicaciones con muchas lecturas y escrituras pequeñas | Desarrollo |
| **AI/BI** (dashboards y Genie) | Visualizar y preguntar a los datos en lenguaje natural | Analistas y negocio |
| **Data Intelligence Engine** | La capa de IA que entiende tus metadatos y optimiza la plataforma | Todos, sin notarlo |

> Los nombres cambian. En el examen puedes ver el nombre nuevo junto al anterior: *Delta Live Tables* es ahora parte de
Lakeflow, *Databricks Assistant* se llama **Genie Code** y los *Genie spaces* se llaman **Genie Agents**.

Databricks SQL y Lakebase se confunden a menudo. **Databricks SQL** es analítica (OLAP): pocas consultas que recorren
muchas filas. **Lakebase** es transaccional (OLTP): muchas operaciones pequeñas, como guardar el carrito de un
cliente{{What is Lakebase?|https://docs.databricks.com/aws/en/oltp/}}.
""")
b.fig(arbol, "De la necesidad al componente.", [
    ("Un tablero de ventas que se actualiza cada mañana", "Databricks SQL + AI/BI"),
    ("Traer Salesforce al lakehouse sin escribir código", "Lakeflow Connect"),
    ("Saber quién puede ver la tabla clientes y de dónde sale", "Unity Catalog"),
    ("Encadenar tres tareas todas las noches", "Lakeflow Jobs"),
    ("Una app que guarda pedidos uno por uno", "Lakebase"),
    ("Servir un modelo que predice la demanda", "Mosaic AI")])
b.casos("¿es el componente adecuado?",
    ("Gerencia quiere preguntar \"¿cuánto vendimos en Cali?\" sin saber SQL.", "si",
     "Es el caso de Genie: traduce la pregunta a SQL sobre tablas gobernadas por Unity Catalog."),
    ("Una aplicación móvil necesita leer y escribir el carrito de cada cliente en milisegundos. Proponen un SQL warehouse.", "no",
     "Un SQL warehouse está pensado para analítica. Para miles de operaciones pequeñas conviene Lakebase (Postgres)."),
    ("Quieres que un reporte corra después de que termine la carga nocturna.", "si",
     "Lakeflow Jobs permite encadenar tareas: primero la carga y después la consulta o el dashboard."),
    ("Un analista quiere usar Mosaic AI para sumar ventas por mes.", "no",
     "Una suma es trabajo de SQL. Mosaic AI es para crear, evaluar y servir modelos y agentes."))

b.sec("Un recorrido por la interfaz", """
En la barra lateral izquierda encuentras casi todo lo que usa un analista:

| Menú | Qué haces allí |
|---|---|
| **Workspace** | Tus carpetas, notebooks, consultas y dashboards |
| **Catalog** | Explorar catálogos, esquemas, tablas, volúmenes y su linaje |
| **SQL Editor** | Escribir y ejecutar consultas |
| **Queries / Dashboards / Alerts** | Consultas guardadas, tableros y alertas |
| **Genie Agents** | Preguntar en lenguaje natural |
| **Query History** | Ver qué consultas se ejecutaron y cuánto tardaron |
| **SQL Warehouses** | El cómputo que ejecuta tus consultas |
| **Marketplace** | Productos de datos listos para usar |

### Laboratorio en la interfaz (10 minutos)

1. Abre **Catalog** y busca `workspace` → `curso_analista`. Abre la tabla `ventas` y mira las pestañas **Overview** y **Sample Data**.
2. Usa la barra de búsqueda de arriba y escribe `ventas`. Fíjate en que también busca en los comentarios.
3. Abre **SQL Editor**, elige tu SQL warehouse y ejecuta `SELECT * FROM workspace.curso_analista.ventas LIMIT 10`.
4. Abre **Query History** y localiza la consulta que acabas de ejecutar.

Ahora lo mismo con SQL, desde este notebook:
""")
b.sql("SHOW TABLES IN workspace.curso_analista")
b.sql("""
-- ¿Qué contiene la tabla ventas?
SELECT COUNT(*) AS filas, COUNT(DISTINCT id_pedido) AS pedidos, MIN(fecha) AS desde, MAX(fecha) AS hasta
FROM workspace.curso_analista.ventas""")
b.md("El nombre `workspace.curso_analista.ventas` tiene tres niveles: **catálogo.esquema.tabla**. Lo verás en detalle en el Bloque 2.")

b.sec("Delta Lake: por qué puedes confiar en la tabla", """
Toda tabla que creas en Databricks es **Delta** salvo que digas otra cosa. Una tabla Delta son archivos Parquet más un
**registro de transacciones** (*transaction log*, la carpeta `_delta_log`) que anota cada cambio{{What is Delta Lake?|https://docs.databricks.com/aws/en/delta/}}.
De ahí salen las garantías **ACID**:

* **Atomicidad:** una escritura se aplica completa o no se aplica. Nunca ves una carga a medias.
* **Consistencia:** los datos cumplen el esquema y las restricciones de la tabla.
* **Aislamiento** (*isolation*): puedes consultar mientras otro proceso escribe; ves una versión estable.
* **Durabilidad:** lo confirmado no se pierde.

El mismo registro permite ver el **historial** de la tabla y consultar versiones anteriores (Bloque 9).
""")
b.sql("DESCRIBE HISTORY ventas")
b.casos("¿lo garantiza Delta Lake?",
    ("Una carga falla en la mitad. ¿Los analistas ven la mitad de las filas nuevas?", "no",
     "La escritura es atómica: si no se confirma en el registro de transacciones, nadie la ve."),
    ("Alguien carga una columna de texto donde la tabla espera un número. ¿La detiene Delta?", "si",
     "Delta valida el esquema al escribir (*schema enforcement*) y rechaza lo que no se puede convertir."),
    ("Las cifras cargadas están mal en el sistema de origen. ¿Delta lo detecta?", "depende",
     "Solo si definiste una restricción que lo describa, como `CHECK (importe >= 0)`. ACID no corrige datos erróneos."))

b.sec("Databricks Marketplace", """
**Databricks Marketplace** es un catálogo abierto donde proveedores publican productos de datos e IA y tú los usas sin
copiar archivos por correo ni montar una integración{{What is Databricks Marketplace?|https://docs.databricks.com/aws/en/marketplace/}}.

* **Qué hay:** conjuntos de datos (tablas y volúmenes), notebooks, modelos de IA, aplicaciones y servidores MCP.
* **Cómo se entrega:** con el protocolo abierto de **Delta Sharing** (la documentación reciente lo llama *OpenSharing*). Los
  datos compartidos aparecen como un **catálogo de solo lectura** en tu Unity Catalog, sin duplicarlos.
* **Disponibilidad:** algunos productos son inmediatos al aceptar los términos; otros requieren que el proveedor apruebe la solicitud.
* **Visibilidad:** los listados pueden ser públicos o de un **intercambio privado** (*private exchange*) para miembros invitados.
* **Costo:** hay productos gratuitos, muestras gratis y productos comerciales. El examen suele preguntar por la utilidad, no por precios.

### Laboratorio en la interfaz

1. Abre **Marketplace** en la barra lateral y filtra por productos gratuitos (**Free**).
2. Elige un conjunto de datos, por ejemplo de clima o población, y pulsa **Get instant access**.
3. Acepta los términos y mira en **Catalog** el nuevo catálogo compartido.
4. Intenta borrar una fila: no podrás, porque es de solo lectura.
""")
b.fig(flujo, "Cómo llega un producto del Marketplace a tu consulta.",
      ["Proveedor publica", "Tú aceptas los términos", "Aparece un catálogo", "Lo cruzas con tus tablas"],
      detalle=["datos, modelos, notebooks, apps", "acceso inmediato o con aprobación", "solo lectura, sin copiar datos", "JOIN normal en SQL"])
b.casos("¿Marketplace es la respuesta?",
    ("Quieres enriquecer las ventas con datos de clima por ciudad y no tienes proveedor.", "si",
     "Buscas un conjunto de datos de clima, lo obtienes y lo cruzas por ciudad y fecha."),
    ("Necesitas cargar un Excel que te envió un proveedor local.", "no",
     "Para un archivo suelto basta la carga desde la interfaz (Bloque 3)."),
    ("Quieres corregir valores erróneos en el catálogo que obtuviste del Marketplace.", "no",
     "Es de solo lectura. Crea tu propia tabla con un `CREATE TABLE ... AS SELECT` y corrige allí."))

b.consejos(
    ["Empieza por la necesidad (\"¿qué quiero lograr?\") y después elige el componente.",
     "Usa Unity Catalog para buscar antes de pedir una tabla nueva: quizá ya existe.",
     "Revisa el Marketplace antes de construir una integración para datos externos comunes."],
    ["Pensar que un SQL warehouse guarda los datos: solo los procesa; los datos están en el almacenamiento.",
     "Confundir Lakebase (transaccional) con Databricks SQL (analítico).",
     "Creer que lo que obtienes del Marketplace se copia a tus tablas y se puede modificar."],
    ["*Unified governance*, *lineage* o *access control* apuntan a **Unity Catalog**.",
     "*Orchestrate* o *schedule tasks* apuntan a **Lakeflow Jobs**; *declarative transformations*, a los **pipelines**.",
     "*ACID*, *time travel* y *open table format* apuntan a **Delta Lake**.",
     "*OLTP*, *Postgres* o *low-latency application* apuntan a **Lakebase**.",
     "*Discover and access third-party data products* apunta a **Marketplace**."])

b.resuelto("🟢", "Primer vistazo", "Muestra el nombre y el precio de los cinco productos más caros.",
    "`ORDER BY ... DESC` ordena de mayor a menor y `LIMIT` corta el resultado. Sin `ORDER BY`, `LIMIT` devuelve filas cualesquiera.",
    "SELECT producto, precio FROM productos ORDER BY precio DESC LIMIT 5")
b.resuelto("🟡", "Conocer una tabla", "Muestra las columnas de `clientes`, su tipo y su comentario.",
    "`DESCRIBE TABLE` devuelve una fila por columna. Los comentarios vienen de Unity Catalog; Genie y la búsqueda los usan.",
    "DESCRIBE TABLE clientes")
b.resuelto("🔴", "¿Quién escribió en la tabla?", "Muestra los cambios que ha tenido la tabla `productos`: versión, fecha y operación.",
    "El historial sale del registro de transacciones de Delta. La versión 0 es la creación; la 1, la inserción de los productos. Si ejecutas dos veces la celda de datos verás más versiones.",
    "DESCRIBE HISTORY productos")
b.resuelto("🟣", "Datos externos simulados", """Supón que obtuviste del Marketplace la población de tres ciudades (créala con `VALUES`).
Calcula los clientes por cada 100 000 habitantes: Bogotá 7 900 000, Medellín 2 600 000 y Cali 2 280 000.""",
    "Los datos del Marketplace se usan como cualquier tabla. Aquí `VALUES` hace de catálogo compartido y se une por ciudad.",
    """
WITH poblacion AS (
  SELECT * FROM VALUES ('Bogotá', 7900000), ('Medellín', 2600000), ('Cali', 2280000) AS t(ciudad, habitantes)
)
SELECT p.ciudad, COUNT(c.id_cliente) AS clientes,
       ROUND(COUNT(c.id_cliente) * 100000.0 / p.habitantes, 2) AS por_100_mil
FROM poblacion p
LEFT JOIN clientes c ON c.ciudad = p.ciudad
GROUP BY p.ciudad, p.habitantes
ORDER BY por_100_mil DESC""".replace("  SELECT * FROM VALUES ('Bogotá', 7900000), ('Medellín', 2600000), ('Cali', 2280000) AS t(ciudad, habitantes)",
   "  SELECT * FROM VALUES ('Bogotá', 7900000), ('Medellín', 2600000), ('Cali', 2280000)\n    AS t(ciudad, habitantes)"))

b.ejercicio("m1", "Inventario de tablas", """
Cuenta las filas de `clientes`, `productos`, `tiendas` y `pedidos`. Columnas: `tabla`, `filas`. Una fila por tabla, con el
nombre de la tabla en minúscula.""", ["Escribe un `SELECT 'clientes', COUNT(*) FROM clientes` y únelo con los demás.", "Usa `UNION ALL` entre las cuatro consultas."],
"""
CREATE OR REPLACE TEMP VIEW r_m1 AS
SELECT 'clientes' AS tabla, COUNT(*) AS filas FROM clientes
UNION ALL SELECT 'productos', COUNT(*) FROM productos
UNION ALL SELECT 'tiendas', COUNT(*) FROM tiendas
UNION ALL SELECT 'pedidos', COUNT(*) FROM pedidos""")
b.ejercicio("m2", "Productos de una categoría", """
Lista los productos de la categoría `Equipos` con precio mayor que 100 000. Columnas: `producto`, `precio`.""",
["Combina dos condiciones con `AND`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT producto, precio FROM productos WHERE categoria = 'Equipos' AND precio > 100000")
b.ejercicio("m3", "Une necesidad y componente", """
Para cada necesidad escribe el componente. Usa exactamente uno de estos textos: `Unity Catalog`, `Lakeflow Jobs`,
`Lakebase`, `Marketplace`, `Delta Lake`. Columnas: `caso` (número) y `componente`.

1. Encadenar una carga y un reporte cada noche.
2. Ver el linaje de una tabla y quién tiene permiso.
3. Guardar los pedidos de una app, uno por uno, con respuesta en milisegundos.
4. Obtener datos demográficos de un tercero.
5. Garantizar que una escritura se aplique completa o no se aplique.""",
["Puedes escribir la tabla con `SELECT * FROM VALUES (1, '...'), (2, '...') AS t(caso, componente)`.", "ACID es la palabra clave del caso 5."],
"""
CREATE OR REPLACE TEMP VIEW r_m3 AS
SELECT * FROM VALUES (1, 'Lakeflow Jobs'), (2, 'Unity Catalog'), (3, 'Lakebase'), (4, 'Marketplace'),
  (5, 'Delta Lake') AS t(caso, componente)""")
b.ejercicio("d1", "Ventas de un vistazo", """
Con `ventas`, calcula por `region`: número de pedidos distintos y total de `importe`. Columnas: `region`, `pedidos`,
`importe_total`.""", ["`COUNT(DISTINCT id_pedido)` cuenta pedidos, no líneas.", "Agrupa por `region`."],
"""
CREATE OR REPLACE TEMP VIEW r_d1 AS
SELECT region, COUNT(DISTINCT id_pedido) AS pedidos, SUM(importe) AS importe_total
FROM ventas GROUP BY region""")
b.ejercicio("d2", "Columnas con datos personales", """
En `clientes` los comentarios de las columnas marcan los datos personales con `(PII)`. A partir de esta lista de
columnas y comentarios, deja solo las que son PII. Columnas: `columna`.

```sql
SELECT * FROM VALUES ('id_cliente', 'Identificador del cliente'), ('nombre', 'Nombre y apellido (PII)'),
  ('email', 'Correo electrónico (PII)'), ('telefono', 'Celular (PII)'), ('ciudad', 'Ciudad de residencia')
  AS t(columna, comentario)
```""", ["`LIKE '%(PII)%'` busca un texto dentro de otro.", "En Databricks puedes obtener esta lista de `information_schema.columns`."],
"""
CREATE OR REPLACE TEMP VIEW r_d2 AS
SELECT columna FROM VALUES ('id_cliente', 'Identificador del cliente'), ('nombre', 'Nombre y apellido (PII)'),
  ('email', 'Correo electrónico (PII)'), ('telefono', 'Celular (PII)'), ('ciudad', 'Ciudad de residencia')
  AS t(columna, comentario)
WHERE comentario LIKE '%(PII)%'""")
b.ejercicio("s1", "Participación por región", """
Calcula qué porcentaje del `importe` total de `ventas` aporta cada `region`, redondeado a un decimal. Columnas:
`region`, `porcentaje`.""", ["Necesitas el total general en cada fila: una subconsulta `(SELECT SUM(importe) FROM ventas)` sirve.",
"Multiplica por 100.0 antes de dividir."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
SELECT region, ROUND(SUM(importe) * 100.0 / (SELECT SUM(importe) FROM ventas), 1) AS porcentaje
FROM ventas GROUP BY region""")
b.ejercicio("s2", "Cruce con datos del Marketplace", """
Obtuviste del Marketplace un catálogo con el ingreso promedio por ciudad:

```sql
SELECT * FROM VALUES ('Bogotá', 2.9), ('Medellín', 2.4), ('Cali', 2.0), ('Leticia', 1.3)
  AS t(ciudad, ingreso_millones)
```

Muestra **todas** las ciudades de ese catálogo con su número de clientes de Tienda Andina; si no hay clientes debe salir 0.
Columnas: `ciudad`, `ingreso_millones`, `clientes`.""", ["Quieres conservar todas las filas del catálogo: `LEFT JOIN`.",
"`COUNT(id_cliente)` da 0 cuando no hubo coincidencia; `COUNT(*)` daría 1."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
SELECT i.ciudad, i.ingreso_millones, COUNT(c.id_cliente) AS clientes
FROM VALUES ('Bogotá', 2.9), ('Medellín', 2.4), ('Cali', 2.0), ('Leticia', 1.3) AS i(ciudad, ingreso_millones)
LEFT JOIN clientes c ON c.ciudad = i.ciudad
GROUP BY i.ciudad, i.ingreso_millones""")

q = b.q
q("Lakehouse", "¿Qué describe mejor un lakehouse?",
  ("Una arquitectura que combina el almacenamiento abierto de un data lake con las garantías de un data warehouse.", "Une almacenamiento abierto y barato con transacciones ACID, gobierno y rendimiento para BI."),
  ("Un data warehouse que solo admite tablas estructuradas y se paga por servidor instalado.", "El lakehouse admite cualquier tipo de dato."),
  ("Una copia nocturna del data lake dentro de una base de datos relacional para los reportes.", "Eso duplica datos; el lakehouse busca una sola copia."),
  ("Una herramienta de visualización que se conecta a varios data warehouses a la vez.", "Es una arquitectura de datos, no una herramienta de gráficos."))
q("Lakehouse", "Una empresa mantiene un data lake para ciencia de datos y un data warehouse para BI. ¿Qué problema evita al pasar a un lakehouse?",
  ("Mantener copias duplicadas y permisos separados de los mismos datos.", "Una sola copia y un solo modelo de gobierno."),
  ("Tener que escribir consultas SQL para los reportes.", "Se sigue usando SQL."),
  ("Pagar por el almacenamiento en la nube.", "El almacenamiento sigue teniendo costo."),
  ("Definir esquemas en las tablas.", "Las tablas del lakehouse también tienen esquema."))
q("Componentes", "¿Qué componente ofrece permisos, linaje, búsqueda y auditoría centralizados?",
  ("Unity Catalog", "Es la capa de gobierno de la plataforma."), ("Delta Lake", "Es el formato de tabla."),
  ("Lakeflow Jobs", "Orquesta tareas."), ("Mosaic AI", "Es para modelos y agentes de IA."))
q("Componentes", "Un analista debe ejecutar tres consultas en orden todas las noches a las 2:00. ¿Qué usa?",
  ("Lakeflow Jobs", "Programa y encadena tareas, incluidas consultas SQL."), ("Lakebase", "Es una base de datos transaccional."),
  ("Databricks Marketplace", "Sirve para obtener productos de datos."), ("Catalog Explorer", "Sirve para explorar y gobernar objetos."))
q("Componentes", "¿Para qué está diseñado Lakebase?",
  ("Para cargas transaccionales (OLTP) de aplicaciones, sobre Postgres administrado.", "Muchas lecturas y escrituras pequeñas con baja latencia."),
  ("Para visualizar resultados de consultas en tableros compartidos.", "Eso son los dashboards AI/BI."),
  ("Para traer datos de aplicaciones SaaS con conectores.", "Eso es Lakeflow Connect."),
  ("Para entrenar modelos de aprendizaje automático con GPU.", "Eso corresponde a Mosaic AI."))
q("Componentes", "¿Qué componente define transformaciones de forma declarativa e incluye controles de calidad de datos?",
  ("Lakeflow Spark Declarative Pipelines", "Es el nombre actual de Delta Live Tables."), ("SQL warehouse", "Es cómputo para consultas."),
  ("Databricks Marketplace", "Es un catálogo de productos de datos."), ("Genie", "Responde preguntas en lenguaje natural."))
q("Componentes", "¿Qué hace la capa de inteligencia (Data Intelligence Engine) de la plataforma?",
  ("Usa IA para entender los metadatos y el uso de los datos, y mejora búsqueda y rendimiento.", "Aprovecha nombres, comentarios, linaje y patrones de uso."),
  ("Reemplaza Unity Catalog cuando la empresa no quiere administrar permisos.", "No reemplaza el gobierno."),
  ("Convierte automáticamente cada tabla Delta en una tabla de Postgres.", "No existe esa conversión automática."),
  ("Corrige sin supervisión los valores erróneos de los sistemas de origen.", "No modifica tus datos de origen."))
q("Componentes", "El equipo de ventas quiere traer datos de Salesforce al lakehouse con un conector administrado. ¿Qué componente ofrece esos conectores?",
  ("Lakeflow Connect", "Tiene conectores administrados para SaaS y bases de datos."), ("Delta Lake", "Es el formato donde quedarán guardados."),
  ("AI/BI dashboards", "Sirven para visualizar."), ("Query History", "Muestra consultas ejecutadas."))
q("Componentes", "¿Qué componente usarías para crear, evaluar y servir un agente de IA?",
  ("Mosaic AI", "Es el conjunto de herramientas de IA de Databricks."), ("Lakeflow Connect", "Es para ingesta."),
  ("SQL Editor", "Es para escribir consultas."), ("Unity Catalog", "Gobierna el modelo, pero no lo crea ni lo sirve."))
q("Componentes", "¿Cuál es el nombre actual de Databricks Assistant?",
  ("Genie Code", "El asistente para escribir y depurar código cambió de nombre en 2026."), ("Mosaic Assistant", "No existe ese producto."),
  ("Lakeflow Code", "No existe ese producto."), ("Genie Spaces", "Es el nombre anterior de los Genie Agents."))
q("Componentes", "Un gerente sin conocimientos de SQL quiere preguntar por las ventas en lenguaje natural. ¿Qué le ofreces?",
  ("Un Genie Agent sobre las tablas de ventas", "Traduce la pregunta a SQL y muestra el resultado."), ("Un notebook de Python con pandas", "Exige programar."),
  ("Acceso al registro de transacciones de Delta", "Es información técnica de la tabla."), ("Un pipeline declarativo nuevo", "Transforma datos; no responde preguntas."))
q("Databricks SQL", "¿Qué función cumple un SQL warehouse?",
  ("Aporta el cómputo que ejecuta consultas, dashboards y alertas.", "Es cómputo; los datos están en el almacenamiento."),
  ("Guarda de forma permanente los archivos de las tablas.", "El almacenamiento es independiente del warehouse."),
  ("Controla qué usuarios pueden leer cada columna.", "Eso lo hace Unity Catalog."),
  ("Publica productos de datos para otras empresas.", "Eso es el Marketplace."))
q("Databricks SQL", "¿Qué pasa con las tablas cuando se apaga el SQL warehouse?",
  ("Nada: los datos siguen en el almacenamiento y se leen al encenderlo de nuevo.", "Cómputo y almacenamiento están separados."),
  ("Se borran a las 24 horas si nadie las consulta.", "No existe ese comportamiento."),
  ("Pasan a ser de solo lectura hasta que un administrador intervenga.", "No cambia nada en la tabla."),
  ("Se convierten en vistas temporales.", "Las tablas no cambian de tipo."))
q("Delta Lake", "¿Qué parte de una tabla Delta hace posibles las transacciones ACID?",
  ("El registro de transacciones (_delta_log)", "Anota de forma ordenada y atómica cada cambio."), ("La vista previa de Catalog Explorer", "Solo muestra datos."),
  ("El tamaño del SQL warehouse", "Influye en el rendimiento, no en las garantías."), ("El comentario de la tabla", "Es documentación."))
q("Delta Lake", "Una carga de 10 millones de filas falla al 60 %. ¿Qué ven los analistas que consultan la tabla Delta?",
  ("La última versión confirmada, sin ninguna fila de la carga fallida.", "Atomicidad: todo o nada."),
  ("Las primeras 6 millones de filas nuevas.", "La escritura parcial nunca se confirma."),
  ("Un error hasta que un administrador repare la tabla.", "La tabla sigue disponible."),
  ("Una tabla vacía, porque la transacción se deshizo.", "Se conserva la versión anterior."))
q("Delta Lake", "¿Qué garantía de ACID permite leer una tabla mientras otro proceso escribe en ella, sin ver datos a medias?",
  ("Aislamiento", "Cada lectura ve una versión estable de la tabla."), ("Durabilidad", "Significa que lo confirmado no se pierde."),
  ("Disponibilidad", "No es una de las letras de ACID."), ("Compresión", "No es una garantía transaccional."))
q("Delta Lake", "¿Qué formato tienen por defecto las tablas nuevas en Databricks?",
  ("Delta", "Es el formato por defecto."), ("CSV", "Es un formato de archivo para intercambio."),
  ("JSON", "Es semiestructurado y no es el valor por defecto."), ("Excel", "Se puede importar, pero no es formato de tabla."))
q("Interfaz", "¿Dónde exploras las tablas, sus columnas, permisos y linaje?",
  ("Catalog Explorer", "Es la interfaz de Unity Catalog."), ("Query History", "Lista consultas ejecutadas."),
  ("Alerts", "Administra alertas."), ("Marketplace", "Muestra productos de proveedores."))
q("Interfaz", "¿Dónde ves cuánto tardaron las consultas que se ejecutaron ayer?",
  ("Query History", "Conserva las consultas recientes con su duración y estado."), ("SQL Editor, pestaña de esquema", "Muestra tablas y columnas."),
  ("Workspace", "Contiene carpetas y archivos."), ("Catalog, Sample Data", "Muestra filas de ejemplo."))
q("Marketplace", "¿Para qué sirve Databricks Marketplace?",
  ("Para descubrir y usar productos de datos e IA publicados por proveedores.", "Incluye datos, notebooks, modelos y aplicaciones."),
  ("Para vender licencias de SQL warehouses entre empresas.", "No se comercia con cómputo."),
  ("Para programar la actualización de los dashboards.", "Eso se hace con programaciones o jobs."),
  ("Para revisar las consultas más costosas del mes.", "Eso se ve en el historial y en tablas del sistema."))
q("Marketplace", "Obtienes un conjunto de datos del Marketplace. ¿Cómo aparece en tu workspace?",
  ("Como un catálogo de solo lectura en Unity Catalog.", "Los datos se comparten sin copiarlos."),
  ("Como un archivo CSV en tu carpeta personal.", "No se entrega como archivo suelto."),
  ("Como una tabla administrada que puedes modificar.", "No puedes modificar datos compartidos."),
  ("Como un nuevo SQL warehouse dedicado.", "El Marketplace no crea cómputo."))
q("Marketplace", "¿Qué tecnología abierta usa el Marketplace para entregar datos sin copiarlos?",
  ("Delta Sharing (OpenSharing)", "Es el protocolo abierto de intercambio."), ("Auto Loader", "Ingiere archivos nuevos."),
  ("Photon", "Es un motor de ejecución."), ("Lakeflow Jobs", "Orquesta tareas."))
q("Marketplace", "Además de tablas, ¿qué puede publicar un proveedor en el Marketplace?",
  ("Notebooks, modelos de IA y aplicaciones", "También volúmenes con archivos y servidores MCP."), ("Usuarios y grupos del workspace", "La identidad no se publica."),
  ("Tokens de acceso personales", "Son credenciales privadas."), ("Historiales de consultas ajenos", "No es un producto de datos."))
q("Marketplace", "Tu empresa quiere ofrecer datos solo a un grupo de socios invitados. ¿Qué opción del Marketplace encaja?",
  ("Un intercambio privado (private exchange)", "Solo lo ven los consumidores miembros."), ("Un listado público gratuito", "Lo vería todo el mundo."),
  ("Una alerta con destino externo", "Las alertas envían notificaciones, no datos completos."), ("Una vista temporal", "Solo existe en tu sesión."))
q("Marketplace", "Necesitas corregir valores de un catálogo obtenido del Marketplace. ¿Qué haces?",
  ("Creas tu propia tabla a partir de esos datos y la corriges.", "Un CTAS te da una copia que sí puedes modificar."),
  ("Ejecutas UPDATE sobre el catálogo compartido.", "Es de solo lectura."),
  ("Pides más memoria para el SQL warehouse.", "No tiene relación con los permisos."),
  ("Cambias el dueño del catálogo compartido con ALTER.", "Ser dueño del catálogo local no permite modificar los datos del proveedor."))

b.glosario(("Lakehouse", "Lakehouse", "Arquitectura que une data lake y data warehouse"),
    ("Registro de transacciones", "Transaction log", "Lista ordenada de cambios de una tabla Delta"),
    ("Gobierno de datos", "Data governance", "Reglas y controles sobre quién usa qué datos"),
    ("Linaje", "Lineage", "De dónde vienen los datos y quién los usa"),
    ("Orquestar", "Orchestrate", "Programar tareas y sus dependencias"),
    ("Producto de datos", "Data product", "Conjunto listo para consumir, con dueño y documentación"),
    ("Transaccional / analítico", "OLTP / OLAP", "Muchas operaciones pequeñas / pocas consultas grandes"))
b.resumen("El lakehouse mantiene una sola copia de los datos para BI, ingeniería e IA.",
    "Unity Catalog gobierna, Delta Lake guarda, Databricks SQL consulta y Lakeflow mueve y orquesta.",
    "Lakebase es para aplicaciones transaccionales; Mosaic AI, para modelos y agentes.",
    "El registro de transacciones da ACID, historial y time travel.",
    "Marketplace entrega productos de datos de solo lectura mediante Delta Sharing, sin copiarlos.")
