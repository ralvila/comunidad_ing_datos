"""Construye el notebook de teoría del Bloque 1."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_fundamentos_big_data_spark" / "B01_teoria_fundamentos.ipynb"

nb = Notebook()

# =====================================================================
# PORTADA
# =====================================================================
nb.md("""
# Bloque 1 · Fundamentos de Big Data y Apache Spark

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante (no necesitas saber nada de Spark ni de Databricks)
**Tiempo estimado:** 3 a 4 horas (lectura + ejemplos + ejercicios)

---

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** al
> final de cada sección, con enlaces para ampliar los temas más complejos.

## 🎯 Objetivos del bloque

Al terminar este notebook podrás:

1. Explicar con tus palabras qué es un ecosistema moderno de datos (Data Warehouse, Data Lake, Lakehouse, ETL/ELT, batch/streaming).
2. Definir **Big Data** y explicar por qué una sola máquina no es suficiente.
3. Entender la idea de **computación distribuida**: cluster, nodos, particiones, paralelismo y tolerancia a fallos.
4. Argumentar **por qué Apache Spark** (ventajas) y **cuáles son sus retos** (tema que **sí pregunta el examen**).
5. Nombrar los **módulos del ecosistema Spark** y para qué sirve cada uno.
6. Describir qué es **Databricks** y sus piezas principales.
7. Ejecutar tus primeras líneas de PySpark y ver, en la práctica, que **Spark trabaja por particiones y de forma perezosa (lazy)**.

## 🧭 Cómo usar este notebook

* Lee cada sección en orden. Las celdas de código se ejecutan con **Shift + Enter**.
* Las cajas marcadas con **📝 Examen** resumen lo que suele preguntarse en la certificación.
* Al final hay **ejercicios** de 4 niveles: 🟢 fácil, 🟡 medio, 🔴 difícil y 🟣 súper difícil.
  Intenta resolverlos **antes** de mirar la solución.
* Después de este notebook, lee la guía en PDF del bloque y realiza la evaluación.

## 📚 Contenido

1. Preparación del entorno
2. El ecosistema moderno de datos
3. ¿Qué es Big Data?
4. Computación distribuida (visión general)
5. ¿Por qué Apache Spark? Ventajas y retos
6. El ecosistema de Apache Spark (módulos)
7. Introducción a Databricks
8. Primer contacto con PySpark
9. Buenas prácticas, malas prácticas y tips de examen
10. Ejercicios con soluciones explicadas
11. Resumen y próximos pasos
""")

# =====================================================================
# 1. ENTORNO
# =====================================================================
nb.md("""
## 1. Preparación del entorno
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
En Databricks **ya existe** un objeto llamado `spark`: es la **SparkSession**, la puerta de entrada a
todas las funcionalidades de Spark (lo estudiaremos a fondo en el Bloque 3). Veamos su versión:
""")
nb.code("""
print("Versión de Spark:", spark.version)
""")

# =====================================================================
# 2. ECOSISTEMA DE DATOS
# =====================================================================
nb.md("""
## 2. El ecosistema moderno de datos

Antes de hablar de Spark, necesitamos un mapa del territorio. Una empresa produce datos en muchos
lugares (aplicaciones, páginas web, sensores, sistemas contables) y quiere **convertirlos en
decisiones**. El conjunto de herramientas y procesos que lo hace posible es el *ecosistema de datos*.

### 2.1 Roles principales

| Rol | ¿Qué hace? | Herramientas típicas |
|---|---|---|
| **Ingeniero/a de datos** | Construye los *pipelines* que mueven, limpian y transforman datos. | Spark, SQL, Python, Databricks, Airflow |
| **Analista de datos** | Responde preguntas de negocio con datos ya preparados. | SQL, Power BI, Tableau |
| **Científico/a de datos** | Crea modelos estadísticos y de *machine learning*. | Python, MLlib, scikit-learn |
| **Ingeniero/a de ML** | Lleva los modelos a producción. | MLflow, Model Serving |

La certificación **Spark Developer Associate** está pensada para quien **escribe código Spark**:
principalmente ingenieros de datos.

### 2.2 Sistemas transaccionales vs analíticos

* **OLTP** (*Online Transaction Processing*): las bases de datos de las aplicaciones (registrar una
  venta, actualizar un saldo). Muchas operaciones pequeñas, rápidas, sobre pocas filas.
* **OLAP** (*Online Analytical Processing*): análisis de grandes volúmenes (ventas por país en
  los últimos 3 años). Pocas consultas, pero cada una lee **millones de filas**.

👉 **Spark es un motor OLAP / analítico.** No es una base de datos transaccional.

### 2.3 Dónde se guardan los datos analíticos

| Arquitectura | Idea | Ventaja | Desventaja |
|---|---|---|---|
| **Data Warehouse** | Base de datos analítica con esquema estricto. | Rápido, confiable, SQL. | Costoso; poco flexible con datos no estructurados. |
| **Data Lake** | Archivos (CSV, JSON, Parquet, imágenes) en almacenamiento barato (S3, ADLS, GCS). | Barato, guarda *cualquier* dato. | Sin transacciones ni calidad: se vuelve un "pantano de datos". |
| **Lakehouse** | Data Lake + capa de tablas transaccionales (Delta Lake, Iceberg). | Lo mejor de ambos mundos. | Requiere un motor potente (como Spark). |

Databricks popularizó el concepto **Lakehouse**<sup>[[1]](#ref1)</sup>, y su formato de tablas **Delta Lake** agrega
transacciones **ACID**<sup>[[2]](#ref2)</sup> (Atomicidad, Consistencia, Aislamiento, Durabilidad) a los archivos del lago.

### 2.4 ETL vs ELT

* **ETL** (*Extract, Transform, Load*): se transforma **antes** de cargar en el destino.
* **ELT** (*Extract, Load, Transform*): se carga el dato crudo y se transforma **dentro** de la
  plataforma, aprovechando su poder de cómputo. Es el enfoque habitual en un Lakehouse.<sup>[[3]](#ref3)</sup>

### 2.5 Batch vs Streaming

* **Batch (lotes):** se procesan datos acumulados cada cierto tiempo (por ejemplo, cada noche).
* **Streaming:** se procesan los datos casi en tiempo real, a medida que llegan.
* En Spark, **la misma API de DataFrames** sirve para batch y para streaming (*Structured
  Streaming*, bloque dedicado más adelante).

### 2.6 Arquitectura Medallion (Bronce, Plata, Oro)<sup>[[4]](#ref4)</sup>

Un patrón de organización muy usado en Databricks:

```
 Fuentes ──►  🥉 BRONCE  ──►  🥈 PLATA  ──►  🥇 ORO  ──► Reportes / ML
             (dato crudo)   (limpio,       (agregado,
                             validado)      listo para negocio)
```

> 📝 **Examen:** no se pregunta la arquitectura Medallion en detalle, pero sí debes saber que
> Spark procesa tanto batch como streaming con la misma API y que es un motor de **análisis**.


#### 📖 Para profundizar

<a id="ref1"></a>**[1]** Armbrust et al. (2021), *Lakehouse* (CIDR): <https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf>  
<a id="ref2"></a>**[2]** Delta Lake en Databricks: <https://docs.databricks.com/aws/en/delta/>  
<a id="ref3"></a>**[3]** Glosario de Databricks: ETL: <https://www.databricks.com/glossary/extract-transform-load>  
<a id="ref4"></a>**[4]** Arquitectura medallion: <https://docs.databricks.com/aws/en/lakehouse/medallion>  
""")

# =====================================================================
# 3. BIG DATA
# =====================================================================
nb.md("""
## 3. ¿Qué es Big Data?

**Big Data** son conjuntos de datos tan grandes, rápidos o variados que **no se pueden procesar de
forma eficiente con una sola máquina y herramientas tradicionales**. Se describe con las **5 V**:

| V | Significado | Ejemplo |
|---|---|---|
| **Volumen** | Cantidad enorme de datos. | Terabytes de registros de clics al día. |
| **Velocidad** | Ritmo al que llegan los datos. | Miles de transacciones con tarjeta por segundo. |
| **Variedad** | Diferentes formatos. | Tablas, JSON, imágenes, audio, logs. |
| **Veracidad** | Calidad y confiabilidad. | Datos duplicados, nulos, errores de captura. |
| **Valor** | Utilidad para el negocio. | Detectar fraude, recomendar productos. |

### 3.1 Tipos de datos según su estructura

* **Estructurados:** filas y columnas con esquema fijo (tablas, CSV).
* **Semiestructurados:** tienen estructura pero flexible (JSON, XML, Avro).
* **No estructurados:** sin esquema (texto libre, imágenes, video).

### 3.2 ¿Por qué no basta un computador?

Imagina un archivo de **2 TB** y un portátil con **16 GB de RAM**:

* No cabe en memoria → hay que leerlo por partes.
* Leer 2 TB de un disco a ~500 MB/s toma **más de una hora** solo en lectura.
* Si el computador falla a mitad de camino, se pierde todo el trabajo.

Hay dos formas de crecer:

* **Escalar verticalmente (*scale up*):** comprar una máquina más grande. Tiene un límite físico y
  el precio crece muy rápido.
* **Escalar horizontalmente (*scale out*):** agregar **más máquinas normales** que trabajen juntas.
  No tiene un límite práctico. **Esta es la filosofía de Spark.**
""")

# =====================================================================
# 4. COMPUTACIÓN DISTRIBUIDA
# =====================================================================
nb.md("""
## 4. Computación distribuida (visión general)

La **computación distribuida** consiste en repartir un trabajo entre varias computadoras (nodos)
conectadas en red que colaboran como si fueran una sola.

### 4.1 Vocabulario esencial

| Término | Significado |
|---|---|
| **Cluster** | Grupo de máquinas que trabajan juntas. |
| **Nodo** | Cada máquina del cluster. |
| **Partición** | Un "trozo" de los datos. Spark divide los datos en particiones. |
| **Tarea (task)** | La unidad mínima de trabajo: procesar **una partición**. |
| **Paralelismo** | Cuántas tareas se ejecutan al mismo tiempo (depende de los *cores* disponibles). |
| **Tolerancia a fallos** | Capacidad de seguir funcionando si un nodo falla. |

### 4.2 Analogía: contar votos en unas elecciones

* Una sola persona contando 10 millones de votos tardaría semanas.
* Se reparten las urnas entre 1.000 mesas (**particiones**), cada mesa cuenta la suya en paralelo
  (**tareas**), y al final un coordinador (**driver**) **suma los resultados parciales**.
* Si una mesa tiene un problema, solo se vuelve a contar **esa** urna (**tolerancia a fallos**).

Ese es exactamente el modelo de Spark: **dividir, procesar en paralelo y combinar.**

### 4.3 Un poco de historia: de MapReduce a Spark

* **2004:** Google publica el paper de **MapReduce**<sup>[[5]](#ref5)</sup>: un modelo de programación con dos fases,
  `map` (transformar cada dato) y `reduce` (combinar resultados).
* **2006:** nace **Apache Hadoop** (HDFS para almacenar + MapReduce para procesar).
* **Problema:** MapReduce **escribe en disco** los resultados intermedios entre cada paso. Para
  algoritmos iterativos (machine learning) o consultas interactivas es **muy lento**.
* **2009:** en el AMPLab de la Universidad de Berkeley, Matei Zaharia crea **Spark**, que mantiene
  los datos intermedios **en memoria** siempre que puede<sup>[[6]](#ref6)</sup>.
* **2013:** Spark se dona a la Apache Software Foundation y sus creadores fundan **Databricks**.
* **2016:** Spark 2.0 consolida la API de **DataFrames** y **SparkSession**.
* **2020:** Spark 3.0 incorpora **Adaptive Query Execution (AQE)**.
* **2025:** Spark 4.0: **Spark Connect** madura, modo ANSI SQL por defecto, tipo `VARIANT`, entre otros<sup>[[7]](#ref7)</sup>.

### 4.4 ¿Cómo se ve una partición en la práctica?

Ejecuta la siguiente celda. `spark.range(n)` crea un DataFrame con los números de 0 a n-1.
La función `spark_partition_id()` nos dice **en qué partición** quedó cada fila.
""")
nb.code("""
from pyspark.sql import functions as F

numeros = spark.range(1_000_000)          # DataFrame con 1 millón de números

# ¿Cuántas filas quedaron en cada partición?
filas_por_particion = (numeros
    .withColumn("particion", F.spark_partition_id())
    .groupBy("particion")
    .count()
    .orderBy("particion"))

display(filas_por_particion)
""")
nb.md("""
**¿Qué estás viendo?** Spark repartió el millón de números en varias particiones (el número
exacto depende de los *cores* de tu cluster). Cada partición puede ser procesada por una tarea
distinta, **en paralelo**.

Ahora pidámosle explícitamente **4 particiones** con `repartition(4)`:
""")
nb.code("""
en_4 = (numeros.repartition(4)
        .withColumn("particion", F.spark_partition_id())
        .groupBy("particion").count().orderBy("particion"))
display(en_4)
""")
nb.md("""
Cada partición tiene ~250.000 filas. Más adelante (Bloques 2, 14 y 15) veremos **cuántas
particiones conviene tener** y el costo de reparticionar (el famoso *shuffle*).

> 📝 **Examen:** una **tarea (task)** procesa **una partición**. El paralelismo máximo está
> limitado por el número de **cores (slots)** disponibles en los executors.<sup>[[8]](#ref8)</sup>


#### 📖 Para profundizar

<a id="ref5"></a>**[5]** Dean y Ghemawat (2004), *MapReduce*: <https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/>  
<a id="ref6"></a>**[6]** Zaharia et al. (2012), *Resilient Distributed Datasets* (NSDI): <https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia>  
<a id="ref7"></a>**[7]** Notas de la versión Spark 4.0.0: <https://spark.apache.org/releases/spark-release-4-0-0.html>  
<a id="ref8"></a>**[8]** Cluster Mode Overview: <https://spark.apache.org/docs/latest/cluster-overview.html>  
""")

# =====================================================================
# 5. ¿POR QUÉ SPARK?
# =====================================================================
nb.md("""
## 5. ¿Por qué Apache Spark? Ventajas y retos

**Apache Spark** es un **motor unificado de análisis** de código abierto para procesar datos a gran
escala, de forma **distribuida** y principalmente **en memoria**.

### 5.1 Ventajas (📝 tema del examen: *"advantages of Spark"*)

1. **Velocidad:** procesa en memoria y optimiza los planes de ejecución (optimizador *Catalyst*<sup>[[9]](#ref9)</sup>,
   motor *Tungsten*<sup>[[10]](#ref10)</sup>, *AQE*<sup>[[11]](#ref11)</sup>). Puede ser hasta 100 veces más rápido que MapReduce en ciertas cargas.
2. **Motor unificado:** un solo motor para SQL, batch, streaming, machine learning y grafos.
3. **Facilidad de uso:** APIs de alto nivel (DataFrames, SQL) en **Python, Scala, Java, R y SQL**.
4. **Escalabilidad horizontal:** desde tu portátil (`local[*]`) hasta miles de nodos.
5. **Tolerancia a fallos:** si se pierde una partición, Spark la **recalcula** a partir de su
   *linaje* (la receta de transformaciones que la produjo).
6. **Evaluación perezosa (*lazy evaluation*):** las transformaciones no se ejecutan hasta que
   pides un resultado (*acción*); así Spark puede optimizar el plan completo.
7. **Múltiples fuentes:** lee y escribe CSV, JSON, Parquet, ORC, Avro, Delta, JDBC, Kafka, etc.
8. **Open source y gran comunidad**, con soporte en todas las nubes.

### 5.2 Retos o desafíos (📝 tema del examen: *"challenges"*)

1. **Gestión de memoria:** datos que no caben provocan *spill* a disco o errores `OutOfMemory`.
2. **Shuffle costoso:** mover datos entre nodos (joins, groupBy) es la operación más cara<sup>[[12]](#ref12)</sup>.
3. **Data skew (sesgo):** si una clave tiene muchos más datos que las demás, una tarea tarda
   mucho más y frena todo el job.
4. **Archivos pequeños (*small files*):** miles de archivos diminutos degradan la lectura.
5. **Ajuste (*tuning*) no trivial:** número de particiones, memoria, tamaño de cluster.
6. **Depuración distribuida:** los errores ocurren en máquinas remotas; hay que aprender a leer
   la **Spark UI** y los logs del driver y de los executors.
7. **No es transaccional (OLTP):** no sirve para actualizar filas sueltas miles de veces por segundo.
8. **Costo:** un cluster mal dimensionado puede salir caro.

### 5.3 Spark vs alternativas

| | pandas | Hadoop MapReduce | Apache Spark |
|---|---|---|---|
| Ejecución | 1 máquina | Distribuida | Distribuida |
| Datos intermedios | Memoria | **Disco** | **Memoria** (y disco si hace falta) |
| API | Python | Java (verbosa) | Python, SQL, Scala, Java, R |
| Streaming | No | No | Sí |
| Tamaño ideal | < unos GB | TB–PB | GB–PB |

> 💡 **Tip:** si tus datos caben cómodamente en la memoria de un portátil, pandas puede ser más
> simple y rápido. Spark brilla cuando los datos crecen o el proceso debe escalar.


#### 📖 Para profundizar

<a id="ref9"></a>**[9]** Deep Dive into Spark SQL's Catalyst Optimizer: <https://www.databricks.com/blog/2015/04/13/deep-dive-into-spark-sqls-catalyst-optimizer.html>  
<a id="ref10"></a>**[10]** Project Tungsten: <https://www.databricks.com/blog/2015/04/28/project-tungsten-bringing-spark-closer-to-bare-metal.html>  
<a id="ref11"></a>**[11]** Adaptive Query Execution: <https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution>  
<a id="ref12"></a>**[12]** Shuffle operations: <https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations>  
""")

# =====================================================================
# 6. ECOSISTEMA SPARK
# =====================================================================
nb.md("""
## 6. El ecosistema de Apache Spark (módulos)

```
 ┌──────────────┬────────────────────┬──────────┬──────────────────┬─────────┐
 │  Spark SQL   │ Structured         │  MLlib   │ Pandas API       │ GraphX  │
 │ + DataFrames │ Streaming          │   (ML)   │ on Spark         │(grafos) │
 ├──────────────┴────────────────────┴──────────┴──────────────────┴─────────┤
 │                 Spark Core (motor de ejecución, RDDs, scheduler)          │
 ├───────────────────────────────────────────────────────────────────────────┤
 │   Cluster manager: Standalone · YARN · Kubernetes · (Databricks)          │
 └───────────────────────────────────────────────────────────────────────────┘
     Spark Connect: cliente ligero que se conecta remotamente a un servidor Spark
```

| Módulo | ¿Para qué sirve? | ¿Cuánto pesa en el examen? |
|---|---|---|
| **Spark Core** | Motor base: planificación de tareas, memoria, tolerancia a fallos, RDDs. | Arquitectura (20 %) |
| **Spark SQL y DataFrames** | Datos estructurados con SQL o API de DataFrames. **Es el corazón del examen.** | SQL (20 %) + API (30 %) |
| **Structured Streaming**<sup>[[14]](#ref14)</sup> | Procesamiento de flujos con la misma API de DataFrames. | 10 % |
| **MLlib**<sup>[[17]](#ref17)</sup> | Algoritmos de machine learning distribuidos. | Solo saber qué es |
| **GraphX** | Procesamiento de grafos (API basada en RDDs, Scala). | Solo saber qué es |
| **Pandas API on Spark**<sup>[[15]](#ref15)</sup> | Sintaxis de pandas sobre datos distribuidos (`import pyspark.pandas as ps`). | 5 % |
| **Spark Connect**<sup>[[16]](#ref16)</sup> | Arquitectura cliente-servidor desacoplada (gRPC). | 5 % |

### 6.1 RDD, DataFrame y Dataset

* **RDD** (*Resilient Distributed Dataset*): la abstracción original y de bajo nivel. Hoy casi
  no se usa directamente.
* **DataFrame:** colección distribuida de filas con **columnas con nombre y tipo** (como una tabla).
  Es la API recomendada y la que pregunta el examen.
* **Dataset:** versión **fuertemente tipada** del DataFrame. **Solo existe en Scala y Java.**
  En Python solo hay DataFrames (en Scala, `DataFrame = Dataset[Row]`).

> 📝 **Examen:** pregunta trampa frecuente: "¿Puedo usar la API Dataset tipada en PySpark?" → **No.**<sup>[[13]](#ref13)</sup>

### 6.2 Lenguajes soportados

Python (**PySpark**), Scala (el lenguaje en que está escrito Spark), Java, SQL y R (SparkR está
**deprecado desde Spark 4.0**). El examen usa **exclusivamente Python**.


#### 📖 Para profundizar

<a id="ref13"></a>**[13]** Spark SQL Guide: Datasets and DataFrames: <https://spark.apache.org/docs/latest/sql-programming-guide.html#datasets-and-dataframes>  
<a id="ref14"></a>**[14]** Structured Streaming Programming Guide: <https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html>  
<a id="ref15"></a>**[15]** Pandas API on Spark: <https://spark.apache.org/docs/latest/api/python/user_guide/pandas_on_spark/index.html>  
<a id="ref16"></a>**[16]** Spark Connect Overview: <https://spark.apache.org/docs/latest/spark-connect-overview.html>  
<a id="ref17"></a>**[17]** MLlib Guide: <https://spark.apache.org/docs/latest/ml-guide.html>  
""")

# =====================================================================
# 7. DATABRICKS
# =====================================================================
nb.md("""
## 7. Introducción a Databricks

**Databricks** es una plataforma en la nube de **datos e inteligencia artificial** creada por los
fundadores de Apache Spark. Funciona sobre AWS, Azure (Azure Databricks) y Google Cloud.
Spark es el motor; Databricks es "el taller completo" alrededor del motor.

### 7.1 Componentes principales

| Componente | ¿Qué es? |
|---|---|
| **Workspace** | Tu espacio de trabajo web: carpetas, notebooks, archivos. |
| **Notebooks** | Documentos interactivos con celdas de código (Python, SQL, Scala, R) y texto. |
| **Compute** | Clusters clásicos (tú eliges máquinas) o **Serverless** (Databricks las gestiona). |
| **Databricks Runtime** | Versión de Spark optimizada por Databricks + librerías preinstaladas. |
| **Delta Lake** | Formato de tablas transaccionales por defecto. |
| **Unity Catalog**<sup>[[18]](#ref18)</sup> | Gobierno de datos: catálogos, esquemas, tablas, volúmenes y permisos (`catalogo.esquema.tabla`). |
| **Jobs / Lakeflow** | Orquestación y automatización de procesos. |
| **Git folders (Repos)** | Integración con Git (así trabajaremos con este curso). |
| **Databricks SQL** | Consultas SQL y dashboards sobre *SQL warehouses*. |

### 7.2 ¿Dónde practicar gratis?

* **Databricks Free Edition**: versión gratuita para aprender (reemplazó a la antigua
  *Community Edition*). Usa cómputo **serverless** y **Unity Catalog**.<sup>[[19]](#ref19)</sup>
* **Prueba gratuita** de Databricks en AWS / Azure / GCP (créditos por tiempo limitado).
* **Local:** `pip install pyspark` + Java 17 o superior (lo veremos en el Bloque 3).

> ⚠️ **Importante sobre serverless / Free Edition:** usa **Spark Connect** por debajo; por eso
> algunas APIs de bajo nivel **no están disponibles** (por ejemplo `spark.sparkContext`, RDDs).
> En este curso escribimos código que funciona en ambos mundos y te avisaremos cuando algo
> solo funcione en clusters clásicos.<sup>[[20]](#ref20)</sup>

### 7.3 `display()` vs `show()`

* `df.show()` → API estándar de Spark: imprime texto plano. Funciona en cualquier lugar.
* `display(df)` → función **exclusiva de Databricks**: tabla interactiva, ordenable, con gráficos.
* En el examen verás `show()`, `collect()`, `take()`, etc.; `display()` no es parte de Spark.


#### 📖 Para profundizar

<a id="ref18"></a>**[18]** Unity Catalog: <https://docs.databricks.com/aws/en/data-governance/unity-catalog/>  
<a id="ref19"></a>**[19]** Limitaciones de Free Edition: <https://docs.databricks.com/aws/en/getting-started/free-edition-limitations>  
<a id="ref20"></a>**[20]** Limitaciones del cómputo serverless: <https://docs.databricks.com/aws/en/compute/serverless/limitations>  
""")

# =====================================================================
# 8. PRIMER CONTACTO
# =====================================================================
nb.md("""
## 8. Primer contacto con PySpark

Vamos a leer el archivo de ventas de nuestra empresa ficticia **TiendaDatos** (20.000 ventas).
No te preocupes por entender cada detalle: todo esto se estudia a fondo en los bloques 4 al 8.
El objetivo aquí es **ver a Spark en acción**.
""")
nb.code("""
ventas = (spark.read
          .option("header", True)        # la primera fila tiene los nombres de columna
          .option("inferSchema", True)   # que Spark adivine los tipos de dato
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))

ventas.printSchema()      # muestra columnas y tipos
""")
nb.code("""
ventas.show(5)            # acción: muestra 5 filas
print("Total de ventas:", ventas.count())   # acción: cuenta las filas
""")
nb.md("""
### 8.1 Transformaciones y acciones: la evaluación perezosa en vivo

* Una **transformación** (`filter`, `select`, `withColumn`, `groupBy`...) **solo describe** qué
  hacer. Devuelve un **nuevo DataFrame** de inmediato, sin procesar ningún dato.
* Una **acción** (`show`, `count`, `collect`, `write`...) **dispara** la ejecución real (un *job*).

Observa que la siguiente celda termina **instantáneamente**, aunque "filtra y agrega" los datos:
""")
nb.code("""
import time

inicio = time.time()
ventas_por_canal = (ventas
    .filter(F.col("cantidad") >= 2)                                    # transformación
    .withColumn("total", F.col("cantidad") * F.col("precio_unitario")) # transformación
    .groupBy("canal")                                                  # transformación
    .agg(F.round(F.sum("total"), 2).alias("ventas_totales")))          # transformación
print(f"Tiempo en 'definir' el cálculo: {time.time() - inicio:.4f} s  → ¡no se procesó nada aún!")
""")
nb.md("""
Spark solo construyó un **plan**. Podemos verlo con `explain()`. Lee el plan **de abajo hacia
arriba**: primero se leen los datos (`FileScan csv`), luego se filtra, se agrega y aparece un
**`Exchange`**, que significa **shuffle** (intercambio de datos entre particiones).
""")
nb.code("""
ventas_por_canal.explain()
""")
nb.code("""
inicio = time.time()
ventas_por_canal.show()                     # ACCIÓN → ahora sí se ejecuta
print(f"Tiempo de ejecución real: {time.time() - inicio:.2f} s")
""")
nb.md("""
> 📝 **Examen:** debes distinguir **transformaciones** de **acciones** sin dudar<sup>[[21]](#ref21)</sup>. Si una pregunta
> muestra código sin ninguna acción, **no se ejecuta ningún job**.
>
> **Acciones comunes:** `show()`, `count()`, `collect()`, `take(n)`, `first()`, `head()`,
> `foreach()`, `write...save()`, `toPandas()`.
> **Transformaciones comunes:** `select()`, `filter()/where()`, `withColumn()`, `groupBy().agg()`,
> `join()`, `orderBy()`, `distinct()`, `union()`, `repartition()`.

### 8.2 La misma consulta en SQL

Spark SQL y la API de DataFrames producen **el mismo plan** y el mismo rendimiento<sup>[[22]](#ref22)</sup>. Registramos el
DataFrame como una vista temporal y lo consultamos con SQL:
""")
nb.code("""
ventas.createOrReplaceTempView("ventas")

resultado_sql = spark.sql(\"\"\"
    SELECT canal, ROUND(SUM(cantidad * precio_unitario), 2) AS ventas_totales
    FROM ventas
    WHERE cantidad >= 2
    GROUP BY canal
\"\"\")
resultado_sql.show()
""")
nb.md("""

#### 📖 Para profundizar

<a id="ref21"></a>**[21]** RDD Programming Guide: RDD Operations: <https://spark.apache.org/docs/latest/rdd-programming-guide.html#rdd-operations>  
<a id="ref22"></a>**[22]** Armbrust et al. (2015), *Spark SQL* (SIGMOD): <https://people.csail.mit.edu/matei/papers/2015/sigmod_spark_sql.pdf>  
""")

# =====================================================================
# 9. BUENAS / MALAS PRÁCTICAS
# =====================================================================
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* **Usa la API de DataFrames o SQL**, no RDDs: se benefician del optimizador Catalyst.
* **Importa las funciones con alias:** `from pyspark.sql import functions as F`. Evita
  `from pyspark.sql.functions import *`, que oculta funciones de Python como `sum`, `max` o `round`.
* **Piensa en particiones:** cada operación se ejecuta por partición, en paralelo.
* **Trae al driver solo resultados pequeños** (agregados, `limit`, `take`).
* **Lee el plan con `explain()`** cuando quieras entender qué hará Spark.
* **Usa un esquema explícito** en producción (en vez de `inferSchema`), lo veremos en el Bloque 4.

### ❌ Malas prácticas

* `df.collect()` o `df.toPandas()` sobre millones de filas: **trae todo al driver** y puede
  provocar un `OutOfMemoryError`.
* Llamar acciones innecesarias (por ejemplo `count()` "para ver cómo va") dentro de un proceso:
  cada acción lanza un job completo.
* Usar Spark para unos pocos MB de datos que pandas maneja sin problema.
* Pensar en Spark como una base de datos transaccional (actualizar fila por fila).
* Escribir bucles `for` de Python que recorren filas de un DataFrame.

### 💡 Tips para el examen

* El examen tiene **45 preguntas puntuadas** (puede incluir hasta 10 adicionales no puntuadas),
  **90 minutos**, opción múltiple, **en inglés** y **todo el código en Python**.
* Distribución oficial (guía de agosto de 2026): Arquitectura 20 %, Spark SQL 20 %,
  API de DataFrames 30 %, Troubleshooting y Tuning 10 %, Structured Streaming 10 %,
  Spark Connect 5 %, Pandas API on Spark 5 %.
* Memoriza el vocabulario en inglés: *driver, executor, partition, task, stage, job, shuffle,
  lazy evaluation, transformation, action, lineage, fault tolerance*.
""")

# =====================================================================
# 10. EJERCICIOS
# =====================================================================
nb.md("""
## 10. Ejercicios

Intenta resolver cada ejercicio en la celda vacía antes de ver la solución.

---
### 🟢 Ejercicio 1 (fácil) · Contar clientes

Lee el archivo `f"{RUTA_DATOS}/csv/clientes.csv"` (tiene encabezado), muestra su esquema e imprime
cuántos clientes hay.
""")
nb.code("""
# ✍️ Tu solución aquí

""")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

```python
clientes = (spark.read
            .option("header", True)
            .option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))
clientes.printSchema()
print("Clientes:", clientes.count())   # 500
```

**Explicación:**
* `spark.read` devuelve un `DataFrameReader`; `.option("header", True)` indica que la primera línea
  son nombres de columna.
* `inferSchema` hace que Spark recorra los datos para adivinar tipos (por eso es más lento).
* `printSchema()` **no** es una acción que procese todos los datos: solo imprime metadatos.
* `count()` **sí** es una acción: lanza un job y devuelve un entero de Python.
</details>
""")
nb.code("""
# ▶️ Solución ejecutable (ejecútala para comparar)
clientes = (spark.read.option("header", True).option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))
clientes.printSchema()
print("Clientes:", clientes.count())
""")

nb.md("""
---
### 🟡 Ejercicio 2 (medio) · Particiones a la vista

1. Crea un DataFrame con `spark.range(100)`.
2. Reparticiónalo en **5** particiones.
3. Muestra cuántas filas quedaron en cada partición usando `F.spark_partition_id()`.
4. Responde: si tu cluster tuviera **2 cores**, ¿cuántas tareas podrían ejecutarse al mismo tiempo
   y cuántas "rondas" (*waves*) se necesitarían para procesar las 5 particiones?
""")
nb.code("""
# ✍️ Tu solución aquí

""")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

```python
df = spark.range(100).repartition(5)
(df.withColumn("particion", F.spark_partition_id())
   .groupBy("particion").count().orderBy("particion").show())
```

**Explicación:**
* `repartition(5)` redistribuye las filas de forma aproximadamente uniforme en 5 particiones
  (~20 filas cada una). Esto implica un **shuffle**.
* Cada partición se procesa con **una tarea**. Con **2 cores** solo se ejecutan **2 tareas a la vez**,
  así que se necesitan **3 rondas**: 2 + 2 + 1. El último core trabaja solo en la tercera ronda.
* Conclusión práctica: es buena idea que el número de particiones sea **un múltiplo** del número
  de cores, para no dejar cores ociosos.
</details>
""")
nb.code("""
# ▶️ Solución ejecutable
df = spark.range(100).repartition(5)
(df.withColumn("particion", F.spark_partition_id())
   .groupBy("particion").count().orderBy("particion").show())
""")

nb.md("""
---
### 🔴 Ejercicio 3 (difícil) · El clásico *Word Count*

El "hola mundo" de la computación distribuida es contar palabras. Usando el archivo de texto
`f"{RUTA_DATOS}/texto/spark_frases.txt"`:

1. Léelo con `spark.read.text(...)` (genera una columna llamada `value` con cada línea).
2. Pasa todo a minúsculas, separa cada línea en palabras y genera **una fila por palabra**.
3. Elimina palabras vacías y las de **3 letras o menos**.
4. Muestra las **10 palabras más frecuentes**.

Pistas: `F.lower`, `F.split`, `F.explode`, `F.length`, `groupBy().count()`, `orderBy(F.desc(...))`.
""")
nb.code("""
# ✍️ Tu solución aquí

""")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

```python
lineas = spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")

top_palabras = (lineas
    .select(F.explode(F.split(F.lower(F.col("value")), r"[^a-záéíóúñü]+")).alias("palabra"))
    .filter(F.length("palabra") > 3)
    .groupBy("palabra")
    .count()
    .orderBy(F.desc("count"), F.asc("palabra"))
    .limit(10))
top_palabras.show()
```

**Explicación paso a paso:**
1. `spark.read.text` crea un DataFrame con una sola columna string `value`.
2. `F.lower` normaliza a minúsculas para que "Spark" y "spark" cuenten como la misma palabra.
3. `F.split(col, regex)` corta por cualquier carácter que **no** sea letra → devuelve un **array**.
4. `F.explode` convierte cada elemento del array en **una fila nueva** (equivale a la fase *map*).
5. `filter(F.length(...) > 3)` descarta vacíos y palabras cortas ("de", "el", "los").
6. `groupBy().count()` agrupa palabras iguales (equivale a la fase *reduce*). Requiere **shuffle**:
   todas las apariciones de una palabra deben llegar a la misma partición.
7. `orderBy` con dos criterios garantiza un resultado **determinista** cuando hay empates.
8. Todo es perezoso hasta `show()`.
</details>
""")
nb.code("""
# ▶️ Solución ejecutable
lineas = spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt")
top_palabras = (lineas
    .select(F.explode(F.split(F.lower(F.col("value")), r"[^a-záéíóúñü]+")).alias("palabra"))
    .filter(F.length("palabra") > 3)
    .groupBy("palabra").count()
    .orderBy(F.desc("count"), F.asc("palabra"))
    .limit(10))
top_palabras.show()
""")

nb.md("""
---
### 🟣 Ejercicio 4 (súper difícil) · Driver vs cluster y lectura de planes

Tu jefe quiere el **total vendido por país** (`cantidad * precio_unitario * (1 - descuento)`),
cruzando `ventas.csv` con `clientes.csv` por `id_cliente`.

1. **Versión A (mala práctica):** trae ambos DataFrames al driver con `toPandas()` y calcula el
   resultado con pandas.
2. **Versión B (buena práctica):** hazlo completamente con Spark y trae al driver **solo** el
   resultado (máximo unas pocas filas).
3. Ejecuta `explain()` sobre la versión B y responde:
   * ¿Cuántos `Exchange` (shuffles) o `BroadcastExchange` aparecen y por qué?
   * ¿Qué pasaría con la versión A si `ventas` tuviera 5.000 millones de filas?
4. **Reto extra:** verifica por código que ambas versiones dan el mismo resultado (redondeado a 2 decimales).
""")
nb.code("""
# ✍️ Tu solución aquí

""")
nb.md("""
<details><summary><b>👀 Ver solución explicada</b></summary>

**Versión A (mala):** `toPandas()` es una **acción** que trae **todas** las filas al driver.
Con 20.000 filas funciona; con 5.000 millones el driver se quedaría sin memoria
(`OutOfMemoryError`) y además se perdería todo el paralelismo: una sola máquina haría el trabajo.

**Versión B (buena):** el `join` y la agregación se reparten entre los executors. Solo viajan
al driver ~6 filas (una por país).

**Lectura del plan:** normalmente verás un **`BroadcastExchange`**: como `clientes` es pequeña
(500 filas), Spark decide automáticamente **enviar una copia completa a cada executor**
(*broadcast hash join*) y así evita hacer shuffle de la tabla grande. Luego aparece un
**`Exchange hashpartitioning(pais)`** por el `groupBy`: las filas de un mismo país deben
reunirse en la misma partición. Finalmente, el `orderBy("pais")` agrega un tercer intercambio,
**`Exchange rangepartitioning`**: ordenar globalmente también exige mover datos.
Resultado típico: **1 `BroadcastExchange` + 2 `Exchange`**. Si desactivas el broadcast
(`spark.sql.autoBroadcastJoinThreshold = -1`), verías un `SortMergeJoin` con **dos** `Exchange`
adicionales (uno por cada lado del join). Esto lo profundizaremos en los Bloques 7 y 15.

> En serverless, AQE puede mostrar `AdaptiveSparkPlan isFinalPlan=false`: el plan final se decide
> durante la ejecución.
</details>
""")
nb.code("""
# ▶️ Solución ejecutable
import pandas as pd

clientes = (spark.read.option("header", True).option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))

# ---------- Versión A: TODO en el driver (❌ no escala) ----------
pv = ventas.toPandas()
pc = clientes.toPandas()
pdf = pv.merge(pc[["id_cliente", "pais"]], on="id_cliente", how="inner")
pdf["total"] = pdf["cantidad"] * pdf["precio_unitario"] * (1 - pdf["descuento"])
version_a = pdf.groupby("pais")["total"].sum().round(2).sort_index()

# ---------- Versión B: TODO distribuido (✅ escala) ----------
version_b_df = (ventas
    .join(clientes.select("id_cliente", "pais"), on="id_cliente", how="inner")
    .withColumn("total", F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")))
    .groupBy("pais")
    .agg(F.round(F.sum("total"), 2).alias("total"))
    .orderBy("pais"))

version_b_df.explain()
version_b = version_b_df.toPandas().set_index("pais")["total"]   # solo ~6 filas al driver

print(version_b)
iguales = (version_a - version_b).abs().max() < 0.05
print("¿Ambas versiones coinciden?", iguales)
""")

# =====================================================================
# 11. RESUMEN
# =====================================================================
nb.md("""
## 11. Resumen y próximos pasos

* **Big Data** = datos que superan la capacidad de una máquina (las 5 V). La solución es
  **escalar horizontalmente** con computación distribuida.
* Spark **divide los datos en particiones**, procesa cada una con **una tarea** en paralelo, y
  combina resultados. Si algo falla, **recalcula** solo lo perdido gracias al **linaje**.
* Ventajas de Spark: velocidad (memoria + optimizador), motor **unificado**, APIs sencillas,
  escalabilidad, tolerancia a fallos. Retos: memoria, **shuffle**, **skew**, archivos pequeños,
  tuning y depuración.
* Módulos: Spark SQL/DataFrames, Structured Streaming, MLlib, GraphX, Pandas API on Spark,
  Spark Connect, sobre **Spark Core**.
* En Python **solo existen DataFrames** (la API Dataset es de Scala/Java).
* **Transformaciones** son perezosas; las **acciones** disparan jobs.
* **Databricks** = plataforma gestionada sobre Spark: workspace, notebooks, compute, Delta Lake,
  Unity Catalog.

### ✅ Antes de pasar al Bloque 2

1. Lee `B01_guia_teorica.pdf` (incluye la bibliografía para profundizar).
2. Resuelve `B01_evaluacion.pdf` **sin mirar las respuestas**, cronometrándote (≈2 min por pregunta).
3. Si obtienes menos de 80 %, repasa las secciones que fallaste.

**Siguiente:** Bloque 2 · Arquitectura de Apache Spark (driver, executors, jobs, stages, tasks, DAG y shuffle).
""")

nb.guardar(DESTINO)
