"""Construye el notebook de teoría del Bloque 12 · Lakeflow Connect y Lakehouse Federation."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B12
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 12
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Decidir entre **copiar** datos de una base relacional (Lakeflow Connect) o **consultarlos donde están** "
    "(Lakehouse Federation).",
    "Explicar la arquitectura de los conectores CDC: **gateway**, **staging** y **pipeline de ingesta**.",
    "Conocer los requisitos de CDC de **SQL Server**, **MySQL** y **PostgreSQL**, y cuándo usar un conector "
    "**basado en consultas**.",
    "Crear conexiones y catálogos foráneos y entender el **pushdown**.",
    "Dar los **permisos** justos sobre conexiones y catálogos foráneos.",
], [
    "Preparación del entorno",
    "Copiar o consultar en el origen",
    "Lakeflow Connect: conectores de bases de datos",
    "Requisitos de CDC por base de datos",
    "Simulación: gateway, staging y pipeline de ingesta",
    "Conectores basados en consultas",
    "Lakehouse Federation",
    "Pushdown: que trabaje el origen",
    "Permisos y credenciales",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b12", PREP_B12, """
No hace falta un SQL Server real: la preparación crea una base **SQLite** en el disco del driver que hace de base
operativa, con `clientes`, `pedidos` (2 000 filas) y una tabla de cambios `cdc_clientes` que se llena con
*triggers*, igual que las *change tables* de SQL Server o el *binlog* de MySQL.

Las funciones imitan las piezas de Databricks: `gateway()` (ingestion gateway), `pipeline_ingesta()` (ingestion
pipeline), `ingesta_por_cursor()` (conector basado en consultas) y `consulta_origen(sql)` (consulta federada con
pushdown). `cambios_en_origen(1|2)` simula la actividad de la aplicación. Todo funciona igual en Databricks y en local.
""")

# 2
nb.md(f"""
## 2. Copiar o consultar en el origen

Hay dos maneras de usar datos de una base relacional desde Databricks{sup(1)}:

| | Lakeflow Connect (ingesta) | Lakehouse Federation (consulta) |
|---|---|---|
| Qué hace | **Copia** los datos a streaming tables de Delta | **Consulta** la base de origen en el momento |
| Frescura | La de la última sincronización (CDC: minutos) | La del origen (en vivo) |
| Carga en el origen | Baja: lee el log de cambios | Cada consulta llega al origen |
| Historia (SCD 2) | Sí | No: solo el estado actual |
| Rendimiento | El de Delta (estadísticas, clustering, caché) | Depende del origen y del pushdown |
| Escritura | — | Solo lectura (salvo la federación del Hive metastore) |
| Ideal para | Datos muy consultados, historia, pipelines | Exploración, consultas puntuales, pruebas de concepto |

> 🎯 Un patrón intermedio que Databricks recomienda: una **vista materializada** sobre una tabla foránea, refrescada
> por un job. Copia sin construir un pipeline de CDC.
""" + refs([(1, "What is Lakehouse Federation?", DBX + "query-federation/")]))
casos(nb, N, "copiar_o_federar")

# 3
nb.md(f"""
## 3. Lakeflow Connect: conectores de bases de datos

Los conectores gestionados de bases de datos (SQL Server, MySQL, PostgreSQL y Oracle) tienen cuatro piezas{sup(2)}:

1. **Conexión** de Unity Catalog: host, puerto y credenciales del origen.
2. **Ingestion gateway**: un pipeline que corre **siempre**, en **cómputo clásico**, dentro de tu red (VPC/VNet).
   Hace la foto inicial y lee el **log de cambios** antes de que la base lo trunque.
3. **Staging**: un **volumen** de Unity Catalog donde el gateway deja lo extraído (se purga a los 30 días).
4. **Ingestion pipeline**: un pipeline **serverless** que aplica lo de staging a **streaming tables** destino, en
   **SCD tipo 1 o 2**.

```text
Base de origen ──log de cambios──▶ Gateway (clásico, continuo) ──▶ Volumen de staging ──▶ Pipeline de ingesta (serverless) ──▶ Streaming tables
```

* El gateway factura **todo el tiempo**, aunque el pipeline de ingesta esté parado.
* Un gateway puede alimentar varios pipelines de ingesta; la frecuencia del pipeline de ingesta (programada o
  continua) decide la frescura.
* Se crean desde la interfaz de ingesta, la API, la CLI o un bundle (Bloque 21).
""" + refs([(2, "Database connectors: CDC overview", DBX + "ingestion/lakeflow-connect/cdc-overview")]))

# 4
nb.md(f"""
## 4. Requisitos de CDC por base de datos

| Base | Mecanismo | Qué hay que activar en el origen |
|---|---|---|
| **SQL Server** | *Change tracking* o *CDC* | `ALTER DATABASE ... SET CHANGE_TRACKING = ON` y por tabla (tablas con clave primaria), o CDC (`sys.sp_cdc_enable_db` / `_table`) para tablas sin clave; un usuario con permisos sobre esas vistas; retención suficiente |
| **MySQL** | *Binlog* | `binlog_format = ROW`, `binlog_row_image = FULL`, retención del binlog suficiente, usuario con `REPLICATION SLAVE` y `REPLICATION CLIENT` |
| **PostgreSQL** | Replicación lógica | `wal_level = logical`, una **publicación** y un **slot de replicación**, `REPLICA IDENTITY` adecuada (FULL para tablas sin clave), usuario con permiso de replicación |
| **Oracle** | LogMiner | *Supplemental logging* y archivado de los redo logs |

Ideas que se preguntan en el examen{sup(3)}:

* Si el log de cambios se **trunca** antes de que el gateway lo lea (retención corta, gateway parado), hay que hacer
  una **foto completa** de nuevo (*full refresh* de la tabla).
* La clave primaria permite aplicar los cambios por clave; sin ella, se necesita CDC completo o `REPLICA IDENTITY FULL`.
* La base de origen solo necesita **conectividad de red** desde el gateway (VPN, peering, Private Link, IP pública).
""" + refs([(3, "Managed connectors in Lakeflow Connect", DBX + "ingestion/lakeflow-connect/")]))
casos(nb, N, "conector")

# 5
nb.md("""
## 5. Simulación: gateway, staging y pipeline de ingesta

La base de origen ya tiene 8 clientes y su tabla de cambios (8 `INSERT`). Primera sincronización: el gateway lleva
los cambios a staging y el pipeline de ingesta los aplica.
""")
nb.code('''
gateway()
pipeline_ingesta()
spark.table(T["clientes"]).orderBy("id_cliente").show()
print("Además arrancamos el conector por cursor de pedidos (lo vemos en la sección 6):", ingesta_por_cursor(), "pedidos")
''')
nb.md("La aplicación sigue trabajando: cambia ciudades, borra un cliente y crea otro.")
nb.code('''
cambios_en_origen(1)
gateway()
spark.table(T["staging_cdc"]).filter("lsn > 8").orderBy("lsn").show()
''')
nb.md("""
Staging guarda **cada** cambio, en orden de LSN (*log sequence number*), también los dos cambios seguidos del
cliente 3. El pipeline de ingesta se queda con el último por clave y aplica los borrados:
""")
nb.code('''
pipeline_ingesta()
spark.table(T["clientes"]).orderBy("id_cliente").show()
''')
nb.md("""
* El gateway y el pipeline de ingesta son **independientes**: si el pipeline se para, el gateway sigue acumulando en
  staging y no se pierde nada (mientras staging no se purgue).
* El pipeline real escribe en streaming tables con **AUTO CDC** (Bloque 10): por eso puede ofrecer SCD 2.
""")
nb.code('''
cambios_en_origen(2)
print("Cambios extraídos:", gateway())
print("¿Y si el pipeline de ingesta no corre todavía? Staging tiene", spark.table(T["staging_cdc"]).count(), "cambios")
pipeline_ingesta()
spark.table(T["clientes"]).orderBy("id_cliente").show()
''')

# 6
nb.md(f"""
## 6. Conectores basados en consultas

Cuando no se puede activar CDC, los conectores **basados en consultas** leen la tabla directamente con una
**columna cursor** (un entero o una marca de tiempo que crece con cada cambio)
y guardan la **marca de agua** de la última ejecución{sup(4)}:

* No hay gateway ni staging: usan una conexión de Lakehouse Federation y corren **programados**.
* Modos: `SCD_TYPE_1`, `SCD_TYPE_2` o `APPEND_ONLY`.
* Con un cursor de tiempo, cada ejecución vuelve a leer una pequeña ventana bajo la marca para atrapar filas que se
  confirmaron tarde (el `MERGE` por clave evita duplicados).
* **No ven los estados intermedios** entre dos ejecuciones ni los **borrados físicos** (los lógicos sí, con una
  condición de borrado).
""" + refs([(4, "Query-based connectors", DBX + "ingestion/lakeflow-connect/query-based-overview")]))
nb.code('''
print("Carga incremental:", ingesta_por_cursor(), "pedidos con cursor mayor que la marca anterior")
spark.table(T["pedidos_qb"]).filter("id_pedido IN (1, 3, 2001)").orderBy("id_pedido").show()
''')
nb.md("""
La carga trajo los pedidos 1, 3 y 2001 con su **último** valor. El pedido 3 pasó por `monto = 1` antes de quedar en
`monto = 3`: ese estado intermedio nunca llegó al destino. ¿Y los borrados?
""")
nb.code('''
origen = leer_tabla_origen("pedidos")
destino = spark.table(T["pedidos_qb"])
print("Filas en origen:", origen.count(), "| en destino:", destino.count())
print("Pedidos borrados en el origen que siguen en el destino (filas fantasma):")
destino.join(origen, "id_pedido", "left_anti").select("id_pedido", "monto").show()
''')
nb.md("""
Los pedidos 2 y 5 se borraron físicamente en el origen y siguen en el destino: una consulta por cursor no puede ver
una fila que ya no existe. Las salidas: borrados lógicos (una columna `dado_de_baja` y una condición de borrado), la
detección de borrados físicos del conector (en Beta) o un conector CDC.
""")

# 7
nb.md(f"""
## 7. Lakehouse Federation

La federación de consultas registra una base externa como un **catálogo foráneo** de Unity Catalog. Las consultas
se envían al origen por JDBC y Unity Catalog gobierna el acceso{sup(5)}.

```sql
-- 1. Conexión (las credenciales, en un secret scope)
CREATE CONNECTION pg_finanzas TYPE postgresql
OPTIONS (host 'pg.empresa.com', port '5432',
         user secret('finanzas', 'usuario'), password secret('finanzas', 'clave'));

-- 2. Catálogo foráneo (MySQL no lleva database: su espacio de nombres tiene dos niveles)
CREATE FOREIGN CATALOG finanzas_pg USING CONNECTION pg_finanzas OPTIONS (database 'contabilidad');

-- 3. Consultar como cualquier tabla de Unity Catalog
SELECT * FROM finanzas_pg.public.facturas WHERE fecha >= '2026-01-01';

-- 4. Materializar si se consulta mucho
CREATE MATERIALIZED VIEW oro.facturas_2026 AS SELECT * FROM finanzas_pg.public.facturas WHERE fecha >= '2026-01-01';
```

* Orígenes: MySQL, PostgreSQL, SQL Server, Azure Synapse, Oracle, Teradata, Redshift, Snowflake, BigQuery,
  Salesforce Data 360 y otros workspaces de Databricks.
* **Federación de catálogos** (Hive metastore, AWS Glue, Snowflake Horizon…): Unity Catalog lee **directamente el
  almacenamiento** de las tablas en lugar de pasar por el motor externo. Útil para migrar a Unity Catalog poco a poco.
* Cómputo: Databricks Runtime 13.3 LTS o superior (modo estándar o dedicado) o un SQL warehouse Pro o serverless.
* Sin caché de resultados; los nombres de tablas y esquemas se pasan a minúsculas; el esquema se refresca solo al
  consultar (o con `REFRESH FOREIGN CATALOG | SCHEMA | TABLE`).
""" + refs([(5, "What is query federation?", DBX + "query-federation/database-federation")]))
nb.code('''
# Solo en Databricks: conexiones y catálogos foráneos visibles para tu usuario
if EN_DATABRICKS:
    try:
        spark.sql("SHOW CONNECTIONS").show(truncate=False)
        spark.sql("SELECT catalog_name, catalog_type FROM system.information_schema.catalogs "
                  "WHERE catalog_type = 'FOREIGN_CATALOG'").show()
    except Exception as e:
        print("Sin permisos para listar conexiones:", type(e).__name__)
else:
    print("En local no hay Unity Catalog: seguimos con la base SQLite.")
''')

# 8
nb.md("""
## 8. Pushdown: que trabaje el origen

Con *pushdown*, los filtros, proyecciones, agregaciones y algunos joins se traducen a SQL del origen y solo viaja el
resultado. Se comprueba con `EXPLAIN FORMATTED` o en el Query Profile, que muestran la **consulta remota**.

Comparamos las dos formas de calcular las ventas por ciudad:
""")
nb.code('''
print("Sin pushdown (traer las tablas y agregar en Spark):")
sin = (leer_tabla_origen("pedidos").join(leer_tabla_origen("clientes"), "id_cliente")
       .groupBy("ciudad").agg(F.count("*").alias("pedidos"), F.round(F.sum("monto"), 1).alias("ventas")))
sin.orderBy("ciudad").show()

print("Con pushdown (la agregación se ejecuta en el origen):")
con = consulta_origen("""
    SELECT c.ciudad, count(*) AS pedidos, round(sum(p.monto), 1) AS ventas
    FROM pedidos p JOIN clientes c USING (id_cliente) GROUP BY c.ciudad
""")
con.orderBy("ciudad").show()
''')
nb.md("""
El resultado es el mismo, pero sin pushdown viajan unas 2 000 filas y con pushdown solo 5. Con tablas de millones de
filas, eso decide si la consulta tarda segundos u horas, y cuánto sufre la base operativa.

* Las funciones que el origen no entiende (una UDF de Python, algunas funciones de Spark) **cortan** el pushdown: el
  filtro se aplica en Spark después de traer los datos.
* `remote_query('conexion', query => '...')` envía una consulta **literal** al origen cuando necesitas su dialecto.
""")

# 9
nb.md("""
## 9. Permisos y credenciales

| Para… | Hace falta |
|---|---|
| Crear una conexión | `CREATE CONNECTION` sobre el metastore |
| Crear un catálogo foráneo | `CREATE CATALOG` sobre el metastore **y** ser dueño de la conexión o tener `CREATE FOREIGN CATALOG` sobre ella |
| Usar la conexión en un pipeline de ingesta o en `remote_query` | `USE CONNECTION` sobre la conexión |
| Consultar un catálogo foráneo | `USE CATALOG`, `USE SCHEMA` y `SELECT` (como cualquier catálogo) |
| Crear pipelines de Lakeflow Connect | Permisos sobre el catálogo y el esquema destino y sobre el volumen de staging |

* Las credenciales viven en la **conexión** (cifradas) o en **secretos**: los usuarios del catálogo foráneo nunca las
  ven.
* Todos los usuarios del catálogo foráneo consultan con **la misma credencial** de la conexión: el control fino se hace
  con los permisos de Unity Catalog (filtros de filas y máscaras, Bloque 22), no en la base de origen.
""")
casos(nb, N, "permisos")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Federation para explorar y consultas puntuales; ingesta (o una MV) para lo que se consulta mucho.
* Conector CDC para tablas grandes, con borrados y con historia; por cursor cuando no se puede activar CDC.
* Retención del log de cambios mayor que cualquier parada prevista del gateway.
* Credenciales en secretos; permisos mínimos sobre la conexión.

**❌ Malas prácticas**

* Tableros pesados que consultan en vivo la base de producción.
* Conector por cursor en tablas con borrados físicos que deben reflejarse.
* Parar el gateway para ahorrar sin revisar la retención del log.
* Funciones que cortan el pushdown en consultas federadas grandes.

**🎯 Tips para el examen**

* Gateway = cómputo **clásico**, continuo, lee el log; pipeline de ingesta = **serverless**; staging = **volumen**.
* SQL Server: change tracking o CDC · MySQL: binlog ROW/FULL · PostgreSQL: `wal_level = logical`, publicación y slot.
* `CREATE CONNECTION ... TYPE ... OPTIONS (...)` → `CREATE FOREIGN CATALOG ... USING CONNECTION ...`.
* Federation es de **solo lectura**; el pushdown se ve en `EXPLAIN FORMATTED` / Query Profile.
* Por cursor: sin gateway, programado, sin borrados físicos ni estados intermedios.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Cambios por operación", """
Cuenta los cambios de staging por tipo de operación.
""", """
Staging tiene **todos** los cambios extraídos, no el estado final.
""", '''
spark.table(T["staging_cdc"]).groupBy("operacion").count().orderBy("operacion").show()
''')
resuelto(nb, "🟡", 2, "¿Destino igual al origen?", """
Comprueba que la tabla `clientes` del destino coincide con la del origen (id, nombre, ciudad).
""", """
Con CDC, después de aplicar todos los cambios el destino refleja el origen, incluidos los borrados.
""", '''
origen = leer_tabla_origen("clientes")
destino = spark.table(T["clientes"]).select("id_cliente", "nombre", "ciudad")
print("¿Iguales?", origen.exceptAll(destino).count() == 0 and destino.exceptAll(origen).count() == 0)
''')
resuelto(nb, "🔴", 3, "Historia desde staging", """
Con staging, reconstruye la historia de ciudades del cliente 3 (como haría un SCD 2) en orden de LSN.
""", """
Staging conserva cada cambio con su LSN: es lo que permite al pipeline real ofrecer SCD 2. `lead` da el fin de cada
versión.
""", '''
w = Window.partitionBy("id_cliente").orderBy("lsn")
(spark.table(T["staging_cdc"]).filter("id_cliente = 3")
 .withColumn("hasta_lsn", F.lead("lsn").over(w)).select("lsn", "hasta_lsn", "operacion", "ciudad").show())
''')
resuelto(nb, "🟣", 4, "¿Cuántas filas ahorra el pushdown?", """
Calcula el total de ventas del cliente 7 de dos formas, trayendo toda la tabla y con la consulta en el origen, y
compara las filas transferidas.
""", """
`consulta_origen` deja en `_ESTADO["transferidas"]` las filas de la última transferencia. Un filtro selectivo es
donde el pushdown más ahorra.
""", '''
total_sin = leer_tabla_origen("pedidos").filter("id_cliente = 7").agg(F.sum("monto")).first()[0]
filas_sin = _ESTADO["transferidas"]
total_con = consulta_origen("SELECT sum(monto) AS total FROM pedidos WHERE id_cliente = 7").first()[0]
filas_con = _ESTADO["transferidas"]
print(f"Total {total_sin} = {total_con} | filas: {filas_sin} frente a {filas_con}")
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Lakeflow Connect **copia** (CDC o por cursor); Lakehouse Federation **consulta** en el origen.",
    "Conector CDC: conexión → gateway (clásico, continuo) → staging (volumen) → pipeline de ingesta (serverless).",
    "Cada base tiene su mecanismo de CDC: change tracking/CDC, binlog, replicación lógica, LogMiner.",
    "Por cursor: sin gateway, pero sin borrados físicos ni estados intermedios.",
    "Federation: `CREATE CONNECTION` + `CREATE FOREIGN CATALOG`, solo lectura, pushdown y permisos de Unity Catalog.",
])
nb.guardar(notebook_teoria(N))
