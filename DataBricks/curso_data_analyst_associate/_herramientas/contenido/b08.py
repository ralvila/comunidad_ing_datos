from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(8, "cte_ventanas", "Consultas avanzadas: CTE, subconsultas, ventanas y corrección de errores",
    "CTE, subconsultas, funciones de ventana, CASE, expresiones y método para depurar consultas",
    "escribir consultas largas que se entienden y corregir las que no dan el resultado esperado.",
    ["Dividir una consulta en pasos con **CTE**.", "Elegir entre subconsulta escalar, `IN`, `EXISTS` y CTE.",
     "Usar **funciones de ventana**: posición, acumulados, variación y participación.", "Aplicar un **método para depurar** una consulta que falla o que da un resultado incorrecto."],
    ["CTE y subconsultas.", "Ventanas: posición.", "Ventanas: acumulados y variación.", "CASE y clasificación.", "Depurar consultas."],
    {4: "consultas de análisis en el editor SQL", 5: "corregir una consulta para obtener el resultado deseado"})

b.sec("CTE y subconsultas", """
Una **CTE** (*common table expression*) es un resultado con nombre que existe solo durante la consulta. Se escribe con `WITH` y se lee de arriba abajo{{Common table expression (CTE)|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-cte}}.

| Opción | Úsala cuando |
|---|---|
| **CTE** | La lógica tiene varios pasos o reutilizas un resultado en la misma consulta |
| **Subconsulta escalar** | Necesitas un solo valor: `importe > (SELECT AVG(importe) FROM ventas)` |
| **`IN` o `EXISTS`** | Filtras por pertenencia a otro conjunto |
| **Vista** | Varias consultas o personas reutilizan la lógica (Bloque 10) |
| **Tabla temporal o vista temporal** | Reutilizas el resultado en varias consultas de la sesión |
""")
b.sql("""
WITH pedidos_valor AS (          -- paso 1: una fila por pedido
  SELECT id_pedido, region, SUM(importe) AS importe FROM ventas GROUP BY id_pedido, region),
promedio AS (                    -- paso 2: promedio por región
  SELECT region, AVG(importe) AS media FROM pedidos_valor GROUP BY region)
SELECT p.region, ROUND(m.media) AS media, COUNT(*) AS pedidos_sobre_la_media
FROM pedidos_valor p JOIN promedio m ON p.region = m.region
WHERE p.importe > m.media
GROUP BY ALL ORDER BY media DESC""")
b.md("""
> Una CTE **no guarda** el resultado. Es una forma de organizar el código. Si la usas dos veces, el motor puede calcularla dos veces.

Una subconsulta escalar debe devolver **una fila y una columna**. Si devuelve más filas, la consulta falla:
""")
b.sql("""
SELECT producto, precio, ROUND(precio / (SELECT AVG(precio) FROM productos), 2) AS veces_la_media
FROM productos
WHERE precio > (SELECT AVG(precio) FROM productos)
ORDER BY precio DESC LIMIT 5""")
b.casos("¿una CTE?",
    ("Una consulta tiene tres subconsultas anidadas que nadie entiende.", "si", "Con CTE cada paso tiene nombre y se prueba por separado."),
    ("Diez tableros usan la misma lógica de ingresos.", "no", "Una CTE vive en una sola consulta. Crea una vista o una metric view."),
    ("Usas una CTE para que la segunda ejecución sea más rápida.", "no", "No guarda resultados. Para eso hay caché y vistas materializadas."))

b.sec("Funciones de ventana: posición", """
Una **función de ventana** calcula sobre un grupo de filas relacionadas **sin reducir** el número de filas{{Window functions|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-window-functions}}.

`función() OVER (PARTITION BY grupo ORDER BY orden)`

| Función | Con valores 100, 90, 90, 80 devuelve |
|---|---|
| `ROW_NUMBER()` | 1, 2, 3, 4 |
| `RANK()` | 1, 2, 2, 4 (deja un hueco) |
| `DENSE_RANK()` | 1, 2, 2, 3 (sin hueco) |
| `NTILE(4)` | Reparte las filas en 4 grupos |
""")
b.sql("""
SELECT v, ROW_NUMBER() OVER (ORDER BY v DESC) AS fila, RANK() OVER (ORDER BY v DESC) AS posicion,
       DENSE_RANK() OVER (ORDER BY v DESC) AS densa
FROM VALUES (100), (90), (90), (80) AS t(v)""")
b.md("**Los N mejores de cada grupo** es la aplicación más pedida: agrega, numera y filtra. `WHERE` no admite ventanas; por eso va en otra CTE (o usa `QUALIFY`).")
b.sql("""
WITH t AS (SELECT region, producto, SUM(importe) AS importe FROM ventas GROUP BY ALL),
r AS (SELECT *, RANK() OVER (PARTITION BY region ORDER BY importe DESC) AS posicion FROM t)
SELECT region, posicion, producto, importe FROM r WHERE posicion <= 2 ORDER BY region, posicion""")

b.sec("Ventanas: acumulados, variación y participación", """
| Pregunta | Expresión |
|---|---|
| ¿Cuánto llevamos en el año? | `SUM(x) OVER (PARTITION BY anio ORDER BY mes)` |
| ¿Cuánto cambió frente al mes anterior? | `x - LAG(x) OVER (ORDER BY mes)` |
| ¿Cuál es el promedio móvil de 3 meses? | `AVG(x) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` |
| ¿Qué porcentaje del total representa? | `x / SUM(x) OVER ()` |
| ¿Cuál fue el primer valor? | `FIRST_VALUE(x) OVER (PARTITION BY c ORDER BY fecha)` |
""")
b.sql("""
WITH m AS (SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas
           WHERE fecha >= '2026-01-01' GROUP BY ALL)
SELECT mes, importe,
       SUM(importe) OVER (ORDER BY mes) AS acumulado,
       ROUND(100 * (importe / LAG(importe) OVER (ORDER BY mes) - 1), 1) AS variacion_pct,
       ROUND(AVG(importe) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS movil_3
FROM m ORDER BY mes""")
b.md("""
**Detalle del marco:** con `ORDER BY` y sin marco, la ventana va desde el inicio hasta la fila actual **y sus empates** (`RANGE`). Si hay valores repetidos en
el orden, el acumulado salta. Usa `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` o agrega una columna que desempate.
""")
b.casos("¿función de ventana o GROUP BY?",
    ("Necesitas el total por región, una fila por región.", "no", "Basta `GROUP BY`: reduce las filas."),
    ("Necesitas cada pedido junto con el total de su región.", "si", "`SUM(importe) OVER (PARTITION BY region)` conserva todas las filas."),
    ("Necesitas la variación frente al mes anterior y falta un mes en los datos.", "depende", "`LAG` toma la fila anterior, no el mes anterior. Completa el calendario antes de usarlo."))

b.sec("CASE: clasificar y contar con condiciones", """
`CASE` devuelve el resultado de la **primera** condición verdadera. Si ninguna se cumple y no hay `ELSE`, devuelve `NULL`.
""")
b.sql("""
WITH c AS (SELECT id_cliente, SUM(importe) AS importe FROM ventas WHERE id_cliente IS NOT NULL GROUP BY id_cliente)
SELECT CASE WHEN importe >= 10000000 THEN 'A. alto' WHEN importe >= 4000000 THEN 'B. medio' ELSE 'C. bajo' END AS grupo,
       COUNT(*) AS clientes, SUM(importe) AS importe
FROM c GROUP BY ALL ORDER BY grupo""")

b.sec("Depurar: cuando la consulta falla o miente", """
El examen muestra una consulta y pregunta qué cambiar para obtener el resultado deseado. Hay dos situaciones.

### 1. La consulta falla

| Mensaje | Causa habitual | Arreglo |
|---|---|---|
| `MISSING_AGGREGATION` | Columna sin agregar | Agrégala a `GROUP BY` |
| `UNRESOLVED_COLUMN` | Nombre mal escrito o alias usado en `WHERE` | Corrige el nombre o repite la expresión |
| `TABLE_OR_VIEW_NOT_FOUND` | Esquema equivocado o falta de permiso | Usa el nombre completo |
| `AMBIGUOUS_REFERENCE` | La columna está en las dos tablas del join | Antepón el alias |
| `CAST_INVALID_INPUT` | Texto que no es número o fecha | `TRY_CAST` |
| `DIVIDE_BY_ZERO` | Divisor cero | `try_divide` o `NULLIF(x, 0)` |

### 2. La consulta funciona, pero el resultado es incorrecto

1. **¿Qué representa una fila?** Compruébalo con `COUNT(*)` y `COUNT(DISTINCT llave)`.
2. **¿Faltan filas?** Busca un `INNER JOIN` o un filtro sobre nulos.
3. **¿Sobran filas?** Busca una llave repetida en un join.
4. **Prueba cada CTE** por separado con `SELECT * FROM paso LIMIT 20`.
5. **Compara** con una cifra conocida de un solo día o cliente.

**Genie Code** ayuda con `/fix` en el primer caso. En el segundo, la consulta es válida: tú tienes que explicar qué esperabas.
""")
b.fig(flujo, "Método de depuración.", ["Lee el mensaje", "Aísla el paso", "Cuenta filas", "Corrige", "Compara"], detalle=["código del error", "una CTE a la vez", "antes y después", "un cambio cada vez", "con una cifra conocida"])
b.md("**Ejemplo.** Alguien reporta que el importe por segmento no cuadra con el total. La consulta usa `INNER JOIN` con `clientes`:")
b.sql("""
SELECT 'con INNER JOIN' AS version, SUM(v.importe) AS importe
FROM ventas v JOIN clientes c ON v.id_cliente = c.id_cliente
UNION ALL SELECT 'total real', SUM(importe) FROM ventas
UNION ALL SELECT 'ventas sin cliente', SUM(importe) FROM ventas WHERE id_cliente IS NULL""")
b.md("La diferencia es exactamente la venta sin cliente. Con `LEFT JOIN` y `COALESCE(c.segmento, 'Sin cliente')` el total cuadra.")
b.casos("¿qué corrige la consulta?",
    ("Falla con `AMBIGUOUS_REFERENCE` en `id_cliente` y propones usar `v.id_cliente`.", "si", "El alias indica de qué tabla viene la columna."),
    ("El total sale duplicado y propones agregar `DISTINCT`.", "no", "Busca la llave repetida. `DISTINCT` puede borrar ventas reales."),
    ("Falla con `DIVIDE_BY_ZERO` y propones `try_divide`.", "depende", "Evita el error. Decide también qué debe mostrar el informe cuando el divisor es cero."))

b.consejos(["Una CTE por paso, con nombres que describan su contenido.", "Agrega una columna de desempate al `ORDER BY` de las ventanas.", "Cambia una sola cosa cada vez al depurar.", "Guarda una consulta de control con el total esperado."],
    ["Filtrar una ventana en `WHERE`.", "Usar `RANK` cuando quieres exactamente una fila por grupo.", "Usar `LAG` con periodos faltantes.", "Creer que una CTE guarda resultados."],
    ["*Top N per group* = `ROW_NUMBER` o `RANK` + filtro.", "*Running total* = `SUM() OVER (ORDER BY ...)`.", "*Compare with previous row* = `LAG`; con la siguiente, `LEAD`.", "Con empates: `ROW_NUMBER` no repite, `RANK` deja huecos, `DENSE_RANK` no."])

b.resuelto("🟢", "Primera compra", "Fecha de la primera compra de cada cliente. Muestra 5.", "No hace falta una ventana: `MIN` con `GROUP BY` da una fila por cliente.",
    "SELECT id_cliente, MIN(fecha) AS primera FROM ventas WHERE id_cliente IS NOT NULL\nGROUP BY id_cliente ORDER BY primera, id_cliente LIMIT 5")
b.resuelto("🟡", "Participación por región", "Porcentaje del importe de cada tienda sobre el total.", "`SUM(SUM(importe)) OVER ()` suma los totales ya agrupados.",
    "SELECT tienda, SUM(importe) AS importe, ROUND(100 * SUM(importe) / SUM(SUM(importe)) OVER (), 1) AS pct\nFROM ventas GROUP BY tienda ORDER BY importe DESC")
b.resuelto("🔴", "Días entre compras", "Promedio de días entre un pedido y el siguiente, para clientes con al menos 25 pedidos.",
    "`LAG` trae la fecha anterior del mismo cliente. La primera compra tiene `NULL` y `AVG` la ignora.",
    """
WITH p AS (SELECT DISTINCT id_cliente, id_pedido, fecha FROM ventas WHERE id_cliente IS NOT NULL),
d AS (SELECT *, datediff(fecha, LAG(fecha) OVER (PARTITION BY id_cliente ORDER BY fecha, id_pedido)) AS dias FROM p)
SELECT id_cliente, COUNT(*) AS pedidos, ROUND(AVG(dias), 1) AS dias_promedio
FROM d GROUP BY id_cliente HAVING COUNT(*) >= 25 ORDER BY dias_promedio, id_cliente""")
b.resuelto("🟣", "Regla 80/20", "¿Cuántos productos concentran el 80 % del importe?", "Se ordena de mayor a menor, se acumula y se cuentan los productos cuyo acumulado anterior todavía no llegaba al 80 %.",
    """
WITH p AS (SELECT producto, SUM(importe) AS importe FROM ventas GROUP BY producto),
a AS (SELECT *, SUM(importe) OVER (ORDER BY importe DESC, producto ROWS UNBOUNDED PRECEDING) AS acum,
             SUM(importe) OVER () AS total FROM p)
SELECT COUNT(*) AS productos, (SELECT COUNT(*) FROM p) AS vendidos FROM a WHERE acum - importe < 0.8 * total""")

b.ejercicio("m1", "Sobre el promedio", "Productos con `precio` mayor que el promedio de **su categoría**. Columnas: `producto`, `categoria`, `precio`.", ["Calcula el promedio por categoría en una CTE o con `AVG(precio) OVER (PARTITION BY categoria)`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nWITH p AS (SELECT *, AVG(precio) OVER (PARTITION BY categoria) AS media FROM productos)\nSELECT producto, categoria, precio FROM p WHERE precio > media")
b.ejercicio("m2", "El mejor mes de cada tienda", "Para cada tienda, el mes (primer día, tipo fecha) con mayor importe y ese importe. Columnas: `tienda`, `mes`, `importe`.", ["Agrega por tienda y mes; numera por tienda.", "`CAST(date_trunc('MONTH', fecha) AS DATE)`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nWITH m AS (SELECT tienda, CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas GROUP BY ALL),\nr AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY tienda ORDER BY importe DESC, mes) AS n FROM m)\nSELECT tienda, mes, importe FROM r WHERE n = 1")
b.ejercicio("m3", "Repara la consulta", """La consulta debería listar los 3 pedidos más grandes de cada región, pero falla. Corrígela.

```sql
SELECT region, id_pedido, SUM(importe) AS importe
FROM ventas
WHERE ROW_NUMBER() OVER (PARTITION BY region ORDER BY importe DESC) <= 3
GROUP BY region
```

Columnas: `region`, `id_pedido`, `importe`. Desempata por `id_pedido`.""", ["Primero agrega por pedido en una CTE.", "Después numera y filtra en otra consulta."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nWITH p AS (SELECT region, id_pedido, SUM(importe) AS importe FROM ventas GROUP BY region, id_pedido),\nr AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY region ORDER BY importe DESC, id_pedido) AS n FROM p)\nSELECT region, id_pedido, importe FROM r WHERE n <= 3")
b.ejercicio("d1", "Variación trimestral", "Importe por trimestre (primer día, tipo fecha) y variación porcentual frente al trimestre anterior, con un decimal. Columnas: `trimestre`, `importe`, `variacion_pct`.", ["`LAG(importe) OVER (ORDER BY trimestre)`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nWITH t AS (SELECT CAST(date_trunc('QUARTER', fecha) AS DATE) AS trimestre, SUM(importe) AS importe FROM ventas GROUP BY ALL)\nSELECT trimestre, importe, ROUND(100 * (importe / LAG(importe) OVER (ORDER BY trimestre) - 1), 1) AS variacion_pct FROM t")
b.ejercicio("d2", "Clientes nuevos por mes", "Clientes cuya **primera** compra ocurrió en cada mes de 2025. Columnas: `mes` (primer día, tipo fecha), `nuevos`.", ["Primero `MIN(fecha)` por cliente con toda la historia.", "Filtra 2025 después de calcular la primera compra."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nWITH p AS (SELECT id_cliente, MIN(fecha) AS primera FROM ventas WHERE id_cliente IS NOT NULL GROUP BY id_cliente)\nSELECT CAST(date_trunc('MONTH', primera) AS DATE) AS mes, COUNT(*) AS nuevos FROM p WHERE YEAR(primera) = 2025 GROUP BY ALL")
b.ejercicio("s1", "Rachas de caída", "Meses en los que el importe total cayó frente al mes anterior **dos veces seguidas** (cayeron ese mes y el previo). Columnas: `mes` (primer día, tipo fecha), `importe`.", ["Usa `LAG(importe, 1)` y `LAG(importe, 2)`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nWITH m AS (SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas GROUP BY ALL),\nl AS (SELECT *, LAG(importe) OVER (ORDER BY mes) AS a1, LAG(importe, 2) OVER (ORDER BY mes) AS a2 FROM m)\nSELECT mes, importe FROM l WHERE importe < a1 AND a1 < a2")
b.ejercicio("s2", "Segmentación RFM", """Para cada cliente con ventas calcula, al 2026-06-30: recencia (días desde la última compra), frecuencia (pedidos) e importe. Clasifica: `activo valioso` si la recencia es menor o igual a 60 y el importe
es mayor o igual a 6 millones; `activo` si solo cumple la recencia; `en riesgo` en los demás casos. Columnas: `grupo`, `clientes`, `importe`.""", ["Una CTE por cliente, otra con `CASE`, y agrupa al final."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
WITH c AS (SELECT id_cliente, datediff(DATE '2026-06-30', MAX(fecha)) AS recencia, COUNT(DISTINCT id_pedido) AS frecuencia,
                  SUM(importe) AS importe FROM ventas WHERE id_cliente IS NOT NULL GROUP BY id_cliente),
g AS (SELECT *, CASE WHEN recencia <= 60 AND importe >= 6000000 THEN 'activo valioso'
                     WHEN recencia <= 60 THEN 'activo' ELSE 'en riesgo' END AS grupo FROM c)
SELECT grupo, COUNT(*) AS clientes, SUM(importe) AS importe FROM g GROUP BY grupo""")

q = b.q
q("CTE", "¿Qué palabra clave inicia una CTE?", ("WITH", "WITH nombre AS (consulta)."), ("CREATE", "Crea objetos permanentes o temporales."), ("DECLARE", "Declara variables."), ("USING", "Se usa en joins y en MERGE."))
q("CTE", "¿Cuánto tiempo existe una CTE?", ("Solo durante esa consulta", "No queda guardada."), ("Hasta cerrar la sesión", "Así son las vistas temporales."), ("De forma permanente en el esquema", "Así son las vistas."), ("Durante 24 horas", "Es la duración de una caché, no de una CTE."))
q("CTE", "Varias consultas de distintos equipos repiten la misma CTE. ¿Qué propones?", ("Crear una vista en Unity Catalog", "Se reutiliza y se gobierna."), ("Copiar la CTE en cada consulta", "Es difícil de mantener."), ("Usar un warehouse más grande", "No resuelve la duplicación."), ("Agregar DISTINCT a cada CTE", "No tiene relación."))
q("Subconsultas", "¿Qué debe devolver una subconsulta escalar?", ("Una fila y una columna", "Se usa como un valor."), ("Una fila por cada grupo", "Fallaría."), ("Una columna con muchas filas", "Eso sirve para IN."), ("Cualquier cantidad de columnas", "Solo una."))
q("Subconsultas", "¿Qué obtiene `WHERE precio > (SELECT AVG(precio) FROM productos)`?", ("Productos sobre el precio promedio", "Compara cada fila con un valor."), ("El producto más caro", "Eso usa MAX."), ("El precio promedio de cada producto", "No agrupa."), ("Un error: falta GROUP BY", "Es válida."))
q("Ventanas", "¿Qué diferencia a una función de ventana de GROUP BY?", ("Conserva todas las filas", "Agrega un cálculo a cada una."), ("Reduce a una fila por grupo", "Eso hace GROUP BY."), ("Elimina los duplicados", "No los elimina."), ("Solo funciona con fechas", "Admite cualquier tipo."))
q("Ventanas", "Con valores 50, 40, 40 y 30, ¿qué devuelve RANK() en orden descendente?", ("1, 2, 2, 4", "Deja un hueco después del empate."), ("1, 2, 2, 3", "Eso es DENSE_RANK."), ("1, 2, 3, 4", "Eso es ROW_NUMBER."), ("1, 1, 2, 3", "El empate está en el segundo lugar."))
q("Ventanas", "Necesitas exactamente una fila por cliente, la más reciente, aunque haya empates. ¿Qué función usas?", ("ROW_NUMBER", "Nunca repite el número."), ("RANK", "Puede devolver dos filas en un empate."), ("DENSE_RANK", "También repite en un empate."), ("NTILE", "Reparte en grupos."))
q("Ventanas", "¿Qué función trae el valor de la fila anterior?", ("LAG", "Mira hacia atrás."), ("LEAD", "Mira hacia adelante."), ("FIRST_VALUE", "Trae el primero de la ventana."), ("RANK", "Devuelve una posición."))
q("Ventanas", "¿Qué calcula esta expresión? `SUM(importe) OVER (PARTITION BY anio ORDER BY mes)`", ("El acumulado del año, mes a mes", "Se reinicia con cada año."), ("El total del año repetido en cada fila", "Eso sería sin ORDER BY."), ("La variación frente al mes anterior", "Eso usa LAG."), ("El promedio móvil de tres meses", "Eso usa AVG con marco."))
q("Ventanas", "¿Por qué falla `WHERE ROW_NUMBER() OVER (...) = 1`?", ("WHERE se evalúa antes que las ventanas", "Filtra en una consulta exterior o con QUALIFY."), ("ROW_NUMBER exige un GROUP BY", "No lo exige."), ("ROW_NUMBER empieza en cero", "Empieza en 1."), ("Falta un alias en la función", "El alias no lo resuelve."))
q("Ventanas", "¿Qué cláusula de Databricks filtra directamente por una función de ventana?", ("QUALIFY", "Se evalúa después de las ventanas."), ("HAVING", "Filtra grupos."), ("WHERE", "Se evalúa antes."), ("LIMIT", "Recorta filas."))
q("Ventanas", "¿Cómo calculas un promedio móvil de 3 filas que incluya la actual?", ("ROWS BETWEEN 2 PRECEDING AND CURRENT ROW", "Dos anteriores más la actual."), ("ROWS BETWEEN 3 PRECEDING AND CURRENT ROW", "Son cuatro filas."), ("PARTITION BY 3", "Particiona por una constante."), ("LIMIT 3", "Recorta el resultado."))
q("Ventanas", "¿Cómo obtienes el porcentaje de cada fila sobre el total general?", ("x / SUM(x) OVER ()", "La ventana vacía abarca todas las filas."), ("x / SUM(x)", "Falta GROUP BY o la ventana."), ("x / COUNT(*) OVER ()", "Divide entre filas."), ("RANK() OVER (ORDER BY x)", "Devuelve la posición."))
q("Ventanas", "Tus datos no tienen filas para abril. ¿Qué trae LAG en mayo?", ("El valor de marzo", "LAG toma la fila anterior, no el mes anterior."), ("NULL", "Solo en la primera fila."), ("Cero", "No completa valores."), ("Un error por el mes faltante", "No falla."))
q("CASE", "¿Qué devuelve CASE si ninguna condición se cumple y no hay ELSE?", ("NULL", "Es el valor por defecto."), ("0", "Hay que escribirlo en ELSE."), ("Un error", "No falla."), ("La última condición", "No se cumple."))
q("CASE", "Con `CASE WHEN x > 10 THEN 'A' WHEN x > 100 THEN 'B' END`, ¿qué obtiene x = 500?", ("A", "Se toma la primera condición verdadera."), ("B", "La primera ya se cumplió."), ("NULL", "Hay una condición verdadera."), ("A y B", "Devuelve un solo valor."))
q("Depurar", "Una consulta falla con AMBIGUOUS_REFERENCE en la columna id. ¿Qué corriges?", ("Anteponer el alias de la tabla", "Indica de cuál de las dos viene."), ("Cambiar el tipo de id", "No es un problema de tipo."), ("Agregar GROUP BY id", "No resuelve la ambigüedad."), ("Reiniciar el warehouse", "Es un error de la consulta."))
q("Depurar", "Una consulta falla con UNRESOLVED_COLUMN y la columna es un alias usado en WHERE. ¿Qué haces?", ("Repetir la expresión o usar una CTE", "El alias aún no existe en WHERE."), ("Crear la columna en la tabla", "No es necesario."), ("Mover el alias a ORDER BY y quitar el filtro", "Cambia el resultado."), ("Usar TRY_CAST sobre el alias", "No es un error de conversión."))
q("Depurar", "La consulta debe mostrar ventas de marzo, pero devuelve todos los meses. ¿Qué falta?", ("Un filtro de fecha en WHERE", "Nada limita el periodo."), ("Un ORDER BY fecha", "Solo ordena."), ("Un LIMIT 31", "Recorta filas al azar."), ("Un DISTINCT mes", "No filtra marzo."),
  codigo="SELECT tienda, SUM(importe) AS importe\nFROM ventas\nGROUP BY tienda;")
q("Depurar", "El total por segmento es menor que el total de ventas. La consulta usa INNER JOIN con clientes. ¿Qué cambias?", ("Usar LEFT JOIN desde ventas", "Conserva las ventas sin cliente."), ("Usar CROSS JOIN", "Multiplica filas."), ("Agregar HAVING", "Descarta más."), ("Quitar el GROUP BY", "No recupera las filas."))
q("Depurar", "¿Cuál es el primer paso ante un total que parece duplicado?", ("Verificar si un join repite la llave", "Es la causa más frecuente."), ("Dividir el resultado entre dos", "No corrige la causa."), ("Ejecutar VACUUM", "Borra archivos antiguos."), ("Cambiar SUM por MAX", "Cambia la pregunta."))
q("Depurar", "Una consulta con cinco CTE da un resultado inesperado. ¿Cómo la revisas?", ("Consultando cada CTE por separado", "Encuentras el paso que falla."), ("Reescribiéndola desde cero", "Pierdes tiempo."), ("Aumentando el tamaño del warehouse", "No cambia el resultado."), ("Agregando LIMIT a la última CTE", "Oculta el problema."))
q("Depurar", "Aparece DIVIDE_BY_ZERO al calcular una tasa. ¿Qué expresión lo evita?", ("a / NULLIF(b, 0)", "Divide entre NULL y devuelve NULL."), ("COALESCE(a / b, 0)", "La división falla antes."), ("CAST(a / b AS INT)", "La división falla antes."), ("ROUND(a / b, 2)", "La división falla antes."))
q("Depurar", "La consulta funciona, pero el resultado no es el esperado. ¿Por qué /fix puede no ayudar?", ("No hay un error que corregir", "Debes describir el resultado que esperabas."), ("Solo funciona con Python", "También funciona con SQL."), ("Requiere ser administrador", "No lo requiere."), ("Solo revisa el formato", "Propone correcciones de errores."))
b.glosario(("Expresión de tabla común", "Common table expression (CTE)", "Resultado con nombre dentro de una consulta"), ("Función de ventana", "Window function", "Cálculo sobre filas relacionadas sin agruparlas"),
    ("Acumulado", "Running total", "Suma desde el inicio hasta la fila actual"), ("Promedio móvil", "Moving average", "Promedio de las últimas N filas"), ("Subconsulta escalar", "Scalar subquery", "Subconsulta que devuelve un valor"), ("Depurar", "Debug", "Encontrar y corregir errores"))
b.resumen("Las CTE ordenan la consulta; no guardan resultados.", "Una ventana calcula sin reducir filas y no se filtra en WHERE.", "ROW_NUMBER no repite, RANK deja huecos, DENSE_RANK no.",
    "LAG mira la fila anterior, no el periodo anterior.", "Si el total no cuadra, revisa el nivel de detalle y los joins.")
