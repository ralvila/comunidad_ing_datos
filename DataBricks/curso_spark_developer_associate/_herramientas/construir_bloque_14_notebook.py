"""Construye el notebook de teoría del Bloque 14 · Arquitectura de ejecución."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_arquitectura_ejecucion" / "B14_teoria_arquitectura_ejecucion.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 14 · Arquitectura de ejecución

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio-avanzado (requiere los Bloques 2 y 5 a 13)
**Tiempo estimado:** 3-4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Seguir el camino de una consulta por el optimizador **Catalyst**: plan lógico, plan optimizado y plan físico.
2. Leer la salida de `explain()` en sus distintos modos y reconocer los operadores importantes.
3. Distinguir transformaciones **estrechas** y **anchas** en el plan (el operador `Exchange`).
4. Controlar las **particiones**: al leer, en los shuffles, con `repartition`, `coalesce` y `repartitionByRange`.
5. Entender qué hace **Adaptive Query Execution (AQE)** y cuándo actúa.

Cubre parte de **Apache Spark Architecture and Components (20 %)** y de **Troubleshooting and Tuning (10 %)**.

## 📚 Contenido

1. Preparación del entorno
2. De tu código al plan: Catalyst
3. Plan lógico: lo que Catalyst optimiza
4. Plan físico: operadores y cómo leerlos
5. Modos de `explain()`
6. Particiones: al leer, al barajar y a mano
7. `repartition`, `coalesce` y `repartitionByRange`
8. Adaptive Query Execution (AQE)
9. Optimización basada en costes (CBO)
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
import io
import re
from contextlib import redirect_stdout

from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")


def plan_texto(df, modo="extended"):
    """Devuelve como texto lo que imprime df.explain(mode=modo)."""
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain(mode=modo)
    return b.getvalue()


def seccion(texto, nombre):
    """Extrae una sección ('Parsed Logical Plan', 'Analyzed Logical Plan', ...) de explain('extended')."""
    m = re.search(rf"== {nombre} ==\\n(.*?)(?=\\n== |\\Z)", texto, re.S)
    return m.group(1).strip() if m else ""


def cambiar_conf(clave, valor):
    """Intenta cambiar una configuración; en entornos gestionados algunas no se pueden cambiar."""
    try:
        spark.conf.set(clave, valor)
        return True
    except Exception as e:
        print(f"⚠️ No se pudo cambiar {clave} en este entorno ({type(e).__name__}).")
        return False


def particiones(df):
    """Número de particiones con datos, sin usar df.rdd (que no existe en Spark Connect)."""
    return df.select(F.spark_partition_id().alias("p")).distinct().count()


print("Utilidades listas: plan_texto, seccion, cambiar_conf, particiones")
''')

nb.md(f"""
## 2. De tu código al plan: Catalyst

Da igual que escribas SQL, Python o Scala: todo termina en el optimizador **Catalyst**{sup(1)}, que trabaja en cuatro
fases:

| Fase | Qué produce | Qué hace |
|---|---|---|
| 1. **Análisis** | Plan lógico **analizado** | Resuelve nombres de columnas y tablas con el catálogo; comprueba tipos. Aquí aparecen los `AnalysisException` |
| 2. **Optimización lógica** | Plan lógico **optimizado** | Aplica reglas: empujar filtros, podar columnas, plegar constantes, combinar filtros... |
| 3. **Planificación física** | Plan **físico** | Elige algoritmos concretos (tipo de join, agregación) usando estadísticas y costes |
| 4. **Generación de código** | Bytecode Java | *Whole-stage codegen* (Tungsten) compila varios operadores en una sola función |

Antes de la fase 1 existe el **plan sin resolver** (*parsed/unresolved*): la consulta tal y como la escribiste, sin
comprobar que las columnas existen.

> 💡 Por eso una transformación con una columna que no existe falla **al definirla** (análisis), no al ejecutar una
> acción: el análisis es inmediato aunque la ejecución sea perezosa. En Spark Connect el error puede aparecer al
> primer uso del DataFrame (por ejemplo, al pedir su esquema o al ejecutar una acción).

En **Databricks**, el plan físico puede ejecutarse con **Photon**, un motor vectorizado en C++. Los operadores
aparecen con el prefijo `Photon` (`PhotonScan`, `PhotonGroupingAgg`, `PhotonShuffleExchangeSink`...).
""" + refs([(1, "Databricks blog: Deep Dive into Spark SQL's Catalyst Optimizer",
             "https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html")]))

nb.md(f"""
## 3. Plan lógico: lo que Catalyst optimiza

Con `explain(mode="extended")` vemos los cuatro planes. Escribamos a propósito una consulta "mal hecha" para ver
cómo la arregla Catalyst{sup(2)}:

* Dos `filter` seguidos → **CombineFilters**: un solo filtro con `AND`.
* `F.lit(2) * F.lit(3)` → **ConstantFolding**: se calcula una vez, al planificar (`6`).
* Seleccionamos muchas columnas y luego solo usamos dos → **ColumnPruning**: se leen solo las necesarias.
* El filtro va después del `select` → **PushDownPredicates**: el filtro baja hacia la fuente de datos.
""" + refs([(2, "Código fuente de Catalyst: reglas del optimizador (Optimizer.scala)",
             "https://github.com/apache/spark/blob/master/sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala")]))
nb.code('''
consulta = (ventas
            .select("id_venta", "canal", "cantidad", "precio_unitario", "descuento", "metodo_pago")
            .withColumn("factor", F.lit(2) * F.lit(3))
            .filter(F.col("canal") == "app")
            .filter(F.col("cantidad") > 3)
            .select("id_venta", "factor"))

texto = plan_texto(consulta, "extended")
analizado = seccion(texto, "Analyzed Logical Plan")
optimizado = seccion(texto, "Optimized Logical Plan")
print("Nodos Filter en el plan analizado: ", len(re.findall(r"\\bFilter\\b", analizado)))
print("Nodos Filter en el plan optimizado:", len(re.findall(r"\\bFilter\\b", optimizado)))
print("¿Constante plegada (6 AS factor)?  ", "6 AS factor" in optimizado)
fisico_q = seccion(texto, "Physical Plan")
lectura = re.search(r"ReadSchema: (struct<[^>]*>)", fisico_q)
print("Columnas que lee el plan físico:   ", lectura.group(1) if lectura else "(este motor no muestra ReadSchema)")
print()
print("== Plan lógico optimizado ==")
print(optimizado)
''')
nb.md("""
👆 En el plan optimizado verás un único `Filter` con las dos condiciones (y un `isnotnull` añadido por Catalyst) y la
constante `6` ya calculada. La poda de columnas se ve en el **plan físico**: `ReadSchema` solo contiene `id_venta`,
`canal` y `cantidad`, aunque en el plan lógico la `Relation` siga listando todas las columnas del archivo.
""")

nb.md(f"""
## 4. Plan físico: operadores y cómo leerlos

El plan físico se lee **de abajo hacia arriba** (de los datos al resultado). Operadores frecuentes{sup(3)}:

| Operador | Qué hace | ¿Shuffle? |
|---|---|---|
| `FileScan parquet` / `PhotonScan` | Lee archivos; muestra `PushedFilters`, `ReadSchema` | No |
| `Filter`, `Project` | Filtra filas, calcula/selecciona columnas | No |
| `HashAggregate (partial_...)` | Agregación parcial **antes** del shuffle (como un combiner) | No |
| `Exchange hashpartitioning` | **Shuffle** por clave (groupBy, join) | **Sí** |
| `Exchange rangepartitioning` | Shuffle por rangos (`orderBy`) | **Sí** |
| `Exchange SinglePartition` | Lleva todo a una partición (por ejemplo, una ventana sin `partitionBy`) | **Sí** |
| `BroadcastExchange` + `BroadcastHashJoin` | Copia la tabla pequeña a todos los ejecutores | No (de la tabla grande) |
| `SortMergeJoin` | Join de dos tablas grandes: shuffle + orden en ambos lados | **Sí** |
| `Sort` | Ordena dentro de cada partición | No |
| `AdaptiveSparkPlan` | La raíz cuando AQE está activo | — |

* Un `Exchange` marca una **frontera de stage**: las transformaciones **estrechas** (filter, select) no lo
  necesitan; las **anchas** (groupBy, join, orderBy, distinct, repartition) sí.
* Los asteriscos `*(1)`, `*(2)` indican **whole-stage codegen**: los operadores con el mismo número se compilan
  juntos en una función. (Photon no los muestra: tiene su propio motor).
""" + refs([(3, "Spark SQL: EXPLAIN", DOCS + "sql-ref-syntax-qry-explain.html")]))
nb.code('''
agregado = (ventas.filter(F.col("cantidad") > 1)
                  .groupBy("canal")
                  .agg(F.sum("cantidad").alias("unidades"))
                  .orderBy(F.desc("unidades")))
fisico = plan_texto(agregado, "simple")
print(fisico)
print("Shuffles por clave (hashpartitioning): ", fisico.count("hashpartitioning("))
print("Shuffles por rango (rangepartitioning):", fisico.count("rangepartitioning("))
''')
nb.md("""
👆 De abajo arriba: lectura → filtro → agregación **parcial** en cada partición → `Exchange hashpartitioning(canal)`
→ agregación **final** → `Exchange rangepartitioning` para ordenar → `Sort`. Dos shuffles, tres stages.
""")

nb.md(f"""
## 5. Modos de `explain()`

| Llamada | Muestra |
|---|---|
| `df.explain()` o `mode="simple"` | Solo el plan físico |
| `df.explain(True)` o `mode="extended"` | Plan sin resolver, analizado, optimizado y físico |
| `mode="formatted"` | Plan físico resumido + detalle numerado de cada operador (el más legible) |
| `mode="cost"` | Plan lógico optimizado con estadísticas (tamaño estimado, filas) si existen |
| `mode="codegen"` | El código Java generado (solo motores con codegen) |

En SQL: `EXPLAIN`, `EXPLAIN EXTENDED`, `EXPLAIN FORMATTED`, `EXPLAIN COST`, `EXPLAIN CODEGEN`{sup(4)}.
""" + refs([(4, "PySpark API: DataFrame.explain", API + "DataFrame.explain.html")]))
nb.code('''
agregado.explain(mode="formatted")
''')
nb.code('''
print(seccion(plan_texto(agregado, "cost"), "Optimized Logical Plan")[:800])
''')

nb.md(f"""
## 6. Particiones: al leer, al barajar y a mano

Una **partición** es un trozo de los datos que procesa **una tarea**. El número de particiones decide el paralelismo.

| Momento | Quién decide | Configuración clave |
|---|---|---|
| **Al leer archivos** | Tamaño de los archivos | `spark.sql.files.maxPartitionBytes` = **128 MB**{sup(5)} (y `openCostInBytes` = 4 MB) |
| **Tras un shuffle** | Configuración (y AQE) | `spark.sql.shuffle.partitions` = **200** |
| **A mano** | Tú | `repartition`, `coalesce`, `repartitionByRange` |

* **Pocas particiones** → poco paralelismo, tareas enormes, riesgo de falta de memoria y derrames a disco (*spill*).
* **Demasiadas** → tareas diminutas, sobrecarga de planificación y archivos pequeños al escribir.
* Regla práctica: particiones de **100-200 MB** y al menos **2-3 tareas por núcleo**.

> 💡 En Spark Connect no existe `df.rdd.getNumPartitions()`. Para contar particiones con datos usamos
> `F.spark_partition_id()` (función `particiones()` de la preparación).
""" + refs([(5, "Spark SQL Performance Tuning: otras opciones de configuración", DOCS + "sql-performance-tuning.html#other-configuration-options")]))
nb.code('''
print("Particiones al leer el Parquet de ventas:", particiones(ventas))
try:
    print("spark.sql.shuffle.partitions =", spark.conf.get("spark.sql.shuffle.partitions"))
    print("spark.sql.files.maxPartitionBytes =", spark.conf.get("spark.sql.files.maxPartitionBytes"))
except Exception as e:
    print("No se pueden leer estas configuraciones aquí:", type(e).__name__)

por_particion = (ventas.repartition(4)
                       .groupBy(F.spark_partition_id().alias("particion")).count().orderBy("particion"))
por_particion.show()
''')

nb.md(f"""
## 7. `repartition`, `coalesce` y `repartitionByRange`

| Método | ¿Shuffle? | Puede subir particiones | Cómo reparte | Uso típico |
|---|---|---|---|---|
| `repartition(n)` | **Sí** | Sí | Round-robin: tamaños **uniformes** | Aumentar paralelismo, equilibrar |
| `repartition(n, "col")` / `repartition("col")` | **Sí** | Sí | Hash de la columna: misma clave → misma partición | Preparar joins/escrituras por clave |
| `coalesce(n)` | **No** | **No** (si pides más, se queda igual) | Junta particiones vecinas: puede quedar **desigual** | Reducir particiones antes de escribir |
| `repartitionByRange(n, "col")` | **Sí** | Sí | Rangos ordenados de la columna (por muestreo) | Datos ordenados por rango, escrituras ordenadas |

Las tres son **transformaciones** (perezosas){sup(6)}.

> ⚠️ `coalesce(1)` antes de escribir produce **un solo archivo**, pero obliga a que **una sola tarea** haga todo el
> trabajo de la última etapa. Úsalo solo con datos pequeños.
""" + refs([(6, "PySpark API: DataFrame.coalesce", API + "DataFrame.coalesce.html")]))
nb.code('''
r8 = ventas.repartition(8)
print("repartition(8):              ", particiones(r8))
print("repartition(8).coalesce(3):  ", particiones(r8.coalesce(3)))
print("repartition(8).coalesce(16): ", particiones(r8.coalesce(16)), "← coalesce no puede subir")

print("¿repartition genera Exchange?", "Exchange" in plan_texto(r8, "simple"))
print("¿coalesce genera Exchange?   ", "Exchange" in plan_texto(ventas.coalesce(1), "simple"))

por_canal = ventas.repartition(6, "canal")
print("repartition(6, 'canal') → particiones con datos:", particiones(por_canal), "(solo hay 3 canales)")
''')
nb.md("""
👆 Con `repartition(n, "canal")` todas las filas de un mismo canal van a la **misma partición**. Como solo hay 3
canales, como mucho 3 de las 6 particiones tendrán datos: el resto quedan vacías. Y como la partición se elige con
`hash(canal) % n`, dos canales distintos pueden caer en la misma partición. Esto es el germen del **sesgo**
(*skew*) que veremos en el Bloque 15.
""")

nb.md(f"""
## 8. Adaptive Query Execution (AQE)

Catalyst decide el plan **antes** de ejecutar, con estimaciones. **AQE** (activo por defecto desde Spark 3.2) vuelve
a optimizar **durante** la ejecución, aprovechando las estadísticas reales de cada shuffle terminado{sup(7)}:

| Función de AQE | Qué hace | Configuración |
|---|---|---|
| **Fusionar particiones** de shuffle | Junta particiones pequeñas tras un shuffle (por ejemplo, de 200 a 5) | `spark.sql.adaptive.coalescePartitions.enabled`, `advisoryPartitionSizeInBytes` (64 MB) |
| **Cambiar la estrategia de join** | Convierte un sort-merge join en broadcast join si un lado resultó pequeño | `spark.sql.adaptive.autoBroadcastJoinThreshold` |
| **Optimizar joins sesgados** | Divide las particiones gigantes en trozos | `spark.sql.adaptive.skewJoin.enabled`, `skewedPartitionFactor` (5), `skewedPartitionThresholdInBytes` (256 MB) |

* Interruptor general: `spark.sql.adaptive.enabled` (`true` por defecto).
* En el plan: la raíz es `AdaptiveSparkPlan isFinalPlan=false` **antes** de ejecutar; tras ejecutar una acción,
  `isFinalPlan=true` y operadores como `AQEShuffleRead coalesced`.
* Una partición es **sesgada** si es mayor que `skewedPartitionFactor` × la mediana **y** mayor que
  `skewedPartitionThresholdInBytes`.
""" + refs([(7, "Spark SQL Performance Tuning: Adaptive Query Execution", DOCS + "sql-performance-tuning.html#adaptive-query-execution")]))
nb.code('''
resumen = ventas.groupBy("metodo_pago").agg(F.count("*").alias("n"))
antes = plan_texto(resumen, "simple")
resumen.collect()                                   # ejecutamos: AQE ve las estadísticas reales
despues = plan_texto(resumen, "simple")
print("Antes de ejecutar  → isFinalPlan=true:", "isFinalPlan=true" in antes)
print("Después de ejecutar → isFinalPlan=true:", "isFinalPlan=true" in despues)
print("Particiones del resultado:", particiones(resumen),
      "(muchas menos que spark.sql.shuffle.partitions: AQE fusionó las particiones pequeñas)")
''')
nb.md("""
👆 En Spark local verás `AQEShuffleRead coalesced` en el plan final. En Databricks serverless el plan muestra
operadores de Photon y la idea es la misma. Si `isFinalPlan` sigue en `false` en tu entorno, es porque el plan se
vuelve a calcular para el `explain` en lugar de reutilizar la ejecución anterior.
""")

nb.md(f"""
## 9. Optimización basada en costes (CBO)

Además de reglas fijas, Catalyst puede usar **estadísticas** de las tablas (número de filas, tamaño, valores
distintos por columna) para elegir, por ejemplo, el **orden de los joins** o si una tabla es lo bastante pequeña
para un broadcast{sup(8)}.

```sql
ANALYZE TABLE ventas COMPUTE STATISTICS                         -- filas y tamaño
ANALYZE TABLE ventas COMPUTE STATISTICS FOR COLUMNS canal, cantidad   -- estadísticas por columna
```

* `spark.sql.cbo.enabled` activa el CBO (desactivado por defecto en Spark; Databricks lo gestiona por ti).
* Con AQE, muchas decisiones se corrigen en tiempo de ejecución aunque las estadísticas no estén al día.
""" + refs([(8, "Spark SQL: ANALYZE TABLE", DOCS + "sql-ref-syntax-aux-analyze-table.html")]))

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Lee el plan con `explain("formatted")` antes de optimizar a ciegas.
* Cuenta los `Exchange`: cada uno es un shuffle (red + disco).
* Deja AQE activado; ajusta `spark.sql.shuffle.partitions` cuando los datos son muy pequeños o muy grandes.
* Usa `coalesce` para **reducir** particiones (sin shuffle) y `repartition` para **aumentar** o equilibrar.
* Filtra y selecciona pronto: Catalyst lo empuja, pero un código claro ayuda a todos.

### ❌ Malas prácticas

* `coalesce(1)` o `repartition(1)` con datos grandes.
* `repartition` "por si acaso" antes de cada operación: añade shuffles innecesarios.
* Usar una columna con pocos valores distintos para `repartition("col")` con muchas particiones (particiones vacías).
* Desactivar AQE sin un motivo medido.

### 💡 Tips para el examen

* Catalyst: análisis → optimización lógica → planificación física → generación de código.
* `explain(True)` muestra los 4 planes; `formatted` es el más legible.
* `Exchange` = shuffle = frontera de stage. Transformaciones anchas: groupBy, join (sin broadcast), orderBy, distinct, repartition.
* `coalesce` no hace shuffle y no puede aumentar particiones; `repartition` siempre hace shuffle.
* `spark.sql.shuffle.partitions` = 200; `spark.sql.files.maxPartitionBytes` = 128 MB.
* AQE: fusiona particiones, cambia a broadcast join, divide particiones sesgadas.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Estrecha o ancha?

Para cada consulta, decide si necesita shuffle comprobando si su plan físico contiene `Exchange`:
(a) `filter` + `select`, (b) `groupBy("canal").count()`, (c) `orderBy("cantidad")`, (d) `union` de dos filtros,
(e) `distinct()` sobre `canal`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`filter`, `select` y `union` son **estrechas**: cada partición de salida depende de una sola de entrada. `groupBy`,
`orderBy` y `distinct` son **anchas**: necesitan reunir filas de muchas particiones, así que aparece un `Exchange`.
</details>""")
nb.code('''
consultas = {
    "a) filter + select": ventas.filter("cantidad > 2").select("canal"),
    "b) groupBy + count": ventas.groupBy("canal").count(),
    "c) orderBy": ventas.orderBy("cantidad"),
    "d) union": ventas.filter("canal = 'app'").union(ventas.filter("canal = 'web'")),
    "e) distinct": ventas.select("canal").distinct(),
}
for nombre, df in consultas.items():
    print(f"{nombre:20} → shuffle: {'Exchange' in plan_texto(df, 'simple')}")
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Reparto de filas

Reparte `ventas` en 5 particiones con `repartition(5)` y, por otro lado, con `repartition(5, "canal")`. Muestra
cuántas filas tiene cada partición en ambos casos. ¿Cuál está más equilibrado y por qué?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`repartition(5)` usa round-robin: 4 000 filas por partición. `repartition(5, "canal")` usa `hash(canal) % 5`: cada
canal entero va a una partición, así que como mucho 3 particiones tienen datos. Con nuestros datos ocurre el caso
extremo: **los tres canales caen en la misma partición** y una sola tarea procesa las 20 000 filas. Así nace el sesgo.
</details>""")
nb.code('''
filas = lambda df: [tuple(r) for r in df.groupBy(F.spark_partition_id().alias("p")).count().orderBy("p").collect()]
print("round-robin :", filas(ventas.repartition(5)))
print("hash(canal) :", filas(ventas.repartition(5, "canal")))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Encontrar las optimizaciones en el plan

Para `clientes.select("nombre", "pais", "edad").filter("edad >= 18").filter("pais = 'Chile'").select("nombre")`,
extrae del plan `extended`: (a) cuántos `Filter` hay en el plan analizado y en el optimizado, y (b) qué columnas
lee la relación en el plan optimizado.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El plan analizado conserva los dos `Filter` tal como los escribimos. En el optimizado, **CombineFilters** los une.
**ColumnPruning** se ve en el plan físico: `ReadSchema` solo pide `nombre`, `edad` y `pais` de las 9 columnas del CSV.
</details>""")
nb.code('''
q = clientes.select("nombre", "pais", "edad").filter("edad >= 18").filter("pais = 'Chile'").select("nombre")
t = plan_texto(q, "extended")
an, op = seccion(t, "Analyzed Logical Plan"), seccion(t, "Optimized Logical Plan")
print("Filter analizado:", len(re.findall(r"\\bFilter\\b", an)), "| Filter optimizado:", len(re.findall(r"\\bFilter\\b", op)))
print(op)
lectura = re.search(r"ReadSchema: (struct<[^>]*>)", seccion(t, "Physical Plan"))
print("ReadSchema:", lectura.group(1) if lectura else "(no se muestra en este motor)")
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · El plan de un join, antes y después

Une `ventas` con `clientes` por `id_cliente` (pista `merge` para forzar un join con shuffle), agrega por `pais` y
ordena por número de ventas. (a) Cuenta en el plan inicial los shuffles por hash y por rango. (b) Ejecuta la consulta
y comprueba si el plan pasó a `isFinalPlan=true`. (c) Repite con `F.broadcast(clientes)`: ¿cuántos shuffles por
hash quedan?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con la pista `merge` hay **3** `hashpartitioning`: los dos lados del join por `id_cliente` y la agregación por `pais`.
El `orderBy` añade **1** `rangepartitioning`. Con `F.broadcast`, los lados del join ya no se barajan y solo queda
el shuffle de la agregación (**1**). Menos shuffles = menos red y disco.
</details>""")
nb.code('''
def shuffles(df):
    p = plan_texto(df, "simple")
    return p.count("hashpartitioning("), p.count("rangepartitioning(")


con_merge = (ventas.join(clientes.hint("merge"), "id_cliente")
                   .groupBy("pais").count().orderBy(F.desc("count")))
print("merge     → (hash, rango):", shuffles(con_merge))
con_merge.collect()
print("¿isFinalPlan=true tras ejecutar?", "isFinalPlan=true" in plan_texto(con_merge, "simple"))

con_broadcast = (ventas.join(F.broadcast(clientes), "id_cliente")
                       .groupBy("pais").count().orderBy(F.desc("count")))
print("broadcast → (hash, rango):", shuffles(con_broadcast))
''')

nb.md("""
## 12. Resumen

* Catalyst: plan sin resolver → analizado → optimizado (reglas) → físico (estrategias) → codegen.
* Reglas típicas: combinar filtros, plegar constantes, podar columnas, empujar predicados.
* El plan físico se lee de abajo arriba; `Exchange` = shuffle = frontera de stage.
* `explain()`: `simple`, `extended`, `formatted`, `cost`, `codegen`.
* Particiones: 128 MB al leer, 200 tras un shuffle, y a mano con `repartition` (shuffle), `coalesce` (sin shuffle,
  solo reduce) y `repartitionByRange`.
* AQE ajusta el plan en ejecución: fusiona particiones, cambia a broadcast join y divide particiones sesgadas.

**Siguiente:** `B14_ejercicios.ipynb`, `B14_guia_teorica.pdf` y `B14_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
