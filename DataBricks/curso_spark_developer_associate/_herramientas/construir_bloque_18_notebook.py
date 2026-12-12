"""Construye el notebook de teoría del Bloque 18 · Spark Connect y modos de despliegue."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_spark_connect_despliegue" / "B18_teoria_spark_connect_despliegue.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 18 · Spark Connect y modos de despliegue

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere el Bloque 14)
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Distinguir los **modos de despliegue**: `local`, `client` y `cluster`.
2. Conocer los **gestores de clúster** (Standalone, YARN, Kubernetes) y lanzar una aplicación con `spark-submit`.
3. Calcular los **recursos** de una aplicación (ejecutores, núcleos, memoria) y saber de dónde sale cada configuración.
4. Entender la arquitectura **cliente-servidor de Spark Connect** y en qué se diferencia de Spark "clásico".
5. Escribir código **compatible con Spark Connect** (sin RDD ni `sparkContext`).

Cubre **Apache Spark Architecture and Components** y **Using Spark Connect to deploy applications** del examen.

## 📚 Contenido

1. Preparación del entorno
2. Repaso: driver, gestor de clúster y ejecutores
3. Modos de despliegue: local, client y cluster
4. `spark-submit` y gestores de clúster
5. Recursos y configuración
6. Spark Connect: arquitectura cliente-servidor
7. Diferencias prácticas entre Spark clásico y Spark Connect
8. Código compatible con Spark Connect
9. Spark Connect en Databricks
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b18"\n' + CODIGO_SALIDA.strip())
nb.code('''
from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")

ES_CONNECT = type(spark).__module__.startswith("pyspark.sql.connect")
print("Clase de la sesión:", type(spark).__module__ + "." + type(spark).__name__)
print("¿Spark Connect?   ", ES_CONNECT)
print("Versión de Spark: ", spark.version)
''')

nb.md(f"""
## 2. Repaso: driver, gestor de clúster y ejecutores

En el Bloque 14 vimos que una aplicación Spark tiene{sup(1)}:

* **Driver**: ejecuta tu programa, crea la `SparkSession`, construye y optimiza el plan y reparte tareas.
* **Gestor de clúster** (*cluster manager*): asigna recursos (máquinas, núcleos, memoria) a la aplicación.
* **Ejecutores** (*executors*): procesos JVM en los nodos de trabajo que ejecutan las tareas y guardan datos en caché.

```text
          ┌──────────── Driver ─────────────┐
          │ SparkSession · planes · tareas  │
          └───────┬─────────────────────────┘
                  │ pide recursos
          ┌───────▼──────────┐
          │ Gestor de clúster│  Standalone · YARN · Kubernetes
          └───────┬──────────┘
        ┌─────────┼─────────┐
   Ejecutor 1  Ejecutor 2  Ejecutor 3   (tareas en paralelo)
```

La pregunta de esta sección es: **¿dónde corre el driver?** De eso tratan los modos de despliegue.
""" + refs([(1, "Cluster Mode Overview", DOCS + "cluster-overview.html")]))

nb.md(f"""
## 3. Modos de despliegue: local, client y cluster

| Modo | ¿Dónde corre el driver? | ¿Dónde corren los ejecutores? | Uso típico |
|---|---|---|---|
| **local** (`--master local[*]`) | En tu máquina | En el **mismo proceso** que el driver (hilos) | Aprender, pruebas unitarias |
| **client** (`--deploy-mode client`) | En la máquina que lanza la aplicación (tu portátil, un nodo *edge*, un notebook) | En el clúster | Trabajo interactivo, notebooks |
| **cluster** (`--deploy-mode cluster`) | **Dentro del clúster**, en un nodo elegido por el gestor | En el clúster | Trabajos de producción programados |

Detalles importantes{sup(2)}:

* `local[4]` usa 4 hilos; `local[*]` usa tantos hilos como núcleos; `local` usa **1** hilo.
* En **client**, si cierras tu portátil o se corta la red, el driver muere y la aplicación falla. La salida de `print`
  y `show()` aparece en tu consola.
* En **cluster**, puedes desconectarte: el driver sigue en el clúster. La salida queda en los **logs** del driver.
* El modo por defecto de `spark-submit` es **client**.
""" + refs([(2, "Submitting Applications", DOCS + "submitting-applications.html")]))
nb.code('''
for clave in ["spark.master", "spark.submit.deployMode", "spark.app.name"]:
    try:
        print(f"{clave:24} = {spark.conf.get(clave)}")
    except Exception as e:
        print(f"{clave:24} → no disponible aquí ({type(e).__name__})")
''')
nb.md("""
> 💡 En Databricks serverless no verás `local[*]`: el cómputo lo gestiona Databricks y tu notebook es un **cliente**
> de Spark Connect. Localmente verás `local[*]` y `client`.
""")

nb.md(f"""
## 4. `spark-submit` y gestores de clúster

`spark-submit` es el comando para **lanzar** una aplicación (un `.py`, un `.jar`) en cualquier gestor{sup(3)}:

```bash
spark-submit \\
  --master yarn \\
  --deploy-mode cluster \\
  --num-executors 10 \\
  --executor-cores 4 \\
  --executor-memory 8g \\
  --driver-memory 4g \\
  --conf spark.sql.shuffle.partitions=200 \\
  --py-files utilidades.zip \\
  mi_trabajo.py 2026-12-01
```

| Valor de `--master` | Gestor |
|---|---|
| `local`, `local[4]`, `local[*]` | Sin gestor: todo en un proceso |
| `spark://host:7077` | **Standalone**, el gestor propio de Spark |
| `yarn` | **Hadoop YARN** |
| `k8s://https://host:443` | **Kubernetes** (los ejecutores son *pods*) |

> ℹ️ **Mesos** quedó obsoleto en Spark 3.2 y se eliminó en Spark 4. En Databricks no usas `spark-submit` a mano: el
> gestor es de Databricks y lanzas trabajos con **Jobs** (Bloque 20).
""" + refs([(3, "Submitting Applications: Master URLs", DOCS + "submitting-applications.html#master-urls")]))
nb.code('''
# Un script de ejemplo, igual al que lanzarías con spark-submit
SCRIPT = Path(RUTA_SALIDA, "mi_trabajo.py")
SCRIPT.write_text(\'\'\'
import sys
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("mi_trabajo").getOrCreate()
n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
print("RESULTADO:", spark.range(n).selectExpr("sum(id) AS total").first()["total"])
print("MASTER:", spark.sparkContext.master, "| DEPLOY:", spark.conf.get("spark.submit.deployMode"))
spark.stop()
\'\'\')
print(SCRIPT.read_text())
''')
nb.code('''
import shutil as _sh, subprocess, sys

spark_submit = _sh.which("spark-submit") or str(Path(sys.executable).parent / "spark-submit")
if not EN_DATABRICKS and Path(spark_submit).exists():
    import pyspark, os
    entorno = dict(os.environ, SPARK_HOME=os.environ.get("SPARK_HOME", str(Path(pyspark.__file__).parent)),
                   PYSPARK_PYTHON=sys.executable)
    r = subprocess.run([spark_submit, "--master", "local[2]", "--conf", "spark.ui.enabled=false",
                        str(SCRIPT), "100"], capture_output=True, text=True, timeout=300, env=entorno)
    lineas = [l for l in r.stdout.splitlines() if l.startswith(("RESULTADO", "MASTER"))]
    print("\\n".join(lineas) if lineas else "spark-submit no se pudo ejecutar aquí:\\n" + r.stderr[-400:])
else:
    print("En Databricks no se usa spark-submit desde un notebook: los trabajos se lanzan con Jobs.")
    print("El comando sería: spark-submit --master local[2]", SCRIPT.name, "100")
''')

nb.md(f"""
## 5. Recursos y configuración

### ¿Cuántas tareas en paralelo?

**Ranuras de tareas** (*task slots*) = número de ejecutores × núcleos por ejecutor. Con 10 ejecutores de 4 núcleos
hay 40 tareas simultáneas. Si un stage tiene 200 tareas, se ejecuta en `ceil(200 / 40) = 5` **oleadas** (*waves*).

### ¿Cuánta memoria pide cada ejecutor?

`spark.executor.memory` (*heap* de la JVM) + **overhead** (`spark.executor.memoryOverhead`), que por defecto es el
**10 %** de la memoria del ejecutor con un mínimo de **384 MB**{sup(4)}. Un ejecutor de 8 GB pide unos 8,8 GB al
gestor.

### ¿De dónde sale cada configuración? (de mayor a menor prioridad)

1. Lo que pones **en el código**: `SparkSession.builder.config(...)` o `spark.conf.set(...)` (esto último solo para
   propiedades de tiempo de ejecución, como las de Spark SQL).
2. Las opciones de **`spark-submit`**: `--conf clave=valor`, `--executor-memory`...
3. El archivo **`spark-defaults.conf`**.
4. El **valor por defecto** de Spark.

> ⚠️ Propiedades como `spark.executor.memory` o `spark.executor.instances` se leen **al arrancar** la aplicación:
> cambiarlas con `spark.conf.set` después no tiene efecto. Las de Spark SQL (`spark.sql.shuffle.partitions`) sí se
> pueden cambiar en caliente.

> ℹ️ En Databricks serverless verás `spark.sql.shuffle.partitions = auto` (Databricks lo ajusta solo) y el error
> `CONFIG_NOT_AVAILABLE` para `spark.executor.memory`: los recursos los gestiona la plataforma.
""" + refs([(4, "Spark Configuration", DOCS + "configuration.html")]))
nb.code('''
def recursos(ejecutores, nucleos, memoria_gb):
    overhead_gb = max(0.384, 0.10 * memoria_gb)
    return {"ranuras": ejecutores * nucleos,
            "memoria_por_ejecutor_gb": round(memoria_gb + overhead_gb, 2),
            "memoria_total_gb": round(ejecutores * (memoria_gb + overhead_gb), 2)}


print(recursos(10, 4, 8))
print(recursos(3, 2, 2))      # overhead = 384 MB, porque el 10 % de 2 GB es menor
''')
nb.code('''
# Propiedad de tiempo de ejecución: se puede cambiar
anterior = spark.conf.get("spark.sql.shuffle.partitions")
spark.conf.set("spark.sql.shuffle.partitions", "16")
print("shuffle.partitions:", anterior, "→", spark.conf.get("spark.sql.shuffle.partitions"))
spark.conf.set("spark.sql.shuffle.partitions", anterior)

# Propiedad estática: no se puede cambiar con la aplicación en marcha
try:
    spark.conf.set("spark.executor.memory", "16g")
    print("spark.executor.memory aceptada (sin efecto hasta reiniciar)")
except Exception as e:
    print("spark.executor.memory →", type(e).__name__, "|", str(e).strip().splitlines()[0][:110])
''')

nb.md(f"""
## 6. Spark Connect: arquitectura cliente-servidor

**Spark Connect** (Spark 3.4+){sup(5)} separa el **cliente** (tu aplicación o notebook) del **servidor** (el driver
de Spark):

```text
  Cliente (tu código PySpark)                       Servidor Spark Connect (driver)
  ┌──────────────────────────┐   plan sin resolver   ┌──────────────────────────────┐
  │ df.filter(...).groupBy() │ ───── gRPC ─────────► │ analiza, optimiza y ejecuta  │
  │ (biblioteca ligera)      │ ◄── Apache Arrow ──── │ en los ejecutores del clúster│
  └──────────────────────────┘     resultados        └──────────────────────────────┘
```

* El cliente construye un **plan lógico sin resolver** y lo envía por **gRPC** cuando hace falta (una acción, el
  esquema...). Los resultados vuelven en formato **Apache Arrow**.
* El cliente **no** tiene JVM ni `SparkContext`: es una biblioteca de Python ligera (`pip install pyspark-client`
  o `pyspark[connect]`).
* Te conectas con una URL `sc://host:15002`:

```python
spark = SparkSession.builder.remote("sc://mi-servidor:15002").getOrCreate()
```

**Ventajas:** estabilidad (si tu código consume mucha memoria, no tumba el driver), actualizaciones independientes de
cliente y servidor, clientes en otros lenguajes (Go, Rust, Swift...) y conectarte desde cualquier sitio (IDE,
aplicaciones web).
""" + refs([(5, "Spark Connect Overview", DOCS + "spark-connect-overview.html")]))

nb.md(f"""
## 7. Diferencias prácticas entre Spark clásico y Spark Connect

| Aspecto | Spark clásico | Spark Connect |
|---|---|---|
| Dónde corre tu código Python | En el mismo proceso que el driver | En un cliente separado |
| `spark.sparkContext`, RDD | ✅ | ❌ No disponibles |
| Errores de análisis (columna inexistente) | Al **definir** la transformación | Al **ejecutar** o pedir el esquema (`columns`, `printSchema`) |
| `df.columns`, `df.schema` | Locales, baratos | Una **llamada al servidor** |
| Archivos y dependencias | `sc.addPyFile`, `--py-files` | `spark.addArtifacts(..., pyfile=True)` |
| Sesión | Una por proceso con `getOrCreate` | Varias sesiones independientes por servidor |

El cambio más sorprendente es el de los **errores de análisis**{sup(6)}: en Connect, `df.select("no_existe")` no
falla hasta que lo usas. Compruébalo:
""" + refs([(6, "Application Development with Spark Connect", DOCS + "app-dev-spark-connect.html")]))
nb.code('''
from pyspark.errors import PySparkException

try:
    malo = ventas.select("columna_que_no_existe")
    print("1) Definición: sin error (análisis diferido, típico de Spark Connect)")
except PySparkException as e:
    print("1) Definición: error inmediato (típico de Spark clásico) →", e.getErrorClass())
    malo = None

if malo is not None:
    try:
        malo.columns
    except PySparkException as e:
        print("2) Al pedir columns: error →", e.getErrorClass())
''')
nb.code('''
# APIs de Spark clásico que no existen en Spark Connect
for nombre, accion in [("spark.sparkContext", lambda: spark.sparkContext),
                       ("df.rdd", lambda: ventas.rdd)]:
    try:
        accion()
        print(f"{nombre:20} → disponible (Spark clásico)")
    except Exception as e:
        print(f"{nombre:20} → no disponible: {type(e).__name__}")
''')

nb.md(f"""
## 8. Código compatible con Spark Connect

Si tu código usa RDD o `sparkContext`, tradúcelo a la API de DataFrames{sup(7)}:

| Spark clásico | Equivalente compatible |
|---|---|
| `sc.parallelize(datos)` | `spark.createDataFrame(datos, esquema)` |
| `rdd.map(f)` | `select` / `withColumn` con funciones de `F`; si no hay más remedio, UDF o Pandas UDF |
| `rdd.mapPartitions(f)` | `df.mapInPandas(f, esquema)` o `mapInArrow` |
| `rdd.reduceByKey(f)` | `groupBy(...).agg(...)` |
| `rdd.flatMap(f)` | `F.explode(F.split(...))` |
| `sc.textFile(ruta)` | `spark.read.text(ruta)` |
| `sc.broadcast(v)` | Join con `F.broadcast(df)` o un literal con `F.lit` / `F.create_map` |
| Acumuladores | Agregaciones (`F.sum`, `F.count`) |
| `sc.setLogLevel` | Configurar el nivel de log del servidor (no desde el cliente) |
| `df.cache()` | Disponible en Connect clásico; **no** en Databricks serverless (Bloque 13) |
""" + refs([(7, "Spark Connect: supported and unsupported APIs", DOCS + "spark-connect-overview.html#what-is-supported")]))
nb.code('''
# ❌ Versión con RDD (no funciona en Spark Connect)
codigo_rdd = \'\'\'
lineas = spark.sparkContext.textFile(ruta)
conteo = (lineas.flatMap(lambda l: l.lower().split())
                .map(lambda p: (p, 1))
                .reduceByKey(lambda a, b: a + b))
\'\'\'

# ✅ Versión con DataFrames: funciona en Spark clásico y en Spark Connect
conteo = (spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")
               .select(F.explode(F.split(F.lower("value"), r"\\s+")).alias("palabra"))
               .filter(F.col("palabra") != "")
               .groupBy("palabra").count()
               .orderBy(F.desc("count"), "palabra"))
conteo.show(5)
''')

nb.md(f"""
## 9. Spark Connect en Databricks

* Los **notebooks en serverless** y en clústeres con modo de acceso **estándar** usan Spark Connect por debajo: por eso
  `sparkContext`, RDD o `cache()` no están disponibles en Free Edition.
* **Databricks Connect**{sup(8)} es el cliente de Spark Connect para Databricks: ejecutas código desde tu IDE (VS Code,
  PyCharm) y el cómputo corre en el workspace:

```python
from databricks.connect import DatabricksSession
spark = DatabricksSession.builder.serverless().getOrCreate()   # o .clusterId("...")
spark.table("workspace.curso_spark.ventas").limit(5).show()
```

* La versión del paquete `databricks-connect` debe ser compatible con la del runtime del cómputo.
""" + refs([(8, "Databricks Connect", "https://docs.databricks.com/aws/en/dev-tools/databricks-connect/")]))

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Escribe código solo con la **API de DataFrames**: funciona en local, en clústeres clásicos y en Spark Connect.
* `local[*]` para pruebas unitarias; `cluster` para trabajos de producción que no dependen de tu máquina.
* Valida pronto los nombres de columnas (`df.columns`) si vas a trabajar con Spark Connect.
* Configura recursos al lanzar (`spark-submit`, configuración del clúster), no a mitad del programa.

### ❌ Malas prácticas

* Depender de `sparkContext` o RDD en código nuevo.
* Lanzar trabajos largos en modo **client** desde un portátil.
* Pedir `df.columns` o `df.schema` dentro de un bucle grande en Spark Connect: cada llamada va al servidor.
* Ejecutores enormes (más de ~5 núcleos o decenas de GB) o diminutos (1 núcleo): pierdes paralelismo o eficiencia.

### 💡 Tips para el examen

* Deploy modes: **client** → driver donde lanzas; **cluster** → driver en el clúster; **local** → todo en un proceso.
* El modo por defecto de `spark-submit` es client. `local[*]` = un hilo por núcleo.
* Ranuras = ejecutores × núcleos. Overhead = máx(384 MB, 10 %).
* Spark Connect: cliente-servidor, gRPC + Arrow, plan sin resolver, sin RDD ni `sparkContext`,
  `SparkSession.builder.remote("sc://host:15002")`, puerto por defecto **15002**.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Dónde está el driver?

Para cada situación, indica el modo de despliegue: (a) pruebas unitarias en tu portátil sin clúster; (b) un analista
explora datos desde un notebook conectado a un clúster YARN; (c) un trabajo nocturno que debe seguir aunque se apague
la máquina desde la que se lanzó.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

(a) **local**: no hay clúster, driver y ejecutores en un proceso. (b) **client**: el driver vive en el notebook para ver
los resultados al instante. (c) **cluster**: el driver corre dentro del clúster y no depende de la máquina de origen.
</details>""")
nb.code('''
respuestas = {"a": "local", "b": "client", "c": "cluster"}
for k, v in respuestas.items():
    print(k, "→", v)
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Oleadas de tareas

Un clúster tiene 6 ejecutores de 5 núcleos. Un stage lee 12 GB en archivos con particiones de 128 MB. ¿Cuántas tareas
tiene el stage y en cuántas oleadas se ejecuta? ¿Y si duplicas los ejecutores?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Tareas = 12 × 1024 / 128 = 96. Ranuras = 6 × 5 = 30. Oleadas = ceil(96 / 30) = 4 (la última, con solo 6 tareas,
deja 24 ranuras ociosas). Con 12 ejecutores: 60 ranuras → 2 oleadas.
</details>""")
nb.code('''
import math


def oleadas(datos_gb, particion_mb, ejecutores, nucleos):
    tareas = math.ceil(datos_gb * 1024 / particion_mb)
    return tareas, math.ceil(tareas / (ejecutores * nucleos))


print("6 ejecutores: (tareas, oleadas) =", oleadas(12, 128, 6, 5))
print("12 ejecutores:(tareas, oleadas) =", oleadas(12, 128, 12, 5))
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Migrar a Spark Connect

Reescribe sin RDD: a partir de `ventas`, calcula el importe total por `metodo_pago` (cantidad × precio × (1 −
descuento)), redondeado a 2 decimales, ordenado de mayor a menor. Código original:

```python
(ventas.rdd.map(lambda r: (r.metodo_pago, r.cantidad * r.precio_unitario * (1 - r.descuento)))
           .reduceByKey(lambda a, b: a + b).sortBy(lambda t: -t[1]).collect())
```
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`map` + `reduceByKey` es un `groupBy().agg(F.sum(...))`; `sortBy` es `orderBy`. Además de ser compatible con Connect,
es más rápido: Catalyst optimiza el plan y no hay serialización de filas a Python.
</details>""")
nb.code('''
(ventas.groupBy("metodo_pago")
       .agg(F.round(F.sum(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))), 2).alias("importe"))
       .orderBy(F.desc("importe"))
       .show())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Validar columnas antes de ejecutar

En Spark Connect, un nombre de columna mal escrito no falla hasta la acción, quizá tras minutos de trabajo. Escribe
`seleccionar_seguro(df, columnas)` que compruebe **antes** con una sola consulta del esquema y lance `ValueError` con
la lista de columnas que faltan. Pruébala con una lista correcta y otra con dos errores.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Guardamos `df.columns` en una variable (una sola llamada al servidor en Connect) y comparamos. Así el error aparece al
principio, con un mensaje claro, igual en Spark clásico y en Spark Connect.
</details>""")
nb.code('''
def seleccionar_seguro(df, columnas):
    existentes = set(df.columns)                       # una sola consulta del esquema
    faltan = [c for c in columnas if c not in existentes]
    if faltan:
        raise ValueError(f"Columnas inexistentes: {faltan}")
    return df.select(*columnas)


print(seleccionar_seguro(ventas, ["id_venta", "canal"]).columns)
try:
    seleccionar_seguro(ventas, ["id_venta", "monto", "Canal_"])
except ValueError as e:
    print("❌", e)
''')

nb.md("Limpieza de los archivos de este bloque:")
nb.code('''
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
## 12. Resumen

* Driver + gestor de clúster + ejecutores. El modo de despliegue dice dónde corre el driver.
* **local** (un proceso), **client** (driver donde lanzas, por defecto), **cluster** (driver en el clúster).
* `spark-submit --master {local[*] | spark://... | yarn | k8s://...} --deploy-mode {client | cluster}`.
* Ranuras = ejecutores × núcleos; overhead = máx(384 MB, 10 %). Prioridad: código > spark-submit > spark-defaults.
* Spark Connect: cliente ligero que envía planes sin resolver por gRPC; resultados en Arrow; `sc://host:15002`.
* Sin `sparkContext` ni RDD; errores de análisis diferidos. En Databricks, serverless y Databricks Connect lo usan.

**Siguiente:** `B18_ejercicios.ipynb`, `B18_guia_teorica.pdf` y `B18_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
