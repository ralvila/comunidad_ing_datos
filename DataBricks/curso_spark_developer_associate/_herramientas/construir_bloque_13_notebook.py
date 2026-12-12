"""Construye el notebook de teoría del Bloque 13 · Caché, persistencia y variables compartidas."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_cache_persistencia" / "B13_teoria_cache_persistencia.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
API = "https://spark.apache.org/docs/latest/api/python/reference/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 13 · Caché, persistencia y variables compartidas

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 3 a 12)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender **por qué** Spark recalcula un DataFrame en cada acción y cuándo conviene guardarlo.
2. Usar `cache()`, `persist()` y `unpersist()`, y elegir el **nivel de almacenamiento** (`StorageLevel`).
3. Cachear tablas con SQL (`CACHE TABLE`) y con `spark.catalog`.
4. Cortar el linaje con **checkpoint**.
5. Conocer las **variables compartidas**: variables broadcast y acumuladores.
6. Entender el **modelo de memoria** del ejecutor y el papel del **recolector de basura** (GC).

Cubre parte de **Apache Spark Architecture and Components (20 %)** y de **Troubleshooting and Tuning (10 %)**.

> ⚠️ **Databricks Free Edition (serverless)** no permite `cache()`, `persist()`, `checkpoint()` ni acceder a
> `spark.sparkContext` (variables broadcast y acumuladores). Databricks gestiona la caché por ti. Las celdas que lo
> necesitan detectan el entorno y explican qué pasaría: **ejecútalas en local o en un clúster clásico** para ver el
> efecto real. El examen sí pregunta por estos conceptos.

## 📚 Contenido

1. Preparación del entorno
2. Por qué cachear: evaluación perezosa y linaje
3. `cache()`, `persist()` y niveles de almacenamiento
4. Caché en SQL y con `spark.catalog`
5. Cuándo cachear (y cuándo no)
6. Checkpoint: cortar el linaje
7. Variables broadcast
8. Acumuladores
9. Memoria del ejecutor y recolección de basura
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark import StorageLevel
from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")

# ¿Tenemos SparkContext (necesario para broadcast y acumuladores)? En Spark Connect / serverless, no.
try:
    sc = spark.sparkContext
except Exception:
    sc = None

# ¿Podemos cachear? En serverless, no.
try:
    _prueba = spark.range(1).cache()
    _prueba.count()
    _prueba.unpersist()
    CACHE_DISPONIBLE = True
except Exception as e:
    CACHE_DISPONIBLE = False
    print("Caché no disponible en este entorno:", type(e).__name__)

print("SparkContext disponible:", sc is not None, "| Caché disponible:", CACHE_DISPONIBLE)
''')

nb.md(f"""
## 2. Por qué cachear: evaluación perezosa y linaje

Las transformaciones son **perezosas**: un DataFrame es una **receta** (su linaje o *lineage*), no un resultado. Cada
**acción** ejecuta la receta completa desde las fuentes{sup(1)}.

```python
caras = ventas.filter(...).join(...).groupBy(...).agg(...)   # receta
caras.count()      # ejecuta la receta completa
caras.show()       # ¡la vuelve a ejecutar completa!
```

Si vas a usar el mismo DataFrame en **varias acciones**, puedes pedir a Spark que guarde el resultado la primera vez
que se calcule: eso es **cachear** (o persistir).
""" + refs([(1, "RDD Programming Guide: RDD Persistence", DOCS + "rdd-programming-guide.html#rdd-persistence")]))
nb.code('''
import time

caras = (ventas.join(productos.select("id_producto", "categoria"), "id_producto")
               .groupBy("categoria", "canal")
               .agg(F.sum(F.col("cantidad") * F.col("precio_unitario")).alias("bruto")))


def cronometro(etiqueta, accion):
    t0 = time.time()
    accion()
    print(f"{etiqueta:28} {time.time() - t0:6.2f} s")


cronometro("Acción 1 (sin caché)", lambda: caras.count())
cronometro("Acción 2 (sin caché)", lambda: caras.collect())
''')
nb.md("""
👆 Con datos tan pequeños los tiempos son parecidos y varían entre ejecuciones; lo importante es que **las dos acciones
recalculan todo**. Con datos grandes, la diferencia es enorme.
""")

nb.md(f"""
## 3. `cache()`, `persist()` y niveles de almacenamiento

* `df.cache()` = `df.persist()` con el nivel por defecto.
* `df.persist(StorageLevel.X)` permite elegir el nivel{sup(2)}.
* Ambos son **perezosos**: la caché se llena con la **primera acción**. Una acción que solo lee parte de los datos
  (`first()`, `show()`) cachea **solo las particiones que usó**; `count()` las recorre todas.
* `df.unpersist()` libera la memoria. `df.storageLevel` y `df.is_cached` muestran el estado.

| Nivel | Memoria | Disco | Deserializado | Réplicas |
|---|---|---|---|---|
| `MEMORY_ONLY` | ✅ | | | 1 |
| `MEMORY_AND_DISK` | ✅ | ✅ | | 1 |
| `MEMORY_AND_DISK_DESER` | ✅ | ✅ | ✅ | 1 |
| `DISK_ONLY` | | ✅ | | 1 |
| `MEMORY_ONLY_2`, `MEMORY_AND_DISK_2`, `DISK_ONLY_2` | | | | **2** |
| `OFF_HEAP` | fuera del heap de la JVM | ✅ | | 1 |

**Niveles por defecto:**

* `DataFrame.cache()` → **`MEMORY_AND_DISK`** en Scala; en PySpark aparece como `MEMORY_AND_DISK_DESER`
  (memoria + disco, deserializado). Lo que no cabe en memoria se guarda en disco.
* `RDD.cache()` → **`MEMORY_ONLY`**: lo que no cabe se **recalcula** cuando se necesita.

> 💡 En PySpark los datos siempre se guardan **serializados** en la JVM; la columna "deserializado" importa sobre
> todo en Scala y Java. Las variantes `_2` guardan una copia extra en otro nodo: tolerancia a fallos a cambio del doble
> de memoria.
""" + refs([(2, "PySpark API: DataFrame.persist", API + "pyspark.sql/api/pyspark.sql.DataFrame.persist.html")]))
nb.code('''
for nombre in ["MEMORY_ONLY", "MEMORY_AND_DISK", "MEMORY_AND_DISK_DESER", "DISK_ONLY", "MEMORY_AND_DISK_2", "OFF_HEAP"]:
    n = getattr(StorageLevel, nombre)
    print(f"{nombre:22} disco={n.useDisk!s:5} memoria={n.useMemory!s:5} offheap={n.useOffHeap!s:5} "
          f"deserializado={n.deserialized!s:5} réplicas={n.replication}")
''')
nb.code('''
if CACHE_DISPONIBLE:
    print("Antes:", caras.storageLevel, "| is_cached:", caras.is_cached)
    caras.cache()                        # perezoso: todavía no guarda nada
    print("Después de cache():", caras.storageLevel, "| is_cached:", caras.is_cached)
    cronometro("Acción 1 (llena la caché)", lambda: caras.count())
    cronometro("Acción 2 (lee de la caché)", lambda: caras.collect())
    plan_cache = caras.select("*")._jdf.queryExecution().executedPlan().toString() if sc else ""
    print("¿InMemoryTableScan en el plan?", "InMemoryTableScan" in plan_cache)
    caras.unpersist()
    print("Tras unpersist():", caras.storageLevel)

    disco = ventas.persist(StorageLevel.DISK_ONLY)
    print("persist(DISK_ONLY):", disco.storageLevel)
    disco.unpersist()
else:
    print("En serverless Databricks gestiona la caché automáticamente (caché de disco de los archivos).")
    print("En local o en un clúster clásico verías: cache() → MEMORY_AND_DISK y el operador InMemoryTableScan.")
''')

nb.md(f"""
## 4. Caché en SQL y con `spark.catalog`

| SQL | API | Comportamiento |
|---|---|---|
| `CACHE TABLE t` | `spark.catalog.cacheTable("t")` | SQL: **impaciente** (llena la caché en el acto); la API es perezosa |
| `CACHE LAZY TABLE t` | | Perezoso: se llena con la primera consulta |
| `UNCACHE TABLE t` | `spark.catalog.uncacheTable("t")` | Libera |
| | `spark.catalog.isCached("t")` | ¿Está en caché? |
| `CLEAR CACHE` | `spark.catalog.clearCache()` | Libera **todo** |

`CACHE TABLE t AS SELECT ...` crea una vista temporal y la cachea en un solo paso{sup(3)}.
""" + refs([(3, "Spark SQL: CACHE TABLE", DOCS + "sql-ref-syntax-aux-cache-cache-table.html")]))
nb.code('''
ventas.createOrReplaceTempView("ventas")
if CACHE_DISPONIBLE:
    spark.sql("CACHE TABLE ventas_app AS SELECT * FROM ventas WHERE canal = 'app'")
    print("¿ventas_app en caché?", spark.catalog.isCached("ventas_app"))
    spark.sql("UNCACHE TABLE ventas_app")
    print("¿Después de UNCACHE?", spark.catalog.isCached("ventas_app"))
    spark.catalog.clearCache()
else:
    print("CACHE TABLE no está disponible en serverless.")
''')

nb.md(f"""
## 5. Cuándo cachear (y cuándo no)

**✅ Cachea cuando:**

* Reutilizas el mismo DataFrame en **varias acciones** (por ejemplo, exploración interactiva o varios informes).
* Es **caro** de calcular (joins, agregaciones) y **cabe** razonablemente en memoria.
* Algoritmos iterativos que vuelven a leer los mismos datos (Machine Learning).

**❌ No caches cuando:**

* Solo usas el DataFrame **una vez**: cachear añade trabajo.
* Es una lectura directa de un formato eficiente (Parquet, Delta) que no reutilizas.
* No cabe en memoria: provoca desalojos (*eviction*), escritura a disco y más presión sobre el GC.

**En Databricks** existe además la **caché de disco** (*disk cache*, antes "Delta cache"){sup(4)}: guarda copias
locales de los archivos Parquet y Delta en los discos SSD de los nodos de forma **automática**. No hay que llamar a
nada y no consume memoria de Spark. En serverless está gestionada por la plataforma.
""" + refs([(4, "Databricks: Optimize performance with caching",
             "https://docs.databricks.com/aws/en/optimizations/disk-cache")]))

nb.md(f"""
## 6. Checkpoint: cortar el linaje

Un **checkpoint** guarda los datos del DataFrame y **olvida su linaje**{sup(5)}. Sirve cuando el plan crece demasiado
(bucles que encadenan cientos de transformaciones) y el optimizador se vuelve lento, o para no recalcular desde el
principio si falla algo.

| Método | Dónde guarda | ¿Sobrevive a fallos de ejecutor? |
|---|---|---|
| `df.checkpoint()` | Directorio fiable (`sc.setCheckpointDir(...)`) | Sí |
| `df.localCheckpoint()` | Almacenamiento de los ejecutores | No |

Ambos son **impacientes** por defecto (`eager=True`): ejecutan un trabajo en el momento.

> 🆚 **Cache frente a checkpoint:** la caché **conserva** el linaje (si se pierde una partición, se recalcula);
> el checkpoint lo **corta**.
""" + refs([(5, "PySpark API: DataFrame.checkpoint", API + "pyspark.sql/api/pyspark.sql.DataFrame.checkpoint.html")]))
nb.code('''
import tempfile

if sc is not None:
    sc.setCheckpointDir(tempfile.mkdtemp())
    iterado = ventas.select("id_venta", "cantidad")
    for i in range(30):                                    # un bucle que hace crecer el plan
        iterado = iterado.withColumn("cantidad", F.col("cantidad") + 0)
    print("Líneas del plan lógico antes:", len(iterado._jdf.queryExecution().logical().toString().splitlines()))
    corto = iterado.checkpoint()
    print("Líneas del plan lógico después:", len(corto._jdf.queryExecution().logical().toString().splitlines()))
else:
    print("checkpoint() necesita SparkContext: no disponible en serverless.")
''')

nb.md(f"""
## 7. Variables broadcast

Cuando una función usa una variable del driver (un diccionario, por ejemplo), Spark la **envía con cada tarea**. Si es
grande y la usan muchas tareas, es un desperdicio. Una **variable broadcast** se envía **una vez a cada ejecutor** y
queda en caché allí, **de solo lectura**{sup(6)}.

```python
iva = sc.broadcast({{"Libros": 0.0, "Ropa": 0.12}})   # se crea en el driver
iva.value["Ropa"]                                     # se lee en las tareas con .value
iva.unpersist()   # borra las copias de los ejecutores
iva.destroy()     # la elimina por completo (ya no se puede usar)
```

> 🆚 No la confundas con el **broadcast join** (`F.broadcast(df)`, Bloque 7), que envía un **DataFrame** pequeño a
> todos los ejecutores para hacer un join sin shuffle. En la API de DataFrames, lo habitual es el broadcast join o
> una columna `map` creada con `F.create_map`.
""" + refs([(6, "RDD Programming Guide: Broadcast Variables", DOCS + "rdd-programming-guide.html#broadcast-variables")]))
nb.code('''
IVA = {"Libros": 0.0, "Ropa": 0.12, "Hogar": 0.16, "Deportes": 0.16, "Tecnología": 0.19}

if sc is not None:
    iva_b = sc.broadcast(IVA)
    tasa = F.udf(lambda c: iva_b.value.get(c, 0.0), "double")      # la UDF lee la copia local del ejecutor
    productos.select("categoria", tasa("categoria").alias("iva")).distinct().orderBy("categoria").show()
    iva_b.unpersist()
else:
    print("Sin SparkContext: usamos la alternativa de DataFrames (create_map), que funciona en todas partes.")

# Alternativa sin SparkContext: un mapa literal dentro del plan
from itertools import chain
mapa = F.create_map(*[F.lit(x) for x in chain(*IVA.items())])
productos.select("categoria", mapa[F.col("categoria")].alias("iva")).distinct().orderBy("categoria").show()
''')

nb.md(f"""
## 8. Acumuladores

Un **acumulador** es una variable a la que las tareas solo pueden **sumar** y que solo el **driver** puede leer{sup(7)}.
Se usa para contadores y métricas (por ejemplo, contar registros inválidos mientras se procesa).

```python
malos = sc.accumulator(0)
def revisar(fila):
    if fila.cantidad <= 0:
        malos.add(1)
df.foreach(revisar)     # acción
print(malos.value)      # se lee en el driver
```

> ⚠️ **Garantía:** dentro de una **acción** (`foreach`), cada tarea suma **una sola vez**. Dentro de una
> **transformación** (`map`, una UDF), si la tarea se reintenta o el DataFrame se recalcula, la suma se **repite**.
> Por eso los acumuladores en transformaciones solo sirven para depurar.
""" + refs([(7, "RDD Programming Guide: Accumulators", DOCS + "rdd-programming-guide.html#accumulators")]))
nb.code('''
if sc is not None:
    descuento_alto = sc.accumulator(0)

    def revisar(fila):
        if fila.descuento >= 0.15:
            descuento_alto.add(1)

    ventas.foreach(revisar)                       # acción: cada tarea suma una vez
    print("Con acumulador:", descuento_alto.value)
else:
    print("Acumuladores no disponibles en serverless.")

# Alternativa con DataFrames: una agregación (funciona en todas partes y es lo recomendado)
print("Con agregación:", ventas.select(F.sum(F.when(F.col("descuento") >= 0.15, 1).otherwise(0))).first()[0])
''')

nb.md(f"""
## 9. Memoria del ejecutor y recolección de basura

La memoria (heap) de cada ejecutor se reparte así (**modelo de memoria unificado**){sup(8)}:

| Zona | Tamaño | Para qué |
|---|---|---|
| Reservada | 300 MB fijos | Objetos internos de Spark |
| **Memoria de Spark** | `spark.memory.fraction` = **0,6** del resto | Ejecución + almacenamiento |
| ↳ Almacenamiento | `spark.memory.storageFraction` = **0,5** de la anterior | Caché y variables broadcast |
| ↳ Ejecución | el resto | Shuffles, joins, ordenaciones, agregaciones |
| Memoria de usuario | el 0,4 restante | Tus estructuras de datos, metadatos, UDF |

**Ejemplo** con `spark.executor.memory = 10g` (10 240 MB): (10 240 − 300) × 0,6 = **5 964 MB** de memoria de Spark,
de los que 2 982 MB son la zona protegida de almacenamiento. La memoria de usuario es (10 240 − 300) × 0,4 = 3 976 MB.

* La frontera entre ejecución y almacenamiento es **flexible**: cada una puede tomar prestado el espacio libre de la
  otra. La **ejecución puede desalojar** bloques de caché hasta dejar la zona de almacenamiento protegida; el
  almacenamiento **no** puede desalojar a la ejecución.
* Fuera del heap hay además **memoria de overhead** (`spark.executor.memoryOverhead`, por defecto el 10 % o 384 MB
  como mínimo) para la JVM, los procesos de Python y los buffers nativos.

**Recolección de basura (GC).** La JVM libera los objetos que ya no se usan. Si hay muchos objetos y poca memoria, las
pausas de GC se alargan y las tareas se ralentizan{sup(9)}. Síntomas: la columna **GC Time** alta en la pestaña
*Executors* o *Stages* de la Spark UI (más del 10 % del tiempo de la tarea es mala señal).

Remedios habituales: más memoria por ejecutor o más particiones (cada tarea maneja menos datos), cachear menos o en
forma serializada, evitar `collect()` de datos grandes, preferir funciones nativas (Tungsten guarda los datos en
formato binario compacto, con menos objetos) y el recolector **G1GC**.
""" + refs([(8, "Tuning Spark: Memory Management Overview", DOCS + "tuning.html#memory-management-overview"),
            (9, "Tuning Spark: Garbage Collection Tuning", DOCS + "tuning.html#garbage-collection-tuning")]))
nb.code('''
def memoria_ejecutor(memoria_mb, fraccion=0.6, fraccion_almacen=0.5, reservada=300):
    util = memoria_mb - reservada
    spark_mem = util * fraccion
    return {"memoria_spark": round(spark_mem, 1),
            "almacenamiento_protegido": round(spark_mem * fraccion_almacen, 1),
            "memoria_usuario": round(util * (1 - fraccion), 1)}


for gb in [4, 10, 32]:
    print(f"{gb:>3} GB →", memoria_ejecutor(gb * 1024))
''')

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Cachea solo lo que **reutilizas** y es **caro** de calcular; llama a `unpersist()` cuando termines.
* Usa `count()` si quieres llenar la caché completa a propósito (`show()` solo cachea algunas particiones).
* Filtra y selecciona columnas **antes** de cachear: menos datos en memoria.
* Prefiere agregaciones a acumuladores, y broadcast joins o `create_map` a variables broadcast, en código de DataFrames.
* Vigila la columna **GC Time** de la Spark UI.

### ❌ Malas prácticas

* Cachear todos los DataFrames "por si acaso".
* Olvidar `unpersist()` en bucles: la memoria se llena de cachés viejas.
* Confiar en un acumulador actualizado dentro de una transformación.
* Usar `MEMORY_ONLY` con datos que no caben: se recalculan una y otra vez.

### 💡 Tips para el examen

* `cache()` = `persist()` con el nivel por defecto; ambos son **perezosos**.
* DataFrame: `MEMORY_AND_DISK` por defecto. RDD: `MEMORY_ONLY`.
* `_2` = 2 réplicas. `DISK_ONLY` no usa memoria. `OFF_HEAP` usa memoria fuera de la JVM.
* `CACHE TABLE` (SQL) es impaciente; `CACHE LAZY TABLE` es perezoso.
* Broadcast variable: solo lectura, una copia por ejecutor. Acumulador: las tareas suman, el driver lee.
* `spark.memory.fraction` = 0,6; `spark.memory.storageFraction` = 0,5; 300 MB reservados.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Leer un `StorageLevel`

Para `MEMORY_AND_DISK_2` y `DISK_ONLY`, imprime si usan memoria, disco y cuántas réplicas guardan. Si la caché está
disponible, persiste `ventas` con `DISK_ONLY`, haz `count()` y comprueba `storageLevel`; después libéralo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un `StorageLevel` es un conjunto de cinco propiedades: disco, memoria, off-heap, deserializado y réplicas. Los
nombres son atajos para las combinaciones más comunes.
</details>""")
nb.code('''
for nombre in ["MEMORY_AND_DISK_2", "DISK_ONLY"]:
    n = getattr(StorageLevel, nombre)
    print(nombre, "| memoria:", n.useMemory, "| disco:", n.useDisk, "| réplicas:", n.replication)

if CACHE_DISPONIBLE:
    v = ventas.persist(StorageLevel.DISK_ONLY)
    v.count()
    print("storageLevel:", v.storageLevel)
    v.unpersist()
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · ¿Cuánta memoria tengo?

Un ejecutor tiene `spark.executor.memory = 16g` y alguien cambió `spark.memory.fraction` a `0.75`. Calcula la memoria
de Spark, la zona protegida de almacenamiento y la memoria de usuario en MB. ¿Qué riesgo tiene subir la fracción?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

(16 384 − 300) × 0,75 = 12 063 MB para Spark y 4 021 MB para el usuario. Subir la fracción da más espacio a caché y
ejecución, pero **reduce la memoria de usuario**: UDF o estructuras grandes pueden provocar `OutOfMemoryError`.
</details>""")
nb.code('''
print(memoria_ejecutor(16 * 1024, fraccion=0.75))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Sustituir un acumulador

Cuenta, en **una sola pasada** sobre los datos, cuántas ventas tienen `cantidad >= 5`, cuántas tienen el descuento
máximo (`0.2`) y cuántas no tienen tienda (`id_tienda` nulo). Hazlo sin acumuladores. Si tienes `SparkContext`,
compara el primer conteo con un acumulador usado en `foreach`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un solo `select` con varias agregaciones condicionales recorre los datos **una vez** y devuelve los tres números,
sin depender del `SparkContext`. Es la forma idiomática en DataFrames y funciona en serverless.
</details>""")
nb.code('''
fila = ventas.select(
    F.sum(F.when(F.col("cantidad") >= 5, 1).otherwise(0)).alias("muchas_unidades"),
    F.sum(F.when(F.col("descuento") == 0.2, 1).otherwise(0)).alias("descuento_maximo"),
    F.sum(F.when(F.col("id_tienda").isNull(), 1).otherwise(0)).alias("sin_tienda"),
).first()
print(fila.asDict())

if sc is not None:
    acc = sc.accumulator(0)
    ventas.foreach(lambda r: acc.add(1) if r.cantidad >= 5 else None)
    print("Acumulador:", acc.value, "| ¿Igual?", acc.value == fila.muchas_unidades)
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Tres formas de usar un diccionario pequeño

Con el diccionario `IVA` por categoría, calcula el **IVA total** por categoría de todas las ventas (neto × tasa) de
tres formas: (a) un **broadcast join** con un DataFrame creado desde el diccionario, (b) una columna **`create_map`** y
(c) una **variable broadcast** dentro de una UDF (solo si hay `SparkContext`). Comprueba que coinciden.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

(a) y (b) se quedan dentro del motor (sin Python por fila) y funcionan en serverless. (c) necesita `SparkContext` y
además usa una UDF, así que es la más lenta. Las tres dan el mismo resultado redondeado.
</details>""")
nb.code('''
neto = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))
base = ventas.join(productos.select("id_producto", "categoria"), "id_producto").withColumn("neto", neto)


def total(df_con_tasa):
    return {r[0]: r[1] for r in df_con_tasa.groupBy("categoria")
            .agg(F.round(F.sum(F.col("neto") * F.col("tasa")), 2)).collect()}


tasas = spark.createDataFrame(list(IVA.items()), "categoria string, tasa double")
a = total(base.join(F.broadcast(tasas), "categoria"))
b = total(base.withColumn("tasa", mapa[F.col("categoria")]))
print("broadcast join:", dict(sorted(a.items())))
print("¿create_map igual?", a == b)

if sc is not None:
    iva_b = sc.broadcast(IVA)
    tasa_udf = F.udf(lambda c: iva_b.value[c], "double")
    c = total(base.withColumn("tasa", tasa_udf("categoria")))
    print("¿variable broadcast igual?", a == c)
    iva_b.destroy()
''')

nb.md("""
## 12. Resumen

* Cada acción recalcula el linaje; `cache()`/`persist()` guardan el resultado tras la primera acción (perezosos).
* Niveles: `MEMORY_ONLY`, `MEMORY_AND_DISK` (DataFrame por defecto), `DISK_ONLY`, `_2`, `OFF_HEAP`.
* SQL: `CACHE TABLE` (impaciente), `CACHE LAZY TABLE`, `UNCACHE TABLE`, `CLEAR CACHE`; `spark.catalog.isCached`.
* Checkpoint corta el linaje; la caché lo conserva.
* Variable broadcast: solo lectura, una copia por ejecutor. Acumulador: sumas en tareas, lectura en el driver.
* Memoria: 300 MB reservados, 60 % Spark (50 % protegido para almacenamiento), 40 % usuario; vigila el GC Time.
* En Databricks serverless, la caché la gestiona la plataforma (caché de disco).

**Siguiente:** `B13_ejercicios.ipynb`, `B13_guia_teorica.pdf` y `B13_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
