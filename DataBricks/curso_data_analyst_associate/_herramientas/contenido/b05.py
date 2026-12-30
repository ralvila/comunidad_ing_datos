from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

REFSQL = DBX + "sql/language-manual/"
b = Bloque(5, "filtrar_agregar", "Consultar: filtrar, ordenar y agregar",
    "SELECT, WHERE, GROUP BY, HAVING, ORDER BY, conteos exactos y aproximados, estadísticas de resumen, PIVOT y ROLLUP",
    "responder preguntas de negocio con una sola tabla y sin errores de agregación.",
    ["Escribir consultas con el orden correcto de cláusulas y explicar el **orden lógico** de ejecución.",
     "Elegir entre **WHERE** y **HAVING**.",
     "Usar `COUNT`, `COUNT(DISTINCT)`, **`approx_count_distinct`**, `AVG` y estadísticas de resumen.",
     "Ordenar con varios criterios y controlar la posición de los nulos.",
     "Crear totales con `ROLLUP` y tablas cruzadas con `PIVOT`."],
    ["Orden de las cláusulas.", "Filtros.", "Agregaciones y nulos.", "WHERE y HAVING.", "Conteo aproximado y estadísticas.", "ROLLUP, FILTER y PIVOT."],
    {4: "agregaciones, filtros y ordenamientos con `approx_count_distinct`, media y estadísticas de resumen",
     5: "detectar errores como un `GROUP BY` faltante"})

b.sec("Una consulta se escribe en un orden y se ejecuta en otro", """
Se escribe así: `SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT`.
Lógicamente se resuelve así{{SELECT|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select}}:
""")
b.fig(flujo, "Orden lógico de una consulta.", ["FROM y JOIN", "WHERE", "GROUP BY", "HAVING", "SELECT", "ORDER BY", "LIMIT"],
      detalle=["elige filas", "filtra filas", "agrupa", "filtra grupos", "calcula columnas", "ordena", "recorta"])
b.md("""
Esto explica tres reglas que aparecen en el examen:

* En `WHERE` no puedes usar `SUM()` ni otra agregación: los grupos todavía no existen. Usa `HAVING`.
* En `WHERE` no puedes usar un alias creado en el `SELECT`. En `ORDER BY` sí. Databricks también lo permite en `GROUP BY` y `HAVING`.
* Sin `ORDER BY`, el orden del resultado **no está garantizado**, aunque hoy parezca ordenado.
""")
b.sql("""
SELECT region, categoria, SUM(importe) AS importe
FROM ventas
WHERE fecha >= '2026-01-01'          -- 1. filtra filas
GROUP BY region, categoria           -- 2. agrupa
HAVING SUM(importe) > 5000000        -- 3. filtra grupos
ORDER BY importe DESC                -- 4. ordena
LIMIT 5                              -- 5. recorta""")
b.md("""
`GROUP BY ALL` agrupa por todas las columnas del `SELECT` que no son agregaciones. Es cómodo, evita el error de olvidar una
columna y existe en Databricks SQL{{GROUP BY clause|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-groupby}}.
""")

b.sec("Filtrar filas con WHERE", """
| Necesitas | Escribe |
|---|---|
| Un rango de fechas | `fecha >= '2026-01-01' AND fecha < '2026-02-01'` |
| Una lista de valores | `region IN ('Centro', 'Caribe')` |
| Un texto parcial | `producto LIKE 'Café%'`; sin distinguir mayúsculas, `ILIKE 'café%'` |
| Valores ausentes | `id_cliente IS NULL` |
| Lo contrario | `NOT IN`, `NOT LIKE`, `IS NOT NULL`, `<>` |

**Con fechas y horas prefiere `>=` y `<`**. `BETWEEN '2026-01-01' AND '2026-01-31'` incluye los dos extremos, pero en una columna `TIMESTAMP` el segundo
extremo es el 31 a las 00:00 y pierdes casi todo ese día:
""")
b.sql("""
SELECT COUNT_IF(fecha_pedido BETWEEN '2026-01-01' AND '2026-01-31') AS con_between,
       COUNT_IF(fecha_pedido >= '2026-01-01' AND fecha_pedido < '2026-02-01') AS correcto
FROM pedidos""")
b.md("""
**Precedencia:** `AND` se evalúa antes que `OR`. Usa paréntesis:

* `region = 'Centro' OR region = 'Caribe' AND importe > 100000` devuelve **todo** Centro y solo lo grande de Caribe.
* `(region = 'Centro' OR region = 'Caribe') AND importe > 100000` aplica el importe a las dos.
""")
b.casos("¿el filtro es correcto?",
    ("Para enero usas `WHERE MONTH(fecha) = 1` en una tabla con ventas de 2025 y 2026.", "no",
     "Mezcla los eneros de los dos años. Filtra por el rango completo de fechas."),
    ("`WHERE id_cliente <> 'C001'` debe devolver todos los pedidos de otros clientes, incluidos los anónimos.", "no",
     "Los pedidos con `id_cliente` nulo no cumplen `<>`. Agrega `OR id_cliente IS NULL`."),
    ("`BETWEEN '2026-01-01' AND '2026-01-31'` sobre `ventas.fecha`.", "si",
     "`ventas.fecha` es `DATE`, sin hora, así que incluye el 31 completo. Con `TIMESTAMP` no serviría."))

b.sec("Agregar: qué cuenta cada COUNT", """
| Expresión | Qué cuenta |
|---|---|
| `COUNT(*)` | Filas, aunque tengan nulos |
| `COUNT(columna)` | Filas donde la columna **no es nula** |
| `COUNT(DISTINCT columna)` | Valores distintos no nulos |
| `COUNT_IF(condición)` | Filas que cumplen la condición |

`SUM`, `AVG`, `MIN` y `MAX` **ignoran los nulos**. Un promedio con nulos divide por las filas que sí tienen valor.
""")
b.sql("""
SELECT COUNT(*) AS pedidos,
       COUNT(id_cliente) AS con_cliente,
       COUNT(DISTINCT id_cliente) AS clientes,
       COUNT_IF(estado = 'cancelado') AS cancelados
FROM pedidos""")
b.md("""
### El error más común: la columna que falta en GROUP BY

`SELECT region, tienda, SUM(importe) FROM ventas GROUP BY region` falla con `MISSING_AGGREGATION`: hay varias tiendas por región y
el motor no sabe cuál mostrar. Tienes tres salidas: agrega `tienda` al `GROUP BY`, quítala del `SELECT` o agrégala con una función
como `COUNT(DISTINCT tienda)`.

### El segundo error más común: el nivel de detalle

`ventas` tiene **una fila por línea de pedido**. Para el valor promedio de un pedido no sirve `AVG(importe)`, que promedia líneas:
""")
b.sql("""
SELECT ROUND(AVG(importe)) AS promedio_por_linea,
       ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS promedio_por_pedido
FROM ventas""")

b.sec("WHERE o HAVING", """
* **`WHERE`** filtra **filas antes** de agrupar.
* **`HAVING`** filtra **grupos después** de agrupar.

Si la condición no usa una agregación, ponla en `WHERE`: se leen y agrupan menos filas{{HAVING clause|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-having}}.
""")
b.sql("""
-- Clientes con al menos 30 pedidos válidos en total
SELECT id_cliente, COUNT(DISTINCT id_pedido) AS pedidos, SUM(importe) AS importe
FROM ventas
WHERE id_cliente IS NOT NULL
GROUP BY id_cliente
HAVING COUNT(DISTINCT id_pedido) >= 30
ORDER BY pedidos DESC, id_cliente""")
b.casos("¿WHERE o HAVING?",
    ("Solo ventas de la región Caribe.", "si", "Va en `WHERE`: es una condición sobre cada fila."),
    ("Solo productos que vendieron más de 100 unidades, escrito como `WHERE SUM(cantidad) > 100`.", "no", "Es una condición sobre el grupo: `HAVING SUM(cantidad) > 100`."),
    ("Escribes `HAVING region = 'Caribe'` después de agrupar por región.", "depende", "El resultado es correcto, pero es mejor en `WHERE`, porque descarta filas antes de agrupar."))

b.sec("Conteo aproximado y estadísticas de resumen", """
Contar valores distintos en miles de millones de filas es costoso. **`approx_count_distinct`** estima el resultado con un error relativo típico de
**5 %**, configurable, y mucha menos memoria{{approx_count_distinct aggregate function|https://docs.databricks.com/aws/en/sql/language-manual/functions/approx_count_distinct}}.
Úsalo en tableros de tendencias, nunca en una factura ni en un informe legal.

| Función | Resultado |
|---|---|
| `AVG` o `mean` | Promedio |
| `median` | Valor central; resiste valores extremos |
| `percentile_approx(x, 0.9)` | Percentil 90 aproximado |
| `stddev`, `variance` | Dispersión |
| `min`, `max` | Extremos |
| `mode` | Valor más frecuente |
| `max_by(a, b)` | El valor de `a` donde `b` es máximo |
""")
b.sql("""
SELECT categoria, COUNT(*) AS lineas, ROUND(AVG(importe)) AS media, ROUND(MEDIAN(importe)) AS mediana,
       percentile_approx(importe, 0.9) AS p90, ROUND(STDDEV(importe)) AS desviacion
FROM ventas GROUP BY categoria ORDER BY media DESC""")
b.md("""
**Media mucho mayor que mediana** = pocas ventas muy grandes. Reporta las dos.

En un notebook o en el editor SQL no necesitas escribir esas funciones para una primera mirada: en la tabla de resultados pulsa
**+** → **Data Profile** y verás conteos, nulos, extremos e histogramas de cada columna. En notebooks, `dbutils.data.summarize(df)` hace lo mismo.
""")
b.casos("¿approx_count_distinct?",
    ("Un tablero muestra visitantes únicos por día sobre 5000 millones de eventos.", "si", "Un error pequeño no cambia la tendencia y la consulta es mucho más rápida."),
    ("Facturas a un proveedor por cada usuario activo.", "no", "Para cobrar necesitas el valor exacto: `COUNT(DISTINCT ...)`."),
    ("La tabla tiene 2000 filas.", "depende", "Funciona, pero no ganas nada. Usa el conteo exacto."))

b.sec("Totales, agregación condicional y PIVOT", """
* **`ROLLUP(a, b)`** agrega subtotales por `a` y un total general.
* **`CUBE(a, b)`** agrega todas las combinaciones.
* **`FILTER (WHERE ...)`** limita una agregación concreta. Es una alternativa a `SUM(CASE WHEN ...)`.
* **`PIVOT`** convierte valores de filas en columnas{{PIVOT clause|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-pivot}}.
""")
b.sql("""
SELECT COALESCE(region, 'TOTAL') AS region, SUM(importe) AS importe,
       SUM(importe) FILTER (WHERE categoria = 'Café') AS solo_cafe
FROM ventas
GROUP BY ROLLUP(region)
ORDER BY importe DESC""")
b.sql("""
SELECT * FROM (SELECT region, YEAR(fecha) AS anio, importe FROM ventas)
PIVOT (SUM(importe) FOR anio IN (2025, 2026))
ORDER BY region""")
b.md("""
Ordenar con cuidado: `ORDER BY a DESC NULLS LAST`. Por defecto, los nulos van primero en orden ascendente y al final en descendente.
""")

b.consejos(
    ["Define primero el nivel de detalle: ¿una fila por línea, por pedido o por cliente?", "Filtra en `WHERE` todo lo que no dependa de una agregación.",
     "Usa rangos `>=` y `<` para columnas con hora.", "Compara el total de tu consulta con una cifra conocida."],
    ["Promediar líneas cuando preguntan por pedidos.", "Promediar promedios: calcula suma total entre conteo total.",
     "Suponer que el resultado sale ordenado sin `ORDER BY`.", "Olvidar que `COUNT(columna)` no cuenta nulos."],
    ["Si ves una columna sin agregar y sin `GROUP BY`, el error es ese.", "*Faster distinct count, small error acceptable* = `approx_count_distinct`.",
     "`UNION`, `LIMIT` y `ORDER BY` no resuelven errores de agregación.", "*Filter groups* = `HAVING`; *filter rows* = `WHERE`."])

b.resuelto("🟢", "Las tiendas de 2026", "Importe y número de pedidos por tienda en 2026, de mayor a menor importe.",
    "El filtro de fechas va en `WHERE`. Los pedidos se cuentan con `DISTINCT` porque hay varias líneas por pedido.",
    "SELECT tienda, SUM(importe) AS importe, COUNT(DISTINCT id_pedido) AS pedidos\nFROM ventas WHERE fecha >= '2026-01-01'\nGROUP BY tienda ORDER BY importe DESC")
b.resuelto("🟡", "Margen por categoría", "Calcula el margen porcentual por categoría: (importe − costo) / importe.",
    "Primero suma y después divide. Promediar el margen de cada línea daría el mismo peso a una venta pequeña y a una grande.",
    "SELECT categoria, ROUND(100 * (SUM(importe) - SUM(costo)) / SUM(importe), 1) AS margen_pct\nFROM ventas GROUP BY categoria ORDER BY margen_pct DESC")
b.resuelto("🔴", "El producto estrella de cada región", "Muestra por región el producto con mayor importe, en una sola consulta con agregación.",
    "La subconsulta suma por región y producto; `max_by(producto, importe)` devuelve el producto donde el importe es máximo.",
    """
SELECT region, max_by(producto, importe) AS producto, MAX(importe) AS importe
FROM (SELECT region, producto, SUM(importe) AS importe FROM ventas GROUP BY region, producto)
GROUP BY region ORDER BY importe DESC""")
b.resuelto("🟣", "Tasa de cancelación por medio de pago y trimestre", """Calcula el porcentaje de pedidos cancelados por medio de pago y trimestre de
2025, con una columna por trimestre.""",
    "`COUNT_IF` cuenta los cancelados. Con `PIVOT`, cada trimestre pasa a ser una columna. La subconsulta entrega solo las columnas necesarias, porque `PIVOT` agrupa por todas las que no usa.",
    """
SELECT * FROM (
  SELECT medio_pago, QUARTER(fecha_pedido) AS trimestre, IF(estado = 'cancelado', 100.0, 0.0) AS cancelado
  FROM pedidos WHERE YEAR(fecha_pedido) = 2025)
PIVOT (ROUND(AVG(cancelado), 1) FOR trimestre IN (1 AS t1, 2 AS t2, 3 AS t3, 4 AS t4))
ORDER BY medio_pago""")

b.ejercicio("m1", "Ventas por segmento", "Importe total y unidades vendidas por `segmento`, solo de ventas con cliente identificado. Columnas: `segmento`, `importe`, `unidades`.",
["Filtra `id_cliente IS NOT NULL`."], "CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT segmento, SUM(importe) AS importe, SUM(cantidad) AS unidades\nFROM ventas WHERE id_cliente IS NOT NULL GROUP BY segmento")
b.ejercicio("m2", "Productos frecuentes", "Productos con más de 130 líneas de venta. Columnas: `producto`, `lineas`.", ["Cuenta filas por producto.", "Filtra el grupo con `HAVING`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT producto, COUNT(*) AS lineas FROM ventas GROUP BY producto HAVING COUNT(*) > 130")
b.ejercicio("m3", "Los pedidos de marzo", "Cuenta los pedidos de marzo de 2026 por `estado`. Recuerda que `fecha_pedido` tiene hora. Columnas: `estado`, `pedidos`.",
["Usa `>= '2026-03-01'` y `< '2026-04-01'`."], "CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT estado, COUNT(*) AS pedidos FROM pedidos\nWHERE fecha_pedido >= '2026-03-01' AND fecha_pedido < '2026-04-01' GROUP BY estado")
b.ejercicio("d1", "Valor promedio del pedido", "Valor promedio por pedido en cada región (no por línea), redondeado a pesos. Columnas: `region`, `promedio_pedido`.",
["`SUM(importe) / COUNT(DISTINCT id_pedido)`."], "CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT region, ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS promedio_pedido FROM ventas GROUP BY region")
b.ejercicio("d2", "Participación de cada categoría", "Porcentaje del importe total que aporta cada categoría, con un decimal. Columnas: `categoria`, `pct`.",
["Divide por el total con una subconsulta escalar o con `SUM(SUM(importe)) OVER ()`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT categoria, ROUND(100 * SUM(importe) / (SELECT SUM(importe) FROM ventas), 1) AS pct\nFROM ventas GROUP BY categoria")
b.ejercicio("s1", "Mes a mes en columnas", """Unidades vendidas por categoría en el primer trimestre de 2026, con una columna por mes. Columnas: `categoria`,
`enero`, `febrero`, `marzo`.""", ["Puedes usar `PIVOT` o `SUM(cantidad) FILTER (WHERE MONTH(fecha) = 1)`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT * FROM (SELECT categoria, MONTH(fecha) AS mes, cantidad FROM ventas\n               WHERE fecha >= '2026-01-01' AND fecha < '2026-04-01')\nPIVOT (SUM(cantidad) FOR mes IN (1 AS enero, 2 AS febrero, 3 AS marzo))")
b.ejercicio("s2", "Subtotales sin ambigüedad", """Importe por región y categoría con subtotal por región y total general. Donde no aplique, escribe
`TODAS` en la categoría y `TOTAL` en la región. Columnas: `region`, `categoria`, `importe`.""",
["`GROUP BY ROLLUP(region, categoria)`.", "`COALESCE` reemplaza los nulos que genera el subtotal."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT COALESCE(region, 'TOTAL') AS region, COALESCE(categoria, 'TODAS') AS categoria, SUM(importe) AS importe\nFROM ventas GROUP BY ROLLUP(region, categoria)")

q = b.q
q("Orden", "¿Qué cláusula se resuelve antes de agrupar?", ("WHERE", "Filtra filas antes de GROUP BY."), ("HAVING", "Filtra grupos ya formados."), ("ORDER BY", "Ordena al final."), ("LIMIT", "Es lo último."))
q("Orden", "¿Cuál es el orden correcto al escribir la consulta?", ("SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY", "Es el orden de la sintaxis."), ("SELECT, WHERE, FROM, HAVING, GROUP BY, ORDER BY", "FROM va antes de WHERE."), ("FROM, SELECT, WHERE, ORDER BY, GROUP BY, HAVING", "ORDER BY va al final."), ("SELECT, FROM, GROUP BY, WHERE, HAVING, ORDER BY", "WHERE va antes de GROUP BY."))
q("Agregación", "Esta consulta falla. ¿Por qué?", ("tienda no está en GROUP BY ni agregada", "Es el error MISSING_AGGREGATION."), ("SUM no admite columnas numéricas", "Sí las admite."), ("Falta ORDER BY importe", "Es opcional."), ("GROUP BY exige HAVING", "HAVING es opcional."),
  codigo="SELECT region, tienda, SUM(importe) AS importe\nFROM ventas\nGROUP BY region;")
q("Agregación", "Una tabla tiene 100 filas y la columna email tiene 20 nulos. ¿Qué devuelve COUNT(email)?", ("80", "COUNT(columna) ignora los nulos."), ("100", "Ese es COUNT(*)."), ("20", "Es la cantidad de nulos."), ("NULL", "COUNT nunca devuelve nulo."))
q("Agregación", "¿Cómo trata AVG los valores nulos?", ("Los ignora en la suma y en el conteo", "Divide por las filas con valor."), ("Los cuenta como cero", "Eso exige COALESCE."), ("Devuelve NULL si hay alguno", "Solo si todos son nulos."), ("Produce un error de tipo", "No falla."))
q("Agregación", "La tabla ventas tiene una fila por línea de pedido. ¿Cómo calculas el valor promedio por pedido?", ("SUM(importe) / COUNT(DISTINCT id_pedido)", "Divide entre pedidos, no entre líneas."), ("AVG(importe)", "Promedia líneas."), ("SUM(importe) / COUNT(*)", "También divide entre líneas."), ("MEDIAN(importe)", "Es la mediana de las líneas."))
q("HAVING", "Quieres solo las regiones con más de 50 pedidos. ¿Dónde va la condición?", ("En HAVING", "Es una condición sobre el conteo del grupo."), ("En WHERE", "No admite agregaciones."), ("En LIMIT", "Recorta filas."), ("En ORDER BY", "Solo ordena."))
q("HAVING", "¿Qué devuelve esta consulta?", ("Categorías con más de 1000 en ventas de 2026", "Primero filtra 2026 y luego los grupos."), ("Ventas de 2026 mayores de 1000", "HAVING actúa sobre la suma, no sobre cada venta."), ("Todas las categorías de 2026", "HAVING descarta algunas."), ("Un error, por usar WHERE y HAVING", "Se pueden combinar."),
  codigo="SELECT categoria, SUM(importe)\nFROM ventas\nWHERE fecha >= '2026-01-01'\nGROUP BY categoria\nHAVING SUM(importe) > 1000;")
q("Filtros", "¿Qué filtro toma todo enero de 2026 en una columna TIMESTAMP?", ("f >= '2026-01-01' AND f < '2026-02-01'", "Incluye todas las horas del 31."), ("f BETWEEN '2026-01-01' AND '2026-01-31'", "Pierde el 31 después de las 00:00."), ("MONTH(f) = 1", "Mezcla todos los años."), ("f = '2026-01'", "Compara con un solo instante."))
q("Filtros", "¿Qué devuelve `WHERE region <> 'Centro'` para las filas con region nula?", ("No las devuelve", "La comparación con NULL no es verdadera."), ("Las devuelve", "Haría falta OR region IS NULL."), ("Produce un error", "No falla."), ("Las convierte en 'Centro'", "No modifica datos."))
q("Filtros", "¿Qué operador busca texto sin distinguir mayúsculas?", ("ILIKE", "Es LIKE sin distinguir mayúsculas."), ("LIKE", "Distingue mayúsculas."), ("IN", "Compara con una lista exacta."), ("BETWEEN", "Compara rangos."))
q("Filtros", "¿Qué filas pasan este filtro? `a = 1 OR b = 2 AND c = 3`", ("a = 1, o bien b = 2 y c = 3 a la vez", "AND se evalúa antes que OR."), ("c = 3, y además a = 1 o b = 2", "Eso requiere paréntesis."), ("Solo las que cumplen las tres", "Sería AND en todo."), ("Las que cumplen cualquiera de las tres", "Sería OR en todo."))
q("Conteo aproximado", "Un tablero muestra usuarios únicos sobre miles de millones de filas y tolera un error pequeño. ¿Qué función usas?", ("approx_count_distinct(id_usuario)", "Es más rápida y usa menos memoria."), ("COUNT(DISTINCT id_usuario)", "Es exacta, pero más costosa."), ("COUNT(id_usuario)", "Cuenta filas, no usuarios."), ("SUM(id_usuario)", "Suma identificadores."))
q("Conteo aproximado", "¿En qué caso NO conviene approx_count_distinct?", ("En la facturación por usuario activo", "Se necesita el valor exacto."), ("En una tendencia de visitantes únicos", "Tolera un error pequeño."), ("En una exploración inicial de datos", "Es útil para explorar."), ("En una tabla de miles de millones de filas", "Es donde más ayuda."))
q("Estadísticas", "La media de las compras es 500 y la mediana es 80. ¿Qué indica?", ("Hay unas pocas compras muy grandes", "Los extremos elevan la media."), ("La mitad de las compras supera 500", "La mitad supera 80."), ("Hay un error en los datos", "Es una distribución asimétrica común."), ("Todas las compras son iguales", "Media y mediana coincidirían."))
q("Estadísticas", "¿Qué función devuelve el percentil 90 aproximado?", ("percentile_approx(x, 0.9)", "Recibe la columna y el percentil."), ("approx_count_distinct(x, 0.9)", "Cuenta distintos."), ("max_by(x, 0.9)", "Devuelve el valor asociado a un máximo."), ("stddev(x) * 0.9", "Mide dispersión."))
q("Estadísticas", "¿Cómo ves conteos, nulos e histogramas de cada columna sin escribir SQL?", ("Con Data Profile en la tabla de resultados", "Genera un perfil de los datos."), ("Con la pestaña Permissions", "Muestra privilegios."), ("Con DESCRIBE HISTORY", "Muestra versiones."), ("Con el linaje de la tabla", "Muestra dependencias."))
q("Estadísticas", "¿Qué devuelve max_by(producto, importe)?", ("El producto con el importe más alto", "Devuelve el primer argumento donde el segundo es máximo."), ("El importe más alto de cada producto", "Eso es MAX con GROUP BY."), ("El último producto en orden alfabético", "Eso es MAX(producto)."), ("La suma de importes del producto", "Eso es SUM."))
q("Orden", "Una consulta sin ORDER BY devolvió hoy las filas ordenadas por fecha. ¿Qué puedes asumir?", ("Nada: el orden no está garantizado", "Puede cambiar en la siguiente ejecución."), ("Siempre saldrá igual en tablas Delta", "Delta no lo garantiza."), ("Saldrá ordenada mientras no haya datos nuevos", "Tampoco está garantizado."), ("El warehouse ordena por la primera columna", "No existe esa regla."))
q("Orden", "¿Cómo ordenas de mayor a menor dejando los nulos al final de forma explícita?", ("ORDER BY x DESC NULLS LAST", "Indica la posición de los nulos."), ("ORDER BY x DESC WITHOUT NULLS", "No es sintaxis válida."), ("ORDER BY COUNT(x)", "Es una agregación."), ("SORT x NULLS END", "No es sintaxis válida."))
q("GROUP BY", "¿Qué hace GROUP BY ALL?", ("Agrupa por las columnas del SELECT no agregadas", "Las deduce de la lista del SELECT."), ("Agrupa por todas las columnas de la tabla", "Solo por las del SELECT."), ("Devuelve una sola fila con el total", "Eso ocurre sin GROUP BY."), ("Elimina los grupos con nulos", "No descarta grupos."))
q("Totales", "¿Qué agrega ROLLUP(region, tienda)?", ("Subtotales por región y un total general", "Es jerárquico, de izquierda a derecha."), ("Todas las combinaciones de región y tienda", "Eso es CUBE."), ("Solo el total general", "También hay subtotales."), ("Una columna por cada tienda", "Eso es PIVOT."))
q("Totales", "¿Qué cláusula convierte los meses de filas en columnas?", ("PIVOT", "Rota valores a columnas."), ("UNPIVOT", "Hace lo contrario."), ("ROLLUP", "Agrega subtotales."), ("UNION", "Apila resultados."))
q("Totales", "¿Qué calcula esta expresión? `SUM(importe) FILTER (WHERE canal = 'web')`", ("La suma solo de las filas del canal web", "FILTER limita esa agregación."), ("La suma total, y oculta los demás canales", "No afecta otras columnas ni filas."), ("El conteo de filas del canal web", "SUM no cuenta."), ("Un error: falta HAVING", "Es sintaxis válida."))
q("Agregación", "Para el margen de una categoría, ¿qué fórmula pondera bien las ventas?", ("(SUM(importe) - SUM(costo)) / SUM(importe)", "Suma primero y divide después."), ("AVG((importe - costo) / importe)", "Da el mismo peso a cada línea."), ("SUM((importe - costo) / importe)", "Suma porcentajes."), ("MAX(importe - costo) / MIN(importe)", "Mezcla extremos."))
b.glosario(("Agrupar", "Group by", "Reunir filas con el mismo valor"), ("Nivel de detalle", "Grain / granularity", "Lo que representa una fila"),
    ("Conteo aproximado", "Approximate count", "Estimación rápida de valores distintos"), ("Mediana", "Median", "Valor central"), ("Percentil", "Percentile", "Valor bajo el cual queda un porcentaje de los datos"),
    ("Tabla cruzada", "Pivot table / crosstab", "Valores de una columna convertidos en columnas"), ("Estadísticas de resumen", "Summary statistics", "Conteo, media, dispersión y extremos"))
b.resumen("WHERE filtra filas; HAVING filtra grupos.", "Toda columna del SELECT va en GROUP BY o dentro de una agregación.", "COUNT(*) cuenta filas; COUNT(col) ignora nulos.",
    "approx_count_distinct cambia un poco de precisión por velocidad.", "Sin ORDER BY no hay orden garantizado; con horas usa >= y <.")
