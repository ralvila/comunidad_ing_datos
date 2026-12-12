"""Construye el notebook de teoría del Bloque 15 · Optimización de rendimiento."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_optimizacion" / "B15_teoria_optimizacion.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
DBX = "https://docs.databricks.com/aws/en/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 15 · Optimización de rendimiento

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Avanzado (requiere los Bloques 7, 8, 12, 13 y 14)
**Tiempo estimado:** 3-4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Seguir un **método** para optimizar: medir, localizar el cuello de botella, cambiar una cosa y volver a medir.
2. Reconocer los **cinco problemas clásicos**: *spill*, *skew*, *shuffle*, *storage* (archivos pequeños) y
   *serialization*.
3. **Leer menos datos**: poda de columnas, empuje de predicados y poda de particiones.
4. **Barajar menos**: filtrar antes, broadcast joins y agregaciones en dos fases.
5. Detectar y corregir el **sesgo** (*skew*) y el problema de los **archivos pequeños**.

Cubre **Troubleshooting and Tuning Apache Spark DataFrame API Applications (10 %)** y parte de la arquitectura.

## 📚 Contenido

1. Preparación del entorno
2. Método y los cinco problemas clásicos
3. Leer menos: poda de columnas y empuje de predicados
4. Leer menos: poda de particiones
5. Barajar menos
6. Sesgo (*skew*)
7. Archivos pequeños
8. Derrames a disco (*spill*) y memoria
9. Serialización y UDF
10. Formatos y funciones de Databricks
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b15"\n' + CODIGO_SALIDA.strip())
nb.code('''
import io
import re
from contextlib import redirect_stdout

from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
ventas_csv = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")


def plan_texto(df, modo="simple"):
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain(mode=modo)
    return b.getvalue()


def filtro_en_lectura(df, columna):
    """¿Llega un filtro sobre `columna` al lector de archivos? (Spark: PushedFilters; Photon: DataFilters)."""
    return bool(re.search(rf"(PushedFilters|DataFilters): \\[[^\\]]*{columna}", plan_texto(df)))


print("Listo.")
''')

nb.md(f"""
## 2. Método y los cinco problemas clásicos

Optimizar sin medir es adivinar. Un método sencillo{sup(1)}:

1. **Mide** el trabajo (tiempo total y por stage en la Spark UI).
2. **Localiza** el stage más lento y su causa (métricas de tareas: duración, *shuffle read/write*, *spill*, GC).
3. **Cambia una sola cosa**.
4. **Vuelve a medir** con los mismos datos.

Casi todos los problemas de rendimiento caen en una de estas **cinco "S"**:

| Problema | Síntoma en la Spark UI | Remedios típicos |
|---|---|---|
| **Spill** (derrame a disco) | Columnas *Spill (Memory)* y *Spill (Disk)* > 0 | Más particiones, más memoria, menos datos por tarea |
| **Skew** (sesgo) | Una tarea tarda mucho más que la mediana | AQE skew join, *salting*, filtrar claves nulas, broadcast |
| **Shuffle** | Mucho *Shuffle Read/Write*; muchos `Exchange` | Filtrar antes, broadcast joins, evitar `repartition` innecesarios |
| **Storage** (archivos pequeños) | Miles de tareas de lectura muy cortas | Compactar, `coalesce`/`repartition` antes de escribir, `OPTIMIZE` |
| **Serialization** | Operadores `BatchEvalPython`; CPU alta en Python | Funciones nativas, Pandas UDF |
""" + refs([(1, "Databricks: Comprehensive guide to optimize Databricks, Spark and Delta Lake workloads",
             "https://www.databricks.com/discover/pages/optimize-data-workloads-guide")]))

nb.md(f"""
## 3. Leer menos: poda de columnas y empuje de predicados

El trabajo más barato es el que no se hace. Con formatos **columnares** (Parquet, Delta, ORC){sup(2)}:

* **Poda de columnas** (*column pruning*): solo se leen las columnas que usa la consulta (`ReadSchema`).
* **Empuje de predicados** (*predicate pushdown*): el filtro llega al lector, que usa las estadísticas mínimo/máximo
  de cada bloque (*row group*) para **saltarse** bloques enteros.

Con CSV o JSON no hay columnas separadas ni estadísticas: hay que leer y analizar **todo** el texto.
""" + refs([(2, "Spark SQL: Parquet Files", DOCS + "sql-data-sources-parquet.html")]))
nb.code('''
consulta_parquet = ventas.filter(F.col("canal") == "app").select("id_venta", "cantidad")
consulta_csv = ventas_csv.filter(F.col("canal") == "app").select("id_venta", "cantidad")

print("Parquet → ¿filtro en la lectura?", filtro_en_lectura(consulta_parquet, "canal"))
lectura = re.search(r"ReadSchema: (struct<[^>]*>)", plan_texto(consulta_parquet))
print("Parquet → columnas leídas:", lectura.group(1) if lectura else "(no se muestra en este motor)")
print("Mismo resultado en CSV y Parquet:", consulta_parquet.count() == consulta_csv.count())
''')
nb.md("""
> ⚠️ Un filtro deja de empujarse si envuelves la columna en algo que el lector no entiende: una **UDF** (Bloque 12)
> o, a veces, una conversión de tipo. Filtra sobre la columna tal cual siempre que puedas.
""")

nb.md(f"""
## 4. Leer menos: poda de particiones

Si escribes los datos con `partitionBy("col")`, cada valor queda en su carpeta (`col=valor/`). Al filtrar por esa
columna, Spark **ni siquiera abre** las demás carpetas: **poda de particiones** (*partition pruning*){sup(3)}. En el
plan aparece como `PartitionFilters`.

Elige columnas de partición con **pocos valores distintos** y que se usen mucho en los filtros (fecha, país). Una
columna con miles de valores crea miles de carpetas y archivos pequeños.
""" + refs([(3, "Spark SQL: Partition Discovery", DOCS + "sql-data-sources-parquet.html#partition-discovery")]))
nb.code('''
ruta_part = f"{RUTA_SALIDA}/ventas_por_pago"
(ventas.repartition("metodo_pago")                 # una tarea por valor → un archivo por carpeta
       .write.mode("overwrite").partitionBy("metodo_pago").parquet(ruta_part))
listar(ruta_part)

particionado = spark.read.parquet(ruta_part)
efectivo = particionado.filter(F.col("metodo_pago") == "efectivo")
print("Filas en efectivo:", efectivo.count())
print("Archivos leídos:  ", efectivo.select("_metadata.file_path").distinct().count(),
      "de", particionado.select("_metadata.file_path").distinct().count())
print("¿PartitionFilters en el plan?", "PartitionFilters: [isnotnull(metodo_pago" in plan_texto(efectivo)
      or "PartitionFilters: [(metodo_pago" in plan_texto(efectivo))
''')
nb.md("""
👆 La columna oculta `_metadata.file_path` dice de qué archivo viene cada fila: la consulta filtrada solo toca el
archivo de la carpeta `metodo_pago=efectivo`. (En Databricks con Unity Catalog usa `_metadata.file_path` en lugar de
la función antigua `input_file_name()`).
""")

nb.md(f"""
## 5. Barajar menos

Cada `Exchange` mueve datos por la red y los escribe en disco. Para reducirlos{sup(4)}:

* **Filtra y selecciona antes** de joins y agregaciones (Catalyst ayuda, pero no puede adivinar todo).
* **Broadcast join** cuando una tabla es pequeña: `F.broadcast(df)` o el umbral
  `spark.sql.autoBroadcastJoinThreshold` (10 MB por defecto).
* **No repartas por costumbre**: cada `repartition` es un shuffle completo.
* **Agrega antes de unir**: si después vas a agrupar, reduce primero la tabla grande.
* Ajusta `spark.sql.shuffle.partitions` (o deja que AQE fusione particiones).
""" + refs([(4, "Spark SQL Performance Tuning: Join Strategy Hints", DOCS + "sql-performance-tuning.html#join-strategy-hints-for-sql-queries")]))
nb.code('''
neto = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))

ingenuo = (ventas.repartition(50)
                 .join(productos.select("id_producto", "categoria").hint("merge"), "id_producto")
                 .groupBy("categoria").agg(F.round(F.sum(neto), 2).alias("neto")))
mejorado = (ventas.join(F.broadcast(productos.select("id_producto", "categoria")), "id_producto")
                  .groupBy("categoria").agg(F.round(F.sum(neto), 2).alias("neto")))

for nombre, df in [("ingenuo", ingenuo), ("mejorado", mejorado)]:
    p = plan_texto(df)
    print(f"{nombre:9} → shuffles por hash: {p.count('hashpartitioning(')}, ¿repartition round-robin?: "
          f"{'RoundRobinPartitioning' in p}")
print("Mismo resultado:", ingenuo.exceptAll(mejorado).count() == 0)
''')

nb.md(f"""
## 6. Sesgo (*skew*)

Hay **sesgo** cuando unas pocas claves concentran gran parte de las filas. Tras un shuffle, todas las filas de una
clave van a **la misma tarea**: esa tarea tarda muchísimo más y todo el stage la espera{sup(5)}.

En nuestros datos hay un caso real: las ventas **online** no tienen tienda, así que `id_tienda` es **nulo** en dos
de cada tres filas.

**Remedios:**

| Remedio | Cuándo |
|---|---|
| **AQE skew join** (`spark.sql.adaptive.skewJoin.enabled`, activo por defecto) | Joins con particiones sesgadas: AQE las divide sola |
| **Filtrar claves nulas** antes de un inner join | Los nulos nunca coinciden: no hace falta barajarlos |
| **Broadcast join** | Si el otro lado es pequeño, no hay shuffle de la tabla sesgada |
| **Salting** (sal) | Agregaciones o joins muy sesgados: repartir la clave caliente en N subclaves |
""" + refs([(5, "Databricks: Skew join optimization using skew hints", DBX + "archive/legacy/skew-join")]))
nb.code('''
por_clave = ventas.groupBy("id_tienda").count().orderBy(F.desc("count"))
por_clave.show(4)
mayor = por_clave.first()
print(f"La clave más frecuente ({mayor['id_tienda']}) tiene el {100 * mayor['count'] / ventas.count():.1f} % de las filas")
''')
nb.code('''
# Salting en una agregación: fase 1 con (clave, sal), fase 2 solo con la clave
N = 8
fase1 = (ventas.withColumn("sal", F.col("id_venta") % N)          # sal determinista: reparte la clave caliente en 8
               .groupBy("id_tienda", "sal").agg(F.sum("cantidad").alias("u")))
fase2 = fase1.groupBy("id_tienda").agg(F.sum("u").alias("unidades"))
directo = ventas.groupBy("id_tienda").agg(F.sum("cantidad").alias("unidades"))

print("Filas del grupo más grande sin sal:", mayor["count"])
print("Filas del grupo más grande con sal:",
      ventas.withColumn("sal", F.col("id_venta") % N).groupBy("id_tienda", "sal").count().agg(F.max("count")).first()[0])
print("¿Mismo resultado?", fase2.exceptAll(directo).count() == 0 and directo.exceptAll(fase2).count() == 0)
''')
nb.md("""
👆 Con sal, la clave nula se reparte en 8 grupos de unas 1 700 filas en lugar de uno de 13 314. La segunda fase
combina 8 valores por clave: casi gratis. Para sumas y conteos el resultado es idéntico; para medias, combina sumas y
conteos por separado.
""")
nb.code('''
# Join con la clave sesgada: los nulos no coinciden nunca en un inner join
inner = ventas.join(tiendas, "id_tienda")
inner_filtrado = ventas.filter(F.col("id_tienda").isNotNull()).join(tiendas, "id_tienda")
print("Inner join:", inner.count(), "| filtrando nulos antes:", inner_filtrado.count(), "(mismo resultado, menos datos barajados)")
''')

nb.md(f"""
## 7. Archivos pequeños

Cada archivo cuesta: abrirlo, leer sus metadatos, programar una tarea. **Miles de archivos de pocos KB** hacen que el
tiempo se vaya en sobrecarga y no en leer datos{sup(6)}. Causas habituales:

* Escribir con muchas particiones (por ejemplo, las 200 de un shuffle) datos pequeños.
* `partitionBy` con una columna de muchos valores **sin** repartir antes: cada tarea escribe un archivo por cada
  valor que contiene → hasta *tareas × valores* archivos.
* Cargas incrementales muy frecuentes (streaming, micro-lotes).

**Remedios:** `coalesce`/`repartition` antes de escribir, `repartition("col")` antes de `partitionBy("col")`,
`maxRecordsPerFile` para limitar el tamaño máximo, y en Delta, **`OPTIMIZE`** (compactación) o la compactación
automática de Databricks. Objetivo razonable: archivos de **128 MB a 1 GB**.
""" + refs([(6, "Databricks: Optimize data file layout (OPTIMIZE)", DBX + "delta/optimize")]))
nb.code('''
def n_archivos(ruta):
    return len(archivos_de_datos(ruta, ".parquet"))


ventas.repartition(40).write.mode("overwrite").parquet(f"{RUTA_SALIDA}/muchos")
ventas.repartition(40).coalesce(4).write.mode("overwrite").parquet(f"{RUTA_SALIDA}/pocos")
ventas.coalesce(1).write.mode("overwrite").option("maxRecordsPerFile", 3000).parquet(f"{RUTA_SALIDA}/limitados")

print("repartition(40)              →", n_archivos(f"{RUTA_SALIDA}/muchos"), "archivos")
print("repartition(40).coalesce(4)  →", n_archivos(f"{RUTA_SALIDA}/pocos"), "archivos")
print("maxRecordsPerFile = 3000     →", n_archivos(f"{RUTA_SALIDA}/limitados"), "archivos (20 000 / 3 000, redondeado arriba)")
''')

nb.md(f"""
## 8. Derrames a disco (*spill*) y memoria

Cuando una tarea necesita más memoria de ejecución de la disponible (para ordenar, agregar o hacer un join), Spark
**derrama** (*spill*) datos temporales a disco y los vuelve a leer después. Funciona, pero es lento{sup(7)}.

* Síntoma: *Spill (Memory)* y *Spill (Disk)* en la página del stage.
* Causa típica: **particiones demasiado grandes** (pocas particiones de shuffle, o sesgo).
* Remedios: más particiones de shuffle (o dejar que AQE las ajuste), corregir el sesgo, más memoria por núcleo.
""" + refs([(7, "Spark: Tuning, Memory Usage of Reduce Tasks", DOCS + "tuning.html#memory-usage-of-reduce-tasks")]))

nb.md(f"""
## 9. Serialización y UDF

Como vimos en el Bloque 12, las UDF de Python obligan a enviar los datos a otro proceso y bloquean optimizaciones
(empuje de filtros, Photon). Revisa el plan: `BatchEvalPython` o `ArrowEvalPython` indican Python{sup(8)}.

* Sustituye UDF por **funciones nativas** siempre que puedas.
* Si necesitas Python, usa **Pandas UDF** (Arrow, por lotes).
* Evita `collect()` y `toPandas()` de datos grandes: todo pasa por el driver.
""" + refs([(8, "Databricks: User-defined functions (UDFs)", DBX + "udf/")]))

nb.md(f"""
## 10. Formatos y funciones de Databricks

| Técnica | Qué hace |
|---|---|
| **Parquet / Delta** | Columnar, comprimido, con estadísticas: base de la poda y el empuje |
| **Data skipping** (Delta) | Delta guarda mínimos y máximos por archivo y se salta archivos enteros |
| **Z-ORDER** (`OPTIMIZE t ZORDER BY (col)`) | Agrupa valores parecidos en los mismos archivos para saltar más |
| **Liquid clustering** (`CLUSTER BY`) | Sustituto moderno de particiones y Z-ORDER, incremental{sup(9)} |
| **Photon** | Motor vectorizado en C++: acelera operadores nativos (no las UDF) |
| **Optimización predictiva** | Databricks ejecuta `OPTIMIZE` y `VACUUM` automáticamente en tablas gestionadas |

> 💡 En el examen de Spark se pregunta sobre todo la parte de Apache Spark (particiones, shuffles, broadcast,
> caché, AQE). Las funciones de Databricks son útiles en la práctica.
""" + refs([(9, "Databricks: Use liquid clustering for tables", DBX + "delta/clustering")]))

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Mide antes y después; cambia una cosa cada vez.
* Usa Parquet o Delta; filtra por columnas de partición y por columnas con estadísticas.
* Filtra y selecciona pronto; usa broadcast para tablas pequeñas.
* Vigila el sesgo: revisa la distribución de las claves de join y de `groupBy`.
* Escribe archivos de tamaño razonable (128 MB-1 GB).

### ❌ Malas prácticas

* `partitionBy` por una columna de alta cardinalidad (id de cliente, marca de tiempo).
* `repartition` antes de cada paso "por si acaso".
* Unir tablas con millones de claves nulas sin filtrarlas.
* Optimizar a ciegas sin mirar la Spark UI.

### 💡 Tips para el examen

* Las cinco S: spill, skew, shuffle, storage (archivos pequeños), serialization.
* `PushedFilters` = empuje de predicados; `PartitionFilters` = poda de particiones; `ReadSchema` = poda de columnas.
* `spark.sql.autoBroadcastJoinThreshold` = 10 MB; `-1` desactiva el broadcast automático.
* Sesgo: AQE skew join, salting, broadcast, filtrar nulos.
* Archivos pequeños: compactar, `coalesce` antes de escribir, `maxRecordsPerFile`, `OPTIMIZE` en Delta.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Se empuja el filtro?

Para tres consultas sobre `ventas` en Parquet, comprueba con `filtro_en_lectura` si el filtro sobre `cantidad` llega
al lector: (a) `cantidad > 3`, (b) una UDF que devuelve `cantidad > 3`, (c) `cantidad + 0 > 3`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

(a) se empuja. (b) no: el lector no puede ejecutar Python. (c) suele empujarse porque Catalyst simplifica `cantidad +
0`, pero no cuentes con ello para expresiones más complejas: filtra sobre la columna tal cual.
</details>""")
nb.code('''
mayor_3 = F.udf(lambda c: c > 3, "boolean")
for nombre, df in [("a) columna", ventas.filter(F.col("cantidad") > 3)),
                   ("b) UDF", ventas.filter(mayor_3("cantidad"))),
                   ("c) expresión", ventas.filter(F.col("cantidad") + 0 > 3))]:
    print(f"{nombre:13} → filtro en la lectura: {filtro_en_lectura(df, 'cantidad')}")
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Partición por fecha

Escribe las ventas particionadas por **mes** (`yyyy-MM`) en `RUTA_SALIDA/por_mes`, con un archivo por carpeta. Lee
solo diciembre de 2025 y comprueba cuántos archivos se leyeron y cuántas filas hay.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`repartition("mes")` antes de `partitionBy("mes")` hace que todas las filas de un mes estén en la misma tarea: un
archivo por carpeta. Al filtrar `mes = '2025-12'`, la poda de particiones lee un único archivo de 24.
</details>""")
nb.code('''
con_mes = ventas.withColumn("mes", F.date_format(F.to_timestamp("fecha_hora"), "yyyy-MM"))
con_mes.repartition("mes").write.mode("overwrite").partitionBy("mes").parquet(f"{RUTA_SALIDA}/por_mes")
dic = spark.read.parquet(f"{RUTA_SALIDA}/por_mes").filter(F.col("mes") == "2025-12")
print("Filas:", dic.count(), "| archivos leídos:", dic.select("_metadata.file_path").distinct().count(),
      "| carpetas totales:", len([p for p in Path(f"{RUTA_SALIDA}/por_mes").iterdir() if p.name.startswith("mes=")]))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Media con salting

Calcula la **cantidad media** por `id_tienda` con salting (8 sales) y comprueba que coincide con `F.avg`. Cuidado: la
media de medias **no** es la media.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

En la fase 1 guardamos **suma y conteo** por (clave, sal); en la fase 2 sumamos ambos y dividimos. Si promediáramos
las medias de cada sal, los grupos pequeños pesarían igual que los grandes y el resultado sería incorrecto.
</details>""")
nb.code('''
f1 = (ventas.withColumn("sal", F.col("id_venta") % 8)
            .groupBy("id_tienda", "sal").agg(F.sum("cantidad").alias("s"), F.count("*").alias("n")))
con_sal = f1.groupBy("id_tienda").agg(F.round(F.sum("s") / F.sum("n"), 6).alias("media"))
directa = ventas.groupBy("id_tienda").agg(F.round(F.avg("cantidad"), 6).alias("media"))
print("¿Coinciden?", con_sal.exceptAll(directa).count() == 0)
mal = f1.withColumn("m", F.col("s") / F.col("n")).groupBy("id_tienda").agg(F.round(F.avg("m"), 6).alias("media"))
print("Media de medias: filas distintas de la correcta:", mal.exceptAll(directa).count())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Diagnóstico completo

Un compañero escribió este código para obtener el neto por país de tienda y escribirlo:

```python
r = (ventas.repartition(200).join(tiendas, "id_tienda", "left")
           .groupBy("pais").agg(F.sum(neto).alias("neto")).filter("pais IS NOT NULL"))
r.write.partitionBy("pais").parquet(...)
```

Identifica los problemas (shuffles, sesgo, filtro tardío, archivos) y escribe una versión mejorada. Comprueba que
el resultado es el mismo y compara el número de shuffles por hash.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

1. `repartition(200)` añade un shuffle inútil. 2. El `left` join con 13 314 claves nulas las baraja para nada, porque
luego el filtro `pais IS NOT NULL` las descarta: mejor un **inner join** (o filtrar nulos antes). 3. `tiendas` es
pequeña: **broadcast** (aquí Spark ya la difundía sola porque mide menos de 10 MB, pero hacerlo explícito protege
el código si el umbral cambia). 4. El resultado tiene pocas filas: `coalesce(1)` antes de escribir evita un archivo
por partición y país (quedan 6, uno por país).
</details>""")
nb.code('''
original = (ventas.repartition(200).join(tiendas, "id_tienda", "left")
                  .groupBy("pais").agg(F.round(F.sum(neto), 2).alias("neto")).filter("pais IS NOT NULL"))
mejor = (ventas.filter(F.col("id_tienda").isNotNull())
               .join(F.broadcast(tiendas.select("id_tienda", "pais")), "id_tienda")
               .groupBy("pais").agg(F.round(F.sum(neto), 2).alias("neto")))
print("¿Mismo resultado?", original.exceptAll(mejor).count() == 0 and mejor.exceptAll(original).count() == 0)
for nombre, df in [("original", original), ("mejorado", mejor)]:
    p = plan_texto(df)
    print(f"{nombre:9} → shuffles por hash: {p.count('hashpartitioning(')}, "
          f"¿repartition round-robin?: {'RoundRobinPartitioning' in p}, ¿broadcast?: {'Broadcast' in p}")
mejor.coalesce(1).write.mode("overwrite").partitionBy("pais").parquet(f"{RUTA_SALIDA}/neto_pais")
print("Archivos escritos:", n_archivos(f"{RUTA_SALIDA}/neto_pais"))
''')

nb.code('''
# 🧹 Limpieza: borramos lo que escribió este bloque
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
## 13. Resumen

* Método: medir → localizar → cambiar una cosa → medir.
* Cinco S: spill, skew, shuffle, storage, serialization.
* Leer menos: formatos columnares, poda de columnas, empuje de predicados, poda de particiones.
* Barajar menos: filtrar antes, broadcast, sin `repartition` innecesarios, agregar antes de unir.
* Sesgo: AQE, salting (suma y conteo para medias), filtrar nulos, broadcast.
* Archivos pequeños: `coalesce`/`repartition` antes de escribir, `maxRecordsPerFile`, `OPTIMIZE`.

**Siguiente:** `B15_ejercicios.ipynb`, `B15_guia_teorica.pdf` y `B15_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
