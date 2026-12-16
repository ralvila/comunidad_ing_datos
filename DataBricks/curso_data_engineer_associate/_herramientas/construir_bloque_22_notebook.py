"""Construye el notebook de teoría del Bloque 22 · Objetos de Unity Catalog."""
from pathlib import Path

from codigo_bloques import PREP_B22
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_22_unity_catalog" / "B22_teoria_unity_catalog.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 22 · Unity Catalog: objetos, tablas gestionadas y externas, volúmenes

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Principiante-intermedio
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Conocer la **jerarquía** de Unity Catalog: metastore, catálogo, esquema y objetos.
2. Diferenciar **tablas gestionadas** y **externas**: almacenamiento, `DROP`, casos de uso.
3. **Convertir** una tabla externa en gestionada (`SET MANAGED`) y conocer la vuelta atrás.
4. Usar **volúmenes** para archivos que no son tablas.
5. Crear y documentar vistas, funciones, comentarios y etiquetas, y consultar el `information_schema`.

## 🧭 Relación con el examen

* Sección **7 · Data Governance and Security (15 %)**: tablas gestionadas y externas y su conversión (7.1). Los
  permisos están en el Bloque 23 y la seguridad fina en el 24.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. La jerarquía de Unity Catalog
3. Catálogos y esquemas
4. Tablas gestionadas
5. Tablas externas
6. Convertir tablas externas en gestionadas
7. Volúmenes
8. Vistas, funciones y documentación
9. Descubrir objetos: `SHOW`, `DESCRIBE` e `information_schema`
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación crea un **esquema propio del bloque** (`ESQ_COMPLETO`, borrado y creado de cero), la función `n(obj)`
para nombrar objetos dentro de él, `info(tabla, fila)` y `tipo(tabla)` para leer `DESCRIBE TABLE EXTENDED`,
`existe(tabla)` y la vista temporal `clientes_origen`.

> ℹ️ **Databricks Free Edition** no permite crear ubicaciones externas, así que las tablas externas solo se crean
> en la ejecución local (con una carpeta del equipo). En Databricks esas celdas explican lo que harían.
""")
nb.code('PREFIJO = "b22"')
nb.code(PREP_B22)

# 2
nb.md(f"""
## 2. La jerarquía de Unity Catalog

**Unity Catalog** es la capa de gobierno de Databricks: un único lugar para definir datos, permisos, auditoría y
linaje para todos los workspaces de una región{sup(1)}.

```
Metastore (uno por región; lo administra la cuenta)
└── Catálogo            ← p. ej. ventas, workspace (Free Edition), system
    └── Esquema         ← p. ej. bronce, plata, oro
        ├── Tablas (gestionadas, externas, streaming tables, vistas materializadas)
        ├── Vistas
        ├── Volúmenes (gestionados y externos)
        ├── Funciones
        └── Modelos (de MLflow)
```

Se nombran con **tres niveles**: `catalogo.esquema.objeto`. Además, a nivel de metastore existen objetos para
acceder al almacenamiento y compartir: **credenciales de almacenamiento**, **ubicaciones externas**, conexiones
(Lakehouse Federation), *shares* y destinatarios (Delta Sharing, Bloque 24).

| Concepto | Para qué |
|---|---|
| **Storage credential** | Identidad de la nube (rol IAM, *managed identity*) para leer o escribir en un bucket |
| **External location** | Ruta del bucket + credencial; necesaria para tablas y volúmenes externos |
| **Managed storage location** | Dónde guarda UC los datos gestionados; se puede fijar en metastore, catálogo o esquema |
| Catálogo `hive_metastore` | El metastore antiguo de cada workspace (heredado), sin el gobierno de UC |
""" + refs([(1, "What is Unity Catalog?", DBX + "data-governance/unity-catalog/")]))
nb.code('''
print("Catálogo actual:", spark.sql("SELECT current_catalog()").first()[0])
spark.sql("SHOW CATALOGS").show(truncate=False)
''')

# 3
nb.md(f"""
## 3. Catálogos y esquemas

```sql
CREATE CATALOG IF NOT EXISTS ventas COMMENT 'Datos comerciales';
CREATE CATALOG ventas MANAGED LOCATION 's3://empresa-ventas/';   -- almacenamiento propio del catálogo
CREATE SCHEMA IF NOT EXISTS ventas.plata COMMENT 'Datos limpios';
USE CATALOG ventas;
USE SCHEMA plata;           -- a partir de aquí, "pedidos" = ventas.plata.pedidos
DROP SCHEMA ventas.plata CASCADE;   -- CASCADE borra también su contenido
```

Patrones habituales{sup(2)}: un catálogo por **entorno** (`dev`, `prod`), por **unidad de negocio** o por **capa**;
y esquemas por capa (`bronce`, `plata`, `oro`) o por dominio. Crear catálogos suele estar reservado a los
administradores; crear esquemas, a los dueños del catálogo o a quien tenga `CREATE SCHEMA` (Bloque 23).
""" + refs([(2, "Unity Catalog best practices", DBX + "data-governance/unity-catalog/best-practices")]))
nb.code('''
spark.sql(f"DESCRIBE SCHEMA EXTENDED {ESQ_COMPLETO}").show(truncate=False)
''')

# 4
nb.md(f"""
## 4. Tablas gestionadas

En una **tabla gestionada** (*managed*), Unity Catalog decide dónde se guardan los archivos y gestiona su ciclo de
vida{sup(3)}:

* `CREATE TABLE` **sin** `LOCATION` crea una tabla gestionada (es lo recomendado y lo que usa este curso).
* `DROP TABLE` borra la tabla **y sus datos** (en UC, los archivos se eliminan tras 7 días; durante ese tiempo
  `UNDROP TABLE` la recupera).
* Se benefician de la **optimización predictiva**, *liquid clustering* automático, mejores cachés y metadatos.
* Formato Delta (o Iceberg gestionado).
""" + refs([(3, "Unity Catalog managed tables", DBX + "tables/managed")]))
nb.code('''
CLIENTES = n("clientes")
spark.sql(f"CREATE TABLE {CLIENTES} AS SELECT * FROM clientes_origen")
print("Tipo:", tipo(CLIENTES), "| filas:", spark.table(CLIENTES).count())
print("Ubicación:", info(CLIENTES, "Location"))
''')
nb.md("Al borrar una tabla gestionada, su contenido desaparece con ella:")
nb.code('''
spark.sql(f"DROP TABLE {CLIENTES}")
print("¿Existe?", existe(CLIENTES))
if EN_DATABRICKS:
    spark.sql(f"UNDROP TABLE {CLIENTES}")      # en Unity Catalog: hasta 7 días después
    print("Tras UNDROP:", spark.table(CLIENTES).count(), "filas")
else:
    spark.sql(f"CREATE TABLE {CLIENTES} AS SELECT * FROM clientes_origen")
    print("En local no hay UNDROP: la volvemos a crear.")
''')

# 5
nb.md(f"""
## 5. Tablas externas

Una **tabla externa** apunta a una ruta que tú eliges (dentro de una *external location*){sup(4)}:

```sql
CREATE TABLE ventas.bronce.eventos_externos (id BIGINT, evento STRING)
LOCATION 's3://empresa-lake/eventos/';
```

| | Gestionada | Externa |
|---|---|---|
| Ubicación | La decide UC | `LOCATION '<ruta>'` |
| `DROP TABLE` | Borra metadatos **y datos** | Borra solo los metadatos; **los archivos quedan** |
| Formatos | Delta (o Iceberg) | Delta, Parquet, CSV, JSON, Avro, ORC, texto |
| Optimización predictiva | Sí | No |
| Cuándo | Por defecto | Datos que ya existen en el lago, otros motores que escriben directamente, requisitos de ubicación |

Lo comprobamos (solo en local, con una carpeta como "bucket"):
""" + refs([(4, "Work with external tables", DBX + "tables/external")]))
nb.code('''
EXTERNA = n("eventos_externos")
if EXTERNAS_DISPONIBLES:
    ruta = f"{RUTA_EXTERNA}/eventos"
    spark.sql(f"CREATE TABLE {EXTERNA} (id BIGINT, evento STRING) USING DELTA LOCATION '{ruta}'")
    spark.sql(f"INSERT INTO {EXTERNA} VALUES (1, 'alta'), (2, 'baja')")
    print("Tipo:", tipo(EXTERNA), "| ubicación:", info(EXTERNA, "Location"))
    spark.sql(f"DROP TABLE {EXTERNA}")
    print("Tras DROP, ¿existe la tabla?", existe(EXTERNA), "| ¿siguen los archivos?", os.path.exists(ruta))
    spark.sql(f"CREATE TABLE {EXTERNA} USING DELTA LOCATION '{ruta}'")   # se vuelve a registrar
    print("Registrada otra vez:", spark.table(EXTERNA).count(), "filas")
else:
    print("Free Edition no admite ubicaciones externas. Con una external location, el mismo código crearía la "
          "tabla con LOCATION 's3://...' y, tras DROP TABLE, los archivos seguirían en el bucket.")
''')

# 6
nb.md(f"""
## 6. Convertir tablas externas en gestionadas

Desde 2025, Databricks permite convertir **en el sitio** una tabla externa Delta en gestionada{sup(5)}:

```sql
ALTER TABLE ventas.bronce.eventos_externos SET MANAGED;
```

* Copia los datos y el log a la ubicación gestionada **sin cortar las lecturas**; las escrituras se bloquean uno o
  pocos minutos al final.
* Conserva el **nombre**, los **permisos**, las **vistas** que dependen de ella y el **historial**.
* Requiere ser dueño (o `MANAGE`), serverless o Databricks Runtime 17.3 LTS o superior; los *streams* que leen o
  escriben la tabla deben reiniciarse.
* Se puede **deshacer** con `ALTER TABLE ... UNSET MANAGED` durante **14 días** (los datos externos originales se
  conservan ese tiempo).

Antes de esta función, la vía era crear una tabla gestionada nueva con **CTAS** o **`DEEP CLONE`** y redirigir a
los usuarios. Para el camino inverso (gestionada → externa) no hay un comando directo: se crea una tabla nueva con
`LOCATION` a partir de la gestionada.
""" + refs([(5, "Convert an external table to a managed Unity Catalog table", DBX + "tables/convert-external-managed")]))
nb.code('''
GESTIONADA = n("eventos_gestionados")
if EXTERNAS_DISPONIBLES:
    # Delta de código abierto no tiene SET MANAGED: usamos la vía clásica, CTAS a una tabla gestionada
    spark.sql(f"CREATE TABLE {GESTIONADA} AS SELECT * FROM {EXTERNA}")
    print(tipo(EXTERNA), "→", tipo(GESTIONADA), "| filas:", spark.table(GESTIONADA).count())
else:
    print(f"Con una tabla externa haríamos: ALTER TABLE {EXTERNA} SET MANAGED")
''')

# 7
nb.md(f"""
## 7. Volúmenes

Un **volumen** es un objeto de UC para **archivos que no son tablas**: CSV y JSON que llegan, imágenes, modelos,
librerías...{sup(6)}. También hay volúmenes **gestionados** y **externos** (con `LOCATION`).

```sql
CREATE VOLUME ventas.bronce.llegadas;                                   -- gestionado
CREATE EXTERNAL VOLUME ventas.bronce.sftp LOCATION 's3://empresa-sftp/'; -- externo
```

Se accede con rutas `/Volumes/<catalogo>/<esquema>/<volumen>/<ruta>` desde SQL (`read_files`), PySpark,
`dbutils.fs`, Python (`open`, `os`) y la CLI. Los permisos son `READ VOLUME` y `WRITE VOLUME` (Bloque 23). Este
curso guarda sus datos en el volumen `datos` (ver `RUTA_DATOS`).
""" + refs([(6, "What are Unity Catalog volumes?", DBX + "volumes/")]))
nb.code('''
if EN_DATABRICKS:
    VOL = n("archivos")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {VOL} COMMENT 'Volumen de práctica'")
    ruta_vol = f"/Volumes/{CATALOGO}/{ESQ}/archivos"
    with open(f"{ruta_vol}/nota.txt", "w") as f:
        f.write("Hola desde un volumen\\n")
    print(os.listdir(ruta_vol))
    spark.sql(f"DESCRIBE VOLUME {VOL}").show(truncate=False)
else:
    print("En local, un volumen es una carpeta. Los datos del curso están en:", RUTA_DATOS)
    print(sorted(os.listdir(RUTA_LANDING)))
''')

# 8
nb.md(f"""
## 8. Vistas, funciones y documentación

* **Vista**: consulta guardada; no guarda datos. Las **vistas materializadas** sí (Bloque 14).
* **Vista temporal** (`CREATE TEMP VIEW`): solo en la sesión; no es un objeto de UC.
* **Función** (UDF de SQL o Python) registrada en un esquema: se reutiliza y se gobierna con permisos (`EXECUTE`).
  Se usan también para máscaras y filtros de filas (Bloque 24).
* **Documentación**: `COMMENT` en catálogos, esquemas, tablas y columnas; **etiquetas** (*tags*) con `SET TAGS`;
  ambas aparecen en Catalog Explorer y en la búsqueda{sup(7)}.
""" + refs([(7, "Apply tags to Unity Catalog securable objects", DBX + "database-objects/tags")]))
nb.code('''
NORMALIZAR = n("normalizar_ciudad")
spark.sql(f"""CREATE OR REPLACE FUNCTION {NORMALIZAR}(c STRING) RETURNS STRING
              COMMENT 'Quita espacios y pone mayúscula inicial'
              RETURN initcap(trim(c))""")
VISTA = n("clientes_por_ciudad")
spark.sql(f"""CREATE OR REPLACE VIEW {VISTA} COMMENT 'Clientes por ciudad normalizada' AS
              SELECT {NORMALIZAR}(ciudad) AS ciudad, COUNT(*) AS clientes FROM {CLIENTES} GROUP BY 1""")
spark.table(VISTA).orderBy("ciudad").show()
spark.sql(f"COMMENT ON TABLE {CLIENTES} IS 'Clientes de práctica del bloque 22'")
print("Tipo de la vista:", tipo(VISTA), "| comentario de la tabla:", info(CLIENTES, "Comment"))
if EN_DATABRICKS:
    spark.sql(f"ALTER TABLE {CLIENTES} SET TAGS ('dominio' = 'clientes', 'sensible' = 'si')")
''')

# 9
nb.md(f"""
## 9. Descubrir objetos: `SHOW`, `DESCRIBE` e `information_schema`

| Comando | Devuelve |
|---|---|
| `SHOW CATALOGS` / `SHOW SCHEMAS IN c` / `SHOW TABLES IN c.s` / `SHOW VIEWS` / `SHOW VOLUMES` / `SHOW FUNCTIONS` | Listas de objetos |
| `DESCRIBE TABLE EXTENDED t` | Columnas, tipo (MANAGED, EXTERNAL, VIEW...), ubicación, dueño, comentario, propiedades |
| `DESCRIBE DETAIL t` | Formato, archivos, tamaño, claves de clustering |
| `DESCRIBE HISTORY t` | Versiones (Bloque 4) |
| `<catalogo>.information_schema.*` | Vistas SQL estándar: `tables`, `columns`, `views`, `volumes`, `routines`, privilegios... |
| `system.information_schema.*` | Lo mismo para todos los catálogos del metastore |

El `information_schema` solo muestra lo que **tienes permiso de ver**{sup(8)}.
""" + refs([(8, "Information schema", DBX + "sql/language-manual/sql-ref-information-schema")]))
nb.code('''
spark.sql(f"SHOW TABLES IN {ESQ_COMPLETO}").show()
if EN_DATABRICKS:
    spark.sql(f"""SELECT table_name, table_type, comment FROM {CATALOGO}.information_schema.tables
                  WHERE table_schema = '{ESQ}' ORDER BY table_name""").show(truncate=False)
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Tablas y volúmenes **gestionados** por defecto; externos solo con una razón (datos compartidos con otros motores).
* Catálogos por entorno o dominio y esquemas por capa; nombres claros y comentarios.
* Funciones en UC para lógica reutilizable y gobernada.
* Archivos de entrada en volúmenes, no en DBFS ni rutas sueltas.

**❌ Malas prácticas**

* Crear tablas externas "por costumbre" (pierdes optimización predictiva y el ciclo de vida gestionado).
* `DROP SCHEMA ... CASCADE` sin revisar qué contiene.
* Seguir creando tablas nuevas en `hive_metastore`.
* Acceder a datos por ruta (`s3://...`) en lugar de por nombre de tabla.

**🎯 Tips para el examen**

* Jerarquía: metastore → catálogo → esquema → tabla/vista/volumen/función/modelo; nombres de 3 niveles.
* Gestionada: sin `LOCATION`; `DROP` borra datos (UNDROP 7 días). Externa: con `LOCATION`; `DROP` deja los archivos.
* Tablas y volúmenes externos necesitan **external location** + **storage credential**.
* `ALTER TABLE ... SET MANAGED` convierte externa → gestionada; `UNSET MANAGED` la revierte en 14 días.
* Volúmenes: archivos no tabulares, rutas `/Volumes/c/s/v/...`.
""")

# 11
nb.md(f"""
## 11. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · ¿Qué objetos hay?

Lista las tablas y vistas del esquema del bloque con su tipo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`SHOW TABLES` devuelve tablas y vistas; el tipo sale de `DESCRIBE TABLE EXTENDED`.
</details>""")
nb.code('''
for r in spark.sql(f"SHOW TABLES IN {ESQ_COMPLETO}").collect():
    if not r["isTemporary"]:
        print(r["tableName"], "→", tipo(n(r["tableName"])))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Una función para todos

Usa la función `normalizar_ciudad` para crear la tabla gestionada `clientes_limpios` con la ciudad normalizada.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Las funciones de UC se llaman con su nombre completo (o corto si estás en su esquema) igual que las nativas.
</details>""")
nb.code('''
LIMPIOS = n("clientes_limpios")
spark.sql(f"CREATE OR REPLACE TABLE {LIMPIOS} AS SELECT id, nombre, {NORMALIZAR}(ciudad) AS ciudad FROM {CLIENTES}")
spark.table(LIMPIOS).orderBy("id").show()
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · ¿Gestionada o externa?

Un equipo de ciencia de datos escribe archivos Parquet con Spark fuera de Databricks en `s3://lab/experimentos/` y
quiere consultarlos desde Databricks. Otro equipo crea las tablas de oro de los tableros. ¿Qué tipo de tabla usa
cada uno?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* Ciencia de datos: **externa** (sobre una external location), porque otro motor escribe esos archivos.
* Tableros: **gestionada**, la opción por defecto, con optimización predictiva.
</details>""")
nb.code('''
print({"experimentos (otro motor escribe)": "externa", "oro para tableros": "gestionada"})
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Inventario del esquema

Construye un DataFrame con nombre, tipo y comentario de cada objeto del esquema del bloque (tablas, vistas y
funciones).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`SHOW TABLES` + `DESCRIBE TABLE EXTENDED` para tablas y vistas, y `SHOW USER FUNCTIONS` para funciones. En
Databricks, `information_schema.tables` y `information_schema.routines` dan lo mismo con una consulta SQL.
</details>""")
nb.code('''
filas = [(r["tableName"], tipo(n(r["tableName"])), info(n(r["tableName"]), "Comment"))
         for r in spark.sql(f"SHOW TABLES IN {ESQ_COMPLETO}").collect() if not r["isTemporary"]]
filas += [(f[0].split(".")[-1], "FUNCTION", None)
          for f in spark.sql(f"SHOW USER FUNCTIONS IN {ESQ_COMPLETO}").collect()
          if f[0].split(".")[-1] == "normalizar_ciudad"]
spark.createDataFrame(filas, "objeto STRING, tipo STRING, comentario STRING").orderBy("objeto").show(truncate=False)
''')

nb.md("Limpieza: borramos el esquema del bloque con todo su contenido.")
nb.code('''
spark.sql(f"DROP SCHEMA IF EXISTS {ESQ_COMPLETO} CASCADE")
shutil.rmtree(RUTA_EXTERNA, ignore_errors=True)
print("🧹 Esquema del bloque eliminado")
''')

nb.md("""
## 12. Resumen

* Unity Catalog: metastore → catálogo → esquema → objetos; nombres de tres niveles.
* Gestionadas (por defecto, `DROP` borra datos, UNDROP 7 días) frente a externas (`LOCATION`, `DROP` deja archivos).
* `SET MANAGED` para convertir; `UNSET MANAGED` para volver atrás en 14 días.
* Volúmenes para archivos; vistas, funciones, comentarios y etiquetas para organizar y documentar.
* `SHOW`, `DESCRIBE` e `information_schema` para descubrir.

**Siguiente:** `B22_guia_teorica.pdf` → `B22_ejercicios.ipynb` → `B22_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
