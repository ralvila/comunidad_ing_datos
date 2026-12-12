"""Construye el notebook de teoría del Bloque 2 · Arquitectura de Apache Spark."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_arquitectura_spark" / "B02_teoria_arquitectura.ipynb"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md(f"""
# Bloque 2 · Arquitectura de Apache Spark

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante (requiere el Bloque 1)
**Tiempo estimado:** 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** al
> final de cada sección.

---

## 🎯 Objetivos del bloque

Al terminar podrás:

1. Describir los componentes de una aplicación Spark: **driver, executors, cluster manager y worker nodes**.
2. Explicar los **cluster managers** y los **modos de despliegue** (local, client y cluster).
3. Recorrer el **ciclo de vida** de una aplicación, desde el código hasta los resultados.
4. Explicar la jerarquía **Job → Stage → Task** y el papel del **DAG**.
5. Profundizar en la **evaluación perezosa** y en los planes lógico y físico.
6. Distinguir transformaciones **narrow** y **wide** y saber cuándo hay **shuffle**.
7. Orientarte en la **Spark UI**.

Este bloque cubre buena parte de la sección **Apache Spark Architecture and Components (20 % del examen)**
y prepara la sección **Troubleshooting and Tuning (10 %)**.

## 📚 Contenido

1. Preparación del entorno
2. Componentes de una aplicación Spark
3. Cluster managers y modos de despliegue
4. Ciclo de vida de una aplicación
5. Jobs, stages, tasks y el DAG
6. Evaluación perezosa en profundidad
7. Transformaciones narrow y wide
8. El shuffle
9. Introducción a la Spark UI
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import functions as F
import io
import re
from contextlib import redirect_stdout


def plan_fisico(df):
    """Devuelve como texto el plan físico que imprime df.explain()."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        df.explain()
    return buffer.getvalue()


def contar_shuffles(df):
    """Cuenta los shuffles del plan físico, sin contar los broadcast.

    Spark clásico los muestra como "Exchange hashpartitioning(...)" o "Exchange rangepartitioning(...)";
    Photon (Databricks serverless) los muestra como "PhotonShuffleExchangeSink".
    """
    total = 0
    lineas = plan_fisico(df).splitlines()
    for i, linea in enumerate(lineas):
        if "Broadcast" in linea or "Reused" in linea:
            continue
        # Photon marca el broadcast en la línea anterior: "PhotonShuffleMapStage EXECUTOR_BROADCAST"
        if "ShuffleExchangeSink" in linea and i > 0 and "BROADCAST" in lineas[i - 1].upper():
            continue
        if "ShuffleExchangeSink" in linea or re.search(r"\\bExchange (hash|range|roundrobin|single)", linea, re.IGNORECASE):
            total += 1
    return total


ventas = (spark.read.option("header", True).option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))
clientes = (spark.read.option("header", True).option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))
print("Funciones auxiliares listas: plan_fisico(df) y contar_shuffles(df)")
''')

# ───────────────────────────── 2. COMPONENTES ─────────────────────────────
nb.md(f"""
## 2. Componentes de una aplicación Spark

Una **aplicación Spark** es un programa (un notebook, un script) que usa Spark. Cuando se ejecuta en un
cluster, intervienen cuatro piezas{sup(1)}:

```
                ┌──────────────────────┐  1. pide recursos   ┌───────────────────┐
                │        DRIVER        │ ──────────────────► │  CLUSTER MANAGER  │
                │ SparkSession         │                     │ YARN / K8s /      │
                │ DAG Scheduler        │                     │ Standalone        │
                │ Task Scheduler       │                     └─────────┬─────────┘
                └──────────┬───────────┘                               │ 2. lanza executors
          3. envía tareas  │  ▲ resultados                             ▼
      ┌────────────────────┼──┴───────────────┬──────────────────────────────────┐
      ▼                    ▼                  ▼                                  │
 ┌──────────┐        ┌──────────┐       ┌──────────┐      Worker nodes (máquinas) │
 │ EXECUTOR │        │ EXECUTOR │       │ EXECUTOR │                              │
 │ [T][T][T]│        │ [T][T][T]│       │ [T][T][T]│  T = tarea en un core (slot) │
 └──────────┘        └──────────┘       └──────────┘                              │
```

| Componente | ¿Qué es? | Responsabilidades |
|---|---|---|
| **Driver** | El proceso que ejecuta tu programa (la función `main` o el notebook). Hay **uno por aplicación**. | Crea la `SparkSession`, convierte tu código en un plan, lo divide en **jobs, stages y tasks**, las asigna a los executors y recibe los resultados. |
| **Executor** | Proceso (una JVM) que corre en un worker node. Hay **muchos por aplicación**. | Ejecuta las tareas, guarda datos en **caché** y escribe los datos de shuffle. Informa su estado al driver. |
| **Cluster manager** | Servicio externo que administra las máquinas del cluster. | **Asigna recursos** (máquinas, cores, memoria) y lanza los executors. No sabe nada de tu lógica. |
| **Worker node** | Cada máquina del cluster que puede alojar executors. | Proporciona CPU, memoria y disco. |

### 2.1 Cores, slots y paralelismo

* Cada executor tiene un número de **cores** (por ejemplo, 4). Cada core puede ejecutar **una tarea a la vez**:
  por eso también se les llama **slots**.
* **Paralelismo máximo = número de executors × cores por executor.**
* Ejemplo: 5 executors × 4 cores = **20 tareas simultáneas**.

### 2.2 SparkSession y SparkContext

* **`SparkSession`** (desde Spark 2.0) es el **punto de entrada unificado**: lectura de datos, SQL,
  configuración, catálogo. En Databricks ya existe como `spark`.
* **`SparkContext`** es el punto de entrada antiguo, de bajo nivel (RDDs, broadcast, accumulators).
  Se accede con `spark.sparkContext`. **No está disponible en Spark Connect ni en serverless.**

> 📝 **Examen:** preguntas típicas: *"¿Qué componente divide un job en stages?"* → el **driver**
> (su DAG Scheduler). *"¿Quién asigna recursos?"* → el **cluster manager**. *"¿Dónde se guardan los datos
> en caché?"* → en la memoria de los **executors**.
""")
nb.code('''
print("Versión de Spark:", spark.version)
print("Particiones de shuffle por defecto:", spark.conf.get("spark.sql.shuffle.partitions"))

# Información de bajo nivel: solo disponible en clusters clásicos o en Spark local
try:
    sc = spark.sparkContext
    print("Master (cluster manager):", sc.master)
    print("Paralelismo por defecto (≈ cores totales):", sc.defaultParallelism)
except Exception as error:
    print("SparkContext no disponible aquí (Spark Connect / serverless):", type(error).__name__)
''')
nb.md(refs([(1, "Cluster Mode Overview", "https://spark.apache.org/docs/latest/cluster-overview.html")]))

# ───────────────────────────── 3. CLUSTER MANAGERS ─────────────────────────────
nb.md(f"""
## 3. Cluster managers y modos de despliegue

### 3.1 Cluster managers soportados{sup(2)}

| Cluster manager | Descripción |
|---|---|
| **Standalone** | Cluster manager simple incluido con Spark. |
| **Hadoop YARN** | El gestor de recursos de Hadoop; muy común en clusters *on-premise*. |
| **Kubernetes** | Ejecuta driver y executors como *pods* de contenedores. |
| **Local** | No es un cluster manager: todo corre en un solo proceso (`master("local[*]")`). Útil para aprender y probar. |

> Apache Mesos fue deprecado en Spark 3.2 y **eliminado en Spark 4.0**{sup(3)}. En **Databricks** no eliges
> cluster manager: la plataforma lo gestiona por ti.

### 3.2 Modos de despliegue (deploy modes)

El modo de despliegue indica **dónde corre el driver**{sup(4)}:

| Modo | ¿Dónde está el driver? | ¿Cuándo usarlo? |
|---|---|---|
| **Client** | En la máquina desde donde se lanza la aplicación (tu PC, un *gateway*, un notebook). Los executors están en el cluster. | Trabajo interactivo y depuración: ves la salida en tu consola. Si cierras tu máquina, la aplicación muere. |
| **Cluster** | **Dentro del cluster**, en uno de los worker nodes. | Jobs de producción: no dependen de la máquina que los lanzó. |
| **Local** | Driver y executor en el **mismo proceso** de una sola máquina. | Pruebas, aprendizaje, desarrollo. Sin paralelismo real entre máquinas. |

```bash
# Ejemplos con spark-submit (fuera de Databricks)
spark-submit --master yarn --deploy-mode client  mi_app.py
spark-submit --master yarn --deploy-mode cluster mi_app.py
spark-submit --master "local[4]" mi_app.py          # 4 hilos en una sola máquina
```

* `local` = 1 hilo; `local[4]` = 4 hilos; `local[*]` = tantos hilos como cores tenga la máquina.
* **Spark Connect** (Bloque 18) añade otra forma de conectarse: un cliente ligero que habla con un
  servidor Spark remoto.

> 📝 **Examen (sección Spark Connect, 5 %):** debes saber distinguir los modos **client, cluster y local**.
""")
nb.md(refs([
    (2, "Cluster Mode Overview: tipos de cluster manager", "https://spark.apache.org/docs/latest/cluster-overview.html#cluster-manager-types"),
    (3, "Notas de la versión Spark 4.0.0", "https://spark.apache.org/releases/spark-release-4-0-0.html"),
    (4, "Submitting Applications (spark-submit y deploy modes)", "https://spark.apache.org/docs/latest/submitting-applications.html"),
]))

# ───────────────────────────── 4. CICLO DE VIDA ─────────────────────────────
nb.md("""
## 4. Ciclo de vida de una aplicación

1. **Inicio:** se lanza la aplicación y arranca el **driver**, que crea la `SparkSession`.
2. **Recursos:** el driver pide recursos al **cluster manager**, que lanza los **executors** en los workers.
3. **Código:** el driver ejecuta tu programa. Cada **transformación** solo agrega pasos al plan.
4. **Acción:** cuando aparece una **acción**, el driver:
   * Optimiza el plan (Catalyst) y genera el **plan físico**.
   * Crea un **job**, lo divide en **stages** (cortando en cada shuffle) y cada stage en **tasks** (una por partición).
   * Envía las tasks a los executors.
5. **Ejecución:** los executors procesan sus particiones y devuelven resultados (o escriben datos).
6. **Fin:** al terminar la aplicación (`spark.stop()`), se liberan los executors.

> 💡 En Databricks el ciclo de vida del cómputo lo maneja la plataforma: no llames `spark.stop()`
> en un notebook, porque detendrías la sesión compartida.
""")

# ───────────────────────────── 5. JOBS STAGES TASKS ─────────────────────────────
nb.md(f"""
## 5. Jobs, stages, tasks y el DAG

| Concepto | Definición | ¿Qué lo crea? |
|---|---|---|
| **Job** | Todo el trabajo necesario para responder **una acción**. | Cada acción (`count`, `show`, `collect`, `write`...). Algunas operaciones generan jobs extra (por ejemplo, `inferSchema`). |
| **Stage** | Grupo de tareas que pueden ejecutarse **sin mover datos** entre particiones. | Spark corta el job en stages **en cada shuffle** (transformación wide). |
| **Task** | Unidad mínima de trabajo: aplica las operaciones de un stage a **una partición**. | Una por partición del stage. |

### 5.1 El DAG (Directed Acyclic Graph)

Spark representa el trabajo como un **grafo dirigido y acíclico**{sup(5)}: los nodos son operaciones y
las flechas indican de qué datos depende cada paso. *Dirigido* porque va en una sola dirección y
*acíclico* porque nunca vuelve atrás. El **DAG Scheduler** del driver recorre ese grafo y lo divide en stages.

```
 Job (acción: show)
 ├── Stage 0: FileScan csv → Filter → Project → HashAggregate parcial     (narrow)
 │             └── tasks: una por partición del archivo
 │   ═══════ shuffle (Exchange) ═══════
 └── Stage 1: HashAggregate final → resultado
               └── tasks: una por partición de shuffle
```

Veamos el plan de una consulta con un `groupBy`:
""")
nb.code('''
consulta = (ventas
    .filter(F.col("canal") == "web")
    .select("metodo_pago", "cantidad")
    .groupBy("metodo_pago")
    .agg(F.sum("cantidad").alias("unidades")))

consulta.explain()
print("Shuffles en el plan:", contar_shuffles(consulta))
''')
nb.md(f"""
**Cómo leerlo (de abajo hacia arriba):**

1. `FileScan csv`: lectura. Fíjate en `PushedFilters` (el filtro se envía al lector) y en `ReadSchema` (solo lee 3 columnas).
2. `Filter` y `Project`: transformaciones narrow, en el mismo stage.
3. `HashAggregate(... partial_sum ...)`: **agregación parcial** en cada partición, antes del shuffle (reduce los datos a mover).
4. `Exchange hashpartitioning(metodo_pago, N)`: **shuffle**. Aquí termina un stage y empieza otro.
5. `HashAggregate(... sum ...)`: agregación final.

Con **1 shuffle** este job tiene **2 stages**. Regla práctica: **stages ≈ número de shuffles + 1**
(AQE puede agregar o reutilizar stages; la Spark UI muestra el número real){sup(6)}.

> 📝 **Examen:** *"¿Qué provoca un nuevo stage?"* → un **shuffle** (transformación wide).
> *"¿Cuántas tareas tiene un stage?"* → tantas como **particiones** procesa.
""")
nb.code('''
# Una acción = un job. Contemos cuántas tareas tendría el primer stage:
# (una por partición de lectura)
particiones_lectura = ventas.select(F.spark_partition_id().alias("p")).distinct().count()
print("Particiones al leer ventas.csv →", particiones_lectura, "tareas en el primer stage")
''')
nb.md(refs([
    (5, "RDD Programming Guide: RDD Operations", "https://spark.apache.org/docs/latest/rdd-programming-guide.html#rdd-operations"),
    (6, "Web UI: Jobs y Stages", "https://spark.apache.org/docs/latest/web-ui.html"),
]))

# ───────────────────────────── 6. LAZY EVALUATION ─────────────────────────────
nb.md(f"""
## 6. Evaluación perezosa en profundidad

Cuando escribes transformaciones, Spark construye un **plan lógico**. Al llegar una acción, el optimizador
**Catalyst**{sup(7)} lo transforma en varias fases:

```
 Código ─► Plan lógico sin resolver ─► Plan lógico analizado ─► Plan lógico optimizado ─► Plan(es) físico(s) ─► Ejecución
            (nombres sin validar)       (columnas y tipos         (reglas: pushdown,         (elige algoritmos:
                                         verificados)              poda de columnas...)        joins, agregaciones)
```

Podemos ver todas las fases con `explain(mode="extended")`. Observa que escribimos el filtro **después**
del `withColumn`, pero en el plan optimizado el filtro se aplica **antes** (lo más cerca posible de la lectura):
""")
nb.code('''
perezoso = (ventas
    .withColumn("total", F.col("cantidad") * F.col("precio_unitario"))
    .filter(F.col("canal") == "app"))

perezoso.explain(mode="extended")
''')
nb.md(f"""
### 6.1 ¿Cuándo aparecen los errores?

* **Errores de análisis** (una columna que no existe): en Spark clásico aparecen **al definir** la
  transformación, porque el análisis es inmediato. En **Spark Connect / serverless** el análisis también es
  perezoso: el error aparece **en la primera acción** (o al pedir el esquema){sup(8)}.
* **Errores de datos** (por ejemplo, convertir `'abc'` a número en modo ANSI): siempre aparecen **al ejecutar una acción**,
  porque solo entonces se procesan los datos.
""")
nb.code('''
try:
    df_malo = ventas.select("columna_que_no_existe")
    print("La transformación se definió sin error (análisis perezoso: Spark Connect).")
    df_malo.show()
except Exception as error:
    print("Error de análisis:", type(error).__name__)
''')
nb.md(f"""
> 📝 **Examen:** la evaluación perezosa permite **optimizar el plan completo**, **evitar cálculos
> innecesarios** (por ejemplo, con `limit`) y combinar varias operaciones en un solo paso
> (*pipelining* dentro de un stage).
""")
nb.md(refs([
    (7, "Deep Dive into Spark SQL's Catalyst Optimizer", "https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html"),
    (8, "Spark Connect Overview", "https://spark.apache.org/docs/latest/spark-connect-overview.html"),
]))

# ───────────────────────────── 7. NARROW / WIDE ─────────────────────────────
nb.md(f"""
## 7. Transformaciones narrow y wide

| | **Narrow (estrecha)** | **Wide (amplia)** |
|---|---|---|
| Dependencia | Cada partición de salida depende de **una** partición de entrada. | Cada partición de salida depende de **muchas** particiones de entrada. |
| ¿Mueve datos? | No. | Sí: **shuffle**. |
| Stages | Se encadenan en el **mismo stage** (*pipelining*). | Crean un **nuevo stage**. |
| Ejemplos | `select`, `filter`/`where`, `withColumn`, `drop`, `cast`, `union`, `coalesce`, `sample`, `explode` | `groupBy().agg()`, `join` (sin broadcast), `orderBy`/`sort`, `distinct`, `dropDuplicates`, `repartition`, funciones de ventana con `partitionBy` |

Comprobémoslo contando los `Exchange` del plan de cada operación{sup(9)}:
""")
nb.code('''
operaciones = {
    "filter":            ventas.filter(F.col("cantidad") > 2),
    "select":            ventas.select("canal", "cantidad"),
    "withColumn":        ventas.withColumn("doble", F.col("cantidad") * 2),
    "union":             ventas.union(ventas),
    "coalesce(2)":       ventas.coalesce(2),
    "groupBy().count()": ventas.groupBy("canal").count(),
    "distinct":          ventas.select("canal").distinct(),
    "orderBy":           ventas.orderBy("fecha_hora"),
    "repartition(8)":    ventas.repartition(8),
    "join (tabla pequeña)": ventas.join(clientes.select("id_cliente", "pais"), "id_cliente"),
    "join (sort-merge)": ventas.join(clientes.select("id_cliente", "pais").hint("merge"), "id_cliente"),
}
for nombre, df in operaciones.items():
    n = contar_shuffles(df)
    if n:
        etiqueta = "(wide)"
    elif nombre.startswith("join"):
        etiqueta = "(sin shuffle: broadcast; un join sigue siendo wide en teoría)"
    else:
        etiqueta = "(narrow)"
    print(f"{nombre:22s} → {n} shuffle(s)  {etiqueta}")
''')
nb.md("""
> 💡 `union` es narrow: solo concatena las particiones de ambos DataFrames.
> `coalesce` es narrow: **une** particiones vecinas sin shuffle (solo puede **reducir**).
> **Joins:** si una tabla es pequeña (menos de 10 MB por defecto), Spark la difunde a todos los executors
> (*BroadcastHashJoin*) y **no hay shuffle**. Con la pista `.hint("merge")` forzamos un *SortMergeJoin*,
> que necesita **dos** `Exchange` (uno por cada lado). Lo veremos a fondo en el Bloque 7.
""")
nb.md(refs([(9, "RDD Programming Guide: Shuffle operations", "https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations")]))

# ───────────────────────────── 8. SHUFFLE ─────────────────────────────
nb.md(f"""
## 8. El shuffle

Un **shuffle** redistribuye los datos para que todas las filas con la misma clave terminen en la misma
partición. Es **la operación más costosa** de Spark porque implica{sup(10)}:

1. **Serializar** las filas y **escribirlas en disco local** (*shuffle write*) en el stage anterior.
2. **Transferirlas por la red** entre executors.
3. **Leerlas y deserializarlas** (*shuffle read*) en el stage siguiente.

```
 Map 0: [CO][MX][ES][CO] ─┐          ┌─► Reduce 0: todas las CO
 Map 1: [MX][MX][CO][ES] ─┼─ red ────┼─► Reduce 1: todas las MX
 Map 2: [ES][CO][MX][ES] ─┘          └─► Reduce 2: todas las ES
```

### 8.1 ¿Cuántas particiones hay después de un shuffle?

* Lo controla **`spark.sql.shuffle.partitions`** (por defecto **200**).
* Con **AQE** (*Adaptive Query Execution*, activo por defecto desde Spark 3.2){sup(11)}, Spark **combina**
  automáticamente particiones pequeñas después del shuffle (*coalesce*), así que el número real suele ser menor.
""")
nb.code('''
agrupado = ventas.groupBy("metodo_pago").count()

print("spark.sql.shuffle.partitions =", spark.conf.get("spark.sql.shuffle.partitions"))
try:
    print("AQE activo:", spark.conf.get("spark.sql.adaptive.enabled"))
except Exception:
    # En serverless esta configuración no se puede consultar: AQE siempre está activo.
    print("AQE activo: no se puede consultar en serverless (allí siempre está activo)")

# ¿En cuántas particiones quedó realmente el resultado del shuffle?
particiones_resultado = (agrupado.select(F.spark_partition_id().alias("p")).distinct().count())
print("Particiones con datos después del groupBy:", particiones_resultado)
''')
nb.md("""
Hay solo 5 métodos de pago: aunque se pidan 200 particiones de shuffle, como máximo 5 tendrán datos.
(En local, la celda de configuración fija `spark.sql.shuffle.partitions = 8` para ir más rápido.)
Sin AQE, Spark crearía 200 tareas (195 vacías). AQE las combina y ahorra trabajo.

### 8.2 Cómo reducir el costo del shuffle

* **Filtra y selecciona antes** de agrupar o unir: menos datos que mover.
* Usa **broadcast join** cuando una tabla es pequeña (Bloque 7).
* Evita `repartition` innecesarios; para **reducir** particiones usa `coalesce`.
* Ajusta `spark.sql.shuffle.partitions` al volumen de datos (o deja que AQE lo haga).
* Cuidado con el **data skew**: una clave enorme concentra el shuffle en una sola tarea (Bloque 15).
""")
nb.md(refs([
    (10, "Spark Tuning Guide", "https://spark.apache.org/docs/latest/tuning.html"),
    (11, "Performance Tuning: Adaptive Query Execution", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution"),
]))

# ───────────────────────────── 9. SPARK UI ─────────────────────────────
nb.md(f"""
## 9. Introducción a la Spark UI

La **Spark UI** es la interfaz web que muestra qué está haciendo tu aplicación{sup(12)}:

| Pestaña | Qué muestra | Para qué sirve |
|---|---|---|
| **Jobs** | Un job por acción, con duración y estado. | Encontrar qué acción tardó más. |
| **Stages** | Stages de cada job, tareas, *shuffle read/write*, *spill*, métricas mín/mediana/máx. | Detectar **skew** (una tarea mucho más lenta) y shuffles grandes. |
| **Storage** | DataFrames en caché y cuánto ocupan. | Verificar que `cache()` funcionó. |
| **Environment** | Configuración de Spark y variables. | Confirmar parámetros (por ejemplo `spark.sql.shuffle.partitions`). |
| **Executors** | Memoria, cores, tiempo de GC, tareas fallidas, logs. | Problemas de memoria o executors caídos. |
| **SQL / DataFrame** | Plan de cada consulta con métricas por operador. | Ver filas por operador y dónde se pierde el tiempo. |

### ¿Cómo abrirla?

* **Spark local:** <http://localhost:4040> mientras la sesión está activa.
* **Databricks (cluster clásico):** debajo de la celda ejecutada, despliega **Spark Jobs** y haz clic en **View**;
  o en **Compute → tu cluster → Spark UI**.
* **Databricks serverless / Free Edition:** no hay Spark UI clásica; debajo de la celda usa
  **See performance / Query profile**, que muestra el plan y las métricas de cada consulta{sup(13)}.

> 📝 **Examen:** saber qué pestaña usar: tareas lentas o skew → **Stages**; memoria/GC/logs → **Executors**;
> caché → **Storage**; configuración → **Environment**.
""")
nb.md(refs([
    (12, "Web UI (documentación oficial)", "https://spark.apache.org/docs/latest/web-ui.html"),
    (13, "Databricks: Query profile", "https://docs.databricks.com/aws/en/sql/user/queries/query-profile"),
]))

# ───────────────────────────── 10. PRÁCTICAS ─────────────────────────────
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas
* Revisa el plan con `explain()` y cuenta los `Exchange` antes de ejecutar consultas pesadas.
* **Filtra temprano** y selecciona solo las columnas necesarias.
* Ten un número de particiones **múltiplo del número de cores** para no dejar cores ociosos.
* Usa **modo cluster** para jobs de producción y **client** para trabajo interactivo.
* Deja **AQE activado** (es el valor por defecto).

### ❌ Malas prácticas
* Encadenar `repartition()` "por si acaso": cada uno es un shuffle completo.
* Ordenar (`orderBy`) datos grandes cuando no hace falta: es una transformación wide.
* Llamar `spark.stop()` en un notebook de Databricks.
* Traer datos al driver (`collect`, `toPandas`) para hacer en Python lo que Spark haría distribuido.

### 💡 Tips para el examen
* **Driver**: planifica (DAG Scheduler, Task Scheduler). **Executor**: ejecuta y cachea. **Cluster manager**: asigna recursos.
* **Job** = acción; **Stage** = se corta en cada shuffle; **Task** = una por partición.
* `coalesce` es narrow y solo reduce; `repartition` es wide y puede subir o bajar.
* `spark.sql.shuffle.partitions` = 200 por defecto.
* Client mode: driver fuera del cluster. Cluster mode: driver dentro del cluster.
""")

# ───────────────────────────── 11. EJERCICIOS ─────────────────────────────
nb.md("""
## 11. Ejercicios

---
### 🟢 Ejercicio 1 (fácil) · Narrow o wide

Para cada DataFrame de abajo, predice si tendrá shuffle **antes** de ejecutar. Luego verifica con `contar_shuffles`.

1. `ventas.filter(F.col("descuento") > 0).select("id_venta")`
2. `ventas.groupBy("id_tienda").agg(F.avg("cantidad"))`
3. `ventas.withColumn("anio", F.year("fecha_hora"))`
4. `ventas.dropDuplicates(["id_cliente"])`
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

1. **Narrow** (0 shuffles): filtrar y seleccionar se hace partición por partición.
2. **Wide** (1 shuffle): todas las filas de cada tienda deben reunirse.
3. **Narrow** (0): calcular una columna nueva por fila.
4. **Wide** (1): para saber si un cliente está repetido hay que comparar filas de todas las particiones.
</details>
""")
nb.code('''
# ▶️ Solución ejecutable
casos = {
    "1. filter + select": ventas.filter(F.col("descuento") > 0).select("id_venta"),
    "2. groupBy + avg": ventas.groupBy("id_tienda").agg(F.avg("cantidad")),
    "3. withColumn year": ventas.withColumn("anio", F.year("fecha_hora")),
    "4. dropDuplicates": ventas.dropDuplicates(["id_cliente"]),
}
for nombre, df in casos.items():
    print(f"{nombre:22s} → {contar_shuffles(df)} shuffle(s)")
''')

nb.md("""
---
### 🟡 Ejercicio 2 (medio) · Contar stages

Construye una consulta que: filtre las ventas con `cantidad >= 3`, calcule el total vendido por `canal`
(`cantidad * precio_unitario`) y **ordene** el resultado de mayor a menor.

1. ¿Cuántos shuffles predices? ¿Cuántos stages?
2. Verifica con `contar_shuffles` y lee el plan con `explain()`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

* `groupBy("canal")` → **1 shuffle** (`Exchange hashpartitioning`).
* `orderBy(desc)` → **1 shuffle más** (`Exchange rangepartitioning`): ordenar globalmente exige reunir rangos de valores.
* Total: **2 shuffles → ≈ 3 stages**: (lectura + filtro + agregación parcial) → (agregación final) → (ordenamiento).
* Nota: como el resultado tiene solo 3 filas, AQE puede optimizar en ejecución; el plan estimado igual muestra los dos `Exchange`.
</details>
""")
nb.code('''
# ▶️ Solución ejecutable
ej2 = (ventas
       .filter(F.col("cantidad") >= 3)
       .groupBy("canal")
       .agg(F.sum(F.col("cantidad") * F.col("precio_unitario")).alias("total"))
       .orderBy(F.desc("total")))
ej2.explain()
print("Shuffles:", contar_shuffles(ej2))
ej2.show()
''')

nb.md("""
---
### 🔴 Ejercicio 3 (difícil) · El costo de reparticionar

1. Calcula cuántas filas hay por partición en `ventas` tal como se lee.
2. Aplica `repartition(12)` y repite el cálculo. ¿Las particiones quedaron balanceadas?
3. Cuenta los shuffles de `ventas.coalesce(1)` y de `ventas.repartition(1)`. ¿Por qué son distintos?
4. Cuenta los shuffles de `ventas.repartition(12).repartition(2)`. ¿Esperabas 2? Explica lo que hizo el optimizador.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

* Al leer un archivo pequeño (1,3 MB) suele haber **1 partición** (o pocas): toda la data en una sola tarea.
* `repartition(12)` hace un **shuffle completo** con *round-robin*: 12 particiones de ~1.667 filas, muy balanceadas.
* `coalesce(1)` **une** particiones existentes sin redistribuir filas: **0 shuffles** (narrow).
  `repartition(1)` baraja todas las filas: **1 shuffle**.
* `repartition(12).repartition(2)` muestra **1 solo shuffle**: Catalyst detecta que el primer `repartition`
  es inútil (el segundo lo anula) y lo elimina (regla *CollapseRepartition*). ¡Otro beneficio de la evaluación perezosa!
* Regla: para **reducir** particiones (por ejemplo, antes de escribir pocos archivos) usa `coalesce`;
  para **aumentar** o **balancear**, `repartition`.
</details>
""")
nb.code('''
# ▶️ Solución ejecutable
def filas_por_particion(df):
    return (df.groupBy(F.spark_partition_id().alias("particion")).count()
              .orderBy("particion"))

print("Tal como se lee:")
filas_por_particion(ventas).show()

r12 = ventas.repartition(12)
print("Después de repartition(12):")
filas_por_particion(r12).show()

print("Shuffles en coalesce(1):    ", contar_shuffles(ventas.coalesce(1)))
print("Shuffles en repartition(1): ", contar_shuffles(ventas.repartition(1)))
print("Shuffles en repartition(12).repartition(2):", contar_shuffles(r12.repartition(2)))
''')

nb.md("""
---
### 🟣 Ejercicio 4 (súper difícil) · Diseña una consulta eficiente

Necesitamos, **por país del cliente**, el número de clientes distintos que compraron por la `app`
y el total vendido (`cantidad * precio_unitario * (1 - descuento)`), ordenado por total descendente.

1. Escribe una **primera versión ingenua**: une `ventas` con `clientes` (todas las columnas), luego filtra
   por `canal == "app"`, agrupa y ordena. Cuenta sus shuffles.
2. Escribe una **versión optimizada**: selecciona solo las columnas necesarias, filtra **antes** del join,
   y usa `F.broadcast(...)` para la tabla pequeña. Cuenta sus shuffles.
3. Verifica que ambas dan el mismo resultado y explica la diferencia en el plan.

> En serverless el optimizador puede aplicar algunas mejoras por sí solo (por ejemplo, empujar el filtro
> antes del join, o elegir broadcast automáticamente). Compara los planes y explica lo que veas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

* **Ingenua:** sin pistas, Catalyst igual empuja el filtro antes del join (*predicate pushdown*) y, como
  `clientes` es pequeña (<10 MB), suele elegir **BroadcastHashJoin** automáticamente. Por eso los planes
  pueden parecerse más de lo que esperarías: ¡el optimizador trabaja por ti!
* Si desactivas el broadcast automático (`spark.sql.autoBroadcastJoinThreshold = -1`, solo donde esté
  permitido), la versión ingenua usa **SortMergeJoin** con **2 shuffles** adicionales (uno por lado).
* **Optimizada:** `F.broadcast(clientes_min)` fuerza el broadcast aunque el umbral esté desactivado, y
  `select` reduce las columnas que viajan. Quedan solo los shuffles del `groupBy` y del `orderBy`.
* En nuestras pruebas ambas versiones muestran **3 shuffles**: el `groupBy`, uno adicional por
  `countDistinct` (que agrega en dos fases) y el `orderBy`. La diferencia está en **cuántos datos** viajan
  (menos columnas y menos filas en la optimizada), no en el número de `Exchange`.
* En serverless también verás **3 y 3**: allí `clientes` se envía por broadcast automáticamente incluso
  en la versión ingenua.
* **Lección:** el número de `Exchange` es un buen indicador rápido del costo, pero no el único: también
  importa **cuántas filas y columnas** viajan en cada shuffle.
</details>
""")
nb.code('''
# ▶️ Solución ejecutable
total_expr = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))

ingenua = (ventas.join(clientes, "id_cliente")
           .filter(F.col("canal") == "app")
           .groupBy("pais")
           .agg(F.countDistinct("id_cliente").alias("clientes_app"), F.round(F.sum(total_expr), 2).alias("total"))
           .orderBy(F.desc("total")))

clientes_min = clientes.select("id_cliente", "pais")
optimizada = (ventas.filter(F.col("canal") == "app")
              .select("id_cliente", "cantidad", "precio_unitario", "descuento")
              .join(F.broadcast(clientes_min), "id_cliente")
              .groupBy("pais")
              .agg(F.countDistinct("id_cliente").alias("clientes_app"), F.round(F.sum(total_expr), 2).alias("total"))
              .orderBy(F.desc("total")))

print("Shuffles versión ingenua:   ", contar_shuffles(ingenua))
print("Shuffles versión optimizada:", contar_shuffles(optimizada))
print("¿Mismo resultado?", ingenua.collect() == optimizada.collect())
optimizada.show()
''')

# ───────────────────────────── 12. RESUMEN ─────────────────────────────
nb.md("""
## 12. Resumen

* Una aplicación Spark tiene **un driver** (planifica), **varios executors** (ejecutan y cachean) y un
  **cluster manager** (asigna recursos: Standalone, YARN, Kubernetes).
* **Modos de despliegue:** *client* (driver fuera del cluster), *cluster* (driver dentro), *local* (todo en un proceso).
* **Acción → Job → Stages (cortados por shuffles) → Tasks (una por partición).**
* El **DAG** representa las dependencias; Catalyst convierte el plan lógico en físico.
* **Narrow:** sin movimiento de datos, mismo stage. **Wide:** shuffle, nuevo stage.
* El **shuffle** es caro (disco + red + serialización); `spark.sql.shuffle.partitions` = 200 y AQE combina particiones.
* La **Spark UI** (Jobs, Stages, Storage, Environment, Executors, SQL) es la herramienta para entender y depurar.

### ✅ Siguientes pasos

1. Lee `B02_guia_teorica.pdf`.
2. Resuelve `B02_ejercicios.ipynb`.
3. Presenta `B02_evaluacion.pdf` y revisa `B02_evaluacion_solucionario.pdf`.

**Siguiente:** Bloque 3 · Entorno de desarrollo.
""")

nb.guardar(DESTINO)
