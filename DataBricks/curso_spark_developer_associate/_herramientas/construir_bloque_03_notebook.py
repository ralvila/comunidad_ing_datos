"""Construye el notebook de teoría del Bloque 3 · Entorno de desarrollo."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_entorno_desarrollo" / "B03_teoria_entorno.ipynb"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 3 · Entorno de desarrollo

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Principiante (requiere los Bloques 1 y 2)
**Tiempo estimado:** 3 a 4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** al
> final de cada sección.

---

## 🎯 Objetivos del bloque

Al terminar podrás:

1. Elegir dónde practicar Spark: en tu computador, en **Databricks Free Edition** o en un workspace
   empresarial como **Azure Databricks**.
2. Instalar **Apache Spark y PySpark** en tu computador y verificar la instalación.
3. Crear, configurar y consultar una **SparkSession** (`builder`, `appName`, `master`, `config`,
   `getOrCreate`, `spark.conf`, `spark.catalog`).
4. Reconocer si trabajas con Spark **clásico** o con **Spark Connect**, y qué cambia.
5. Usar los **notebooks** de Databricks: celdas, comandos mágicos, `display()` y `dbutils`.
6. Distinguir configuraciones **estáticas** y **de tiempo de ejecución**.
7. Conocer los **datasets del curso** y leerlos en sus distintos formatos.

Este bloque apoya las secciones **Using Spark Connect to Deploy Applications (5 %)** y
**Apache Spark Architecture and Components (20 %)** del examen, y prepara el terreno para todos los
bloques prácticos.

## 📚 Contenido

1. Preparación del entorno
2. ¿Dónde practicar Spark? Opciones de entorno
3. Instalación local de Apache Spark y PySpark
4. PySpark por dentro: Spark clásico y Spark Connect
5. Databricks Free Edition (y el fin de Community Edition)
6. Azure Databricks y otros workspaces empresariales
7. La SparkSession
8. Configuración del entorno
9. Notebooks de Databricks
10. Datasets del curso
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md("""
## 📦 Librerías (ejecuta esta celda primero)

La lectura de Excel necesita `openpyxl`, que **no** viene instalado en el cómputo serverless de Databricks.
`%pip` reinicia Python, por eso va antes de la configuración. En tu computador instálalo una sola vez con
`pip install openpyxl`.
""")
nb.code("%pip install -q openpyxl")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import SparkSession, functions as F
import os
import pyspark

print("Versión del paquete pyspark:", pyspark.__version__)
print("Versión de Spark (motor):    ", spark.version)
''')

# 2
nb.md(f"""
## 2. ¿Dónde practicar Spark? Opciones de entorno

Hay tres formas habituales de trabajar con Spark mientras estudias:

| Opción | Costo | Ventajas | Limitaciones | Ideal para |
|---|---|---|---|---|
| **Spark local** (tu computador) | Gratis | Control total, Spark UI completa, sin internet, funciona `sparkContext` | Una sola máquina; instalar Java y Python | Entender la arquitectura, depurar, practicar sin conexión |
| **Databricks Free Edition** | Gratis | Nada que instalar, Unity Catalog, notebooks, SQL, igual que el entorno del examen | Solo cómputo **serverless**, cuotas diarias, uso no comercial, sin R ni Scala{sup(1)} | Practicar con la plataforma real |
| **Azure Databricks** (o AWS / GCP) | De pago (con créditos de prueba) | Clusters configurables, producción, seguridad empresarial | Requiere suscripción en la nube | Trabajo profesional |

> 🪦 **Databricks Community Edition** fue reemplazada por **Free Edition** en 2025{sup(2)}. Muchos tutoriales
> antiguos la mencionan: ignora esas instrucciones y usa Free Edition.

**Recomendación del curso:** usa **Databricks Free Edition** como entorno principal y, si puedes, instala
también Spark local para explorar la Spark UI y los conceptos que serverless oculta.
""" + refs([
    (1, "Databricks: limitaciones de Free Edition", "https://docs.databricks.com/aws/en/getting-started/free-edition-limitations"),
    (2, "Databricks: Free Edition", "https://docs.databricks.com/aws/en/getting-started/free-edition"),
]))

# 3
nb.md(f"""
## 3. Instalación local de Apache Spark y PySpark

Spark se ejecuta sobre la **JVM** (Java Virtual Machine). PySpark es la API de Python que habla con esa JVM.
Por eso necesitas **Java** y **Python**{sup(3)}.

### 3.1 Requisitos (diciembre de 2026)

| Componente | Versión recomendada | Cómo verificar |
|---|---|---|
| Java (JDK) | **17 o 21** (Spark 4.2 también admite 25) | `java -version` |
| Python | **3.11 o superior** (PySpark 4.3 exige ≥ 3.11) | `python --version` |
| PySpark | La última 4.x (`pip install pyspark`) | `python -c "import pyspark; print(pyspark.__version__)"` |

> ⚠️ Spark 4 **ya no funciona con Java 8 ni 11**. Es la causa más común de errores al instalar.

### 3.2 Pasos con `pip` (Windows, macOS y Linux)

```bash
# 1. Crea un entorno virtual (aísla las librerías del curso)
python -m venv .venv-spark
# 2. Actívalo
source .venv-spark/bin/activate          # macOS / Linux
.venv-spark\\Scripts\\activate             # Windows (PowerShell o cmd)
# 3. Instala PySpark (trae Spark completo dentro del paquete) y librerías útiles
pip install "pyspark[sql,pandas_on_spark]" jupyterlab openpyxl
# 4. Verifica
python -c "from pyspark.sql import SparkSession; s = SparkSession.builder.getOrCreate(); print(s.version); s.stop()"
```

`pip install pyspark` incluye los binarios de Spark: **no necesitas descargar Spark aparte** para
practicar en local. Descargar el paquete completo desde spark.apache.org solo hace falta si quieres
`spark-submit`, `spark-shell` o montar un cluster Standalone.

### 3.3 Variables de entorno

| Variable | Para qué sirve |
|---|---|
| `JAVA_HOME` | Carpeta del JDK. Spark la usa para encontrar Java. |
| `PYSPARK_PYTHON` | Python que usarán los executors (debe ser el mismo que el del driver). |
| `SPARK_HOME` | Solo si descargaste Spark completo; con `pip` no es necesaria. |

### 3.4 Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `JAVA_GATEWAY_EXITED` | Java no instalado o `JAVA_HOME` incorrecto | Instala JDK 17/21 y define `JAVA_HOME` |
| `UnsupportedClassVersionError` | Java demasiado antiguo | Actualiza a JDK 17 o 21 |
| `Python worker failed to connect back` | El driver y los workers usan Pythons distintos | Define `PYSPARK_PYTHON` con la ruta de tu Python |
| En Windows: avisos de `winutils.exe` | Spark busca utilidades de Hadoop | Para leer y escribir localmente suele bastar ignorarlo; si escribir falla, instala `winutils` o usa WSL2 |
| Puerto 4040 ocupado | Ya hay otra SparkSession abierta | Spark usa 4041, 4042…; cierra sesiones viejas con `spark.stop()` |

> 💡 **Tip:** en Windows, **WSL2** (Ubuntu dentro de Windows) evita casi todos los problemas de rutas y
> `winutils`.
""" + refs([
    (3, "Apache Spark: Installation (PySpark)", "https://spark.apache.org/docs/latest/api/python/getting_started/install.html"),
]))
nb.code('''
# Diagnóstico del entorno: funciona tanto en local como en Databricks
import platform
import sys

print("Python:          ", sys.version.split()[0])
print("Sistema:         ", platform.system())
print("pyspark (cliente):", pyspark.__version__)
print("Spark (motor):    ", spark.version)
print("JAVA_HOME:        ", os.environ.get("JAVA_HOME", "(no definida: normal en Databricks)"))
print("¿En Databricks?:  ", EN_DATABRICKS)
''')

# 4
nb.md(f"""
## 4. PySpark por dentro: Spark clásico y Spark Connect

Tu código Python **no procesa los datos**: describe operaciones que la JVM ejecuta. Hay dos formas de
conectar Python con Spark{sup(4)}:

| | **Spark clásico** (Py4J) | **Spark Connect** (cliente-servidor) |
|---|---|---|
| Cómo se comunica | Python y la JVM del driver en el mismo proceso/máquina, vía Py4J | El cliente envía **planes lógicos** al servidor por **gRPC** |
| Dónde corre el driver | Junto a tu código | En el servidor (cluster) |
| `spark.sparkContext` y RDDs | ✅ Disponibles | ❌ No disponibles |
| Ejemplo | `pyspark` local, clusters clásicos | Databricks **serverless**, Databricks Connect, `sc://` |
| Análisis de errores | Al definir la transformación | En la primera acción (o al pedir el schema) |

```python
# Conectarse a un servidor Spark Connect (lo verás a fondo en el Bloque 18)
from pyspark.sql import SparkSession
spark = SparkSession.builder.remote("sc://mi-servidor:15002").getOrCreate()
```

> 📝 **Examen:** la sección *Using Spark Connect to Deploy Applications* (5 %) pregunta por la
> arquitectura cliente-servidor y por qué no hay `sparkContext` en Spark Connect.
""" + refs([
    (4, "Apache Spark: Spark Connect Overview", "https://spark.apache.org/docs/latest/spark-connect-overview.html"),
]))
nb.code('''
def tipo_de_sesion(sesion):
    """Devuelve "Spark Connect" o "Spark clásico" según la clase de la SparkSession."""
    return "Spark Connect" if "connect" in type(sesion).__module__ else "Spark clásico"


print("Clase de la sesión:", type(spark).__module__ + "." + type(spark).__name__)
print("Tipo de sesión:    ", tipo_de_sesion(spark))

try:
    sc = spark.sparkContext
    print("sparkContext disponible. defaultParallelism =", sc.defaultParallelism)
except Exception as e:
    print("sparkContext NO disponible (típico de Spark Connect / serverless):", type(e).__name__)
''')

# 5
nb.md(f"""
## 5. Databricks Free Edition

**Free Edition** es la versión gratuita de Databricks para aprender{sup(2)}. Para registrarte y conectar
este repositorio sigue el tutorial del curso: `00_inicio/Tutorial_Databricks_Free_Edition.pdf`.

Lo que debes saber{sup(1)}:

* **Solo cómputo serverless**: no creas clusters; el notebook se conecta solo. Serverless usa **Spark Connect**.
* **Unity Catalog** viene activado con el catálogo `workspace`. Los archivos se guardan en **Volumes**
  (`/Volumes/<catálogo>/<esquema>/<volumen>/...`).
* **Cuotas de uso justo**: si las superas, el cómputo se apaga hasta el día siguiente (tus datos no se borran).
* **Una SQL warehouse** 2X-Small, hasta 5 tareas de jobs concurrentes.
* **Sin R ni Scala**, sin acceso a internet general (solo dominios de confianza), solo uso **no comercial**.

| Concepto de Spark | Cómo se ve en Free Edition |
|---|---|
| Cluster manager y executors | Invisibles: los administra Databricks |
| Spark UI | Se reemplaza por el **Query profile** de cada celda |
| `spark.sparkContext`, RDD | No disponibles (Spark Connect) |
| `spark.conf.set(...)` | Solo algunas configuraciones están permitidas |
| `display(df)` | Tabla interactiva con gráficos |
""")

# 6
nb.md(f"""
## 6. Azure Databricks y otros workspaces empresariales

**Azure Databricks** es Databricks ofrecido como servicio de primera parte en Microsoft Azure{sup(5)}.
También existe en AWS y Google Cloud con las mismas capacidades principales.

| Elemento | Qué es |
|---|---|
| **Workspace** | Entorno web con notebooks, jobs, SQL, catálogo. Se crea desde el portal de Azure. |
| **Plano de control** | Servicios que administra Databricks (interfaz, planificador de jobs, notebooks). |
| **Plano de cómputo** | Donde corren los clusters: serverless (cuenta de Databricks) o clásico (tu suscripción). |
| **Clusters clásicos** | Eliges versión de runtime, tipo y número de máquinas, autoscaling y apagado automático. |
| **Serverless** | Cómputo que arranca en segundos sin configurar máquinas. |
| **Unity Catalog** | Gobierno de datos: catálogos, esquemas, tablas, volumes y permisos. |

Pasos típicos para empezar en Azure (resumen):

1. En el portal de Azure crea un recurso **Azure Databricks** (elige suscripción, grupo de recursos y región).
2. Abre el workspace con **Launch Workspace**.
3. Crea un cluster (o usa serverless) y un notebook.
4. Clona este repositorio con **Git folders** (Workspace → Create → Git folder).

> 💰 **Cuidado con los costos:** configura siempre **auto-termination** en clusters clásicos y elimina
> los recursos de prueba al terminar.

> 📝 **Examen:** el examen no pregunta por Azure en particular, pero sí por conceptos de despliegue
> (driver, executors, modos) que en un cluster clásico puedes ver directamente.
""" + refs([
    (5, "Microsoft Learn: ¿Qué es Azure Databricks?", "https://learn.microsoft.com/es-es/azure/databricks/introduction/"),
]))

# 7
nb.md(f"""
## 7. La SparkSession

La **SparkSession** es el punto de entrada a toda la funcionalidad de DataFrames y SQL{sup(6)}. En Databricks
ya existe como `spark`; en tu computador la creas con el **builder**:

```python
from pyspark.sql import SparkSession

spark = (SparkSession.builder
         .appName("MiAplicacion")                          # nombre visible en la Spark UI
         .master("local[4]")                               # dónde ejecutar: local con 4 hilos
         .config("spark.sql.shuffle.partitions", "8")      # configuración
         .getOrCreate())                                    # devuelve la sesión activa o crea una
```

| Método | Qué hace |
|---|---|
| `builder` | Objeto para configurar la sesión antes de crearla |
| `appName(nombre)` | Nombre de la aplicación |
| `master(url)` | `local`, `local[N]`, `local[*]`, `spark://host:7077`, `yarn`, `k8s://...` |
| `config(clave, valor)` | Define una configuración |
| `remote("sc://...")` | Se conecta a un servidor **Spark Connect** (no se combina con `master`) |
| `getOrCreate()` | **Reutiliza** la sesión activa si existe; si no, la crea |
| `spark.stop()` | Detiene la sesión (nunca en Databricks) |

### 7.1 Lo que puedes consultar en la sesión

| Atributo | Devuelve |
|---|---|
| `spark.version` | Versión de Spark |
| `spark.conf` | Configuración en tiempo de ejecución (`get`, `set`, `unset`, `isModifiable`) |
| `spark.catalog` | Catálogo: bases de datos, tablas, funciones, caché |
| `spark.read` / `spark.readStream` | Lectores de datos batch / streaming |
| `spark.sql(consulta)` | Ejecuta SQL y devuelve un DataFrame |
| `spark.range(n)` / `spark.createDataFrame(...)` | Crea DataFrames |
| `spark.udf` | Registro de UDF |

> 📝 **Examen:** `getOrCreate()` **no** crea una segunda sesión si ya hay una activa; devuelve la existente.
> Si llamas `builder.config(...)` sobre una sesión existente, las configuraciones **estáticas** se ignoran.
""" + refs([
    (6, "PySpark API: SparkSession", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/spark_session.html"),
]))
nb.code('''
# getOrCreate() devuelve la sesión que ya existe
otra = SparkSession.builder.getOrCreate()
print("¿Es la misma sesión?", otra is spark or otra.version == spark.version)

# Catálogo: dónde estamos
print("Catálogo actual:", spark.catalog.currentCatalog())
print("Base de datos (esquema) actual:", spark.catalog.currentDatabase())

# Crear DataFrames desde la sesión
numeros = spark.range(1, 6)                                   # columna id: 1..5
personas = spark.createDataFrame([("Ana", 31), ("Luis", 27)], ["nombre", "edad"])
numeros.show()
personas.show()

# SQL desde Python
spark.sql("SELECT 1 + 1 AS dos, current_date() AS hoy").show()
''')

# 8
nb.md(f"""
## 8. Configuración del entorno

Spark tiene cientos de propiedades{sup(7)}. Se pueden definir en varios lugares; si una propiedad aparece en
varios, **gana la de mayor prioridad**:

| Prioridad | Dónde | Ejemplo |
|---|---|---|
| 1 (más alta) | En el código: `SparkSession.builder.config(...)` o `spark.conf.set(...)` | `spark.conf.set("spark.sql.shuffle.partitions", 64)` |
| 2 | Al lanzar la aplicación: `spark-submit --conf` | `--conf spark.executor.memory=4g` |
| 3 | Archivo `conf/spark-defaults.conf` | `spark.sql.shuffle.partitions 100` |
| 4 (más baja) | Valor por defecto de Spark | `200` |

### 8.1 Estáticas frente a tiempo de ejecución

* **Estáticas** (de la aplicación o del cluster): se fijan **antes** de arrancar y no cambian después.
  Ejemplos: `spark.executor.memory`, `spark.executor.cores`, `spark.driver.memory`.
* **De tiempo de ejecución** (SQL): se pueden cambiar con `spark.conf.set` en cualquier momento y
  afectan a las consultas siguientes. Ejemplos: `spark.sql.shuffle.partitions`,
  `spark.sql.autoBroadcastJoinThreshold`, `spark.sql.session.timeZone`.

`spark.conf.isModifiable(clave)` responde si una propiedad se puede cambiar en tiempo de ejecución.

> ⚠️ En **serverless** solo se permite cambiar un subconjunto de propiedades; las demás devuelven un
> error `CONFIG_NOT_AVAILABLE` o se ignoran{sup(8)}.
""" + refs([
    (7, "Apache Spark: Configuration", "https://spark.apache.org/docs/latest/configuration.html"),
    (8, "Databricks: propiedades de Spark admitidas en serverless", "https://docs.databricks.com/aws/en/spark/conf#serverless"),
]))
nb.code('''
def leer_conf(clave):
    """Lee una configuración sin fallar si el entorno no permite consultarla."""
    try:
        return spark.conf.get(clave)
    except Exception as e:
        return f"(no disponible: {type(e).__name__})"


for clave in ["spark.sql.shuffle.partitions", "spark.sql.session.timeZone",
              "spark.sql.ansi.enabled", "spark.executor.memory"]:
    print(f"{clave:32s} = {leer_conf(clave)}")

for clave in ["spark.sql.shuffle.partitions", "spark.executor.memory"]:
    try:
        print(f"¿{clave} modificable en ejecución?", spark.conf.isModifiable(clave))
    except Exception as e:
        print(f"¿{clave} modificable? (no se puede consultar: {type(e).__name__})")
''')
nb.code('''
# Cambiar una configuración de tiempo de ejecución y volver al valor anterior
anterior = leer_conf("spark.sql.session.timeZone")
spark.conf.set("spark.sql.session.timeZone", "America/Bogota")
spark.sql("SELECT current_timezone() AS zona").show()
spark.conf.set("spark.sql.session.timeZone", "UTC")
spark.sql("SELECT current_timezone() AS zona").show()
if not anterior.startswith("("):
    spark.conf.set("spark.sql.session.timeZone", anterior)   # buena práctica: dejarlo como estaba
''')

# 9
nb.md(f"""
## 9. Notebooks de Databricks

Un notebook es un documento con **celdas** de código y de texto. Cada notebook tiene un **lenguaje por
defecto** (Python en este curso) y puedes cambiarlo por celda con **comandos mágicos**{sup(9)}:

| Comando | Para qué sirve |
|---|---|
| `%python`, `%sql`, `%scala`, `%r` | Cambian el lenguaje de la celda (Scala y R no están en Free Edition) |
| `%md` | Celda de texto en Markdown |
| `%sh` | Comandos de shell en el driver (limitado en serverless) |
| `%run ./otro_notebook` | Ejecuta otro notebook y trae sus variables y funciones |
| `%pip install paquete` | Instala librerías de Python para el notebook |
| `%fs ls /Volumes/...` | Atajo de `dbutils.fs` |

Herramientas propias de Databricks (no existen en Spark local):

* **`display(df)`**: muestra una tabla interactiva con filtros, perfiles y gráficos. En local el curso la
  reemplaza por `show()`.
* **`dbutils`**: utilidades para archivos (`dbutils.fs.ls`, `cp`, `rm`), secretos (`dbutils.secrets`),
  widgets (`dbutils.widgets`) y flujo entre notebooks (`dbutils.notebook.run`).
* **Variables `_sqldf`**: el resultado de la última celda `%sql` queda disponible en Python.

```sql
%sql
-- Equivale a spark.sql("...") en Python
SELECT canal, COUNT(*) AS ventas FROM parquet.`/Volumes/workspace/curso_spark/datos/parquet/ventas.parquet` GROUP BY canal
```

> ⚠️ Con `csv.` la primera fila **no** se toma como encabezado (las columnas se llaman `_c0`, `_c1`…).
> Para consultar CSV con encabezado desde SQL crea una vista temporal (Bloque 11). Por eso aquí usamos Parquet.

> 💡 **Tip:** `%run` comparte variables (mismo contexto); `dbutils.notebook.run` ejecuta el notebook
> aparte y solo devuelve un texto. Usa `%run` para traer funciones comunes.
""" + refs([
    (9, "Databricks: desarrollar código en notebooks", "https://docs.databricks.com/aws/en/notebooks/notebooks-code"),
]))
nb.code('''
# Mismo resultado con spark.sql (lo que haría una celda %sql)
spark.sql(f"""
    SELECT canal, COUNT(*) AS ventas
    FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet`
    GROUP BY canal
    ORDER BY ventas DESC
""").show()

if EN_DATABRICKS:
    # dbutils solo existe en Databricks
    for archivo in dbutils.fs.ls(RUTA_DATOS):
        print(archivo.name)
else:
    print("dbutils no existe en Spark local; usa os.listdir o pathlib:")
    print(sorted(os.listdir(RUTA_DATOS)))
''')

# 10
nb.md("""
## 10. Datasets del curso

Todos los bloques usan los datos de la empresa ficticia **TiendaDatos**, una cadena de tiendas con
ventas físicas, web y por app en varios países de habla hispana. Los datos son sintéticos y
deterministas (siempre son los mismos), así que los resultados de los ejercicios no cambian.

| Archivo | Formato | Filas | Contenido | Particularidades |
|---|---|---|---|---|
| `csv/clientes.csv` | CSV | 500 | Datos de clientes | Nulos en `email` y `edad` |
| `csv/tiendas.csv` | CSV | 20 | Tiendas físicas | Tabla pequeña: ideal para broadcast |
| `csv/ventas.csv` | CSV | 20 000 | Ventas | `id_tienda` nulo en web y app; un cliente con sesgo (skew) |
| `json/productos.json` | JSON Lines | 60 | Catálogo de productos | `proveedor` es un struct y `etiquetas` un array |
| `parquet/ventas.parquet` | Parquet | 20 000 | Las mismas ventas | Schema incluido en el archivo |
| `excel/tiendas.xlsx` | Excel | 20 | Las mismas tiendas | Spark no lee Excel de forma nativa |
| `texto/spark_frases.txt` | Texto | Varias | Frases sobre Spark | Para *word count* |

### Cómo leer cada formato

| Formato | Lectura |
|---|---|
| CSV | `spark.read.option("header", True).option("inferSchema", True).csv(ruta)` |
| JSON Lines | `spark.read.json(ruta)` |
| Parquet | `spark.read.parquet(ruta)` |
| Texto | `spark.read.text(ruta)` (una fila por línea, columna `value`) |
| Excel | `pandas.read_excel(ruta)` y luego `spark.createDataFrame(pdf)` (para archivos pequeños) |
""")
nb.code('''
lecturas = {
    "clientes (csv)": spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv"),
    "tiendas (csv)": spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv"),
    "ventas (csv)": spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv"),
    "productos (json)": spark.read.json(f"{RUTA_DATOS}/json/productos.json"),
    "ventas (parquet)": spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet"),
    "frases (texto)": spark.read.text(f"{RUTA_DATOS}/texto/spark_frases.txt"),
}
for nombre, df in lecturas.items():
    print(f"{nombre:18s} filas={df.count():6d}  columnas={len(df.columns):2d}  {df.columns[:5]}")
''')
nb.code('''
# Excel: Spark no tiene lector nativo; para archivos pequeños usamos pandas + openpyxl
import pandas as pd

tiendas_pdf = pd.read_excel(f"{RUTA_DATOS}/excel/tiendas.xlsx")   # requiere openpyxl (celda %pip del inicio)
tiendas_excel = spark.createDataFrame(tiendas_pdf)
tiendas_excel.printSchema()
display(tiendas_excel.limit(5))
''')
nb.code('''
# El schema de productos muestra tipos complejos (los estudiarás en el Bloque 4)
lecturas["productos (json)"].printSchema()
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Usa un **entorno virtual** por proyecto y fija la versión de PySpark (`pyspark==4.x.y`).
* Usa `SparkSession.builder.getOrCreate()` en lugar de crear sesiones a mano: funciona igual en local y en
  Databricks.
* Guarda rutas y nombres de catálogo en **variables** al inicio del notebook (como `RUTA_DATOS`).
* Si cambias una configuración para un experimento, **devuélvela** a su valor anterior.
* En Databricks organiza el código en **Git folders** y comparte funciones con `%run` o módulos `.py`.

### ❌ Malas prácticas

* Llamar `spark.stop()` en un notebook de Databricks: rompe la sesión para todo el notebook.
* Escribir rutas absolutas de tu computador (`C:\\Users\\...`) en notebooks que compartirás.
* Depender de `spark.sparkContext` o de RDDs en código nuevo: no funciona en Spark Connect ni serverless.
* Instalar librerías con `%pip` en medio del notebook: reinicia Python y borra variables. Hazlo al inicio.
* Usar `toPandas()` sobre datos grandes para "verlos": usa `display()`, `show()` o `limit()`.

### 💡 Tips para el examen

* `getOrCreate()` devuelve la sesión activa si existe.
* `master("local[*]")` usa todos los cores; `local[2]`, dos hilos; `local`, uno.
* `spark.conf.set` solo cambia configuraciones **de tiempo de ejecución** (por ejemplo,
  `spark.sql.shuffle.partitions`); la memoria de los executors se define al arrancar.
* En Spark Connect el cliente envía **planes lógicos no resueltos** al servidor.
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Informe del entorno

Escribe una función `informe_entorno()` que devuelva un diccionario con: versión de Spark, tipo de sesión
(clásico o Connect), catálogo actual y si `sparkContext` está disponible. Imprímelo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Usamos `try/except` para que la función no falle en serverless, donde `sparkContext` no existe.
Reutilizamos `tipo_de_sesion()` de la sección 4.
</details>""")
nb.code('''
def informe_entorno():
    try:
        spark.sparkContext
        hay_sc = True
    except Exception:
        hay_sc = False
    return {
        "spark": spark.version,
        "sesion": tipo_de_sesion(spark),
        "catalogo": spark.catalog.currentCatalog(),
        "sparkContext": hay_sc,
    }


print(informe_entorno())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Inventario de datasets

Construye un **DataFrame de Spark** con una fila por dataset (`nombre`, `formato`, `filas`, `columnas`) y
muéstralo ordenado por filas descendente. Usa el diccionario `lecturas` de la sección 10.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`count()` es una acción: se ejecuta un job por dataset. Con los resultados (números pequeños) armamos
una lista de tuplas en el driver y la convertimos en DataFrame con `createDataFrame`.
</details>""")
nb.code('''
filas = []
for nombre, df in lecturas.items():
    base, formato = nombre.replace(")", "").split(" (")
    filas.append((base, formato, df.count(), len(df.columns)))

inventario = spark.createDataFrame(filas, ["nombre", "formato", "filas", "columnas"])
inventario.orderBy(F.desc("filas"), "nombre").show()
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · CSV, Parquet y Excel: ¿los mismos datos?

1. Comprueba que `ventas.csv` y `ventas.parquet` tienen **las mismas filas** (usa `exceptAll` en ambos
   sentidos).
2. Comprueba que `tiendas.csv` y `tiendas.xlsx` tienen las mismas filas.
3. Compara los **tipos** de la columna `fecha_hora` en CSV (con `inferSchema`) y en Parquet.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* `a.exceptAll(b)` devuelve las filas de `a` que no están en `b` (respetando duplicados). Si es vacío en
  ambos sentidos, los DataFrames tienen el mismo contenido.
* Para comparar, las columnas deben coincidir en **orden y tipo**: alineamos con `select` y `cast`.
* `inferSchema` detecta `fecha_hora` como `timestamp`. En Parquet el tipo viene **guardado en el archivo**:
  quien lo escribió dejó `fecha_hora` como `string`, y Spark respeta ese tipo. Parquet conserva el schema,
  pero no lo corrige: si escribes mal un tipo, se queda mal. Por eso alineamos con `cast` antes de comparar.
</details>""")
nb.code('''
v_csv = lecturas["ventas (csv)"]
v_parquet = lecturas["ventas (parquet)"]
v_parquet_alineado = v_parquet.select([F.col(c).cast(v_csv.schema[c].dataType) for c in v_csv.columns])
dif_ventas = v_csv.exceptAll(v_parquet_alineado).count() + v_parquet_alineado.exceptAll(v_csv).count()
print("Diferencias ventas CSV vs Parquet:", dif_ventas)

t_csv = lecturas["tiendas (csv)"]
t_excel = tiendas_excel.select([F.col(c).cast(t_csv.schema[c].dataType) for c in t_csv.columns])
dif_tiendas = t_csv.exceptAll(t_excel).count() + t_excel.exceptAll(t_csv).count()
print("Diferencias tiendas CSV vs Excel:", dif_tiendas)

print("Tipo fecha_hora en CSV:    ", v_csv.schema["fecha_hora"].dataType.simpleString())
print("Tipo fecha_hora en Parquet:", v_parquet.schema["fecha_hora"].dataType.simpleString())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una configuración que cambia el resultado

`spark.sql.session.timeZone` cambia cómo se **muestran** los timestamps y cómo se interpretan las cadenas
de fecha sin zona. Toma la cadena `"2026-01-01 00:00:00"`, conviértela a timestamp con zona
`America/Bogota` y luego con `UTC`, y compara los valores Unix (`unix_timestamp`). ¿Cuántas horas de
diferencia hay? Restaura la configuración al final.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una cadena sin zona se interpreta **en la zona de la sesión**. Medianoche en Bogotá (UTC-5) ocurre 5 horas
**después** que medianoche en UTC, así que su valor Unix es 18 000 segundos mayor. Moraleja: fija
`spark.sql.session.timeZone` explícitamente en pipelines que procesan fechas.
</details>""")
nb.code('''
anterior = leer_conf("spark.sql.session.timeZone")
valores = {}
for zona in ["America/Bogota", "UTC"]:
    spark.conf.set("spark.sql.session.timeZone", zona)
    valores[zona] = spark.sql(
        "SELECT unix_timestamp(to_timestamp('2026-01-01 00:00:00')) AS u").first()["u"]
print(valores)
print("Diferencia en horas:", (valores["America/Bogota"] - valores["UTC"]) / 3600)
if not anterior.startswith("("):
    spark.conf.set("spark.sql.session.timeZone", anterior)
''')

nb.md("""
## 13. Resumen

* Puedes practicar en **local** (control total), en **Free Edition** (gratis, serverless) o en
  **Azure Databricks** (empresarial). Community Edition ya no existe.
* Para Spark local necesitas **Java 17/21** y **Python 3.11+**; `pip install pyspark` trae Spark completo.
* La **SparkSession** es la puerta de entrada; `getOrCreate()` reutiliza la sesión activa.
* **Spark Connect** separa cliente y servidor: no hay `sparkContext` ni RDDs.
* Configuración: código > `spark-submit --conf` > `spark-defaults.conf` > defecto. Las propiedades
  **estáticas** se fijan al arrancar; las **SQL** se cambian con `spark.conf.set`.
* Notebooks: comandos mágicos (`%sql`, `%md`, `%run`, `%pip`), `display()` y `dbutils`.
* Los datasets del curso vienen en CSV, JSON, Parquet, Excel y texto.

**Siguiente:** practica con `B03_ejercicios.ipynb`, revisa la guía `B03_guia_teorica.pdf` y haz la
evaluación `B03_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
