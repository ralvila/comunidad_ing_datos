from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(4, "sql_warehouses", "SQL warehouses, editor SQL y Genie Code",
    "Tipos y tamaños de warehouse, escalado, apagado automático, editor SQL y asistente de código",
    "elegir y usar el cómputo adecuado para tus consultas y apoyarte en Genie Code para escribirlas y depurarlas.",
    ["Explicar el papel de un **SQL warehouse** en la ejecución de consultas.",
     "Comparar los tipos **serverless, pro y classic**.",
     "Decidir entre **aumentar el tamaño** y **aumentar el número de clústeres**.",
     "Trabajar en el **editor SQL**: guardar, compartir y parametrizar.",
     "Usar **Genie Code** (antes Databricks Assistant) para escribir, explicar, corregir y optimizar SQL."],
    ["Qué es un SQL warehouse.", "Serverless, pro y classic.", "Tamaño, escalado y apagado automático.", "Editor SQL y consultas guardadas.",
     "Genie Code y sus comandos."],
    {4: "Genie Code en notebooks y editor SQL; papel de los SQL warehouses"})

b.sec("Qué hace un SQL warehouse", """
Un **SQL warehouse** es el **cómputo** que ejecuta tus consultas SQL. No guarda datos: los lee del almacenamiento, los procesa y
devuelve el resultado{{SQL warehouses|https://docs.databricks.com/aws/en/compute/sql-warehouse/}}. Lo usan el editor SQL, los dashboards AI/BI, Genie, las alertas,
las tareas SQL de Lakeflow Jobs y herramientas externas como Power BI o Tableau (por JDBC/ODBC).
""")
b.fig(flujo, "Recorrido de una consulta.", ["Editor SQL, dashboard o Power BI", "SQL warehouse", "Unity Catalog", "Archivos Delta", "Resultado"],
      detalle=["quien pregunta", "planifica y ejecuta con Photon", "verifica permisos", "se leen solo los necesarios", "se guarda en caché"])
b.md("""
### Tres tipos

| | Serverless | Pro | Classic |
|---|---|---|---|
| Arranque típico | **2 a 6 segundos** | Unos 4 minutos | Unos 4 minutos |
| Dónde corre | Cuenta de Databricks | Tu cuenta de nube | Tu cuenta de nube |
| Photon | Sí | Sí | Sí |
| Predictive I/O | Sí | Sí | No |
| Intelligent Workload Management (IWM) | Sí | No | No |
| Úsalo para | Casi todo: BI, consultas ad hoc, picos | Redes personalizadas, sin serverless en tu región | Exploración básica |

Fuente:{{SQL warehouse types|https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types}}. En Free Edition tienes un warehouse serverless de tamaño 2X-Small.

> Los tres tipos incluyen Photon. No es lo que los diferencia.
""")
b.casos("¿serverless?",
    ("Un equipo de BI consulta a ratos durante el día y se queja de esperar el arranque.", "si",
     "Serverless arranca en segundos y se apaga pronto, así no pagas tiempo inactivo."),
    ("Tu empresa debe conectar el warehouse a una base local con una red privada muy personalizada.", "depende",
     "La documentación recomienda **pro** cuando se necesita red personalizada en tu cuenta, por ejemplo para federar bases locales."),
    ("Eliges serverless porque es el único con Photon.", "no", "Todos los tipos incluyen Photon. La razón correcta es el arranque rápido y el escalado."))

b.sec("Tamaño, escalado y apagado automático", """
Hay dos perillas distintas y el examen las contrapone{{SQL warehouse sizing, scaling, and queuing behavior|https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-behavior}}:

| Síntoma | Qué ajustar | Por qué |
|---|---|---|
| **Una** consulta grande tarda mucho o derrama a disco (*spill*) | **Tamaño** (*cluster size*): de Small a Medium... | Más memoria y núcleos por consulta (*scale up*) |
| **Muchas** consultas esperan en cola en horas pico | **Máximo de clústeres** (*scaling max*) | Más consultas al mismo tiempo (*scale out*) |
| Pagas de noche sin que nadie consulte | **Auto stop** más corto | Se apaga al quedar inactivo |

* Como guía, en warehouses pro y classic calcula **un clúster por cada 10 consultas simultáneas**.
* La cola admite hasta 1000 consultas.
* Aumentar el tamaño **no** resuelve una cola por falta de concurrencia, y agregar clústeres **no** acelera una consulta aislada.
* **Channel**: *Current* (estable) o *Preview* (para probar novedades).
* Permisos: **CAN USE** para ejecutar consultas, **CAN MONITOR** para ver además las de otros, **CAN MANAGE** para configurarlo.
""")
b.fig(columnas, "Dos formas de crecer.", [
    ("Más tamaño (scale up)", ["Una consulta pesada", "Joins enormes, spill a disco", "Small → Medium → Large"]),
    ("Más clústeres (scale out)", ["Muchos usuarios a la vez", "Consultas en cola", "Mínimo 1, máximo 5"]),
    ("Auto stop", ["Nadie consulta", "Reduce el costo", "En serverless, unos minutos"])], alto=2.4)
b.casos("¿aumento el tamaño del warehouse?",
    ("A las 8:00, 60 personas abren el mismo dashboard y las consultas quedan en cola.", "no",
     "Es un problema de concurrencia: aumenta el máximo de clústeres."),
    ("Un informe mensual con joins de miles de millones de filas derrama datos a disco.", "si",
     "El *spill* indica falta de memoria por consulta. Un tamaño mayor ayuda."),
    ("Una consulta tarda porque lee la tabla completa cuando solo necesita un día.", "depende",
     "Un tamaño mayor la acelera algo, pero primero corrige el filtro y la organización de la tabla (Bloques 11 y 12)."))

b.sec("El editor SQL", """
**SQL Editor** es tu mesa de trabajo{{Write queries in the SQL editor|https://docs.databricks.com/aws/en/sql/user/sql-editor/write-queries}}:

* Panel izquierdo: catálogo con búsqueda. Haz clic en una tabla para insertar su nombre.
* Barra superior: SQL warehouse, catálogo y esquema activos.
* **Run** ejecuta la sentencia; con varias, separadas por `;`, puedes seleccionar una y ejecutar solo esa.
* Resultados: tabla con filtros, descarga y **+** para agregar una visualización.
* **Save** guarda la consulta en tu carpeta; **Share** da permisos; **Schedule** la programa.
* Los **parámetros** se escriben con dos puntos, `:region`, y aparece un control para el valor (Bloque 15).

El límite de 1000 filas que ves junto a **Run** solo limita lo que se muestra: no cambia la consulta.

### Laboratorio en la interfaz

1. Abre **SQL Editor** y elige tu warehouse, el catálogo `workspace` y el esquema `curso_analista`.
2. Ejecuta la consulta de abajo y guárdala como `Ventas por mes`.
3. Abre **SQL Warehouses**, entra a tu warehouse y mira las pestañas **Overview** y **Monitoring**.
4. Vuelve a ejecutar la consulta y compara el tiempo: la segunda vez sale de la caché.
""")
b.sql("""
SELECT date_trunc('MONTH', fecha) AS mes, SUM(importe) AS importe
FROM workspace.curso_analista.ventas
WHERE fecha >= '2026-01-01'
GROUP BY ALL
ORDER BY mes""")
b.md("""
### ¿Notebook o editor SQL?

| | Editor SQL | Notebook |
|---|---|---|
| Lenguajes | SQL | SQL, Python y Markdown en celdas |
| Cómputo | SQL warehouse | Serverless, clúster o SQL warehouse |
| Ideal para | Una consulta que alimenta un tablero o una alerta | Un análisis explicado paso a paso |

Si conectas un notebook a un **SQL warehouse**, solo se ejecutan las celdas de SQL y Markdown.
""")

b.sec("Genie Code: tu asistente de SQL", """
**Genie Code** es el nombre actual de **Databricks Assistant**. Está en los notebooks, el editor SQL, los dashboards y los jobs, y usa los
metadatos de Unity Catalog a los que **tú** tienes acceso{{Get coding help from Genie Code|https://docs.databricks.com/aws/en/notebooks/code-assistant}}.

| Comando | Qué hace |
|---|---|
| `/explain` | Explica el código de la celda |
| `/fix` | Propone una corrección del error, que aceptas o rechazas |
| `/optimize` | Sugiere mejoras de rendimiento |
| `/doc` | Agrega comentarios al código |
| `/findTables` | Busca tablas relevantes en Unity Catalog |
| `/findQueries` | Busca consultas relevantes |
| `/prettify` | Da formato al SQL |

* **Diagnose error**: botón que aparece cuando una celda falla; ejecuta `/fix`.
* **Quick Fix**: corrige errores de una sola línea.
* **Autocompletado**: `Tab` acepta la sugerencia.
* `Ctrl+I` (`Cmd+I` en Mac) abre el cuadro de instrucciones dentro de la celda.
* `@tabla` menciona una tabla en la instrucción.

**Una buena instrucción** dice la tabla, el resultado, los filtros y la definición de negocio:

> Con @ventas, calcula el importe por región y mes de 2026. Una fila por región y mes. Redondea a pesos y ordena por mes.

**Revisa siempre el resultado.** Genie Code puede elegir un join o una columna equivocada. Compara con una cifra conocida y
usa `/explain` si no entiendes la consulta.

> No confundas **Genie Code** (ayuda a quien escribe código) con **Genie Agents** (responden preguntas del negocio, Bloques 17 y 18).

### Laboratorio en la interfaz: depurar con Genie Code

Copia esta consulta en el editor SQL. Falla porque falta el `GROUP BY`. Pulsa **Diagnose error**, lee la propuesta y acéptala:

```sql
SELECT region, SUM(importe) AS importe
FROM workspace.curso_analista.ventas;
```

El resultado correcto es:
""")
b.sql("SELECT region, SUM(importe) AS importe\nFROM workspace.curso_analista.ventas\nGROUP BY region\nORDER BY importe DESC")
b.casos("¿le pido esto a Genie Code?",
    ("Heredaste una consulta de 200 líneas sin comentarios.", "si", "Usa `/explain` y luego `/doc` para documentarla."),
    ("Un gerente quiere preguntar por las ventas desde su teléfono.", "no", "Para usuarios de negocio están los Genie Agents o un dashboard."),
    ("Necesitas datos de una tabla para la que no tienes permiso.", "no", "Genie Code respeta tus permisos de Unity Catalog; no puede leer lo que tú no puedes."),
    ("La consulta que propuso devuelve el doble de ventas de lo esperado.", "depende",
     "Úsalo para investigar, pero valida tú: un total duplicado suele indicar un join que multiplica filas (Bloque 6)."))

b.consejos(
    ["Usa serverless por defecto y configura un *auto stop* corto.", "Separa warehouses por equipo o carga para medir costos.",
     "Da a los analistas **CAN USE**, no **CAN MANAGE**.", "Escribe instrucciones con tablas, filtros y definiciones; revisa el SQL generado."],
    ["Aumentar el tamaño para resolver colas.", "Dejar un warehouse grande encendido todo el día.",
     "Aceptar el SQL de Genie Code sin comprobar el resultado.", "Creer que apagar el warehouse borra datos."],
    ["*Queued queries*, *many concurrent users* → **más clústeres**.", "*Single slow query*, *spill* → **más tamaño**.",
     "*Fast startup*, *minimal management* → **serverless**.", "Para corregir errores: `/fix` o *Diagnose error*. Para entender: `/explain`.",
     "En la guía verás \"Genie Code (Databricks Assistant)\": es lo mismo."])

b.resuelto("🟢", "Consulta con parámetro fijo", "Muestra los 5 días con más ventas de la región `Centro`.",
    "Es la consulta típica del editor. Si reemplazas `'Centro'` por `:region`, el editor crea un control para elegir el valor.",
    "SELECT fecha, SUM(importe) AS importe FROM ventas WHERE region = 'Centro'\nGROUP BY fecha ORDER BY importe DESC LIMIT 5")
b.resuelto("🟡", "Corrige la consulta", """Esta consulta falla: `SELECT categoria, producto, SUM(importe) FROM ventas GROUP BY categoria`. ¿Por qué? Corrígela para
obtener el importe por categoría y producto.""",
    "`producto` no está en el `GROUP BY` ni dentro de una función de agregación. `/fix` propondría agregarlo.",
    "SELECT categoria, producto, SUM(importe) AS importe FROM ventas\nGROUP BY categoria, producto ORDER BY importe DESC LIMIT 5")
b.prep("Creamos `b04_consultas`, un registro de consultas parecido al que verías en el historial de un SQL warehouse.", sql="""
CREATE OR REPLACE TABLE b04_consultas AS SELECT * FROM VALUES
  (1, 'bi_ventas', 'ana', '2026-06-01 08:00:00', 42, 3, 0.0), (2, 'bi_ventas', 'luis', '2026-06-01 08:00:20', 55, 4, 0.0),
  (3, 'bi_ventas', 'sara', '2026-06-01 08:00:30', 61, 3, 0.0), (4, 'bi_ventas', 'ana', '2026-06-01 11:00:00', 0, 5, 0.0),
  (5, 'cierre', 'marta', '2026-06-01 22:00:00', 0, 940, 85.5), (6, 'cierre', 'marta', '2026-06-02 22:00:00', 1, 910, 79.0),
  (7, 'adhoc', 'jorge', '2026-06-01 15:00:00', 0, 12, 0.0), (8, 'adhoc', 'jorge', '2026-06-02 16:00:00', 0, 9, 0.0)
  AS t(id, warehouse, usuario, inicio, seg_en_cola, seg_ejecucion, gb_derramados)""")
b.limpiar("DROP TABLE IF EXISTS b04_consultas")
b.resuelto("🔴", "¿Cola o ejecución?", "Con `b04_consultas`, calcula por warehouse el tiempo promedio en cola y en ejecución.",
    "`bi_ventas` pierde el tiempo **en cola**: necesita más clústeres. `cierre` pierde el tiempo **ejecutando** y derrama a disco: necesita más tamaño.",
    "SELECT warehouse, ROUND(AVG(seg_en_cola), 1) AS cola, ROUND(AVG(seg_ejecucion), 1) AS ejecucion,\n       ROUND(MAX(gb_derramados), 1) AS spill_gb\nFROM b04_consultas GROUP BY warehouse ORDER BY warehouse")
b.resuelto("🟣", "Recomendación automática", "Convierte el diagnóstico anterior en una recomendación por warehouse.",
    "La regla refleja la tabla de síntomas: primero mira el derrame y la ejecución, luego la cola.",
    """
SELECT warehouse,
       CASE WHEN MAX(gb_derramados) > 0 THEN 'aumentar tamaño'
            WHEN AVG(seg_en_cola) > 10 THEN 'más clústeres'
            ELSE 'sin cambios' END AS recomendacion
FROM b04_consultas GROUP BY warehouse ORDER BY warehouse""")

b.ejercicio("m1", "Tiempo total por consulta", """De `b04_consultas`, calcula el tiempo total (cola + ejecución). Columnas: `id`,
`seg_total`.""", ["Suma las dos columnas."], "CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT id, seg_en_cola + seg_ejecucion AS seg_total FROM b04_consultas")
b.ejercicio("m2", "Elige el tipo de ajuste", """Usa uno de estos textos: `tamaño`, `clústeres`, `auto stop`, `serverless`. Columnas: `caso`,
`ajuste`.

1. 80 usuarios simultáneos y consultas en cola.
2. Una consulta mensual que derrama 90 GB a disco.
3. El warehouse queda encendido toda la noche sin uso.
4. Los usuarios esperan 4 minutos cada mañana a que arranque el warehouse pro.""", ["Repasa la tabla de síntomas de la sección 2."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'clústeres'), (2, 'tamaño'), (3, 'auto stop'), (4, 'serverless') AS t(caso, ajuste)")
b.ejercicio("m3", "Repara la consulta", """Esta consulta tiene tres errores. Corrígela para obtener el importe de 2026 por tienda, solo de tiendas con más de 10 millones.

```sql
SELECT tienda, SUM(importe) AS total
FROM ventas
WHERE fecha > 2026-01-01 AND SUM(importe) > 10000000
ORDER BY total DESC
```

Incluye todo 2026, desde el 1 de enero. Columnas: `tienda`, `total`.""", ["Las fechas van entre comillas.", "Una condición sobre `SUM` va en `HAVING`.", "Falta el `GROUP BY`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT tienda, SUM(importe) AS total FROM ventas\nWHERE fecha >= '2026-01-01' GROUP BY tienda HAVING SUM(importe) > 10000000")
b.ejercicio("d1", "Porcentaje de tiempo en cola", """Por `warehouse`, calcula qué porcentaje del tiempo total se fue en cola, con un decimal.
Columnas: `warehouse`, `pct_cola`.""", ["Suma primero y divide después: `SUM(cola) * 100.0 / SUM(cola + ejecución)`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT warehouse, ROUND(SUM(seg_en_cola) * 100.0 / SUM(seg_en_cola + seg_ejecucion), 1) AS pct_cola\nFROM b04_consultas GROUP BY warehouse")
b.ejercicio("d2", "Hora pico", """Agrupa por `warehouse` y hora del día (`inicio`) y deja solo las horas con 2 consultas o más. Columnas:
`warehouse`, `hora`, `consultas`, `max_cola`.""", ["`hour(CAST(inicio AS TIMESTAMP))`.", "`HAVING COUNT(*) >= 2`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT warehouse, hour(CAST(inicio AS TIMESTAMP)) AS hora, COUNT(*) AS consultas, MAX(seg_en_cola) AS max_cola\nFROM b04_consultas GROUP BY ALL HAVING COUNT(*) >= 2")
b.ejercicio("s1", "Cuántos clústeres", """Con la guía de un clúster por cada 10 consultas simultáneas, calcula cuántos clústeres necesita cada
equipo. Columnas: `equipo`, `clusteres`.

```sql
SELECT * FROM VALUES ('finanzas', 8), ('ventas', 34), ('logistica', 20) AS t(equipo, simultaneas)
```""", ["Redondea hacia arriba con `ceil`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT equipo, ceil(simultaneas / 10) AS clusteres\nFROM VALUES ('finanzas', 8), ('ventas', 34), ('logistica', 20) AS t(equipo, simultaneas)")
b.ejercicio("s2", "Horas facturadas con auto stop", """El warehouse `adhoc` se enciende con cada consulta y se apaga 10 minutos después de terminar.
Calcula por usuario los minutos encendidos en total (ejecución + 10 minutos por consulta), con 2 decimales. Considera solo el warehouse `adhoc` y que
ninguna consulta se solapa. Columnas: `usuario`, `minutos`.""", ["Minutos por consulta = `seg_ejecucion / 60 + 10`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT usuario, ROUND(SUM(seg_ejecucion / 60 + 10), 2) AS minutos FROM b04_consultas\nWHERE warehouse = 'adhoc' GROUP BY usuario")

q = b.q
q("Warehouse", "¿Qué papel cumple un SQL warehouse?", ("Es el cómputo que ejecuta las consultas SQL.", "Lee los datos del almacenamiento y los procesa."),
  ("Es el lugar donde se almacenan las tablas.", "El almacenamiento está separado."), ("Es el catálogo donde se registran los permisos.", "Eso es Unity Catalog."), ("Es la copia de respaldo de los dashboards.", "No guarda copias."))
q("Warehouse", "¿Cuál de estos NO usa un SQL warehouse?", ("Los permisos de Unity Catalog", "Son metadatos de gobierno, no una carga de cómputo."),
  ("Los dashboards AI/BI", "Ejecutan consultas en un warehouse."), ("Las alertas de Databricks SQL", "Evalúan una consulta en un warehouse."), ("Power BI conectado por ODBC", "Se conecta a un warehouse."))
q("Tipos", "¿Qué tipo de warehouse arranca en segundos?", ("Serverless", "Típicamente entre 2 y 6 segundos."), ("Pro", "Tarda unos 4 minutos."), ("Classic", "Tarda unos 4 minutos."), ("Todos por igual", "Hay grandes diferencias."))
q("Tipos", "¿Qué función está en serverless pero no en pro ni classic?", ("Intelligent Workload Management", "Administra la cola y el escalado con IA."),
  ("Photon", "Está en los tres."), ("Ejecución de SQL", "Está en los tres."), ("Apagado automático", "Está en los tres."))
q("Tipos", "¿En qué tipos de warehouse está disponible Photon?", ("Serverless, pro y classic", "Es el motor por defecto de todos."), ("Solo serverless", "También en los demás."), ("Solo pro y serverless", "Classic también lo tiene."), ("En ninguno, solo en clústeres", "Todos lo incluyen."))
q("Tipos", "¿Cuándo recomienda la documentación un warehouse pro?", ("Cuando se necesita red personalizada en tu cuenta de nube", "Por ejemplo, para federar bases locales."),
  ("Cuando se quiere el arranque más rápido", "Ese es serverless."), ("Cuando no se quiere usar Unity Catalog", "No es un criterio."), ("Cuando solo hay consultas de menos de un segundo", "Serverless encaja mejor."))
q("Escalado", "A las 9:00, 100 usuarios abren un dashboard y las consultas quedan en cola. ¿Qué ajustas?", ("El número máximo de clústeres", "Aumenta la concurrencia."),
  ("El tamaño del clúster", "Mejora cada consulta, no la concurrencia."), ("El tiempo de auto stop", "Controla el apagado."), ("El canal Preview", "Es para probar novedades."))
q("Escalado", "Una sola consulta con joins enormes derrama datos a disco. ¿Qué ajustas?", ("El tamaño del warehouse", "Da más memoria por consulta."),
  ("El máximo de clústeres", "Una consulta se ejecuta en un solo clúster."), ("Los permisos CAN USE", "No afectan la memoria."), ("El límite de filas mostradas", "Solo cambia lo que se ve."))
q("Escalado", "¿Qué función reduce el costo de un warehouse sin uso?", ("Auto stop", "Lo apaga tras un periodo de inactividad."), ("Scaling max", "Aumenta la capacidad."), ("Channel", "Elige la versión."), ("Tags", "Ayudan a atribuir costos, no los reducen."))
q("Escalado", "Según la guía para warehouses pro y classic, ¿cuántos clústeres planearías para 30 consultas simultáneas?", ("3", "Aproximadamente uno por cada 10."), ("1", "Se quedaría corto."), ("30", "Es excesivo."), ("300", "Es excesivo."))
q("Permisos", "Un analista solo debe ejecutar consultas en un warehouse. ¿Qué permiso le das?", ("CAN USE", "Es el mínimo para ejecutar."), ("CAN MANAGE", "Permite modificar la configuración."), ("IS OWNER", "Es excesivo."), ("SELECT", "Es un privilegio sobre tablas."))
q("Permisos", "Tienes CAN USE en el warehouse, pero la consulta falla por permisos en la tabla. ¿Qué falta?", ("SELECT sobre la tabla, además de USE CATALOG y USE SCHEMA", "El permiso de cómputo y el de datos son independientes."),
  ("CAN MANAGE sobre el warehouse", "No da acceso a datos."), ("Un tamaño mayor de warehouse", "No cambia permisos."), ("Reiniciar el warehouse", "No cambia permisos."))
q("Editor", "El editor muestra «Run (1000)». ¿Qué significa?", ("Se muestran como máximo 1000 filas del resultado.", "Es un límite de visualización."),
  ("La consulta procesa solo las primeras 1000 filas de la tabla.", "Las agregaciones usan todos los datos."), ("La consulta se ejecuta 1000 veces.", "Se ejecuta una vez."), ("Hay 1000 usuarios conectados.", "No tiene relación."))
q("Editor", "¿Cómo ejecutas solo una de varias sentencias en el editor SQL?", ("Seleccionándola y pulsando Run", "Se ejecuta el texto seleccionado."), ("Borrando las demás de forma permanente", "No hace falta."), ("Creando un warehouse por sentencia", "No es necesario."), ("Convirtiéndola en alerta", "Es otra función."))
q("Editor", "Conectas un notebook a un SQL warehouse. ¿Qué celdas se ejecutan?", ("Solo SQL y Markdown", "Las celdas de Python requieren otro cómputo."), ("Solo Python", "Es al contrario."), ("Todas", "Python no se ejecuta en un warehouse."), ("Ninguna", "SQL sí se ejecuta."))
q("Editor", "¿Cómo se escribe un parámetro llamado region en una consulta?", (":region", "Es la sintaxis de marcador con nombre."), ("$region$", "No es la sintaxis."), ("@region", "Con @ mencionas tablas en Genie Code."), ("%region%", "Sirve como comodín en LIKE."))
q("Genie Code", "¿Qué comando de Genie Code explica qué hace una consulta?", ("/explain", "Describe el código."), ("/fix", "Corrige errores."), ("/doc", "Agrega comentarios."), ("/prettify", "Da formato."))
q("Genie Code", "Una celda SQL falla. ¿Cuál es la forma más directa de recibir una corrección?", ("Usar Diagnose error o /fix", "Propone un cambio que puedes aceptar."), ("Reiniciar el SQL warehouse", "No corrige la consulta."), ("Usar /findTables", "Busca tablas."), ("Crear un Genie Agent", "Es para usuarios de negocio."))
q("Genie Code", "¿Qué comando ayuda a encontrar tablas relevantes?", ("/findTables", "Busca en los metadatos de Unity Catalog."), ("/optimize", "Mejora el rendimiento."), ("/explain", "Explica código."), ("SHOW GRANTS", "Es SQL y muestra permisos."))
q("Genie Code", "¿A qué datos puede acceder Genie Code cuando lo usas?", ("A los que tú puedes ver según Unity Catalog", "Respeta tus permisos."), ("A todas las tablas del metastore", "No salta permisos."), ("Solo a tablas certificadas", "La certificación no es un requisito."), ("A ninguna tabla ni metadato", "Usa metadatos para dar contexto."))
q("Genie Code", "¿Cuál es la mejor instrucción para Genie Code?", ("Con @ventas, suma importe por región en 2026 y ordena de mayor a menor", "Nombra tabla, medida, filtro y orden."), ("Dame los datos buenos", "Es ambigua."), ("Haz un reporte", "No dice de qué."), ("Arregla todo lo de ventas rápido", "No define el resultado."))
q("Genie Code", "Genie Code genera una consulta y el total es el doble del esperado. ¿Qué haces?", ("Revisar los joins y compararla con una cifra conocida", "Un join puede multiplicar filas."), ("Confiar en el resultado, porque usa los metadatos", "Puede equivocarse."), ("Dividir el total entre dos", "No corrige la causa."), ("Aumentar el tamaño del warehouse", "No cambia el resultado."))
q("Genie Code", "¿Qué diferencia a Genie Code de un Genie Agent?", ("Genie Code ayuda a escribir código; un Genie Agent responde preguntas del negocio.", "Están dirigidos a públicos distintos."),
  ("Genie Code solo funciona en dashboards.", "También en notebooks y en el editor."), ("Un Genie Agent reemplaza a Unity Catalog.", "Lo utiliza."), ("Son dos nombres del mismo producto.", "Son productos distintos."))
q("Genie Code", "Esta consulta falla. ¿Qué corrección propondría /fix?", ("Agregar GROUP BY region", "Hay una columna sin agregar junto a SUM."), ("Cambiar SUM por COUNT", "El error seguiría."), ("Agregar ORDER BY region", "No resuelve la agregación."), ("Quitar el alias total", "El alias es válido."),
  codigo="SELECT region, SUM(importe) AS total\nFROM ventas;")
q("Warehouse", "Apagas el warehouse mientras hay tablas gestionadas creadas con él. ¿Qué pasa con ellas?", ("Permanecen disponibles para cualquier otro cómputo.", "Los datos no dependen del warehouse."),
  ("Se eliminan junto con el warehouse.", "No están dentro del warehouse."), ("Quedan bloqueadas hasta encenderlo.", "Otro cómputo puede leerlas."), ("Se convierten en tablas externas.", "No cambian de tipo."))
b.glosario(("Almacén SQL", "SQL warehouse", "Cómputo para consultas SQL"), ("Escalar en tamaño", "Scale up", "Más recursos para cada consulta"),
    ("Escalar en clústeres", "Scale out", "Más consultas a la vez"), ("Derrame a disco", "Spill", "Datos que no caben en memoria y se escriben en disco"),
    ("Cola", "Queue", "Consultas que esperan capacidad"), ("Apagado automático", "Auto stop", "Apaga el warehouse inactivo"), ("Instrucción", "Prompt", "Lo que le pides al asistente"))
b.resumen("El warehouse es cómputo; los datos viven en el almacenamiento.", "Serverless arranca en segundos e incluye Intelligent Workload Management; los tres tipos tienen Photon.",
    "Cola → más clústeres. Consulta pesada o spill → más tamaño. Inactividad → auto stop.", "CAN USE permite consultar; el acceso a los datos lo da Unity Catalog.",
    "Genie Code (antes Databricks Assistant): /explain, /fix, /optimize, /findTables. Revisa siempre el resultado.")
