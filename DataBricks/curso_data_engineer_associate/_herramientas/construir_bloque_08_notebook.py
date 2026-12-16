"""Construye el notebook de teoría del Bloque 8 · Lakeflow Connect, JDBC y APIs REST."""
from pathlib import Path

from codigo_bloques import PREP_B08
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lakeflow_connect" / "B08_teoria_lakeflow_connect.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 8 · Lakeflow Connect, JDBC y APIs REST

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 5 a 7)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.
>
> ℹ️ Free Edition no permite conectarse a bases de datos externas ni crear conectores de bases de datos de Lakeflow
> Connect. Por eso este bloque combina **teoría** (conectores, JDBC, federación) con **práctica** sobre **APIs
> simuladas** que se comportan como las reales (paginación, cursores, errores transitorios).

---

## 🎯 Objetivos del bloque

1. Conocer el mapa de opciones de ingesta de Databricks y **elegir** la adecuada para cada fuente.
2. Entender **Lakeflow Connect**: conectores gestionados (SaaS y bases de datos) y estándar, conexiones, *gateway* y
   *pipeline* de ingesta.
3. Leer de bases de datos con **JDBC** (y saber qué es ODBC), incluida la lectura en paralelo.
4. Ingerir desde **APIs REST** en un notebook: autenticación con *secrets*, paginación, reintentos e ingesta
   incremental.
5. Distinguir **ingesta** de **federación** (Lakehouse Federation) y conocer Kafka y Zerobus.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: Lakeflow Connect (2.1, 2.4), clientes JDBC/ODBC y REST en
  notebooks orquestados por Jobs (2.5) y elección del método de ingesta (2.6).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. El mapa de la ingesta en Databricks
3. Lakeflow Connect: conectores gestionados
4. Conectores estándar y subida de archivos locales
5. JDBC y ODBC
6. Lectura JDBC en paralelo
7. APIs REST: el patrón básico
8. Paginación
9. Errores transitorios: reintentos con espera exponencial
10. Ingesta incremental desde una API (marca de agua)
11. Federación, Kafka y Zerobus
12. Buenas prácticas, malas prácticas y tips para el examen
13. Ejercicios con soluciones explicadas
14. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación define tres **APIs simuladas**: `api_tiendas()` (paginación por número de página), `api_pedidos()`
(paginación por cursor) y `ApiInestable` (falla las primeras llamadas). Devuelven lo mismo que devolvería
`requests.get(...).json()` de una API real.
""")
nb.code(PREP_B08)

# 2
nb.md(f"""
## 2. El mapa de la ingesta en Databricks

| Fuente | Opción recomendada | Bloque |
|---|---|---|
| Archivos en almacenamiento en la nube o volúmenes | **Auto Loader** (o `COPY INTO`) | 5, 7 |
| Archivos en tu computador (CSV, JSON, Excel...) | **Subida de archivos** (*Add data → Upload*) | 8 |
| Aplicaciones SaaS (Salesforce, Workday, ServiceNow, Google Analytics, SharePoint...) | **Lakeflow Connect** (conector gestionado) | 8 |
| Bases de datos (SQL Server, PostgreSQL, MySQL, Oracle...) con cambios continuos | **Lakeflow Connect** (CDC) | 8 |
| Base de datos sin conector gestionado, extracción puntual | **JDBC** en un notebook orquestado por un Job | 8 |
| API REST sin conector | Cliente REST (`requests`) en un notebook + Job | 8 |
| Mensajería (Kafka, Event Hubs, Kinesis, Pub/Sub) | **Structured Streaming** / pipelines declarativos | 6, 14 |
| Aplicaciones que envían eventos directamente | **Zerobus Ingest** (*push*) | 8 |
| Herramientas de terceros (Fivetran, Qlik, dbt...) | **Partner Connect** / conectores de socios | 8 |
| Consultar sin copiar los datos | **Lakehouse Federation** (no es ingesta) | 8 |

Regla práctica: **primero un conector gestionado**; si no existe, Auto Loader para archivos; y, como último recurso,
código propio (JDBC o REST) orquestado con Lakeflow Jobs{sup(1)}.
""" + refs([(1, "Standard connectors and managed connectors in Lakeflow Connect", DBX + "ingestion/overview")]))

# 3
nb.md(f"""
## 3. Lakeflow Connect: conectores gestionados

**Lakeflow Connect** es la familia de conectores de Databricks para ingerir datos de sistemas empresariales en
tablas de Unity Catalog{sup(2)}. Los **conectores gestionados** son *pipelines* serverless que Databricks mantiene:
tú configuras la fuente, el destino y la programación.

| Pieza | Qué es |
|---|---|
| **Conexión** (*connection*) | Objeto de Unity Catalog con las credenciales de la fuente (`CREATE CONNECTION`), gobernado con permisos (`USE CONNECTION`) |
| **Gateway de ingesta** (solo bases de datos) | Proceso continuo en cómputo clásico que captura los cambios (CDC o *change tracking*) y los deja en un volumen de *staging* |
| **Pipeline de ingesta** | Pipeline declarativo serverless que carga los datos en **streaming tables** de destino |
| **Destino** | Catálogo y esquema de Unity Catalog; una tabla por objeto de origen |

```text
 SaaS ──(API)────────────────────────────►  pipeline de ingesta (serverless) ──► streaming tables
 Base de datos ──(CDC)──► gateway ──► volumen de staging ──┘
```

Características que pregunta el examen:

* **Incremental**: tras la carga inicial (*snapshot*) solo trae cambios.
* **Historial**: cada tabla puede guardarse como **SCD tipo 1** (solo el último valor) o **SCD tipo 2** (historial
  de versiones con fechas de inicio y fin).
* **Evolución del esquema**: las columnas nuevas de la fuente se añaden automáticamente (configurable).
* **Se programa y monitorea** como cualquier pipeline o Job (Bloques 14 a 17).
* Se configura con la interfaz (**Data Ingestion → Add data**), con la API, con el CLI o con *bundles* (Bloque 19).
""" + refs([(2, "Managed connectors in Lakeflow Connect", DBX + "ingestion/lakeflow-connect/")]))

# 4
nb.md(f"""
## 4. Conectores estándar y subida de archivos locales

Los **conectores estándar** son las piezas que ya conoces, ahora agrupadas bajo Lakeflow Connect: Auto Loader,
`read_files`, `COPY INTO`, Kafka y otras fuentes de streaming. Para archivos de tu computador está la **subida de
archivos**{sup(3)}:

1. **New → Add or upload data → Create or modify table**.
2. Arrastra el archivo (CSV, TSV, JSON, Avro, Parquet, texto o Excel).
3. Revisa el esquema y las opciones (cabecera, separador), elige catálogo y esquema, y crea la tabla.

También puedes subir archivos a un **volumen** (**Catalog → volumen → Upload to this volume**) y luego leerlos con
`read_files`. Es la forma de traer, por ejemplo, un Excel de referencia que alguien envía por correo.

> 💡 Prueba: sube `datos/referencia/paises.csv` desde tu computador como la tabla `workspace.curso_de.paises_subida`.
""" + refs([(3, "Create or modify a table using file upload", DBX + "ingestion/file-upload/upload-data")]))

# 5
nb.md(f"""
## 5. JDBC y ODBC

**JDBC** (*Java Database Connectivity*) es el estándar con el que Spark lee y escribe en bases de datos
relacionales{sup(4)}. **ODBC** es su equivalente para aplicaciones que no son Java (por ejemplo, Excel o Power BI
conectándose **a** Databricks).

```python
usuario = dbutils.secrets.get(scope="erp", key="usuario")       # ⚠️ nunca escribas credenciales en el código
clave   = dbutils.secrets.get(scope="erp", key="clave")

df = (spark.read.format("jdbc")
      .option("url", "jdbc:postgresql://erp.miempresa.com:5432/ventas")
      .option("dbtable", "public.facturas")          # o .option("query", "SELECT ... WHERE ...")
      .option("user", usuario).option("password", clave)
      .option("fetchsize", 10000)                    # filas por viaje de red
      .load())

df.write.mode("overwrite").saveAsTable("bronce.facturas_erp")
```

| Opción | Para qué |
|---|---|
| `url` | Cadena de conexión `jdbc:<motor>://host:puerto/base` |
| `dbtable` / `query` | Tabla completa o consulta (se ejecuta **en la base de datos**) |
| `user`, `password` | Credenciales (desde *secrets*) |
| `partitionColumn`, `lowerBound`, `upperBound`, `numPartitions` | Lectura en paralelo (sección 6) |
| `fetchsize` | Filas por viaje de red |
| `pushDownPredicate` | Enviar los filtros a la base de datos (por defecto `true`) |

Los **secrets** se guardan en *scopes* (`databricks secrets create-scope`, `put-secret`) y Databricks **oculta** su
valor si intentas imprimirlo (`[REDACTED]`){sup(5)}. En Unity Catalog, la alternativa gobernada es una **conexión**
(`CREATE CONNECTION ... TYPE postgresql`), que guarda las credenciales y se usa con Lakehouse Federation.

> ⚠️ Una lectura JDBC **no es incremental**: lee lo que pides cada vez. Para traer solo lo nuevo, filtra por una
> columna creciente (`query` con `WHERE id > :ultimo`) o usa un conector con CDC.
""" + refs([(4, "Query databases using JDBC", DBX + "connect/external-systems/jdbc"),
            (5, "Secret management", DBX + "security/secrets/")]))
nb.code('''
# Los secrets se usan así (en Free Edition crea antes un scope con el CLI; aquí solo mostramos la API):
if EN_DATABRICKS:
    print("Scopes de secrets disponibles:", [s.name for s in dbutils.secrets.listScopes()])
''')

# 6
nb.md(f"""
## 6. Lectura JDBC en paralelo

Sin opciones de partición, Spark lee la tabla con **una sola conexión** (una tarea): lento con tablas grandes. Con
`partitionColumn` (numérica, de fecha o *timestamp*), `lowerBound`, `upperBound` y `numPartitions`, Spark lanza
`numPartitions` consultas en paralelo, cada una con un rango de la columna{sup(6)}:

```python
.option("partitionColumn", "id_pedido").option("lowerBound", 100001)
.option("upperBound", 102001).option("numPartitions", 4)
```

* `lowerBound` y `upperBound` **no filtran**: solo deciden dónde cortar. Las filas fuera del rango caen en la primera
  o en la última partición.
* Si los límites no reflejan los datos reales, las particiones quedan **desbalanceadas** (*skew*).
* No pongas más particiones de las conexiones que la base de datos aguanta.

La función siguiente reproduce cómo Spark calcula los rangos (la usaremos en los ejercicios):
""" + refs([(6, "JDBC To Other Databases (Spark)", "https://spark.apache.org/docs/latest/sql-data-sources-jdbc.html")]))
nb.code('''
def rangos_jdbc(columna, inferior, superior, n):
    """Cláusulas WHERE que genera Spark para una lectura JDBC en paralelo (columna numérica)."""
    paso = superior // n - inferior // n
    clausulas, actual = [], inferior
    for i in range(n):
        desde = f"{columna} >= {actual}" if i else None
        actual += paso
        hasta = f"{columna} < {actual}" if i < n - 1 else None
        if hasta is None:
            clausulas.append(desde)
        elif desde is None:
            clausulas.append(f"{hasta} or {columna} is null")
        else:
            clausulas.append(f"{desde} AND {hasta}")
    return clausulas


for c in rangos_jdbc("id_pedido", 100001, 102001, 4):
    print(c)
''')
nb.md("Comprobemos el reparto con los pedidos reales (simulamos la tabla de la base de datos con un DataFrame):")
nb.code('''
pedidos_bd = spark.createDataFrame(api_pedidos(0, 10_000)["data"])
for c in rangos_jdbc("id_pedido", 100001, 102001, 4):
    print(f"{pedidos_bd.filter(c).count():>5} filas  ←  {c}")
''')

# 7
nb.md(f"""
## 7. APIs REST: el patrón básico

Muchas fuentes solo ofrecen una **API REST**. El patrón en Databricks{sup(7)}:

1. Un **notebook** (o script) llama a la API con `requests`, con el *token* tomado de un **secret**.
2. Guarda la respuesta **cruda** (JSON) en un **volumen** o directamente en una tabla bronce.
3. Un **Lakeflow Job** lo ejecuta según una programación, con reintentos y alertas (Bloques 16 y 17).

```python
import requests
token = dbutils.secrets.get("crm", "token")
r = requests.get("https://api.crm.com/v1/tiendas", headers={{"Authorization": f"Bearer {{token}}"}},
                 params={{"page": 1, "size": 100}}, timeout=30)
r.raise_for_status()           # error si el código HTTP no es 2xx
datos = r.json()
```

> ℹ️ En Free Edition el acceso saliente a Internet está restringido, así que usamos APIs **simuladas**. Más abajo
> llamamos también a una API **real**: la API REST de tu propio workspace de Databricks.
""" + refs([(7, "Connect to external systems", DBX + "connect/")]))
nb.code('''
respuesta = api_tiendas(pagina=1, tamano=5)
print("Claves:", list(respuesta), "| página:", respuesta["page"], "| siguiente:", respuesta["next_page"])
print(respuesta["data"][0])
''')
nb.code('''
# Una API REST real: la de tu workspace (el SDK de Databricks se autentica solo dentro de Databricks)
if EN_DATABRICKS:
    from databricks.sdk import WorkspaceClient
    versiones = WorkspaceClient().api_client.do("GET", "/api/2.0/clusters/spark-versions")["versions"]
    lts = sorted((v["name"] for v in versiones if "LTS" in v["name"]), reverse=True)[:5]
    print(len(versiones), "versiones de Databricks Runtime. Las LTS más recientes:", lts)
''')

# 8
nb.md("""
## 8. Paginación

Las APIs devuelven los datos **por páginas**. Hay dos estilos habituales:

| Estilo | Cómo se pide la siguiente página | Ejemplo |
|---|---|---|
| Por **número de página** u *offset* | `page=2`, `offset=200` | `api_tiendas(pagina, tamano)` |
| Por **cursor** | El último id o un *token* que devuelve la respuesta | `api_pedidos(desde_id, limite)` |

Leemos todas las páginas y **guardamos cada una como un archivo JSON crudo** en el volumen: así la ingesta queda
auditada y se puede reprocesar sin volver a llamar a la API.
""")
nb.code('''
CRUDO = f"{RUTA_SALIDA}/api/tiendas"
Path(CRUDO).mkdir(parents=True, exist_ok=True)
pagina, n = 1, 0
while pagina:
    resp = api_tiendas(pagina, tamano=6)
    with open(f"{CRUDO}/pagina_{pagina:03d}.json", "w", encoding="utf-8") as f:
        f.write("\\n".join(json.dumps(r, ensure_ascii=False) for r in resp["data"]))
    n += 1
    pagina = resp["next_page"]
print("Llamadas:", n)
tiendas_api = spark.read.json(CRUDO).withColumn("archivo", F.col("_metadata.file_name"))
tiendas_api.groupBy("archivo").count().orderBy("archivo").show()
''')

# 9
nb.md("""
## 9. Errores transitorios: reintentos con espera exponencial

Las APIs fallan a veces (`429 Too Many Requests`, `503 Service Unavailable`, cortes de red). Lo correcto es
**reintentar** con una espera que **crece** en cada intento (*exponential backoff*), y rendirse tras un máximo.
Los errores **permanentes** (`400`, `401`, `404`) no se reintentan.
""")
nb.code('''
def con_reintentos(funcion, intentos=5, espera=0.1):
    for i in range(1, intentos + 1):
        try:
            return funcion(), i
        except ConnectionError as e:
            if i == intentos:
                raise
            print(f"   intento {i} falló ({e}); espero {espera:.2f} s")
            time.sleep(espera)
            espera *= 2


api = ApiInestable(fallos=2)
resultado, usados = con_reintentos(api.get)
print("Respuesta:", resultado, "| intentos:", usados)
''')
nb.md("""
> 💡 Además de los reintentos en el código, una **tarea de Job** se puede configurar con reintentos automáticos
> (Bloque 17). Ambos niveles se complementan.
""")

# 10
nb.md("""
## 10. Ingesta incremental desde una API (marca de agua)

Para no descargar todo cada vez, se guarda una **marca de agua** (*high-water mark*): el último id (o la última
fecha) cargado. La siguiente ejecución pide solo lo posterior. Lo más robusto es **calcular la marca desde la
propia tabla destino** (`MAX(id)`), así no hay estado que se pierda.
""")
nb.code('''
TA = tabla("b08_pedidos_api")
spark.sql(f"DROP TABLE IF EXISTS {TA}")


def ingerir_pedidos(limite=400, max_llamadas=2):
    """Trae pedidos nuevos desde la API (como mucho `max_llamadas` páginas) y los añade a la tabla bronce."""
    ultimo = spark.table(TA).agg(F.max("id_pedido")).first()[0] if spark.catalog.tableExists(TA) else 0
    for _ in range(max_llamadas):
        datos = api_pedidos(desde_id=ultimo or 0, limite=limite)["data"]
        if not datos:
            break
        (spark.createDataFrame(datos).withColumn("fecha_ingesta", F.current_timestamp())
              .write.mode("append").saveAsTable(TA))
        ultimo = max(d["id_pedido"] for d in datos)
    print(f"   filas en bronce: {spark.table(TA).count()} | último id: {ultimo}")


for ejecucion in range(1, 4):
    print("Ejecución", ejecucion); ingerir_pedidos()
''')
nb.md("""
Cada ejecución continúa donde quedó la anterior. Si una ejecución falla a mitad, la siguiente recalcula la marca
desde la tabla y **no duplica** (siempre que cada página se escriba en una transacción, como hace Delta).
""")

# 11
nb.md(f"""
## 11. Federación, Kafka y Zerobus

**Lakehouse Federation** permite **consultar** bases de datos externas (PostgreSQL, MySQL, SQL Server, Snowflake,
BigQuery...) **sin copiar** los datos{sup(8)}:

```sql
CREATE CONNECTION erp_pg TYPE postgresql
  OPTIONS (host 'erp.miempresa.com', port '5432', user secret('erp', 'usuario'), password secret('erp', 'clave'));
CREATE FOREIGN CATALOG erp USING CONNECTION erp_pg OPTIONS (database 'ventas');
SELECT * FROM erp.public.facturas WHERE fecha >= '2025-01-01';      -- la consulta se envía a PostgreSQL
```

| | Federación | Ingesta (Lakeflow Connect, JDBC...) |
|---|---|---|
| Copia los datos | No | Sí |
| Rendimiento | Depende de la base de origen | El del *lakehouse* (Delta, Photon) |
| Uso típico | Exploración, informes puntuales, migraciones | Pipelines y análisis recurrentes |

**Kafka** (y Event Hubs, Kinesis, Pub/Sub) se lee con Structured Streaming:
`spark.readStream.format("kafka").option("kafka.bootstrap.servers", ...).option("subscribe", "pedidos").load()`;
el mensaje llega en las columnas binarias `key` y `value`, que se convierten con `CAST(value AS STRING)` y
`from_json`.

**Zerobus Ingest** permite que aplicaciones y dispositivos **empujen** (*push*) registros directamente a tablas Delta
por gRPC/REST, sin un bus de mensajes intermedio{sup(9)}.
""" + refs([(8, "What is Lakehouse Federation?", DBX + "query-federation/"),
            (9, "Zerobus Ingest", DBX + "ingestion/zerobus-overview")]))

# 12
nb.md("""
## 12. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Conector gestionado de Lakeflow Connect cuando existe; código propio solo si no hay alternativa.
* Credenciales en **secrets** o **conexiones** de Unity Catalog.
* Guardar la respuesta cruda (bronce) antes de transformarla.
* Reintentos con espera exponencial y marca de agua calculada desde el destino.
* JDBC en paralelo con una columna de partición bien distribuida y límites realistas.

### ❌ Malas prácticas

* Contraseñas o *tokens* escritos en el notebook.
* Descargar toda la tabla o toda la API cada día "por si acaso".
* `numPartitions` enorme contra una base de datos de producción.
* Confundir federación (consultar en el origen) con ingesta (copiar al *lakehouse*).

### 💡 Tips para el examen

* Lakeflow Connect = conectores **gestionados** (SaaS y bases de datos, incrementales, SCD 1/2) + **estándar**
  (Auto Loader, `COPY INTO`, subida de archivos, Kafka).
* Bases de datos con CDC: **gateway de ingesta** + **pipeline de ingesta**.
* JDBC/REST en notebooks, orquestados con **Lakeflow Jobs**.
* `dbutils.secrets.get(scope, key)`; los valores se muestran como `[REDACTED]`.
""")

# 13
nb.md("## 13. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Cuántas tiendas hay por país?

Con las tiendas descargadas de la API en la sección 8 (`tiendas_api`), cuenta las tiendas por `codigo_pais`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una vez en el volumen, los datos de la API son archivos JSON como cualquier otro.
</details>""")
nb.code('tiendas_api.groupBy("codigo_pais").count().orderBy("codigo_pais").show()')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Particiones desbalanceadas

Calcula cuántas filas caerían en cada partición si un compañero configura la lectura JDBC con `lowerBound = 100001`,
`upperBound = 100401` y `numPartitions = 4`. ¿Qué problema ves?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Los pedidos llegan hasta ~101.700, pero el límite superior es 100.401: **todo lo que está por encima cae en la
última partición**. Una tarea hace casi todo el trabajo (*skew*). Los límites deben reflejar el rango real
(`SELECT MIN(id), MAX(id)` antes de leer).
</details>""")
nb.code('''
for c in rangos_jdbc("id_pedido", 100001, 100401, 4):
    print(f"{pedidos_bd.filter(c).count():>5} filas  ←  {c}")
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Una API que nunca se recupera

¿Qué hace `con_reintentos` con una API que falla 10 veces si solo permitimos 3 intentos? Compruébalo y explica por
qué es el comportamiento correcto.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Tras el tercer intento se **relanza la excepción**: la tarea falla y el Job lo registra (y puede avisar o reintentar
la tarea completa). Tragarse el error dejaría datos incompletos sin que nadie se entere.
</details>""")
nb.code('''
try:
    con_reintentos(ApiInestable(fallos=10).get, intentos=3, espera=0.01)
except ConnectionError as e:
    print("La función se rinde y propaga el error:", e)
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Ingesta idempotente desde la API

¿Qué pasa si ejecutamos `ingerir_pedidos()` muchas veces más, aunque la API ya no tenga pedidos nuevos? Ejecuta hasta
traer todos los pedidos y comprueba que no hay duplicados.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La marca de agua sale de la tabla: cuando ya está todo, la API devuelve una lista vacía y no se escribe nada. Por eso
el proceso es **idempotente**: repetirlo no cambia el resultado.
</details>""")
nb.code('''
for _ in range(4):
    ingerir_pedidos(limite=500)
t = spark.table(TA)
print("Filas:", t.count(), "| ids distintos:", t.select("id_pedido").distinct().count())
''')

nb.md("Limpieza: borramos la tabla y la carpeta de trabajo del bloque.")
nb.code('''
spark.sql(f"DROP TABLE IF EXISTS {TA}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tabla y carpeta de trabajo del Bloque 8 eliminadas")
''')

nb.md("""
## 14. Resumen

* Elige así: conector gestionado de **Lakeflow Connect** → Auto Loader para archivos → JDBC/REST propio con Jobs.
* Lakeflow Connect: **conexión** (UC) + (*gateway* para bases de datos) + **pipeline de ingesta** serverless →
  streaming tables, incremental, SCD 1/2, evolución de esquema.
* JDBC: `format("jdbc")`, `url`, `dbtable`/`query`, credenciales en **secrets**; en paralelo con
  `partitionColumn`, `lowerBound`, `upperBound`, `numPartitions` (los límites no filtran).
* REST: `requests` + secrets, paginación (página o cursor), reintentos con espera exponencial, marca de agua desde el
  destino, respuesta cruda en bronce.
* Federación consulta sin copiar; Kafka con Structured Streaming; Zerobus para *push*.

**Siguiente:** `B08_guia_teorica.pdf` → `B08_ejercicios.ipynb` → `B08_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
