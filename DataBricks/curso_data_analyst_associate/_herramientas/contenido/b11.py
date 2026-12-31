from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(11, "analizar_consultas", "Analizar consultas: Photon, Query Profile, historial y caché",
    "Cómo se ejecuta una consulta, cómo encontrar lo que la hace lenta y cómo aprovechar la caché",
    "explicar por qué una consulta es lenta con evidencia, no con suposiciones.",
    ["Explicar qué es **Photon** y qué operaciones acelera.", "Encontrar una consulta en **Query History** y leer sus métricas.",
     "Leer un **Query Profile** y reconocer los problemas típicos.", "Usar `EXPLAIN`.", "Distinguir los tipos de **caché** y saber cuándo se invalidan."],
    ["De la consulta al plan.", "Photon.", "Query History.", "Query Profile.", "Caché."],
    {5: "Photon, Query Insights y Query Profiler, historial de consultas y caché"})

b.sec("Del SQL al plan de ejecución", """
Cuando envías una consulta, el motor hace un **plan**: qué archivos leer, en qué orden unir y cómo agregar. Tres operaciones consumen casi todo el tiempo:

| Operación | Qué es | Cómo reducirla |
|---|---|---|
| **Scan** | Leer archivos | Filtrar, elegir columnas, organizar bien la tabla |
| **Shuffle** | Mover filas entre nodos para agrupar o unir | Filtrar y agregar antes, evitar ordenar sin necesidad |
| **Spill** | Escribir en disco lo que no cabe en memoria | Procesar menos datos o usar un warehouse más grande |

**`EXPLAIN`** muestra el plan **sin ejecutar** la consulta{{EXPLAIN|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-explain}}. Úsalo para confirmar que un filtro llega a la lectura.
""")
b.py('''
consulta = "SELECT region, SUM(importe) FROM ventas WHERE fecha >= '2026-06-01' GROUP BY region"
plan = spark.sql("EXPLAIN " + consulta).first()[0]
for linea in plan.splitlines():
    if any(p in linea for p in ("Agg", "Exchange", "Filters", "Scan")):
        print(linea.strip()[:150])
''')
b.md("""
Lee el plan **de abajo hacia arriba**: `Scan` lee la tabla, `HashAggregate` agrupa, `Exchange` es el *shuffle*. En un SQL warehouse los nombres empiezan
por `Photon`, por ejemplo `PhotonScan` y `PhotonGroupingAgg`.

* **Data skipping**: Delta guarda el mínimo y el máximo de cada columna por archivo. Si un archivo solo tiene ventas de enero, una consulta de junio **no lo lee**.
* Una función sobre la columna del filtro puede impedirlo. Prefiere `fecha >= '2026-06-01'` a `date_format(fecha, 'yyyy-MM') = '2026-06'`.
* `SELECT *` lee columnas que no necesitas. El formato es por columnas: pedir 3 de 80 lee mucho menos.
""")
b.fig(flujo, "Dónde se va el tiempo de una consulta.", ["Cola", "Planificación", "Scan", "Shuffle y join", "Resultado"],
      detalle=["espera de capacidad", "optimiza el plan", "lee archivos", "mueve y une filas", "envía al cliente"])

b.sec("Photon", """
**Photon** es el motor de ejecución de Databricks, escrito en C++ y **vectorizado**: procesa lotes de valores en lugar de fila por fila{{What is Photon?|https://docs.databricks.com/aws/en/compute/photon}}.

* Está activo en todos los SQL warehouses y en el cómputo serverless. **No cambias tu SQL.**
* Acelera sobre todo joins, agregaciones, lecturas y escrituras de Delta y Parquet.
* Si una operación no es compatible, esa parte la ejecuta Spark.
* No acelera las UDF de Python ni se nota en consultas que ya tardan menos de unos 2 segundos.
""")
b.casos("¿Photon ayuda?",
    ("Un informe une dos tablas grandes y agrega por mes en un SQL warehouse.", "si", "Joins y agregaciones son su punto fuerte y ya está activo."),
    ("La consulta aplica una UDF de Python fila por fila.", "no", "Photon no ejecuta UDF. Reescríbela con funciones de SQL."),
    ("Una consulta tarda 0,8 segundos y quieres que tarde 0,1.", "no", "En consultas tan cortas la diferencia no suele notarse."))

b.sec("Query History: qué se ejecutó y cuánto costó", """
**Query History** (menú lateral) lista las consultas de los SQL warehouses de los últimos **30 días**{{Query history|https://docs.databricks.com/aws/en/sql/user/queries/query-history}}.

* Filtros: usuario, rango de fechas, warehouse, duración, estado y tipo de sentencia.
* Al abrir una consulta ves texto, duración por etapa, filas leídas y devueltas, bytes y el origen (dashboard, alerta, editor o herramienta externa).
* Ves tus propias consultas. Para ver las de otros necesitas **CAN MONITOR** o superior sobre el warehouse.
* Con SQL, para periodos mayores: la tabla de sistema `system.query.history`.
""")
b.sql("""
-- Las 10 consultas más lentas de la semana (requiere acceso a las tablas de sistema)
SELECT executed_by, statement_type, total_duration_ms / 1000 AS segundos, read_rows, from_result_cache,
       left(statement_text, 60) AS consulta
FROM system.query.history
WHERE start_time >= current_date() - INTERVAL 7 DAYS
ORDER BY total_duration_ms DESC LIMIT 10""", dbx=True)
b.prep("Creamos `b11_historial`, una muestra con columnas parecidas a las de `system.query.history`.", sql="""
CREATE OR REPLACE TABLE b11_historial AS SELECT * FROM VALUES
  (1, 'ana', 'dashboard', 'FINISHED', '2026-06-01 08:00:00', 42000, 38000, 3500, 900000000, 1200, 0.0, false),
  (2, 'ana', 'dashboard', 'FINISHED', '2026-06-01 08:05:00', 300, 0, 0, 0, 1200, 0.0, true),
  (3, 'luis', 'editor', 'FINISHED', '2026-06-01 09:00:00', 185000, 500, 183000, 2100000000, 15, 64.0, false),
  (4, 'luis', 'editor', 'FAILED', '2026-06-01 09:10:00', 900, 0, 0, 0, 0, 0.0, false),
  (5, 'sara', 'alerta', 'FINISHED', '2026-06-01 10:00:00', 2100, 100, 1800, 50000, 1, 0.0, false),
  (6, 'sara', 'alerta', 'FINISHED', '2026-06-01 11:00:00', 2000, 90, 1750, 50000, 1, 0.0, false),
  (7, 'ana', 'dashboard', 'FINISHED', '2026-06-02 08:00:00', 40000, 36500, 3100, 900000000, 1200, 0.0, false),
  (8, 'jorge', 'editor', 'CANCELED', '2026-06-02 15:00:00', 600000, 200, 599000, 9800000000, 0, 210.0, false)
  AS t(id, usuario, origen, estado, inicio, ms_total, ms_cola, ms_ejecucion, filas_leidas, filas_resultado, gb_spill, de_cache)""")
b.limpiar("DROP TABLE IF EXISTS b11_historial")
b.sql("""
SELECT id, usuario, origen, ROUND(ms_total / 1000, 1) AS seg, ROUND(100 * ms_cola / ms_total) AS pct_cola,
       gb_spill, de_cache
FROM b11_historial WHERE estado = 'FINISHED' ORDER BY ms_total DESC LIMIT 5""")
b.casos("¿Query History responde esto?",
    ("¿Qué consultas de ayer fallaron en el warehouse de finanzas?", "si", "Filtra por warehouse, fecha y estado."),
    ("¿Quién cambió el precio de un producto?", "no", "Es el historial de la **tabla**: `DESCRIBE HISTORY`."),
    ("¿Cuál fue la consulta más lenta de hace 4 meses?", "depende", "La interfaz guarda 30 días. Búscala en `system.query.history` si tienes acceso."))

b.sec("Query Profile: dónde está el problema", """
Desde Query History abre la consulta y pulsa **See query profile**{{Query profile|https://docs.databricks.com/aws/en/sql/user/queries/query-profile}}. Verás un grafo con cada operación y tres métricas:
**tiempo**, **memoria máxima** y **filas**. Las operaciones más costosas aparecen en **Top operators**.

La sección **Performance insights** (*Query Insights*) señala problemas y propone cambios. Primero mira qué dice; después confirma en el grafo.

| Lo que ves | Qué significa | Qué hacer |
|---|---|---|
| Se leen muchas filas y se devuelven pocas | Falta filtro o la tabla está mal organizada | Filtrar; liquid clustering (Bloque 12) |
| Un join produce muchas más filas que las que entran | Llave repetida o condición incompleta | Corregir el `ON` |
| Mucho *spill* a disco | Falta memoria | Reducir datos o aumentar el tamaño |
| Muchos archivos pequeños leídos | Tabla fragmentada | `OPTIMIZE` |
| Casi todo el tiempo en cola | Falta capacidad | Más clústeres |
| Una tarea tarda mucho más que las demás | Datos desbalanceados (*skew*) | Revisar la llave que concentra filas |

Detalles que suelen preguntarse:

* Lo ve el **dueño** de la consulta o quien tenga **CAN MONITOR** en el warehouse.
* Si el resultado salió de la **caché**, no hay perfil. Para analizarla, cambia algo de la consulta o desactiva la caché.
* Puedes descargarlo como JSON para compartirlo.

### Laboratorio en la interfaz

1. Ejecuta en el editor SQL la consulta A y luego la B.
2. En **Query History**, abre el perfil de cada una.
3. Compara **filas leídas**, **filas producidas por el join** y **tiempo**.

```sql
-- A: el join multiplica filas porque compara solo la región
SELECT COUNT(*) FROM ventas a JOIN ventas b ON a.region = b.region;
-- B: la llave es correcta
SELECT COUNT(*) FROM ventas a JOIN ventas b ON a.id_pedido = b.id_pedido AND a.linea = b.linea;
```
""")
b.sql("""
SELECT 'A: solo región' AS version, COUNT(*) AS filas_del_join FROM ventas a JOIN ventas b ON a.region = b.region
UNION ALL
SELECT 'B: llave completa', COUNT(*) FROM ventas a JOIN ventas b ON a.id_pedido = b.id_pedido AND a.linea = b.linea""")
b.casos("¿aumento el tamaño del warehouse?",
    ("El perfil muestra que un join convierte 2 mil filas en 1 millón.", "no", "El problema es la condición del join. Un warehouse mayor solo lo disimula."),
    ("El perfil muestra 200 GB de spill en un join necesario, con filtros correctos.", "si", "Falta memoria: un tamaño mayor reduce el spill."),
    ("El 90 % del tiempo está en cola.", "no", "La consulta es rápida, pero espera. Aumenta el máximo de clústeres."))

b.sec("Caché: cuando no hace falta calcular", """
Databricks SQL tiene varias cachés{{Query caching|https://docs.databricks.com/aws/en/sql/user/queries/query-caching}}:

| Caché | Qué guarda | Duración |
|---|---|---|
| **De interfaz** | El último resultado de una consulta o dashboard, por usuario | Hasta 7 días |
| **De resultados local** | Resultados, en la memoria del warehouse | Hasta que se apaga o se llena |
| **De resultados remota** | Resultados, en almacenamiento. Solo warehouses serverless | 24 horas; sobrevive a reinicios |
| **De disco** | Archivos leídos, en los SSD del warehouse | Hasta que se apaga |

* Para usar la caché de resultados, la consulta debe ser **la misma** y las tablas **no haber cambiado**. Si la tabla cambia, el resultado se invalida solo: no verás datos viejos.
* Funciones que cambian en cada ejecución, como `now()`, impiden reutilizar el resultado.
* Para medir el rendimiento real, desactívala: `SET use_cached_result = false;`
* La caché de disco acelera también consultas **distintas** que leen los mismos archivos.
""")
b.casos("¿se usa la caché de resultados?",
    ("Repites la misma consulta 5 minutos después y la tabla no cambió.", "si", "Responde al instante, sin volver a calcular."),
    ("Entre las dos ejecuciones entraron 10 filas nuevas.", "no", "Se invalida cuando cambian los datos."),
    ("El warehouse serverless se apagó y se encendió dentro de las 24 horas.", "si", "La caché remota sobrevive al reinicio. La local, no."))

b.consejos(["Mira el perfil antes de cambiar el warehouse.", "Filtra pronto y pide solo las columnas necesarias.", "Mide con `use_cached_result = false`.", "Revisa cada semana las consultas más lentas y las más frecuentes."],
    ["Concluir que una mejora funcionó cuando el resultado salió de la caché.", "Aumentar el warehouse para compensar un join mal escrito.", "Buscar un Query Profile de una consulta servida desde la caché.", "Aplicar funciones a la columna del filtro sin necesidad."],
    ["*Which operation takes the most time?* → **Query Profile**.", "*Who ran it, when, how long?* → **Query History**.", "*Who changed the table?* → `DESCRIBE HISTORY`.", "*Second run much faster, same query* → **result cache**.", "Photon no requiere cambios en el código."])

b.resuelto("🟢", "Consultas desde la caché", "¿Qué porcentaje de las consultas terminadas salió de la caché?", "`AVG(IF(...))` calcula una proporción.", "SELECT ROUND(100 * AVG(IF(de_cache, 1, 0)), 1) AS pct_cache FROM b11_historial WHERE estado = 'FINISHED'")
b.resuelto("🟡", "Consultas poco selectivas", "Encuentra las consultas terminadas que leen más de 1 millón de filas por cada fila devuelta.", "Es la señal de un filtro ausente o de una tabla mal organizada.", "SELECT id, usuario, filas_leidas, filas_resultado, ROUND(filas_leidas / filas_resultado) AS razon\nFROM b11_historial WHERE estado = 'FINISHED' AND filas_leidas / filas_resultado > 1000000")
b.resuelto("🔴", "Filtro equivalente", "Reescribe `WHERE date_format(fecha, 'yyyy-MM') = '2026-06'` para aprovechar las estadísticas y comprueba que devuelve lo mismo.",
    "Un rango sobre la columna original permite saltar archivos. El resultado es igual, pero se lee menos.",
    "SELECT COUNT_IF(date_format(fecha, 'yyyy-MM') = '2026-06') AS original,\n       COUNT_IF(fecha >= '2026-06-01' AND fecha < '2026-07-01') AS mejorado FROM ventas")
b.resuelto("🟣", "Diagnóstico automático", "Clasifica cada consulta de `b11_historial` por su causa probable de lentitud.", "Se revisan las causas de la más clara a la más general. El orden de `CASE` importa.",
    """
SELECT id, CASE WHEN de_cache THEN 'caché' WHEN estado = 'FAILED' THEN 'falló' WHEN ms_cola > ms_ejecucion THEN 'cola: más clústeres'
                WHEN gb_spill > 0 THEN 'spill: reducir datos o más tamaño' WHEN ms_total < 5000 THEN 'normal' ELSE 'revisar perfil' END AS causa
FROM b11_historial ORDER BY id""")

b.ejercicio("m1", "Las más lentas", "Las 3 consultas terminadas (`FINISHED`) con mayor `ms_ejecucion`. Columnas: `id`, `usuario`, `ms_ejecucion`.", ["Ordena por tiempo de ejecución, no por el total."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT id, usuario, ms_ejecucion FROM b11_historial WHERE estado = 'FINISHED' ORDER BY ms_ejecucion DESC LIMIT 3")
b.ejercicio("m2", "¿Dónde lo busco?", """Elige `Query History`, `Query Profile`, `DESCRIBE HISTORY` o `EXPLAIN`. Columnas: `caso`, `herramienta`.

1. Qué operación de la consulta usó más memoria.
2. Quién borró filas de una tabla ayer.
3. El plan de una consulta que aún no quieres ejecutar.
4. Todas las consultas fallidas de un warehouse esta semana.""", ["Una habla de tablas; las otras, de consultas."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'Query Profile'), (2, 'DESCRIBE HISTORY'), (3, 'EXPLAIN'), (4, 'Query History') AS t(caso, herramienta)")
b.ejercicio("m3", "Resumen por origen", "Por `origen`, número de consultas y segundos totales con un decimal. Columnas: `origen`, `consultas`, `segundos`.", ["`ROUND(SUM(ms_total) / 1000, 1)`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT origen, COUNT(*) AS consultas, ROUND(SUM(ms_total) / 1000, 1) AS segundos FROM b11_historial GROUP BY origen")
b.ejercicio("d1", "Join sospechoso", """Compara el número de filas que produce unir `pedidos` con `detalle_pedidos` por `id_pedido` y unir por `id_pedido` **y** `linea = 1`. Columnas: `version` (`completo` o `una linea`), `filas`.""", ["Dos consultas con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT 'completo' AS version, COUNT(*) AS filas FROM pedidos p JOIN detalle_pedidos d ON p.id_pedido = d.id_pedido\nUNION ALL SELECT 'una linea', COUNT(*) FROM pedidos p JOIN detalle_pedidos d ON p.id_pedido = d.id_pedido AND d.linea = 1")
b.ejercicio("d2", "Ahorro de la caché", """Las consultas 1 y 2 son la misma. Calcula cuántos segundos ahorró la caché y qué porcentaje representa, con un decimal cada uno. Columnas: `segundos`, `pct`.""", ["Usa `MAX(CASE WHEN id = 1 THEN ms_total END)`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nWITH t AS (SELECT MAX(CASE WHEN id = 1 THEN ms_total END) AS a, MAX(CASE WHEN id = 2 THEN ms_total END) AS b FROM b11_historial)\nSELECT ROUND((a - b) / 1000, 1) AS segundos, ROUND(100 * (a - b) / a, 1) AS pct FROM t")
b.ejercicio("s1", "Reescribe para leer menos", """Esta consulta es correcta, pero ineficiente. Reescríbela con un solo recorrido de `ventas`, un filtro por rango y sin subconsultas. El resultado debe ser el mismo.

```sql
SELECT DISTINCT region,
       (SELECT SUM(importe) FROM ventas b WHERE b.region = a.region AND year(b.fecha) = 2026) AS importe,
       (SELECT COUNT(DISTINCT id_pedido) FROM ventas c WHERE c.region = a.region AND year(c.fecha) = 2026) AS pedidos
FROM ventas a
```

Columnas: `region`, `importe`, `pedidos`.""", ["Un `WHERE` por rango y un `GROUP BY`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT region, SUM(importe) AS importe, COUNT(DISTINCT id_pedido) AS pedidos FROM ventas\nWHERE fecha >= '2026-01-01' AND fecha < '2027-01-01' GROUP BY region")
b.ejercicio("s2", "Panel de salud", """Por usuario, con todas las consultas de `b11_historial`: consultas, porcentaje fallidas o canceladas, porcentaje del tiempo total en cola, y GB de spill. Porcentajes con un decimal. Columnas: `usuario`, `consultas`,
`pct_problemas`, `pct_cola`, `gb_spill`.""", ["`COUNT_IF(estado <> 'FINISHED')`.", "`SUM(ms_cola) / SUM(ms_total)`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT usuario, COUNT(*) AS consultas, ROUND(100 * COUNT_IF(estado <> 'FINISHED') / COUNT(*), 1) AS pct_problemas,\n       ROUND(100 * SUM(ms_cola) / SUM(ms_total), 1) AS pct_cola, SUM(gb_spill) AS gb_spill\nFROM b11_historial GROUP BY usuario")

q = b.q
q("Photon", "¿Qué es Photon?", ("Un motor de ejecución vectorizado escrito en C++", "Acelera SQL y DataFrames."), ("Un formato de almacenamiento por columnas", "Eso es Parquet."), ("Una caché de resultados para dashboards", "La caché es otra función."), ("Un asistente que escribe consultas SQL", "Ese es Genie Code."))
q("Photon", "¿Qué debes cambiar en tu SQL para usar Photon en un warehouse?", ("Nada", "Está activo por defecto."), ("Agregar el comentario /*+ PHOTON */", "No es necesario."), ("Crear las tablas USING PHOTON", "No es un formato."), ("Usar solo consultas con LIMIT", "No tiene relación."))
q("Photon", "¿Qué carga se beneficia menos de Photon?", ("Una UDF de Python por fila", "Photon no ejecuta UDF."), ("Un join de dos tablas grandes", "Es uno de sus puntos fuertes."), ("Una agregación con muchos grupos", "La acelera."), ("Una lectura de archivos Delta", "La acelera."))
q("Photon", "¿Qué ocurre si una operación no es compatible con Photon?", ("Esa parte la ejecuta Spark", "El cambio es automático."), ("La consulta falla", "No falla."), ("El resultado es aproximado", "Es exacto."), ("El warehouse se reinicia", "No se reinicia."))
q("Plan", "¿Qué hace EXPLAIN?", ("Muestra el plan sin ejecutar la consulta", "Sirve para revisar antes."), ("Ejecuta la consulta y mide el tiempo", "Eso lo ves en Query Profile."), ("Corrige errores de sintaxis", "No corrige."), ("Muestra el historial de la tabla", "Eso es DESCRIBE HISTORY."))
q("Plan", "¿Qué es un shuffle?", ("Mover filas entre nodos para unir o agrupar", "Es costoso porque usa la red."), ("Ordenar los resultados al azar", "No es aleatorio."), ("Escribir en disco por falta de memoria", "Eso es spill."), ("Leer de la caché", "No tiene relación."))
q("Plan", "¿Qué permite el data skipping de Delta?", ("No leer archivos que no pueden cumplir el filtro", "Usa mínimos y máximos por archivo."), ("Omitir filas con nulos en las agregaciones", "Eso lo hace cada función."), ("Omitir los permisos en tablas certificadas", "Nunca se omiten."), ("Ejecutar la consulta sin warehouse", "Siempre se necesita cómputo."))
q("Plan", "¿Qué filtro aprovecha mejor las estadísticas de la columna fecha?", ("fecha >= '2026-06-01' AND fecha < '2026-07-01'", "Compara la columna directamente."), ("date_format(fecha, 'yyyy-MM') = '2026-06'", "Aplica una función a la columna."), ("CAST(fecha AS STRING) LIKE '2026-06%'", "Convierte la columna."), ("month(fecha) = 6 AND year(fecha) = 2026", "Aplica funciones a la columna."))
q("Historial", "¿Durante cuánto tiempo muestra la interfaz de Query History las consultas?", ("30 días", "Para más, usa system.query.history."), ("24 horas", "Es más."), ("7 días", "Es más."), ("1 año", "Es menos."))
q("Historial", "Quieres ver las consultas que otras personas ejecutan en un warehouse. ¿Qué permiso mínimo necesitas?", ("CAN MONITOR", "Permite ver las consultas y perfiles de otros."), ("CAN USE", "Solo permite ejecutar."), ("SELECT", "Es de tablas."), ("BROWSE", "Es para descubrir objetos."))
q("Historial", "¿Qué consulta con SQL el historial de consultas de la cuenta?", ("system.query.history", "Es una tabla de sistema."), ("information_schema.tables", "Lista tablas."), ("DESCRIBE HISTORY ventas", "Es el historial de una tabla."), ("SHOW QUERIES", "No existe."))
q("Historial", "¿Qué filtro de Query History usarías para encontrar consultas que fallaron?", ("Status", "Permite elegir Failed."), ("Compute", "Filtra por warehouse."), ("Duration", "Filtra por tiempo."), ("Statement", "Filtra por tipo de sentencia."))
q("Perfil", "¿Qué herramienta muestra el tiempo y la memoria de cada operación de una consulta?", ("Query Profile", "Muestra el grafo de operaciones."), ("Catalog Explorer", "Muestra objetos."), ("Data Profile", "Perfila columnas de un resultado."), ("DESCRIBE DETAIL", "Muestra datos de la tabla."))
q("Perfil", "El perfil muestra que un join recibe 1 millón de filas y produce 900 millones. ¿Qué revisas?", ("La condición del join", "Probablemente la llave está repetida o incompleta."), ("El número de clústeres", "No corrige el resultado."), ("La caché de resultados", "No tiene relación."), ("El tiempo de auto stop", "No tiene relación."))
q("Perfil", "La consulta lee 2000 millones de filas y devuelve 12. ¿Qué investigas primero?", ("Filtros y organización de la tabla", "Se leen datos que no se usan."), ("El número de columnas del resultado", "Son pocas filas."), ("La zona horaria de la sesión", "No afecta tanto."), ("Los permisos del usuario", "La consulta funciona."))
q("Perfil", "Abres una consulta y no hay Query Profile disponible. ¿Causa probable?", ("El resultado salió de la caché", "No hubo ejecución que perfilar."), ("La consulta usó un JOIN", "Los joins tienen perfil."), ("La tabla es gestionada", "No influye."), ("La consulta tardó más de un minuto", "Las largas también tienen perfil."))
q("Perfil", "¿Qué indica un spill alto?", ("Falta memoria para la operación", "Los datos se escriben en disco."), ("Hay demasiados usuarios conectados", "Eso produce cola."), ("La tabla tiene muchas versiones", "No tiene relación directa."), ("El resultado tiene nulos", "No tiene relación."))
q("Perfil", "¿Dónde encuentras sugerencias automáticas para mejorar una consulta?", ("En Performance insights del perfil", "Señala problemas y propone cambios."), ("En la pestaña Permissions", "Muestra privilegios."), ("En el registro de Delta", "Guarda versiones."), ("En Marketplace", "Ofrece datos."))
q("Caché", "Ejecutas dos veces la misma consulta y la segunda responde al instante. ¿Por qué?", ("Se usó la caché de resultados", "La consulta es igual y la tabla no cambió."), ("Photon se activó en la segunda", "Está siempre activo."), ("El warehouse aumentó de tamaño", "No cambia solo."), ("La tabla se optimizó sola", "No ocurre entre dos ejecuciones."))
q("Caché", "¿Qué invalida un resultado guardado en la caché?", ("Un cambio en las tablas consultadas", "Evita devolver datos viejos."), ("Que otro usuario abra el dashboard", "No la invalida."), ("Un cambio de nombre del warehouse", "No es la causa."), ("Que pase una hora", "La remota dura 24 horas."))
q("Caché", "¿Qué caché sobrevive al reinicio de un warehouse serverless?", ("La caché remota de resultados", "Se guarda en almacenamiento por 24 horas."), ("La caché local de resultados", "Está en memoria."), ("La caché de disco", "Se pierde al apagarse."), ("Ninguna", "La remota sobrevive."))
q("Caché", "¿Cómo mides el tiempo real de una consulta que ya ejecutaste?", ("SET use_cached_result = false", "Obliga a calcular de nuevo."), ("OPTIMIZE la tabla antes", "Cambia lo que mides."), ("Agregar ORDER BY", "Cambia la consulta."), ("Ejecutar VACUUM", "Borra archivos antiguos."))
q("Caché", "¿Qué función en la consulta impide reutilizar la caché de resultados?", ("now()", "Cambia en cada ejecución."), ("SUM()", "Es determinista."), ("UPPER()", "Es determinista."), ("COALESCE()", "Es determinista."))
q("Caché", "Dos consultas distintas leen los mismos archivos y la segunda es más rápida. ¿Qué caché actuó?", ("La de disco", "Guarda los archivos leídos, no resultados."), ("La de resultados", "Exige la misma consulta."), ("La de interfaz", "Guarda resultados por usuario."), ("La del navegador", "No guarda archivos Delta."))
q("Perfil", "Casi todo el tiempo de la consulta fue espera en cola. ¿Qué concluyes?", ("Falta capacidad para la concurrencia", "Aumenta el máximo de clústeres."), ("La consulta está mal escrita", "Al ejecutarse es rápida."), ("Faltan estadísticas en la tabla", "No produce cola."), ("La caché está dañada", "No produce cola."))
b.glosario(("Plan de ejecución", "Execution plan", "Pasos con los que se resuelve la consulta"), ("Redistribución", "Shuffle", "Movimiento de filas entre nodos"), ("Omisión de datos", "Data skipping", "No leer archivos irrelevantes"),
    ("Perfil de consulta", "Query profile", "Detalle de la ejecución por operación"), ("Caché de resultados", "Result cache", "Resultados guardados para reutilizar"), ("Vectorizado", "Vectorized", "Procesa lotes de valores a la vez"))
b.resumen("Photon está activo en todos los warehouses y no exige cambios.", "Query History: qué, quién y cuánto. Query Profile: por qué. EXPLAIN: el plan sin ejecutar.",
    "Señales: muchas filas leídas, join que multiplica, spill, archivos pequeños y cola.", "La caché de resultados exige la misma consulta y tablas sin cambios; la remota dura 24 horas.", "Corrige la consulta antes de aumentar el warehouse.")
