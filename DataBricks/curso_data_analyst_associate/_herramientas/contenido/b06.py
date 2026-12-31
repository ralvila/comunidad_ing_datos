from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(6, "joins_federacion", "Combinar datos: joins, UNION y consultas federadas",
    "INNER, LEFT, RIGHT, FULL, SEMI, ANTI y CROSS JOIN, operaciones de conjuntos y Lakehouse Federation",
    "unir tablas sin perder ni duplicar filas, y combinar datos de Databricks con otra base de datos.",
    ["Elegir el **tipo de join** según las filas que deben quedar.",
     "Detectar y corregir la **multiplicación de filas**.",
     "Usar `UNION`, `UNION ALL`, `INTERSECT` y `EXCEPT`.",
     "Explicar y escribir un **join federado** con un catálogo foráneo."],
    ["Tipos de join.", "Filas que se pierden y se multiplican.", "SEMI y ANTI.", "Operaciones de conjuntos.", "Lakehouse Federation."],
    {4: "joins, operaciones de conjuntos y consultas federadas entre Databricks y sistemas externos"})

b.sec("Los tipos de join", """
| Tipo | Qué filas quedan | Pregunta típica |
|---|---|---|
| `INNER JOIN` | Solo las que coinciden en ambas | Ventas con su producto |
| `LEFT JOIN` | Todas las de la izquierda; nulos si no hay pareja | Todos los clientes, compren o no |
| `RIGHT JOIN` | Todas las de la derecha | Igual que LEFT, con el orden invertido |
| `FULL OUTER JOIN` | Todas las de ambas | Conciliar dos listas |
| `LEFT SEMI JOIN` | Izquierda **que tiene** pareja, sin columnas de la derecha | Clientes que compraron |
| `LEFT ANTI JOIN` | Izquierda **que no tiene** pareja | Clientes que nunca compraron |
| `CROSS JOIN` | Todas las combinaciones | Calendario × tiendas |

Referencia:{{JOIN|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-join}}.
""")
b.fig(arbol, "Qué join usar.", [("Solo filas con pareja en las dos tablas", "INNER JOIN"), ("Todo lo de la izquierda, aunque no tenga pareja", "LEFT JOIN"),
    ("Comparar dos listas y ver lo que falta en cada una", "FULL OUTER JOIN"), ("Filtrar por existencia, sin traer columnas", "LEFT SEMI JOIN"), ("Encontrar lo que falta", "LEFT ANTI JOIN")])
b.sql("""
-- INNER: solo clientes con pedidos. LEFT: todos los clientes
SELECT 'inner' AS tipo, COUNT(DISTINCT c.id_cliente) AS clientes
FROM clientes c JOIN pedidos p ON c.id_cliente = p.id_cliente
UNION ALL
SELECT 'left', COUNT(DISTINCT c.id_cliente) FROM clientes c LEFT JOIN pedidos p ON c.id_cliente = p.id_cliente""")
b.md("""
### La trampa del WHERE después de un LEFT JOIN

Un filtro sobre la tabla **derecha** en `WHERE` elimina las filas sin pareja, porque ahí la columna es nula. El `LEFT` se comporta
como `INNER`. Pon esa condición en el `ON`:
""")
b.sql("""
SELECT 'filtro en WHERE' AS version, COUNT(*) AS tiendas FROM (
  SELECT t.tienda FROM tiendas t LEFT JOIN pedidos p ON t.id_tienda = p.id_tienda
  WHERE p.estado = 'entregado' GROUP BY t.tienda)
UNION ALL
SELECT 'filtro en ON', COUNT(*) FROM (
  SELECT t.tienda FROM tiendas t LEFT JOIN pedidos p ON t.id_tienda = p.id_tienda AND p.estado = 'entregado'
  GROUP BY t.tienda)""")
b.casos("¿el join es el correcto?",
    ("Un informe de ventas por tienda debe mostrar también las tiendas sin ventas, con cero.", "si", "`LEFT JOIN` desde `tiendas` y `COALESCE(SUM(importe), 0)`."),
    ("Usas `INNER JOIN` entre `pedidos` y `clientes` para calcular la venta total.", "no", "Los pedidos sin `id_cliente` desaparecen y el total queda por debajo. Usa `LEFT JOIN` desde `pedidos`."),
    ("Usas `COUNT(*)` tras un `LEFT JOIN` para contar pedidos por cliente.", "no", "Un cliente sin pedidos cuenta 1. Usa `COUNT(p.id_pedido)`, que da 0."))

b.sec("Cuando el total sale más grande: filas multiplicadas", """
Un join multiplica filas si la llave **se repite** en la otra tabla. Un pedido con tres líneas, unido a `detalle_pedidos`, aparece tres veces. Si después
sumas una columna del pedido, la cuentas tres veces.
""")
b.prep("Creamos `b06_fletes` (una fila por pedido), `b06_crm` (clientes de otro sistema) y dos listas de correos para comparar.", sql="""
CREATE OR REPLACE TABLE b06_fletes AS SELECT id_pedido, 10000 AS flete FROM pedidos WHERE id_tienda <> 1;
CREATE OR REPLACE TABLE b06_crm AS
SELECT id_cliente AS codigo, nombre AS nombre_crm, CASE WHEN rn % 3 = 0 THEN 'oro' WHEN rn % 3 = 1 THEN 'plata' ELSE 'bronce' END AS nivel
FROM (SELECT *, row_number() OVER (ORDER BY id_cliente) AS rn FROM clientes) WHERE rn BETWEEN 11 AND 60
UNION ALL SELECT * FROM VALUES ('X901', 'Prospecto Uno', 'plata'), ('X902', 'Prospecto Dos', 'bronce');
CREATE OR REPLACE TABLE b06_boletin AS SELECT * FROM VALUES ('a@x.co'), ('b@x.co'), ('b@x.co'), ('c@x.co') AS t(correo);
CREATE OR REPLACE TABLE b06_evento AS SELECT * FROM VALUES ('b@x.co'), ('c@x.co'), ('d@x.co') AS t(correo)""")
b.limpiar("DROP TABLE IF EXISTS b06_fletes", "DROP TABLE IF EXISTS b06_crm", "DROP TABLE IF EXISTS b06_boletin", "DROP TABLE IF EXISTS b06_evento")
b.sql("""
SELECT 'multiplicado' AS version, SUM(f.flete) AS fletes
FROM b06_fletes f JOIN detalle_pedidos d ON f.id_pedido = d.id_pedido
UNION ALL
SELECT 'correcto', SUM(flete) FROM b06_fletes""")
b.md("""
**Cómo detectarlo:** compara `COUNT(*)` antes y después del join, y busca repetidos en la llave que debería ser única:
""")
b.sql("""
SELECT 'productos' AS tabla, COUNT(*) AS filas, COUNT(DISTINCT id_producto) AS llaves FROM productos
UNION ALL
SELECT 'detalle_pedidos', COUNT(*), COUNT(DISTINCT id_pedido) FROM detalle_pedidos""")
b.md("""
**Cómo corregirlo:** agrega primero la tabla de detalle al nivel de la otra y después une. `SELECT DISTINCT` al final suele esconder el problema, no resolverlo.
""")
b.sql("""
WITH por_pedido AS (SELECT id_pedido, SUM(importe) AS importe FROM ventas GROUP BY id_pedido)
SELECT COUNT(*) AS pedidos, SUM(v.importe) AS importe, SUM(COALESCE(f.flete, 0)) AS fletes
FROM por_pedido v LEFT JOIN b06_fletes f ON v.id_pedido = f.id_pedido""")
b.casos("¿se multiplican las filas?",
    ("Unes `ventas` con `productos` por `id_producto`, que es único en `productos`.", "no", "Cada línea encuentra un solo producto: la cantidad de filas no cambia."),
    ("Unes `pedidos` con `detalle_pedidos` y sumas una columna de `pedidos`.", "si", "El pedido se repite por cada línea. Agrega el detalle antes de unir."),
    ("Unes por `nombre` de cliente en lugar de `id_cliente`.", "depende", "Si hay dos personas con el mismo nombre, se cruzan. Usa la llave única."))

b.sec("SEMI y ANTI: filtrar por existencia", """
`LEFT SEMI JOIN` equivale a `WHERE EXISTS (...)` y `LEFT ANTI JOIN` a `WHERE NOT EXISTS (...)`. No multiplican filas ni agregan columnas.
""")
b.sql("SELECT id_producto, producto FROM productos p LEFT ANTI JOIN detalle_pedidos d ON p.id_producto = d.id_producto")
b.md("""
**Cuidado con `NOT IN` y los nulos.** Si la subconsulta devuelve algún `NULL`, `NOT IN` no devuelve **ninguna** fila:
""")
b.sql("""
SELECT 'NOT IN' AS metodo, COUNT(*) AS clientes_sin_pedidos FROM clientes
WHERE id_cliente NOT IN (SELECT id_cliente FROM pedidos)
UNION ALL
SELECT 'ANTI JOIN', COUNT(*) FROM clientes c LEFT ANTI JOIN pedidos p ON c.id_cliente = p.id_cliente""")

b.sec("Operaciones de conjuntos", """
Los joins agregan **columnas**; las operaciones de conjuntos combinan **filas** de consultas con el mismo número de columnas y tipos compatibles{{Set operators|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-setops}}.

| Operación | Resultado | Duplicados |
|---|---|---|
| `UNION ALL` | Todas las filas | Se conservan; es la más rápida |
| `UNION` | Todas las filas | Se eliminan |
| `INTERSECT` | Las que están en ambas | Se eliminan |
| `EXCEPT` (o `MINUS`) | Las de la primera que no están en la segunda | Se eliminan |

Las columnas se emparejan **por posición**, no por nombre. Escribe la lista de columnas en el mismo orden en todas las consultas.
""")
b.sql("""
SELECT 'UNION ALL' AS operacion, COUNT(*) AS filas FROM (SELECT * FROM b06_boletin UNION ALL SELECT * FROM b06_evento)
UNION ALL SELECT 'UNION', COUNT(*) FROM (SELECT * FROM b06_boletin UNION SELECT * FROM b06_evento)
UNION ALL SELECT 'INTERSECT', COUNT(*) FROM (SELECT * FROM b06_boletin INTERSECT SELECT * FROM b06_evento)
UNION ALL SELECT 'EXCEPT', COUNT(*) FROM (SELECT * FROM b06_boletin EXCEPT SELECT * FROM b06_evento)""")
b.casos("¿UNION o UNION ALL?",
    ("Apilas las ventas de enero y de febrero para sumarlas.", "si", "`UNION ALL`: dos ventas idénticas son reales y `UNION` borraría una."),
    ("Quieres una lista de correos sin repetir de dos campañas.", "si", "`UNION` elimina los repetidos."),
    ("La primera consulta devuelve (id, nombre) y la segunda (nombre, id).", "no", "Se emparejan por posición: mezclarías datos o fallaría por tipos. Escribe las columnas en el mismo orden."))

b.sec("Consultas federadas con Lakehouse Federation", """
**Lakehouse Federation** permite consultar otra base (PostgreSQL, MySQL, SQL Server, Oracle, Snowflake, Redshift, BigQuery...) **sin mover los datos**{{What is Lakehouse Federation?|https://docs.databricks.com/aws/en/query-federation/}}.

1. **Conexión** (*connection*): guarda el servidor y las credenciales en Unity Catalog.
2. **Catálogo foráneo** (*foreign catalog*): refleja una base de esa conexión.
3. **Consulta**: usas nombres de tres niveles, como con cualquier tabla, y puedes unirla con tablas Delta.

```sql
-- 1 y 2: los crea normalmente administración
CREATE CONNECTION crm_pg TYPE postgresql
OPTIONS (host 'crm.empresa.local', port '5432',
         user secret('crm', 'usuario'), password secret('crm', 'clave'));

CREATE FOREIGN CATALOG crm USING CONNECTION crm_pg OPTIONS (database 'crm_prod');

-- 3: join federado entre PostgreSQL y Delta
SELECT c.nivel, SUM(v.importe) AS importe
FROM workspace.curso_analista.ventas v
JOIN crm.public.clientes c ON v.id_cliente = c.codigo
WHERE v.fecha >= '2026-01-01'
GROUP BY c.nivel;
```

| Dato clave | Detalle |
|---|---|
| Escritura | **Solo lectura** en federación de consultas |
| *Pushdown* | Los filtros que se pueden traducir se ejecutan en la base de origen, para traer menos filas |
| Cómputo | SQL warehouse **pro o serverless** |
| Gobierno | `GRANT SELECT` y linaje en Unity Catalog, como cualquier catálogo |
| Rendimiento | Depende del origen y de la red. Para uso frecuente, conviene ingerir o crear una vista materializada |
""")
b.fig(flujo, "Un join federado.", ["Tu consulta", "SQL warehouse pro o serverless", "Catálogo foráneo", "PostgreSQL"],
      detalle=["tres niveles", "une con tablas Delta", "conexión y permisos", "ejecuta los filtros (pushdown)"])
b.md("Como el notebook no tiene una base externa, simulamos la tabla del CRM con `b06_crm`. El SQL del join es el mismo:")
b.sql("""
SELECT COALESCE(c.nivel, 'sin registro en CRM') AS nivel, COUNT(DISTINCT v.id_pedido) AS pedidos,
       SUM(v.importe) AS importe
FROM ventas v LEFT JOIN b06_crm c ON v.id_cliente = c.codigo
GROUP BY ALL ORDER BY importe DESC""")
b.casos("¿Lakehouse Federation?",
    ("Un análisis puntual necesita cruzar ventas en Delta con clientes en PostgreSQL.", "si", "Evitas construir un pipeline para una pregunta puntual."),
    ("Un dashboard se actualiza cada 5 minutos sobre una tabla enorme de la base operativa.", "no", "Cargarías el sistema operativo y sería lento. Ingesta los datos con Lakeflow Connect."),
    ("Quieres corregir desde Databricks un teléfono en la tabla de PostgreSQL.", "no", "El catálogo foráneo es de solo lectura."))

b.consejos(["Escribe siempre la condición `ON` con la llave completa.", "Cuenta filas antes y después de cada join.", "Agrega antes de unir cuando los niveles de detalle son distintos.", "Prefiere `UNION ALL` salvo que necesites eliminar duplicados."],
    ["Filtrar la tabla derecha en `WHERE` después de un `LEFT JOIN`.", "Usar `NOT IN` con columnas que tienen nulos.", "Arreglar filas multiplicadas con `DISTINCT`.", "Usar federación para cargas pesadas y frecuentes."],
    ["*All customers, including those without orders* = `LEFT JOIN` desde clientes.", "*Without moving data* + base externa = **Lakehouse Federation**.", "Orden: connection → foreign catalog → query.", "`UNION` elimina duplicados; `UNION ALL` no."])

b.resuelto("🟢", "Ventas con precio de lista", "Muestra 5 líneas de pedido con el nombre del producto y su precio de lista.", "Un `INNER JOIN` por la llave única `id_producto`.",
    "SELECT d.id_pedido, p.producto, d.precio_unitario, p.precio\nFROM detalle_pedidos d JOIN productos p ON d.id_producto = p.id_producto\nORDER BY d.id_pedido, d.linea LIMIT 5")
b.resuelto("🟡", "Todas las tiendas", "Importe por tienda, incluidas las que no vendieron.", "Se parte de `tiendas` y se reemplaza el nulo por cero.",
    "SELECT t.tienda, COALESCE(SUM(v.importe), 0) AS importe\nFROM tiendas t LEFT JOIN ventas v ON t.tienda = v.tienda\nGROUP BY t.tienda ORDER BY importe DESC")
b.resuelto("🔴", "Conciliar dos sistemas", "Compara `clientes` con `b06_crm`: cuántos están en ambos, solo en Databricks y solo en el CRM.",
    "`FULL OUTER JOIN` conserva todo. La columna nula indica en qué lado falta.",
    """
SELECT CASE WHEN r.codigo IS NULL THEN 'solo Databricks' WHEN c.id_cliente IS NULL THEN 'solo CRM' ELSE 'en ambos' END AS situacion,
       COUNT(*) AS clientes
FROM clientes c FULL OUTER JOIN b06_crm r ON c.id_cliente = r.codigo
GROUP BY ALL ORDER BY situacion""")
b.resuelto("🟣", "Meses sin ventas", "Lista las combinaciones de región y mes de 2026 (enero a junio), con su importe y cero cuando no hubo ventas.",
    "`CROSS JOIN` crea todas las combinaciones y `LEFT JOIN` trae las ventas. Sin ese paso, un mes sin ventas no aparecería.",
    """
WITH meses AS (SELECT explode(sequence(DATE '2026-01-01', DATE '2026-06-01', INTERVAL 1 MONTH)) AS mes),
regiones AS (SELECT DISTINCT region FROM tiendas),
v AS (SELECT region, CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas GROUP BY ALL)
SELECT r.region, m.mes, COALESCE(v.importe, 0) AS importe
FROM regiones r CROSS JOIN meses m LEFT JOIN v ON v.region = r.region AND v.mes = m.mes
ORDER BY importe, r.region, m.mes LIMIT 8""")

b.ejercicio("m1", "Pedidos por ciudad del cliente", "Número de pedidos por ciudad del cliente. Los pedidos sin cliente van en `Sin cliente`. Columnas: `ciudad`, `pedidos`.",
["Parte de `pedidos` con `LEFT JOIN clientes`.", "`COALESCE(c.ciudad, 'Sin cliente')`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT COALESCE(c.ciudad, 'Sin cliente') AS ciudad, COUNT(*) AS pedidos\nFROM pedidos p LEFT JOIN clientes c ON p.id_cliente = c.id_cliente GROUP BY ALL")
b.ejercicio("m2", "Clientes que nunca compraron", "Clientes sin ningún pedido. Columnas: `id_cliente`, `segmento`.", ["`LEFT ANTI JOIN`.", "Cuidado con `NOT IN`: hay pedidos sin cliente."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT c.id_cliente, c.segmento FROM clientes c LEFT ANTI JOIN pedidos p ON c.id_cliente = p.id_cliente")
b.ejercicio("m3", "Asistieron sin estar en el boletín", "Correos de `b06_evento` que no están en `b06_boletin`. Columna: `correo`.", ["`EXCEPT` en el orden correcto."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT correo FROM b06_evento EXCEPT SELECT correo FROM b06_boletin")
b.ejercicio("d1", "Conteo que incluye ceros", "Para **todas** las tiendas, número de pedidos devueltos. Las que no tienen deben mostrar 0. Columnas: `tienda`, `devueltos`.",
["La condición `estado = 'devuelto'` va en el `ON`.", "Cuenta una columna de la tabla derecha."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT t.tienda, COUNT(p.id_pedido) AS devueltos\nFROM tiendas t LEFT JOIN pedidos p ON t.id_tienda = p.id_tienda AND p.estado = 'devuelto' GROUP BY t.tienda")
b.ejercicio("d2", "Fletes sin multiplicar", """Por `medio_pago`, suma el importe de `ventas` y los fletes de `b06_fletes` de esos mismos pedidos, sin multiplicar los fletes.
Columnas: `medio_pago`, `importe`, `fletes`.""", ["Agrega `ventas` por pedido antes de unir.", "Los pedidos sin flete cuentan 0."],
"""
CREATE OR REPLACE TEMP VIEW r_d2 AS
WITH v AS (SELECT id_pedido, SUM(importe) AS importe FROM ventas GROUP BY id_pedido)
SELECT p.medio_pago, SUM(v.importe) AS importe, COALESCE(SUM(f.flete), 0) AS fletes
FROM v JOIN pedidos p ON v.id_pedido = p.id_pedido LEFT JOIN b06_fletes f ON v.id_pedido = f.id_pedido
GROUP BY p.medio_pago""")
b.ejercicio("s1", "Join federado simulado", """Como si `b06_crm` viniera de PostgreSQL, calcula por `nivel` los clientes registrados en el CRM, cuántos tienen ventas y el importe.
Incluye los niveles aunque algún cliente no tenga ventas. Columnas: `nivel`, `en_crm`, `con_ventas`, `importe`.""",
["Agrega `ventas` por cliente antes de unir.", "`COUNT(*)` cuenta el CRM; `COUNT(v.id_cliente)`, los que tienen ventas."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
SELECT c.nivel, COUNT(*) AS en_crm, COUNT(v.id_cliente) AS con_ventas, COALESCE(SUM(v.importe), 0) AS importe
FROM b06_crm c LEFT JOIN (SELECT id_cliente, SUM(importe) AS importe FROM ventas GROUP BY id_cliente) v
  ON c.codigo = v.id_cliente
GROUP BY c.nivel""")
b.ejercicio("s2", "Productos que se compran juntos", """Encuentra las 5 parejas de productos que aparecen en más pedidos de `ventas`. Cada pareja una sola vez, en orden alfabético. En caso
de empate, ordena por `producto_a` y `producto_b`. Columnas: `producto_a`, `producto_b`, `pedidos`.""",
["Une `ventas` consigo misma por `id_pedido`.", "La condición `a.producto < b.producto` evita repetir la pareja."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
SELECT a.producto AS producto_a, b.producto AS producto_b, COUNT(DISTINCT a.id_pedido) AS pedidos
FROM ventas a JOIN ventas b ON a.id_pedido = b.id_pedido AND a.producto < b.producto
GROUP BY ALL ORDER BY pedidos DESC, producto_a, producto_b LIMIT 5""")

q = b.q
q("Joins", "Un informe debe mostrar todos los clientes, con o sin pedidos. ¿Qué usas?", ("clientes LEFT JOIN pedidos", "Conserva todos los clientes."), ("clientes INNER JOIN pedidos", "Pierde a quienes no compraron."), ("clientes LEFT SEMI JOIN pedidos", "Solo deja a quienes compraron."), ("clientes LEFT ANTI JOIN pedidos", "Solo deja a quienes no compraron."))
q("Joins", "¿Qué join devuelve solo las filas de la izquierda sin coincidencia?", ("LEFT ANTI JOIN", "Es equivalente a NOT EXISTS."), ("LEFT SEMI JOIN", "Devuelve las que sí coinciden."), ("LEFT OUTER JOIN", "Devuelve todas."), ("CROSS JOIN", "Combina todas con todas."))
q("Joins", "Comparas los clientes de dos sistemas y quieres ver los que faltan en cada uno. ¿Qué usas?", ("FULL OUTER JOIN", "Conserva las filas de ambos lados."), ("INNER JOIN", "Solo los comunes."), ("LEFT JOIN", "No muestra los que faltan a la izquierda."), ("CROSS JOIN", "No compara."))
q("Joins", "Tabla A tiene 10 filas y B tiene 4. ¿Cuántas filas devuelve A CROSS JOIN B?", ("40", "Son todas las combinaciones."), ("14", "Eso sería UNION ALL."), ("10", "Sería un LEFT JOIN con llave única."), ("4", "No hay filtro."))
q("Joins", "¿Qué efecto tiene el WHERE en esta consulta?", ("Elimina a los clientes sin pedidos", "Su estado es nulo y no cumple la condición."), ("Conserva a todos los clientes", "Para eso la condición va en ON."), ("Duplica los pedidos entregados", "No duplica."), ("Produce un error de sintaxis", "Es válida."),
  codigo="SELECT c.nombre, p.id_pedido\nFROM clientes c\nLEFT JOIN pedidos p ON c.id = p.id_cliente\nWHERE p.estado = 'entregado';")
q("Joins", "Tras un LEFT JOIN, ¿cómo cuentas los pedidos de cada cliente mostrando 0 a quien no tiene?", ("COUNT(p.id_pedido)", "Ignora los nulos de la tabla derecha."), ("COUNT(*)", "Cuenta 1 para quien no tiene pedidos."), ("COUNT(c.id_cliente)", "También cuenta 1."), ("SUM(c.id_cliente)", "Suma identificadores."))
q("Joins", "¿Qué diferencia a LEFT SEMI JOIN de INNER JOIN?", ("No trae columnas de la derecha ni multiplica filas", "Solo filtra por existencia."), ("Devuelve también las filas sin pareja", "Eso es LEFT JOIN."), ("Solo funciona con llaves numéricas", "Admite otros tipos."), ("Requiere que la llave esté ordenada", "No hace falta."))
q("Filas multiplicadas", "Tras unir pedidos con detalle, la suma de la columna flete del pedido se triplica. ¿Por qué?", ("El pedido se repite por cada línea del detalle", "La llave no es única en el detalle."), ("El warehouse ejecutó la consulta tres veces", "No ocurre."), ("SUM no funciona después de un join", "Sí funciona."), ("Hay nulos en la columna flete", "SUM los ignora."))
q("Filas multiplicadas", "¿Cuál es la mejor corrección cuando un join multiplica filas por distinto nivel de detalle?", ("Agregar el detalle antes de unir", "Iguala el nivel de detalle."), ("Agregar SELECT DISTINCT al final", "Puede esconder el problema y borrar datos válidos."), ("Dividir el total entre el número de líneas", "No es fiable."), ("Cambiar a un warehouse más grande", "No cambia el resultado."))
q("Filas multiplicadas", "¿Cómo verificas que id_producto es único en productos?", ("Comparando COUNT(*) con COUNT(DISTINCT id_producto)", "Si son iguales y no hay nulos, es única."), ("Ejecutando OPTIMIZE productos", "Compacta archivos."), ("Mirando el linaje de la tabla", "No muestra repetidos."), ("Usando ORDER BY id_producto LIMIT 1", "Solo muestra una fila."))
q("NOT IN", "`WHERE id NOT IN (SELECT id_cliente FROM pedidos)` no devuelve filas y debería. ¿Qué ocurre?", ("La subconsulta contiene un NULL", "NOT IN con NULL nunca es verdadero."), ("NOT IN solo admite números", "Admite otros tipos."), ("Falta un ORDER BY", "No influye."), ("La tabla pedidos está vacía", "Entonces devolvería todas las filas."))
q("Conjuntos", "¿Qué diferencia a UNION de UNION ALL?", ("UNION elimina filas duplicadas", "UNION ALL conserva todas y es más rápida."), ("UNION une columnas", "Eso hace JOIN."), ("UNION ALL ordena el resultado", "No ordena."), ("UNION exige una llave primaria", "No la exige."))
q("Conjuntos", "Apilas dos tablas mensuales de ventas para sumarlas. ¿Qué operación es la adecuada?", ("UNION ALL", "Conserva ventas idénticas legítimas."), ("UNION", "Podría borrar ventas iguales."), ("INTERSECT", "Solo deja las comunes."), ("EXCEPT", "Resta filas."))
q("Conjuntos", "¿Cómo se emparejan las columnas en un UNION?", ("Por posición", "El primer SELECT define los nombres."), ("Por nombre", "El nombre no influye."), ("Por tipo de dato", "El tipo debe ser compatible, pero manda la posición."), ("Por orden alfabético", "No se reordenan."))
q("Conjuntos", "¿Qué operación devuelve los correos que están en A pero no en B?", ("A EXCEPT B", "Resta B de A."), ("B EXCEPT A", "Es lo contrario."), ("A INTERSECT B", "Son los comunes."), ("A UNION B", "Son todos."))
q("Conjuntos", "¿Qué requisito cumplen las consultas de un UNION ALL?", ("Igual número de columnas y tipos compatibles", "Es la regla de las operaciones de conjuntos."), ("Las mismas tablas de origen", "Pueden venir de tablas distintas."), ("El mismo número de filas", "No es necesario."), ("Una condición ON", "Es de los joins."))
q("Federación", "¿Qué permite Lakehouse Federation?", ("Consultar bases externas sin mover los datos", "Usa un catálogo foráneo."), ("Copiar tablas entre metastores cada hora", "No copia datos."), ("Compartir tablas con socios externos", "Eso es Delta Sharing."), ("Cargar archivos nuevos desde S3", "Eso es Auto Loader."))
q("Federación", "¿Cuál es el orden correcto para habilitar la federación?", ("Conexión, catálogo foráneo, consulta", "La conexión guarda las credenciales y el catálogo refleja la base."), ("Catálogo foráneo, consulta, conexión", "El catálogo necesita la conexión."), ("Share, recipient, consulta", "Eso es Delta Sharing."), ("Volumen, COPY INTO, consulta", "Eso es ingesta de archivos."))
q("Federación", "Un analista intenta un UPDATE en una tabla de un catálogo foráneo de PostgreSQL. ¿Qué ocurre?", ("Falla, porque es de solo lectura", "La federación de consultas no escribe en el origen."), ("Actualiza PostgreSQL", "No escribe."), ("Crea una copia Delta actualizada", "No crea copias."), ("Queda pendiente de aprobación", "No existe ese flujo."))
q("Federación", "¿Qué es el pushdown en una consulta federada?", ("Ejecutar filtros en la base de origen", "Reduce los datos que viajan por la red."), ("Subir el resultado a un volumen", "No sube archivos."), ("Aumentar el tamaño del warehouse", "No cambia el cómputo."), ("Enviar el resultado por correo", "Eso es una suscripción."))
q("Federación", "¿Con qué cómputo de Databricks SQL se consulta un catálogo foráneo?", ("Warehouse pro o serverless", "Classic no lo admite."), ("Solo warehouse classic", "Es justo el que no lo admite."), ("Cualquier warehouse, incluso apagado", "Se necesita cómputo activo."), ("Ninguno, lo ejecuta Unity Catalog", "Unity Catalog no es cómputo."))
q("Federación", "Un dashboard muy usado consulta cada minuto una tabla enorme de la base operativa federada y va lento. ¿Qué propones?", ("Ingerir los datos a Delta", "Evita cargar el origen y mejora el rendimiento."), ("Quitar los filtros de la consulta", "Empeoraría."), ("Dar CAN MANAGE a los usuarios", "No afecta el rendimiento."), ("Crear otra conexión idéntica", "El origen seguiría igual."))
q("Federación", "¿Cómo unes una tabla Delta con una de MySQL federada?", ("Con un JOIN normal y nombres de tres niveles", "El catálogo foráneo se usa como cualquier otro."), ("Exportando ambas a CSV primero", "No es necesario."), ("Con UNION ALL entre catálogos", "UNION apila filas, no une columnas."), ("Solo desde Python con JDBC", "SQL basta."))
q("Joins", "Un INNER JOIN entre pedidos y clientes da un total menor que la tabla pedidos. ¿Causa probable?", ("Hay pedidos sin cliente asociado", "INNER JOIN los descarta."), ("Los clientes están repetidos", "Eso aumentaría el total."), ("Falta un índice en la tabla", "Delta no usa índices para eso."), ("La caché está desactualizada", "Se invalida al cambiar los datos."))
q("Joins", "¿Para qué sirve unir una tabla consigo misma?", ("Para relacionar filas de la misma tabla", "Por ejemplo, empleado y jefe, o productos de un mismo pedido."), ("Para eliminar duplicados", "Para eso está DISTINCT."), ("Para acelerar la lectura", "No acelera."), ("Para crear una copia de respaldo", "Eso es CLONE."))
b.glosario(("Unión interna", "Inner join", "Solo filas con coincidencia"), ("Multiplicación de filas", "Row fan-out", "Filas repetidas por una llave no única"),
    ("Operación de conjuntos", "Set operation", "UNION, INTERSECT, EXCEPT"), ("Conexión", "Connection", "Objeto con servidor y credenciales"), ("Catálogo foráneo", "Foreign catalog", "Reflejo de una base externa"),
    ("Delegar al origen", "Pushdown", "Ejecutar filtros en la base externa"))
b.resumen("INNER pierde filas sin pareja; LEFT las conserva; ANTI encuentra lo que falta.", "Con LEFT JOIN, la condición sobre la tabla derecha va en el ON.",
    "Si la llave se repite, el join multiplica filas: agrega antes de unir.", "UNION ALL conserva duplicados; UNION los elimina; las columnas van por posición.", "Federación: conexión, catálogo foráneo, solo lectura, warehouse pro o serverless.")
