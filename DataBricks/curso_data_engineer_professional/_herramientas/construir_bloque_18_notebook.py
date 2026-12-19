"""Construye el notebook de teoría del Bloque 18 · Optimización II: Query Profile, Spark UI y caché."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B18
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 18
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Seguir un **método de diagnóstico**: dónde se va el tiempo antes de cambiar nada.",
    "Leer un plan con `EXPLAIN` y el **Query Profile**, y comprobar el *pruning*.",
    "Elegir y forzar estrategias de **join** (broadcast, sort-merge, shuffle hash).",
    "Entender **AQE**, el **sesgo** (*skew*) y el **spill**, y cómo resolverlos.",
    "Distinguir la **caché de disco** de la caché de Spark.",
], [
    "Preparación del entorno",
    "Un método de diagnóstico",
    "Leer un plan: EXPLAIN",
    "Pruning: leer solo lo necesario",
    "Estrategias de join",
    "Shuffle y Adaptive Query Execution",
    "Sesgo (skew) y spill",
    "Caché de disco y caché de Spark",
    "Herramientas: Query Profile, Spark UI, logs y tablas del sistema",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b18", PREP_B18, """
La preparación crea `ventas` (600 000 filas), `clientes` (10 000) y `ventas_sesgo`, donde **el cliente 0 tiene la
mitad de las filas**. Las funciones ayudan a mirar dentro de Spark:

* `plan(df)` devuelve el texto de `df.explain()`; `estrategia_join(df)` dice qué join eligió Spark.
* `particiones(df)` cuenta las filas de cada partición física: así se ve el sesgo.
* `fijar(clave, valor)` cambia una configuración (en serverless algunas no se pueden cambiar y solo avisa).
""")

# 2
nb.md(f"""
## 2. Un método de diagnóstico

Optimizar sin medir es adivinar. El orden{sup(1)}:

1. **¿Dónde se va el tiempo?** Query Profile (SQL warehouses y serverless) o Spark UI (clusters clásicos): qué
   operador o etapa domina.
2. **¿Cuánto se lee?** Archivos y bytes leídos frente a los de la tabla: si son casi todos, falta *pruning*.
3. **¿Cuánto se mueve?** Bytes de *shuffle*: joins y agregaciones.
4. **¿Está equilibrado?** Si unas pocas tareas tardan mucho más que la mediana, hay **sesgo**.
5. **¿Cabe en memoria?** *Spill* a disco = particiones demasiado grandes.

Solo después se cambia algo: el diseño de la tabla (Bloque 17), el join, las particiones o el cómputo.

| Síntoma | Causa típica | Solución |
|---|---|---|
| Se leen casi todos los archivos | Sin pruning | Liquid clustering, estadísticas, filtros sobre columnas sin funciones |
| Mucho *shuffle* en un join | Sort-merge con una tabla pequeña | Broadcast |
| Una tarea tarda 50× la mediana | Sesgo | AQE skew join, salting, separar la clave caliente |
| *Spill (Disk)* alto | Particiones grandes | Más particiones, más memoria, filtrar antes |
| Miles de tareas de milisegundos | Demasiadas particiones o archivos pequeños | AQE coalesce, OPTIMIZE |
""" + refs([(1, "Diagnose cost and performance issues using the Spark UI", DBX + "optimizations/spark-ui-guide/")]))
casos(nb, N, "diagnostico")

# 3
nb.md(f"""
## 3. Leer un plan: EXPLAIN

`EXPLAIN` (SQL) o `df.explain()` muestran cómo Spark va a ejecutar la consulta{sup(2)}. Modos: `simple` (solo el plan
físico), `extended` (lógico y físico), `formatted` (resumen + detalle por operador), `cost`.

* Se lee **de abajo arriba**: primero el `Scan`, al final el resultado.
* En el `Scan` mira `PushedFilters` (y `PartitionFilters` si hay particiones): los filtros que llegan a la lectura.
* `Exchange` = **shuffle**. `BroadcastExchange` = se copia una tabla a todos los ejecutores.
* `AdaptiveSparkPlan isFinalPlan=false`: con AQE el plan final se decide al ejecutar (en el Query Profile o la Spark UI
  ves el definitivo).
""" + refs([(2, "EXPLAIN", DBX + "sql/language-manual/sql-ref-syntax-qry-explain")]))
nb.code('''
consulta = (spark.table(T["ventas"]).filter("fecha >= '2026-06-01'")
            .groupBy("id_cliente").agg(F.sum("monto").alias("total")))
texto = plan(consulta)
print(texto[:1800])
''')
nb.code('''
for linea in texto.splitlines():
    if any(k in linea for k in ("Filters", "Exchange", "HashAggregate")):
        print(linea.strip()[:150])
''')
nb.md("""
El filtro de fecha aparece en el `Scan` (`PushedFilters`): se aplica al leer y permite saltar archivos
por sus estadísticas. Hay **dos** `HashAggregate` (parcial antes del shuffle y final después) y un `Exchange
hashpartitioning(id_cliente)`: la agregación por cliente obliga a mover datos.
""")

# 4
nb.md("""
## 4. Pruning: leer solo lo necesario

El mejor dato es el que no se lee. Spark salta archivos (*file pruning*) con las estadísticas mín/máx de Delta y,
en joins, con **dynamic file pruning** (los valores del lado pequeño filtran los archivos del grande).

Lo que **rompe** el pruning:

* Funciones sobre la columna filtrada: `WHERE year(fecha) = 2026` o `CAST(fecha AS STRING) LIKE '2026%'` en vez de
  `fecha BETWEEN '2026-01-01' AND '2026-12-31'`.
* Datos desordenados: cada archivo contiene todos los valores (Bloque 17).
* Columnas sin estadísticas (fuera de las primeras 32).

En el Query Profile, compara **files read** con **files pruned** y **bytes read** con el tamaño de la tabla.
""")
nb.code('''
dia = "fecha = '2026-03-15'"
for t in ("ventas", "ventas_ordenadas"):
    v = spark.table(T[t])
    print(f"{t:17s} archivos: {archivos_leidos(v):2d} | con filas del {dia[9:19]}: {archivos_leidos(v.filter(dia)):2d}")
''')
nb.md("""
`archivos_leidos` cuenta los archivos de los que salen filas: lo mínimo que la consulta necesita abrir. Son los mismos
datos en 12 archivos, pero en `ventas` cada archivo tiene todas las fechas (nada que saltar) y en `ventas_ordenadas`
cada archivo cubre un rango de días, así que el mín/máx de `fecha` descarta 11 de 12. Eso es lo que consiguen
liquid clustering u `OPTIMIZE` de forma mantenida (Bloque 17).
""")

# 5
nb.md(f"""
## 5. Estrategias de join

| Estrategia | Cómo funciona | Cuándo |
|---|---|---|
| **Broadcast hash join** | La tabla pequeña se envía entera a cada ejecutor; la grande no se mueve | Una de las dos es pequeña |
| **Sort-merge join** | Shuffle de ambas por la clave, ordenar y recorrer | Dos tablas grandes (por defecto) |
| **Shuffle hash join** | Shuffle de ambas y tabla hash del lado menor por partición | Un lado mediano; evita ordenar |
| **Broadcast nested loop** | Sin condición de igualdad (`<`, `BETWEEN`) | Evitar: coste cuadrático |

* Spark hace broadcast solo cuando estima que la tabla es menor que `spark.sql.autoBroadcastJoinThreshold`
  (10 MB por defecto en Spark; Databricks y AQE usan umbrales propios en tiempo de ejecución){sup(3)}.
* Pistas (*hints*): `/*+ BROADCAST(c) */`, `/*+ SHUFFLE_MERGE(c) */`, `/*+ SHUFFLE_HASH(c) */`, o `F.broadcast(df)`.
* Forzar broadcast de una tabla grande provoca errores de memoria en el driver y en los ejecutores.
""" + refs([(3, "Join hints", DBX + "sql/language-manual/sql-ref-syntax-qry-select-hints")]))
nb.code('''
ventas, clientes = spark.table(T["ventas"]), spark.table(T["clientes"])
print("Por defecto:        ", estrategia_join(ventas.join(clientes, "id_cliente")))
print("F.broadcast:        ", estrategia_join(ventas.join(F.broadcast(clientes), "id_cliente")))
print("Pista SHUFFLE_MERGE:", estrategia_join(ventas.join(clientes.hint("shuffle_merge"), "id_cliente")))
print("Pista SHUFFLE_HASH: ", estrategia_join(ventas.join(clientes.hint("shuffle_hash"), "id_cliente")))
print("Sin igualdad:       ", estrategia_join(ventas.join(clientes, ventas.id_cliente < clientes.id_cliente)))
''')
nb.code('''
r1, t1 = cronometrar(lambda: ventas.join(F.broadcast(clientes), "id_cliente").groupBy("ciudad").count().collect())
r2, t2 = cronometrar(lambda: ventas.join(clientes.hint("shuffle_merge"), "id_cliente").groupBy("ciudad").count().collect())
print(f"Broadcast: {t1} s | Sort-merge: {t2} s | mismo resultado: {sorted(r1) == sorted(r2)}")
''')
nb.md("""
"Por defecto" ya sale broadcast: `clientes` mide unos cientos de KB, por debajo del umbral. Los tiempos varían entre ejecuciones y entornos (y en local la diferencia es pequeña), pero el resultado es el mismo:
la estrategia cambia **cómo** se ejecuta, nunca **qué** devuelve.
""")
casos(nb, N, "joins")

# 6
nb.md(f"""
## 6. Shuffle y Adaptive Query Execution

El *shuffle* redistribuye los datos por clave entre ejecutores (joins, `groupBy`, `distinct`, ventanas). Es la
operación más cara: escribe a disco y viaja por la red. `spark.sql.shuffle.partitions` (200 por defecto) fija cuántas
particiones salen.

**AQE** (*Adaptive Query Execution*, activo por defecto) reoptimiza **durante** la ejecución con los tamaños
reales{sup(4)}:

* **Coalesce**: junta particiones de shuffle pequeñas (200 particiones de pocos KB → unas pocas).
* **Cambio de join**: pasa de sort-merge a broadcast si un lado resultó pequeño.
* **Skew join**: parte las particiones sesgadas en trozos.

Con `spark.sql.shuffle.partitions = auto` (Databricks) el número inicial también se elige solo.
""" + refs([(4, "Adaptive query execution", DBX + "optimizations/aqe")]))
nb.code('''
fijar("spark.sql.shuffle.partitions", 200)
agregado = spark.table(T["ventas"]).groupBy("id_cliente").agg(F.sum("monto").alias("total"))
for aqe in ("false", "true"):
    fijar("spark.sql.adaptive.enabled", aqe)
    p = particiones(agregado)
    print(f"AQE={aqe:5s} → {len(p):3d} particiones de salida, {min(p)}-{max(p)} filas cada una")
fijar("spark.sql.adaptive.enabled", "true")
''')
nb.md("""
Sin AQE salen las 200 particiones fijas, cada una con unas pocas decenas de filas. Con AQE, Spark ve que son
diminutas y las junta. (En serverless no se puede desactivar AQE: verás el aviso y el mismo resultado dos veces.)
""")

# 7
nb.md("""
## 7. Sesgo (skew) y spill

**Sesgo**: una clave tiene muchas más filas que las demás (un cliente mayorista, valores `NULL`, un país). Su
partición la procesa **una sola tarea** mientras las demás ya terminaron. En la Spark UI: *max* de duración o de
*shuffle read* muy por encima de la mediana.

Soluciones, de menos a más esfuerzo:

1. **AQE skew join** (`spark.sql.adaptive.skewJoin.enabled`, activo por defecto): parte la partición grande.
2. Filtrar `NULL` antes del join si no se necesitan.
3. Procesar la clave caliente por separado (broadcast para ella, join normal para el resto) y unir.
4. **Salting**: añadir un número aleatorio a la clave para repartirla en N particiones (y replicar N veces el otro
   lado).

**Spill**: cuando una partición no cabe en la memoria de ejecución, Spark escribe a disco (*Spill (Memory)* /
*Spill (Disk)* en la Spark UI). Se reduce con más particiones, menos datos antes del shuffle o nodos con más
memoria.
""")
nb.code('''
fijar("spark.sql.shuffle.partitions", 8)
por_clave = spark.table(T["ventas_sesgo"]).repartition(8, "id_cliente")
p = particiones(por_clave)
print("Filas por partición (por id_cliente):", p)
print(f"La mayor tiene {max(p) / (sum(p) / len(p)):.1f} veces la media")
''')
nb.code('''
# Salting: la clave caliente se reparte en 32 "sub-claves"
con_sal = (spark.table(T["ventas_sesgo"])
           .withColumn("sal", F.when(F.col("id_cliente") == 0, F.col("id_venta") % 32).otherwise(F.lit(0)))
           .repartition(8, "id_cliente", "sal"))
p = particiones(con_sal)
print("Con salting:", p, f"| mayor/media = {max(p) / (sum(p) / len(p)):.1f}")
''')
nb.md("""
La partición más grande pasa de unas 4,5 veces la media a unas 2 (el hash hace que algunas sub-claves caigan en la
misma partición; con más sub-claves o más particiones se reparte mejor). Para agregar con salting se hace en **dos pasos**: primero por `(id_cliente, sal)` y luego por `id_cliente`. Para un
join, el otro lado se replica con cada valor de `sal`. Con AQE, el skew join suele resolverlo sin tocar el código: el
salting queda para los casos que AQE no cubre (por ejemplo agregaciones o ventanas sesgadas).
""")

# 8
nb.md(f"""
## 8. Caché de disco y caché de Spark

| | Caché de disco (*disk cache*) | Caché de Spark (`cache()` / `persist()`) |
|---|---|---|
| Qué guarda | Copias de los archivos Parquet/Delta remotos en el SSD local | El resultado de un DataFrame en memoria/disco |
| Cómo se activa | Automática en SQL warehouses, serverless y tipos de instancia compatibles (`spark.databricks.io.cache.enabled`) | Manual, y se materializa con una acción |
| Cambios en la tabla | Se detectan: lee los archivos nuevos | **No** los ve: datos viejos |
| Serverless | Sí | **No** soportada |

* La caché de disco acelera **lecturas repetidas** de las mismas tablas sin hacer nada{sup(5)}.
* `cache()` solo compensa si un DataFrame se **reutiliza varias veces** en la misma sesión de un cluster clásico.
  Libera con `unpersist()`.
* Además, los SQL warehouses tienen **caché de resultados**: la misma consulta sobre datos sin cambios devuelve el
  resultado guardado.
""" + refs([(5, "Optimize performance with caching on Databricks", DBX + "optimizations/disk-cache")]))
nb.code('''
filtrado = spark.table(T["ventas"]).filter("monto > 300")
try:
    filtrado.cache()
    _, t1 = cronometrar(filtrado.count)   # materializa la caché
    _, t2 = cronometrar(filtrado.count)   # ya sale de memoria
    print(f"Nivel: {filtrado.storageLevel} | 1.ª: {t1} s | 2.ª: {t2} s")
    filtrado.unpersist()
except Exception as e:
    print("cache() no está disponible en este cómputo (serverless):", type(e).__name__)
''')
casos(nb, N, "cache")

# 9
nb.md(f"""
## 9. Herramientas: Query Profile, Spark UI, logs y tablas del sistema

* **Query Profile** (SQL warehouses, serverless y notebooks en serverless): árbol de operadores con tiempo, filas,
  archivos y bytes leídos, *files pruned*, *spill* y *shuffle*. Se abre desde el historial de consultas{sup(6)}.
* **Spark UI** (clusters clásicos): *Jobs* → *Stages* (tareas, duración mín/mediana/máx, *shuffle read/write*,
  *spill*) → *SQL / DataFrame* (plan con métricas reales) → *Executors* (memoria, GC) → *Storage* (lo cacheado).
* **Logs del cluster**: driver (stdout, stderr, log4j) y ejecutores; *event log* del cluster (escalado, terminaciones).
  Se pueden enviar a un volumen o a almacenamiento (*cluster log delivery*).
* **Tablas del sistema**: `system.query.history` (duración, bytes leídos, quién) y `system.compute.*` (Bloque 16).
""" + refs([(6, "Query profile", DBX + "sql/user/queries/query-profile")]))
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql("""
            SELECT executed_by, total_duration_ms, read_bytes, LEFT(statement_text, 60) AS consulta
            FROM system.query.history ORDER BY total_duration_ms DESC LIMIT 5""").show(truncate=False)
    except Exception as e:
        print("Sin acceso a system.query.history:", type(e).__name__)
else:
    print("En local: la Spark UI está en", spark.sparkContext.uiWebUrl)
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Medir antes de cambiar: Query Profile o Spark UI.
* Filtros sobre la columna tal cual, sin funciones, para no romper el pruning.
* Dejar AQE activo; broadcast solo para tablas pequeñas.
* Confiar en la caché de disco; `cache()` solo para reutilizaciones en clusters clásicos.

**❌ Malas prácticas**

* Escalar el cluster sin diagnosticar.
* `cache()` por costumbre, o sobre tablas que cambian.
* Forzar `BROADCAST` sobre tablas grandes.
* `collect()` de millones de filas al driver.

**🎯 Tips para el examen**

* `Exchange` = shuffle; `BroadcastExchange` = broadcast; plan de abajo arriba.
* Broadcast < `autoBroadcastJoinThreshold`; pistas `BROADCAST`, `SHUFFLE_MERGE`, `SHUFFLE_HASH`.
* AQE: coalesce, cambio a broadcast, skew join.
* Skew → una tarea mucho más lenta; spill → particiones que no caben en memoria.
* Disk cache automática y consciente de cambios; `cache()` no en serverless.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Llega el filtro al Scan?", """
Compara los `PushedFilters` del plan de `ventas` filtrada con `fecha = '2026-03-15'` y con `year(fecha) = 2026`: ¿en
cuál llega a la lectura un filtro con un valor que permita saltar archivos?
""", """
Con `fecha = '2026-03-15'` llega `EqualTo(fecha, ...)`, que se compara con el mín/máx de cada archivo. Con
`year(fecha)` solo llega `IsNotNull(fecha)`: la función se evalúa después de leer y no se salta nada. Reescríbelo como
`fecha BETWEEN '2026-01-01' AND '2026-12-31'`.
""", '''
for f in ("fecha = '2026-03-15'", "year(fecha) = 2026"):
    lineas = [l.strip() for l in plan(spark.table(T["ventas"]).filter(f)).splitlines() if "PushedFilters" in l]
    print(f"{f:22s} →", lineas[0][:120] if lineas else "sin PushedFilters")
''')
resuelto(nb, "🟡", 2, "Join con pista en SQL", """
Escribe en SQL el join de `ventas` con `clientes` forzando broadcast de `clientes` y comprueba la estrategia.
""", """
La pista va justo después de `SELECT`, con el alias de la tabla que se envía.
""", '''
df = spark.sql(f"""SELECT /*+ BROADCAST(c) */ c.ciudad, SUM(v.monto) AS total
                  FROM {T['ventas']} v JOIN {T['clientes']} c USING (id_cliente) GROUP BY c.ciudad""")
print(estrategia_join(df))
''')
resuelto(nb, "🔴", 3, "Separar la clave caliente", """
Calcula el total por cliente de `ventas_sesgo` procesando el cliente 0 por separado y uniendo con `unionByName`.
Comprueba que coincide con el `groupBy` directo.
""", """
El grupo caliente se agrega solo (una agregación global, sin shuffle por clave) y el resto con el `groupBy` normal:
ninguna tarea recibe la mitad de los datos.
""", '''
s = spark.table(T["ventas_sesgo"])
caliente = s.filter("id_cliente = 0").agg(F.sum("monto").alias("total")).withColumn("id_cliente", F.lit(0).cast("long"))
resto = s.filter("id_cliente <> 0").groupBy("id_cliente").agg(F.sum("monto").alias("total"))
separado = resto.unionByName(caliente)
directo = s.groupBy("id_cliente").agg(F.sum("monto").alias("total"))
print("Filas:", separado.count(), "| ¿iguales?", separado.exceptAll(directo).count() == 0)
''')
resuelto(nb, "🟣", 4, "Agregación con salting en dos pasos", """
Calcula el total por cliente de `ventas_sesgo` con salting (8 sub-claves para todos) en dos pasos y comprueba que
coincide con el directo (redondea a 2 decimales para comparar).
""", """
Paso 1: `groupBy(id_cliente, sal)` reparte la clave caliente en 8 tareas. Paso 2: `groupBy(id_cliente)` suma 8
subtotales por cliente, que es barato.
""", '''
s = spark.table(T["ventas_sesgo"]).withColumn("sal", F.col("id_venta") % 8)
paso1 = s.groupBy("id_cliente", "sal").agg(F.sum("monto").alias("parcial"))
paso2 = paso1.groupBy("id_cliente").agg(F.round(F.sum("parcial"), 2).alias("total"))
directo = spark.table(T["ventas_sesgo"]).groupBy("id_cliente").agg(F.round(F.sum("monto"), 2).alias("total"))
print("¿iguales?", paso2.exceptAll(directo).count() == 0)
''')

nb.md("Limpieza:")
nb.code('''
fijar("spark.sql.shuffle.partitions", 8 if not EN_DATABRICKS else "auto")
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Primero medir: dónde se va el tiempo, cuánto se lee, cuánto se mueve, si está equilibrado y si cabe en memoria.",
    "El plan se lee de abajo arriba: filtros en el Scan, Exchange = shuffle.",
    "Broadcast para tablas pequeñas; sort-merge para dos grandes; pistas para forzar.",
    "AQE junta particiones, cambia joins y parte el sesgo; salting o separar la clave caliente si no basta.",
    "Caché de disco automática y consciente de cambios; cache() solo para reutilizar en clusters clásicos.",
])
nb.guardar(notebook_teoria(N))
