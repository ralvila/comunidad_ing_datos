"""Construye el notebook de teoría del Bloque 1 · Plataforma y workspace."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from codigo_bloques import PREP_B01
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_plataforma_workspace" / "B01_teoria_plataforma.ipynb"


nb = Notebook()
nb.md(f"""
# Bloque 1 · Plataforma y workspace de Databricks

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Inicial (no requiere conocimientos previos de Databricks)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** al final de cada
> sección. Las celdas de código se ejecutan en orden con **Shift + Enter**.

---

## 🎯 Objetivos del bloque

Al terminar este bloque podrás:

1. Explicar qué es un **lakehouse** y por qué reemplaza la pareja *data warehouse* + *data lake*.
2. Nombrar los componentes de la **Databricks Data Intelligence Platform** y para qué sirve cada uno
   (Delta Lake, Unity Catalog, Lakeflow, Databricks SQL...).
3. Describir la **arquitectura** de Databricks: cuenta, workspace, *control plane*, *compute plane* y almacenamiento.
4. Aplicar la **arquitectura medallion** (bronce, plata y oro) con un primer pipeline de ejemplo.
5. Moverte por el **workspace** y usar los **notebooks** con soltura: comandos mágicos, `display()` y `dbutils`.

## 🧭 Relación con el examen

Este bloque cubre la sección **1 · Databricks Intelligence Platform (6 %)** de la
[guía oficial (agosto 2026)]({GUIA}), objetivo 1.1: *componentes principales de la plataforma, Delta Lake y Unity
Catalog*. Además introduce vocabulario que se usa en **todas** las demás secciones.

## 📚 Contenido

1. Preparación del entorno
2. Del *data warehouse* al *lakehouse*
3. La Databricks Data Intelligence Platform
4. Arquitectura: cuenta, workspace, *control plane* y *compute plane*
5. La arquitectura medallion, con un primer pipeline
6. El workspace
7. Notebooks: idiomas, comandos mágicos, `display()` y `dbutils`
8. Databricks Free Edition: qué puedes hacer y qué no
9. Buenas prácticas, malas prácticas y tips para el examen
10. Ejercicios con soluciones explicadas
11. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B01)

# ───────────────────────────── 2. Lakehouse ─────────────────────────────
nb.md(f"""
## 2. Del *data warehouse* al *lakehouse*

Un **ingeniero de datos** construye y mantiene los *pipelines* que llevan los datos desde los sistemas de origen
(aplicaciones, bases de datos, APIs, archivos) hasta un lugar donde los analistas, los científicos de datos y las
aplicaciones de IA puedan usarlos con confianza. Para entender por qué existe Databricks hay que conocer las dos
arquitecturas que lo precedieron.

| Arquitectura | Qué guarda | Ventajas | Problemas |
|---|---|---|---|
| **Data warehouse** (años 90) | Datos estructurados, ya limpios, en tablas | SQL rápido, transacciones, gobierno | Caro, formato cerrado, no sirve para datos no estructurados ni para ML |
| **Data lake** (años 2010) | Cualquier archivo (CSV, JSON, imágenes...) en almacenamiento barato (S3, ADLS, GCS) | Barato, flexible, formatos abiertos | Sin transacciones ni esquema: se convierte en un "pantano de datos" (*data swamp*) |
| **Lakehouse** (2020) | Archivos abiertos en el data lake **más** una capa de metadatos transaccional | Lo mejor de ambos: barato y abierto, pero con ACID, esquema, gobierno y rendimiento | Requiere una capa de tabla (Delta Lake / Iceberg) y un catálogo |

Muchas empresas tenían **las dos** arquitecturas a la vez: los datos se copiaban del lake al warehouse, con dos
copias, dos sistemas de permisos y datos desactualizados. El **lakehouse**{sup(1)} propone una sola plataforma:

* Los datos viven **una sola vez**, en archivos abiertos (Parquet) en el almacenamiento de la nube.
* Una **capa de tabla** (en Databricks, **Delta Lake**) añade transacciones ACID, esquema, historial y
  `UPDATE`/`DELETE`/`MERGE` sobre esos archivos.
* Un **catálogo** (en Databricks, **Unity Catalog**) gobierna quién puede ver qué, con linaje y auditoría.
* Sobre esa base trabajan todos: ingeniería de datos (ETL), BI con SQL, *streaming*, ML e IA.

> 💡 **Para el examen:** "lakehouse" = almacenamiento barato y abierto del data lake + fiabilidad y rendimiento del
> data warehouse. Si una pregunta menciona *ACID sobre data lake*, *formato abierto* o *una sola copia de los datos*,
> piensa en lakehouse.
""" + refs([(1, "What is a data lakehouse?", DBX + "lakehouse/")]))

# ───────────────────────────── 3. Plataforma ─────────────────────────────
nb.md(f"""
## 3. La Databricks Data Intelligence Platform

Databricks llama a su producto **Data Intelligence Platform**{sup(2)}: un lakehouse al que se le suma IA generativa
que "entiende" tus datos (nombres de tablas, comentarios, uso, linaje) para ayudarte a buscarlos, consultarlos y
optimizarlos. Estos son los componentes que verás en el examen:

| Componente | Qué hace | Bloques del curso |
|---|---|---|
| **Delta Lake** | Formato de tabla abierto: Parquet + registro de transacciones (ACID, *time travel*, `MERGE`) | 3, 4 |
| **Unity Catalog** | Gobierno unificado: catálogo de datos, permisos, linaje, auditoría, volúmenes | 4, 22-24 |
| **Lakeflow Connect** | Ingesta gestionada desde archivos, bases de datos y aplicaciones SaaS | 5, 8 |
| **Lakeflow Spark Declarative Pipelines** | Pipelines declarativos (antes *Delta Live Tables*): *streaming tables*, vistas materializadas, calidad | 14, 15 |
| **Lakeflow Jobs** | Orquestación: tareas, dependencias, programación y disparadores | 16, 17 |
| **Databricks SQL** | SQL warehouses, editor SQL, consultas, alertas | 12 |
| **AI/BI** | Dashboards y **Genie** (preguntas en lenguaje natural sobre tus datos) | 12 |
| **Apache Spark + Photon** | Motor de procesamiento distribuido; Photon es el motor vectorizado en C++ de Databricks | 2, 21 |
| **Databricks Assistant** | Asistente de IA en notebooks y editor SQL: escribe, explica y corrige código | todos |
| **Mosaic AI / Agent Bricks** | Entrenar, servir y evaluar modelos y agentes de IA (fuera del alcance de este examen) | — |

**Lakeflow** es el nombre que agrupa las tres piezas de ingeniería de datos: **Connect** (ingerir), **Spark
Declarative Pipelines** (transformar) y **Jobs** (orquestar).

> ⚠️ **Nombres nuevos y antiguos.** Databricks renombró varios productos en 2025. En la documentación y en preguntas
> antiguas puedes ver los nombres viejos:
>
> | Nombre actual | Nombre anterior |
> |---|---|
> | Lakeflow Spark Declarative Pipelines | Delta Live Tables (DLT), Lakeflow Declarative Pipelines |
> | Lakeflow Jobs | Databricks Workflows, Jobs |
> | Declarative Automation Bundles | Databricks Asset Bundles (DABs) |
> | Git folders | Repos |
""" + refs([(2, "What is Databricks?", DBX + "introduction/"),
            (3, "Lakeflow: data engineering", DBX + "data-engineering/")]))

# ───────────────────────────── 4. Arquitectura ─────────────────────────────
nb.md(f"""
## 4. Arquitectura: cuenta, workspace, *control plane* y *compute plane*

La arquitectura de Databricks{sup(4)} se organiza en niveles:

```text
Cuenta de Databricks (account)          → usuarios, grupos, facturación, metastores
└── Metastore de Unity Catalog (uno por región)
    └── Workspace(s)                    → donde trabajas: notebooks, jobs, cómputo, SQL
        ├── Control plane   (en la cuenta de Databricks): aplicación web, API, programador de jobs,
        │                    almacenamiento de notebooks, gestión del cómputo
        └── Compute plane   (donde se procesan los datos)
            ├── Serverless  → en la cuenta de Databricks, aislado por workspace
            └── Clásico     → máquinas virtuales en TU cuenta de la nube (AWS, Azure o GCP)
```

| Concepto | Dónde vive | Ejemplos |
|---|---|---|
| **Control plane** | Cuenta de Databricks | La interfaz web, la API REST, el programador de Jobs, el código de los notebooks, los resultados de las consultas |
| **Compute plane serverless** | Cuenta de Databricks, en la misma región que el workspace | Notebooks, Jobs, pipelines y SQL warehouses serverless |
| **Compute plane clásico** | Tu cuenta de la nube (tu red virtual) | Clusters *all-purpose* y *jobs compute* clásicos, SQL warehouses *pro* y *classic* |
| **Almacenamiento de datos** | Tu almacenamiento en la nube (o el almacenamiento por defecto gestionado en workspaces serverless) | Archivos Parquet de las tablas Delta, volúmenes |

> 💡 **Idea clave:** los **datos** de tus tablas viven en almacenamiento de objetos (S3, ADLS, GCS), no "dentro" de
> Databricks ni dentro de un cluster. El cómputo se enciende, lee los archivos, los procesa y se apaga. Por eso el
> cómputo y el almacenamiento escalan (y se pagan) **por separado**.

En **Free Edition** solo existe el *compute plane* serverless y los datos van al almacenamiento por defecto que
gestiona Databricks.

Podemos ver dónde estamos ejecutando:
""" + refs([(4, "High-level architecture", DBX + "getting-started/high-level-architecture")]))
nb.code('''
print("¿Estamos en Databricks?:", EN_DATABRICKS)
print("Versión de Spark:", spark.version)
if EN_DATABRICKS:
    print("Runtime / entorno:", os.environ.get("DATABRICKS_RUNTIME_VERSION"))
    print("Catálogo y esquema actuales:", spark.sql("SELECT current_catalog() AS c, current_schema() AS s").first())
    print("Usuario actual:", spark.sql("SELECT current_user()").first()[0][:3] + "***")
else:
    print("Ejecución local: Spark corre en tu computador (modo local[*], un solo proceso).")
''')

# ───────────────────────────── 5. Medallion ─────────────────────────────
nb.md(f"""
## 5. La arquitectura medallion, con un primer pipeline

La **arquitectura medallion**{sup(5)} organiza los datos del lakehouse en capas de calidad creciente:

| Capa | Contenido | Transformaciones típicas | Quién la usa |
|---|---|---|---|
| 🥉 **Bronce** (*bronze*) | Datos **crudos**, tal como llegan, más metadatos de ingesta (archivo de origen, hora de carga) | Ninguna o mínima: se conserva todo para poder reprocesar | Ingenieros de datos |
| 🥈 **Plata** (*silver*) | Datos **limpios y conformados**: tipos correctos, sin duplicados, nulos tratados, estructuras aplanadas | Limpieza, validación, deduplicación, *joins* con tablas de referencia | Ingenieros, científicos de datos |
| 🥇 **Oro** (*gold*) | Datos **agregados y listos para el negocio**: métricas, dimensiones, tablas para dashboards | Agregaciones, modelos dimensionales, KPIs | Analistas, BI, aplicaciones |

Cada capa es un conjunto de **tablas Delta**. La idea es que cada salto de capa sea un paso de un pipeline (un *hop*;
de ahí el nombre *multi-hop architecture*, que verás en el Bloque 13).

### 5.1 La zona de aterrizaje

Antes de bronce suele haber una **zona de aterrizaje** (*landing zone*): una carpeta donde los sistemas de origen
dejan archivos. En el curso es `RUTA_LANDING`, un **volumen** de Unity Catalog. Veamos qué hay:
""" + refs([(5, "What is the medallion lakehouse architecture?", DBX + "lakehouse/medallion")]))
nb.code('''
for nombre, _, es_carpeta in listar_archivos(RUTA_LANDING):
    archivos = listar_archivos(f"{RUTA_LANDING}/{nombre}") if es_carpeta else []
    print(f"📁 {nombre:13} {len(archivos):3} archivo(s), {sum(b for _, b, _ in archivos) / 1024:7.1f} KB")
''')
nb.md("""
Los pedidos llegan como un archivo **JSON Lines** por día (un objeto JSON por línea). Miremos las primeras líneas de
uno, **sin Spark**, como texto:
""")
nb.code('''
with open(f"{RUTA_LANDING}/pedidos/pedidos_2025-01-01.json", encoding="utf-8") as f:
    for _ in range(2):
        print(f.readline()[:230], "...")
''')
nb.md("""
Cada pedido trae un **array anidado** `items` con los productos. Hay errores a propósito (cantidades negativas,
canales en mayúsculas, pedidos repetidos entre archivos), como en la vida real.

### 5.2 Bronce: cargar sin transformar

Leemos **todos** los archivos de la carpeta y añadimos dos columnas de auditoría: el archivo de origen (columna
oculta `_metadata`, que Spark ofrece al leer archivos) y la hora de ingesta. `saveAsTable` crea una **tabla Delta
gestionada** en el esquema del curso.
""")
nb.code('''
bronce = (spark.read.json(f"{RUTA_LANDING}/pedidos/")
          .select("*",
                  F.col("_metadata.file_name").alias("archivo_origen"),
                  F.current_timestamp().alias("fecha_ingesta")))

bronce.write.mode("overwrite").saveAsTable(tabla("b01_pedidos_bronce"))
print("Filas en bronce:", spark.table(tabla("b01_pedidos_bronce")).count())
spark.table(tabla("b01_pedidos_bronce")).printSchema()
''')
nb.md("""
### 5.3 Plata: limpiar y aplanar

En plata dejamos **una fila por ítem** (`explode` del array), normalizamos el canal, quitamos ítems con cantidad no
positiva y los pedidos repetidos, y calculamos el importe. Son técnicas que estudiarás a fondo en los Bloques 9 y 10.
""")
nb.code('''
plata = (spark.table(tabla("b01_pedidos_bronce"))
         .dropDuplicates(["id_pedido"])                         # pedidos repetidos entre archivos
         .withColumn("item", F.explode("items"))                # una fila por ítem
         .select("id_pedido",
                 F.to_timestamp("fecha_hora").alias("fecha_hora"),
                 "id_cliente",
                 F.lower("canal").alias("canal"),               # 'WEB' → 'web'
                 "estado", "descuento",
                 F.col("item.id_producto").alias("id_producto"),
                 F.col("item.cantidad").alias("cantidad"),
                 F.col("item.precio_unitario").alias("precio_unitario"))
         .filter("cantidad > 0")
         .withColumn("importe", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2)))

plata.write.mode("overwrite").saveAsTable(tabla("b01_items_plata"))
print("Ítems en plata:", spark.table(tabla("b01_items_plata")).count())
display(spark.table(tabla("b01_items_plata")).limit(5))
''')
nb.md("""
### 5.4 Oro: métricas de negocio

En oro agregamos para responder una pregunta concreta: **¿cuánto vendimos por día y canal?** (solo pedidos
completados). Usamos SQL: en Databricks puedes mezclar Python y SQL sobre las mismas tablas.
""")
nb.code('''
spark.sql(f"""
    CREATE OR REPLACE TABLE {tabla("b01_ventas_diarias_oro")} AS
    SELECT CAST(fecha_hora AS DATE) AS dia,
           canal,
           COUNT(DISTINCT id_pedido)  AS pedidos,
           ROUND(SUM(importe), 2)     AS ingresos
    FROM {tabla("b01_items_plata")}
    WHERE estado = 'completado'
    GROUP BY ALL
""")
display(spark.table(tabla("b01_ventas_diarias_oro")).orderBy("dia", "canal").limit(9))
''')
nb.md("""
Acabas de construir un pipeline **bronce → plata → oro** completo. En los próximos bloques aprenderás a hacerlo de
forma **incremental** (Auto Loader, Bloque 7), **declarativa** (Lakeflow Spark Declarative Pipelines, Bloque 14),
**automatizada** (Lakeflow Jobs, Bloques 16-17) y **gobernada** (Unity Catalog, Bloques 22-24).

> ✅ **Buena práctica:** bronce conserva los datos **tal como llegaron** (incluidos los errores). Si mañana descubres
> un error en la limpieza, puedes reconstruir plata y oro desde bronce sin volver a pedir los archivos al origen.
""")

# ───────────────────────────── 6. Workspace ─────────────────────────────
nb.md(f"""
## 6. El workspace

El **workspace**{sup(6)} es el entorno web donde trabajas. La barra lateral izquierda agrupa las secciones:

| Sección | Para qué |
|---|---|
| **Workspace** | Árbol de carpetas: notebooks, archivos, Git folders. Tu carpeta personal es `/Workspace/Users/<tu_correo>` |
| **Recents** / **Search** | Lo último que abriste; búsqueda de tablas, notebooks, dashboards |
| **Catalog** | **Catalog Explorer**: catálogos, esquemas, tablas, vistas, volúmenes y funciones de Unity Catalog, con permisos y linaje |
| **Jobs & Pipelines** | Crear y monitorear Lakeflow Jobs y pipelines declarativos |
| **Compute** | Clusters, SQL warehouses, *pools* y políticas (en Free Edition solo verás serverless y un SQL warehouse) |
| **Marketplace** | Conjuntos de datos y modelos compartidos con Delta Sharing |
| **SQL Editor**, **Queries**, **Dashboards**, **Genie**, **Alerts**, **Query History**, **SQL Warehouses** | Herramientas de Databricks SQL y AI/BI (Bloque 12) |
| **Data Ingestion** | Asistentes para subir archivos y crear conectores de Lakeflow Connect (Bloques 5 y 8) |

Tipos de objetos del workspace: **notebooks**, **archivos** (por ejemplo `.py`, `.json`), **carpetas**,
**Git folders**, **consultas**, **dashboards**, **alertas**, **jobs**, **pipelines** y **experimentos de MLflow**.

> ℹ️ **Archivos del workspace frente a volúmenes.** El código y los archivos pequeños de configuración viven en el
> workspace (`/Workspace/...`). Los **datos** (CSV, JSON, imágenes) deben ir en **volúmenes** de Unity Catalog
> (`/Volumes/catalogo/esquema/volumen/...`), que están gobernados con permisos como cualquier tabla.
""" + refs([(6, "Navigate the workspace", DBX + "workspace/")]))

# ───────────────────────────── 7. Notebooks ─────────────────────────────
nb.md(f"""
## 7. Notebooks: idiomas, comandos mágicos, `display()` y `dbutils`

Un **notebook**{sup(7)} es un documento con celdas de código y de texto. Cada notebook tiene un **idioma por defecto**
(Python, SQL, Scala o R) y se conecta a un **cómputo** (botón **Connect**, arriba a la derecha).

### 7.1 Comandos mágicos

La primera línea de una celda puede cambiar su comportamiento:

| Comando | Qué hace | Ejemplo |
|---|---|---|
| `%python`, `%sql`, `%scala`, `%r` | Cambia el idioma **solo de esa celda** | `%sql SELECT * FROM pedidos LIMIT 5` |
| `%md` | Celda de texto en Markdown | `%md ## Título` |
| `%sh` | Ejecuta comandos de shell **en el driver** | `%sh ls /tmp` |
| `%fs` | Atajo de `dbutils.fs` | `%fs ls /Volumes/workspace/curso_de/datos` |
| `%pip` | Instala una biblioteca para la sesión del notebook | `%pip install faker==30.8.0` |
| `%run` | Ejecuta **otro notebook en el mismo contexto**: sus variables y funciones quedan disponibles | `%run ./utilidades` |

Una celda `%sql` equivale a `spark.sql("...")` desde Python, y el resultado de la última consulta queda disponible
en Python como el DataFrame `_sqldf`. Estas dos formas son equivalentes:

```sql
%sql
SELECT canal, COUNT(*) AS items FROM b01_items_plata GROUP BY canal
```
""" + refs([(7, "Databricks notebooks", DBX + "notebooks/")]))
nb.code('''
spark.sql(f"SELECT canal, COUNT(*) AS items FROM {tabla('b01_items_plata')} GROUP BY canal ORDER BY canal").show()
''')
nb.md(f"""
### 7.2 `display()` frente a `show()`

* `df.show(n)` es de Spark: imprime texto plano. Funciona en cualquier sitio.
* `display(df)` es de Databricks: tabla interactiva (ordenar, filtrar, descargar) y **visualizaciones** (gráficos)
  con un clic. En el curso, la celda de configuración define un `display()` de respaldo para cuando trabajas en local.

### 7.3 `dbutils`: la caja de herramientas

**Databricks Utilities (`dbutils`)**{sup(8)} es un objeto disponible en todos los notebooks de Python:

| Módulo | Para qué | Ejemplos |
|---|---|---|
| `dbutils.fs` | Archivos en volúmenes y almacenamiento | `ls`, `head`, `cp`, `mv`, `rm`, `mkdirs`, `put` |
| `dbutils.widgets` | Parámetros del notebook (y de las tareas de Jobs) | `text`, `dropdown`, `get`, `removeAll` |
| `dbutils.notebook` | Ejecutar otro notebook **en un contexto aparte** y devolver un valor | `run(ruta, timeout, params)`, `exit(valor)` |
| `dbutils.secrets` | Leer credenciales sin escribirlas en el código | `get(scope, key)` |
| `dbutils.jobs.taskValues` | Pasar valores entre tareas de un Job (Bloque 16) | `set(key, value)`, `get(...)` |
| `dbutils.library` | Reiniciar Python tras instalar bibliotecas | `restartPython()` |

> 💡 `dbutils.help()` y `dbutils.fs.help()` muestran la ayuda de cada módulo.
""" + refs([(8, "Databricks Utilities (dbutils) reference", DBX + "dev-tools/databricks-utils")]))
nb.code('''
ruta = f"{RUTA_LANDING}/clientes/clientes.csv"
if EN_DATABRICKS:
    print(dbutils.fs.head(ruta, 300))  # noqa: F821   primeros 300 bytes del archivo
    print([f.name for f in dbutils.fs.ls(f"{RUTA_LANDING}/pedidos")][:3], "...")  # noqa: F821
else:
    print("En local no existe dbutils; usamos Python estándar:")
    print(open(ruta, encoding="utf-8").read(300))
''')
nb.md("""
### 7.4 Widgets: parámetros del notebook

Los **widgets** añaden controles en la parte superior del notebook. Su uso más importante en ingeniería de datos es
recibir **parámetros** cuando un Job ejecuta el notebook (Bloque 16). `dbutils.widgets.get()` devuelve **siempre un
texto**.
""")
nb.code('''
if EN_DATABRICKS:
    dbutils.widgets.text("canal", "web", "Canal")  # noqa: F821
    canal = dbutils.widgets.get("canal")  # noqa: F821
else:
    canal = "web"                          # en local no hay widgets: usamos un valor por defecto
print(f"Canal elegido: {canal!r} (tipo {type(canal).__name__})")
print("Ítems de ese canal:", spark.table(tabla("b01_items_plata")).filter(F.col("canal") == canal).count())
''')
nb.md("""
### 7.5 `%run` frente a `dbutils.notebook.run`

| | `%run ./otro` | `dbutils.notebook.run("./otro", 60, {"p": "x"})` |
|---|---|---|
| Contexto | **El mismo**: las variables y funciones del otro notebook quedan disponibles | **Uno nuevo**: no comparte variables |
| Parámetros | No (usa las variables que ya existan) | Sí, como widgets del notebook llamado |
| Valor de retorno | No | Sí: lo que el otro notebook pase a `dbutils.notebook.exit("valor")` (texto) |
| Uso típico | Cargar funciones comunes o configuración | Orquestar notebooks con parámetros (hoy se prefiere **Lakeflow Jobs**) |

> ⚠️ `%run` debe ir **solo** en su celda, sin más código.
""")

# ───────────────────────────── 8. Free Edition ─────────────────────────────
nb.md(f"""
## 8. Databricks Free Edition: qué puedes hacer y qué no

**Free Edition**{sup(9)} es la versión gratuita para aprender (reemplazó a *Community Edition*). Incluye Unity
Catalog, notebooks, Jobs, pipelines, Databricks SQL, dashboards y Genie, con cuotas. Sus límites más relevantes para
este curso:

| Límite | Consecuencia en el curso |
|---|---|
| Solo cómputo **serverless** (sin clusters clásicos) | Los temas de clusters clásicos (Bloque 2) se estudian con la teoría y la interfaz, sin crearlos |
| Un SQL warehouse de tamaño 2X-Small | Suficiente para el Bloque 12 |
| Máximo 5 tareas de Jobs concurrentes y un pipeline activo por tipo | Suficiente para los Bloques 14-17 |
| Sin conectores de Lakeflow Connect con CDC de bases de datos (necesitan cómputo clásico) | El Bloque 8 los explica y practica con los conectores disponibles |
| Una cuenta, un workspace, un metastore; sin consola de cuenta | Los temas de administración de cuenta se ven en teoría |
| Cuotas diarias de uso | Si las superas, el cómputo se detiene hasta el día siguiente; tus datos se conservan |

Cuando algo del curso no se puede ejecutar en Free Edition, el notebook lo indica y te enseña el concepto con la
alternativa más cercana.
""" + refs([(9, "Databricks Free Edition limitations", DBX + "getting-started/free-edition-limitations")]))

# ───────────────────────────── 9. Prácticas ─────────────────────────────
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Organiza los datos en **capas medallion** y conserva bronce sin transformar.
* Guarda los **datos** en tablas y volúmenes de Unity Catalog, y el **código** en Git folders.
* Usa nombres de tres niveles (`catalogo.esquema.tabla`) en el código que irá a producción.
* Añade columnas de **auditoría** en bronce (archivo de origen, hora de ingesta).
* Parametriza los notebooks con widgets para reutilizarlos desde Jobs.

### ❌ Malas prácticas

* Mantener un data lake y un data warehouse con copias duplicadas de los mismos datos.
* Limpiar los datos "en el sitio" sin conservar la versión cruda.
* Guardar datos en la raíz de DBFS o en carpetas del workspace en lugar de volúmenes.
* Escribir contraseñas o *tokens* en un notebook (usa `dbutils.secrets`).

### 💡 Tips para el examen

* **Control plane** = servicios de Databricks (web, API, programador de Jobs, notebooks). **Compute plane** = donde se
  procesan los datos (serverless en la cuenta de Databricks; clásico en tu cuenta de la nube).
* Los datos de las tablas viven en el **almacenamiento de objetos**, no en el cluster.
* Bronce = crudo + metadatos; plata = limpio y conformado; oro = agregado para el negocio.
* `%run` comparte contexto; `dbutils.notebook.run` no, pero acepta parámetros y devuelve un valor.
* `dbutils.widgets.get` devuelve texto. `%sh` corre en el driver. `%pip` instala para la sesión del notebook.
* Lakeflow = Connect (ingesta) + Spark Declarative Pipelines (transformación) + Jobs (orquestación).
""")

# ───────────────────────────── 10. Ejercicios ─────────────────────────────
nb.md("## 10. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Inventario de la landing

Usa `listar_archivos` para obtener, por cada carpeta de `RUTA_LANDING`, cuántos archivos tiene. Muestra el resultado
ordenado de mayor a menor número de archivos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Recorremos las carpetas y contamos los archivos de cada una. En Databricks, `listar_archivos` usa `dbutils.fs.ls`,
que devuelve objetos `FileInfo` con `name`, `size` e `isDir()`. Ordenamos con `sorted(..., key=..., reverse=True)`.
</details>""")
nb.code('''
conteo = {nombre: len(listar_archivos(f"{RUTA_LANDING}/{nombre}"))
          for nombre, _, es_carpeta in listar_archivos(RUTA_LANDING) if es_carpeta}
for carpeta, n in sorted(conteo.items(), key=lambda kv: kv[1], reverse=True):
    print(f"{carpeta:13} {n}")
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · ¿Qué problemas trae bronce?

Lee `clientes.csv` (con encabezado) y calcula: filas totales, filas distintas (`distinct`), emails nulos y emails que
no están en minúsculas o tienen espacios. Estos son los problemas que la capa plata deberá resolver.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`distinct()` elimina filas idénticas: la diferencia con `count()` son los duplicados exactos. Un email "sucio" es el
que cambia al aplicar `lower(trim(email))`. Fíjate en que **no corregimos nada**: en bronce solo medimos.
</details>""")
nb.code('''
clientes = spark.read.option("header", True).csv(f"{RUTA_LANDING}/clientes/clientes.csv")
total, distintas = clientes.count(), clientes.distinct().count()
nulos = clientes.filter(F.col("email").isNull()).count()
sucios = clientes.filter(F.col("email") != F.lower(F.trim("email"))).count()
print(f"Filas: {total} | distintas: {distintas} | duplicadas: {total - distintas} | "
      f"emails nulos: {nulos} | emails sucios: {sucios}")
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Bronce de eventos web

Crea la tabla bronce `b01_eventos_bronce` con todos los archivos de `eventos_web/`, añadiendo `archivo_origen`.
Luego cuenta, por archivo, cuántos eventos tienen el campo `dispositivo` informado. ¿Qué observas?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Al leer JSON, Spark infiere un esquema que **une** los campos de todos los archivos: `dispositivo` aparece como
columna, pero vale `NULL` en los archivos 1 a 3, donde no existía. Es un caso de **evolución del esquema** en el
origen. En el Bloque 7 verás cómo Auto Loader lo detecta y gestiona automáticamente.
</details>""")
nb.code('''
(spark.read.json(f"{RUTA_LANDING}/eventos_web/")
      .withColumn("archivo_origen", F.col("_metadata.file_name"))
      .write.mode("overwrite").saveAsTable(tabla("b01_eventos_bronce")))

(spark.table(tabla("b01_eventos_bronce"))
      .groupBy("archivo_origen")
      .agg(F.count("*").alias("eventos"), F.count("dispositivo").alias("con_dispositivo"))
      .orderBy("archivo_origen").show())
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una capa oro reutilizable

Escribe una función `crear_top_productos(n)` que cree (o reemplace) la tabla oro `b01_top_productos` con los `n`
productos de mayores ingresos en pedidos completados, a partir de `b01_items_plata`, y que devuelva la lista de
`id_producto`. Debe poder ejecutarse varias veces sin duplicar datos (**idempotente**).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`mode("overwrite")` reemplaza la tabla completa en cada ejecución: si el Job se repite, el resultado es el mismo
(idempotencia). Ordenamos por ingresos descendentes y, para desempatar de forma determinista, por `id_producto`.
</details>""")
nb.code('''
def crear_top_productos(n):
    top = (spark.table(tabla("b01_items_plata"))
           .filter("estado = 'completado'")
           .groupBy("id_producto")
           .agg(F.round(F.sum("importe"), 2).alias("ingresos"))
           .orderBy(F.desc("ingresos"), "id_producto")
           .limit(n))
    top.write.mode("overwrite").saveAsTable(tabla("b01_top_productos"))
    return [r.id_producto for r in spark.table(tabla("b01_top_productos")).orderBy(F.desc("ingresos")).collect()]


print(crear_top_productos(5))
print(crear_top_productos(5))   # segunda ejecución: mismo resultado, sin duplicados
print("Filas en la tabla:", spark.table(tabla("b01_top_productos")).count())
''')

nb.md("Limpieza: borramos las tablas creadas en este bloque (los archivos de la landing se conservan).")
nb.code('''
for t in ["b01_pedidos_bronce", "b01_items_plata", "b01_ventas_diarias_oro", "b01_eventos_bronce", "b01_top_productos"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
if EN_DATABRICKS:
    dbutils.widgets.removeAll()  # noqa: F821
print("🧹 Tablas del Bloque 1 eliminadas")
''')

nb.md("""
## 11. Resumen

* **Lakehouse** = almacenamiento abierto y barato del data lake + ACID, esquema, gobierno y rendimiento del warehouse.
* **Data Intelligence Platform**: Delta Lake, Unity Catalog, Lakeflow (Connect, Spark Declarative Pipelines, Jobs),
  Databricks SQL, AI/BI, Photon y Databricks Assistant.
* **Arquitectura**: cuenta → metastore → workspaces; *control plane* (Databricks) y *compute plane* (serverless en la
  cuenta de Databricks, clásico en tu nube); los datos viven en almacenamiento de objetos.
* **Medallion**: bronce (crudo + auditoría) → plata (limpio) → oro (agregado). Cada capa son tablas Delta.
* **Notebooks**: `%sql`, `%md`, `%sh`, `%fs`, `%pip`, `%run`; `display()`; `dbutils.fs/widgets/notebook/secrets`.

**Siguiente:** `B01_guia_teorica.pdf` → `B01_ejercicios.ipynb` → `B01_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
