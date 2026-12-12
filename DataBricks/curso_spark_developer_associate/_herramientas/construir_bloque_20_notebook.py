"""Construye el notebook de teoría del Bloque 20 · Desarrollo en Databricks."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_databricks import CODIGO_B20, CODIGO_DELTA_LOCAL
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_desarrollo_databricks" / "B20_teoria_desarrollo_databricks.ipynb"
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
# Bloque 20 · Desarrollo en Databricks

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 8 y 11)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Moverte por el **workspace** de Databricks y usar los **notebooks** con soltura (comandos mágicos, `dbutils`).
2. Distinguir los tipos de **cómputo**: serverless, clústeres, *job compute* y SQL warehouses.
3. Instalar **bibliotecas** y parametrizar notebooks con **widgets**.
4. Versionar el código con **Git folders** y automatizarlo con **Jobs**.
5. Entender lo básico de **Unity Catalog**: catálogo, esquema, tabla, volumen y permisos.
6. Trabajar con **Delta Lake**: transacciones, `UPDATE`, `DELETE`, `MERGE`, historial y *time travel*.

> ℹ️ Este bloque está pensado para **Databricks Free Edition**. En local, las secciones de Delta Lake funcionan si
> instalas `delta-spark==4.0.0`; las de widgets, Jobs y Unity Catalog solo muestran qué harías en Databricks.

## 📚 Contenido

1. Preparación del entorno
2. El workspace
3. Notebooks: comandos mágicos y `dbutils`
4. Cómputo
5. Bibliotecas
6. Widgets y parámetros
7. Git folders
8. Jobs
9. Unity Catalog (introducción)
10. Delta Lake (introducción)
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md("""
> 🔺 **Solo si trabajas en local:** la primera celda arranca Spark con Delta Lake. Debe ir **antes** de la
> configuración del curso porque los paquetes de Spark se cargan al arrancar. En Databricks no hace nada.
""")
nb.code(CODIGO_DELTA_LOCAL)
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(CODIGO_B20)

nb.md(f"""
## 2. El workspace

El **workspace**{sup(1)} es tu espacio de trabajo en Databricks. En la barra lateral encontrarás:

| Sección | Para qué |
|---|---|
| **Workspace** | Carpetas con notebooks, archivos y Git folders (`/Workspace/Users/tu_correo/...`) |
| **Catalog** | Explorar catálogos, esquemas, tablas y volúmenes de Unity Catalog |
| **Compute** | Clústeres y SQL warehouses (en Free Edition, solo serverless) |
| **Jobs & Pipelines** | Programar y monitorear trabajos |
| **SQL Editor** | Escribir consultas SQL contra un SQL warehouse |

> 💡 El tutorial `00_inicio/` de este curso explica cómo crear tu cuenta de **Free Edition** e importar el repositorio
> como Git folder.
""" + refs([(1, "Navigate the workspace", DBX + "workspace/")]))

nb.md(f"""
## 3. Notebooks: comandos mágicos y `dbutils`

Un notebook de Databricks{sup(2)} tiene un **idioma por defecto** (Python en este curso), pero cada celda puede usar
otro con un **comando mágico** en la primera línea:

| Comando | Qué hace |
|---|---|
| `%python`, `%sql`, `%scala`, `%r` | Cambia el idioma de la celda |
| `%md` | Celda de texto en Markdown |
| `%sh` | Comandos de shell en el driver |
| `%pip install paquete` | Instala una biblioteca para este notebook |
| `%run ./otro_notebook` | Ejecuta otro notebook **en el mismo contexto** (comparte variables) |
| `%fs ls /Volumes/...` | Atajo de `dbutils.fs` |

**`dbutils`** es la caja de herramientas de Databricks: `dbutils.fs` (archivos), `dbutils.widgets` (parámetros),
`dbutils.notebook` (ejecutar notebooks y devolver valores), `dbutils.secrets` (credenciales). `display(df)` muestra
un DataFrame como tabla interactiva con gráficos.
""" + refs([(2, "Databricks notebooks", DBX + "notebooks/")]))
nb.code('''
if EN_DATABRICKS:
    for f in dbutils.fs.ls(RUTA_DATOS)[:6]:  # noqa: F821
        print("📁" if f.name.endswith("/") else "📄", f.name)
else:
    print("En local no hay dbutils; el equivalente es Path:")
    for p in sorted(Path(RUTA_DATOS).iterdir())[:6]:
        print("📁" if p.is_dir() else "📄", p.name)
''')
nb.md("""
Una celda `%sql` equivale a `spark.sql(...)` desde Python. Por ejemplo, estas dos formas son equivalentes:

```sql
%sql
SELECT canal, COUNT(*) AS ventas FROM parquet.`/Volumes/workspace/curso_spark/datos/parquet/ventas.parquet` GROUP BY canal
```
""")
nb.code('''
spark.sql(f"SELECT canal, COUNT(*) AS ventas FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet` "
          "GROUP BY canal ORDER BY canal").show()
''')

nb.md(f"""
## 4. Cómputo

| Tipo | Qué es | Cuándo |
|---|---|---|
| **Serverless** | Databricks gestiona las máquinas; arranca en segundos | Notebooks y Jobs sin administrar clústeres (Free Edition) |
| **All-purpose cluster** | Clúster que creas tú, compartido para trabajo interactivo | Exploración en equipo, configuración a medida |
| **Job compute** | Clúster que se crea para un Job y se apaga al terminar | Producción; más barato que all-purpose |
| **SQL warehouse** | Cómputo para SQL (Photon) | Dashboards, SQL Editor, herramientas de BI |

Conceptos de un clúster clásico{sup(3)}: **Databricks Runtime** (versión de Spark + bibliotecas), **modo de acceso**
(*standard*, compartido y con Unity Catalog; *dedicated*, para un usuario), **autoescalado** (mínimo y máximo de
workers), **auto-terminación** tras minutos de inactividad y **Photon** (motor vectorizado en C++).
""" + refs([(3, "Compute", DBX + "compute/")]))

nb.md(f"""
## 5. Bibliotecas

* **Con alcance de notebook**: `%pip install paquete==versión` al principio del notebook. Reinicia Python
  (`dbutils.library.restartPython()`) si hace falta. Es lo habitual en serverless.
* **Entorno de serverless**: el panel *Environment* del notebook permite fijar dependencias y la versión del entorno.
* **Bibliotecas de clúster**: se instalan en un clúster clásico y están disponibles para todos sus notebooks.
* **Archivos propios**: un `.whl` o `.py` en un Volume o en el Git folder; se importa con `%pip install` o con
  `import` si está en la misma carpeta.

> ⚠️ Fija siempre la versión (`pandas==2.2.3`) para que los Jobs sean reproducibles{sup(4)}.
""" + refs([(4, "Libraries", DBX + "libraries/")]))
nb.code('''
from importlib.metadata import version

for paquete in ["pyspark", "pandas", "pyarrow"]:
    try:
        print(f"{paquete:8} {version(paquete)}")
    except Exception:
        print(f"{paquete:8} (no instalado como paquete de Python)")
''')

nb.md(f"""
## 6. Widgets y parámetros

Los **widgets**{sup(5)} añaden controles en la parte superior del notebook y, sobre todo, son la forma de recibir
**parámetros** cuando el notebook se ejecuta desde un Job:

```python
dbutils.widgets.text("fecha_inicio", "2024-01-01", "Fecha inicial")
dbutils.widgets.dropdown("canal", "web", ["web", "app", "tienda"], "Canal")
canal = dbutils.widgets.get("canal")        # siempre devuelve un str
dbutils.widgets.removeAll()
```

Tipos: `text`, `dropdown`, `combobox`, `multiselect`. En un Job, los **parámetros de la tarea** con el mismo nombre
sustituyen el valor por defecto del widget.

> 💡 La función `obtener_parametro(nombre, defecto)` de la preparación lee el widget si existe y, si no, usa el valor
> por defecto. Así el mismo código funciona en Databricks, en un Job y en local.
""" + refs([(5, "Databricks widgets", DBX + "notebooks/widgets")]))
nb.code('''
if EN_DATABRICKS:
    dbutils.widgets.text("canal", "web", "Canal")  # noqa: F821
canal = obtener_parametro("canal", "web")
fecha_inicio = obtener_parametro("fecha_inicio", "2024-07-01")
print(f"Parámetros: canal={canal!r}, fecha_inicio={fecha_inicio!r}")
print("Ventas que cumplen:", ventas.filter((F.col("canal") == canal) & (F.col("fecha_hora") >= fecha_inicio)).count())
''')

nb.md(f"""
## 7. Git folders

Las **Git folders** (antes *Repos*){sup(6)} conectan una carpeta del workspace con un repositorio Git (GitHub,
GitLab, Azure DevOps, Bitbucket):

* **Clonar** un repositorio (así importaste este curso), **crear ramas**, **commit**, **push** y **pull** desde la
  interfaz.
* Los notebooks se guardan como archivos (`.ipynb` o `.py` con formato de origen) y se pueden revisar en *pull
  requests*.
* Base de **CI/CD**: pruebas automáticas y despliegue con **Declarative Automation Bundles** (antes *Databricks Asset
  Bundles*), que describen Jobs y pipelines en YAML.

> ⚠️ Nunca guardes contraseñas o *tokens* en un notebook versionado: usa **secretos** (`dbutils.secrets.get`).
""" + refs([(6, "Git folders", DBX + "repos/")]))

nb.md(f"""
## 8. Jobs

Un **Job**{sup(7)} (Lakeflow Jobs) ejecuta trabajo de forma programada o bajo demanda:

* Está formado por **tareas** (notebook, script Python, *wheel*, SQL, pipeline, dbt...) con **dependencias** entre
  ellas (un grafo).
* **Disparadores**: programación (*cron*), llegada de archivos, actualización de tablas, continuo o manual.
* **Parámetros** de Job y de tarea, que llegan a los widgets del notebook.
* **Reintentos**, avisos por correo, tiempo máximo y el cómputo de cada tarea (serverless o *job compute*).
* Dentro de un notebook: `dbutils.notebook.run("ruta", timeout, {{"param": "valor"}})` ejecuta otro notebook en un
  contexto **separado** (a diferencia de `%run`) y `dbutils.notebook.exit("valor")` devuelve un resultado.

```yaml
# Fragmento de un bundle (databricks.yml) que define un Job
resources:
  jobs:
    ventas_diarias:
      name: ventas_diarias
      schedule: {{quartz_cron_expression: "0 0 6 * * ?", timezone_id: "America/Bogota"}}
      tasks:
        - task_key: limpiar
          notebook_task: {{notebook_path: ./limpiar.ipynb, base_parameters: {{canal: web}}}}
        - task_key: agregar
          depends_on: [{{task_key: limpiar}}]
          notebook_task: {{notebook_path: ./agregar.ipynb}}
```
""" + refs([(7, "Lakeflow Jobs", DBX + "jobs/")]))

nb.md(f"""
## 9. Unity Catalog (introducción)

**Unity Catalog**{sup(8)} es la capa de gobierno de datos de Databricks. Organiza los datos en tres niveles:

```text
metastore
└── catálogo        (workspace)
    └── esquema     (curso_spark)
        ├── tablas y vistas   → workspace.curso_spark.ventas
        ├── volúmenes         → /Volumes/workspace/curso_spark/datos/...
        └── funciones
```

* **Nombre de tres niveles**: `catalogo.esquema.tabla`. `USE CATALOG` y `USE SCHEMA` fijan los valores por defecto.
* **Tablas gestionadas** (*managed*): Unity Catalog decide dónde se guardan y borra los datos con `DROP TABLE`.
  **Externas**: los datos viven en una ruta tuya y `DROP` solo borra la definición.
* **Volúmenes**: archivos no tabulares (CSV, imágenes...) gobernados como cualquier objeto.
* **Permisos** con SQL: `GRANT SELECT ON TABLE workspace.curso_spark.ventas TO \\`analistas\\``.
* **Linaje** y auditoría automáticos.
""" + refs([(8, "What is Unity Catalog?", DBX + "data-governance/unity-catalog/")]))
nb.code('''
if EN_DATABRICKS:
    spark.sql("SHOW CATALOGS").show()
    spark.sql(f"SHOW SCHEMAS IN {CATALOGO}").show()
    print("Catálogo y esquema actuales:",
          spark.sql("SELECT current_catalog() AS c, current_schema() AS s").first().asDict())
else:
    print("En local no hay Unity Catalog. Bases de datos del catálogo local:")
    spark.sql("SHOW DATABASES").show()
''')

nb.md(f"""
## 10. Delta Lake (introducción)

**Delta Lake**{sup(9)} es el formato de tabla por defecto en Databricks: archivos Parquet + un **registro de
transacciones** (`_delta_log/`) que aporta:

| Característica | Qué significa |
|---|---|
| Transacciones **ACID** | Una escritura se completa entera o no se ve; lectores y escritores no se pisan |
| `UPDATE`, `DELETE`, `MERGE` | Modificar filas, algo imposible en Parquet "a secas" |
| **Esquema obligatorio** (*enforcement*) | Rechaza escrituras con columnas o tipos que no encajan |
| **Evolución del esquema** | `mergeSchema=true` añade columnas nuevas de forma controlada |
| **Historial y *time travel*** | `DESCRIBE HISTORY`, `VERSION AS OF`, `TIMESTAMP AS OF`, `RESTORE` |
| Mantenimiento | `OPTIMIZE` (compacta archivos), *liquid clustering*, `VACUUM` (borra archivos antiguos) |

> ⚠️ **En Databricks serverless** la plataforma puede lanzar un `OPTIMIZE` automático (*auto compaction* u
> *optimización predictiva*) justo después de un `UPDATE` o `DELETE`. Ese `OPTIMIZE` aparece como una versión más en
> `DESCRIBE HISTORY`, así que **no supongas números de versión fijos**: consúltalos en el historial. Si una operación
> coincide con ese `OPTIMIZE` puede fallar con `DELTA_CONCURRENT_WRITE`; basta con reintentarla.
""" + refs([(9, "What is Delta Lake?", DBX + "delta/")]))
nb.code('''
T = tabla("b20_ventas_web")
if DELTA:
    (ventas.filter("canal = 'web' AND fecha_hora < '2024-02'")
           .write.format("delta").mode("overwrite").saveAsTable(T))
    print("Filas iniciales:", spark.table(T).count())

    spark.sql(f"UPDATE {T} SET descuento = 0 WHERE metodo_pago = 'efectivo'")
    spark.sql(f"DELETE FROM {T} WHERE cantidad >= 4")
    print("Filas tras UPDATE y DELETE:", spark.table(T).count())

    (spark.sql(f"DESCRIBE HISTORY {T}").select("version", "operation")
          .orderBy("version").show(truncate=False))
''')
nb.code('''
if DELTA:
    v0 = spark.read.option("versionAsOf", 0).table(T)     # time travel
    print("Versión 0:", v0.count(), "filas | actual:", spark.table(T).count(), "filas")
    print("Con descuento 0 en v0:", v0.filter("descuento = 0").count(),
          "| ahora:", spark.table(T).filter("descuento = 0").count())
''')
nb.code('''
# MERGE: actualiza las ventas que ya existen e inserta las nuevas (upsert)
if DELTA:
    cambios = (ventas.filter("canal = 'web' AND fecha_hora < '2024-02'").limit(5)
                     .withColumn("cantidad", F.col("cantidad") + 100)
                     .unionByName(ventas.filter("canal = 'web' AND fecha_hora >= '2024-02' "
                                                "AND fecha_hora < '2024-02-03'")))
    cambios.createOrReplaceTempView("cambios")
    spark.sql(f"""
        MERGE INTO {T} AS t
        USING cambios AS c
        ON t.id_venta = c.id_venta
        WHEN MATCHED THEN UPDATE SET t.cantidad = c.cantidad
        WHEN NOT MATCHED THEN INSERT *
    """)
    print("Filas tras MERGE:", spark.table(T).count(),
          "| con cantidad > 100:", spark.table(T).filter("cantidad > 100").count())
''')
nb.code('''
# Esquema obligatorio y evolución del esquema
if DELTA:
    con_columna_nueva = spark.table(T).limit(1).withColumn("comentario", F.lit("prueba"))
    try:
        con_columna_nueva.write.format("delta").mode("append").saveAsTable(T)
    except Exception as e:
        print("❌ Rechazado por el esquema:", type(e).__name__)
    con_columna_nueva.write.format("delta").mode("append").option("mergeSchema", "true").saveAsTable(T)
    print("✅ Con mergeSchema → columnas:", spark.table(T).columns[-2:])
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Código en **Git folders**, con ramas y revisiones; Jobs definidos en **bundles**.
* Notebooks **parametrizados** con widgets y valores por defecto razonables.
* *Job compute* o serverless para producción; all-purpose solo para trabajo interactivo.
* Nombres de tres niveles (`catalogo.esquema.tabla`) y tablas **Delta gestionadas** en Unity Catalog.
* Fija las versiones de las bibliotecas; credenciales en **secretos**.

### ❌ Malas prácticas

* Copiar y pegar código entre notebooks en lugar de módulos o `%run`.
* Ejecutar producción en un clúster all-purpose encendido todo el día.
* Rutas de archivos "sueltas" (DBFS raíz, montajes) en lugar de Volumes de Unity Catalog.
* `VACUUM` con retención muy corta: pierdes el *time travel*.

### 💡 Tips para el examen

* `%run` comparte el contexto; `dbutils.notebook.run` ejecuta en un contexto aparte y admite parámetros y resultado.
* `dbutils.widgets.get` devuelve **texto**. Los parámetros de un Job llegan a los widgets.
* Delta = Parquet + `_delta_log`: ACID, `MERGE`, *time travel* (`VERSION AS OF`), `DESCRIBE HISTORY`.
* Unity Catalog: `catalogo.esquema.tabla`; volúmenes en `/Volumes/catalogo/esquema/volumen`.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Nombres de Unity Catalog

Escribe `nombre_completo(nombre)` que complete un nombre de tabla de 1, 2 o 3 partes con el catálogo `workspace` y el
esquema `curso_spark` por defecto. Pruébala con `ventas`, `ventas_2024.diarias` y `main.ventas.mensuales`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Unity Catalog resuelve los nombres incompletos con el catálogo y el esquema actuales. Partimos por puntos y
completamos por la izquierda.
</details>""")
nb.code('''
def nombre_completo(nombre, catalogo="workspace", esquema="curso_spark"):
    partes = nombre.split(".")
    if len(partes) == 1:
        partes = [catalogo, esquema] + partes
    elif len(partes) == 2:
        partes = [catalogo] + partes
    return ".".join(partes)


for n in ["ventas", "ventas_2024.diarias", "main.ventas.mensuales"]:
    print(f"{n:24} → {nombre_completo(n)}")
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Parámetros validados

Escribe `leer_parametros()` que lea `canal` (por defecto `web`) y `minimo` (por defecto `"2"`) con
`obtener_parametro`, convierta `minimo` a entero y lance `ValueError` si el canal no es válido. Úsala para contar las
ventas del canal con `cantidad >= minimo`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Los widgets siempre devuelven texto: hay que convertirlos. Validar al principio evita que un Job procese datos con un
parámetro mal escrito.
</details>""")
nb.code('''
def leer_parametros():
    canal = obtener_parametro("canal", "web")
    minimo = int(obtener_parametro("minimo", "2"))
    if canal not in {"web", "app", "tienda"}:
        raise ValueError(f"Canal no válido: {canal!r}")
    return canal, minimo


canal, minimo = leer_parametros()
print(canal, minimo, ventas.filter((F.col("canal") == canal) & (F.col("cantidad") >= minimo)).count())
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Deshacer un error con Delta

Sobre la tabla `T` de la sección 10, borra **por error** todas las ventas pagadas con `tarjeta_credito`, compruébalo y
deshazlo con `RESTORE` a la versión anterior al borrado.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Guardamos la versión actual antes del borrado con `DESCRIBE HISTORY`. `RESTORE TABLE ... TO VERSION AS OF n` crea una
**nueva** versión con el contenido de la versión `n`: el historial no se pierde.
</details>""")
nb.code('''
if DELTA:
    antes = spark.sql(f"DESCRIBE HISTORY {T}").agg(F.max("version")).first()[0]
    n_antes = spark.table(T).count()
    spark.sql(f"DELETE FROM {T} WHERE metodo_pago = 'tarjeta_credito'")
    print("Antes:", n_antes, "| tras el borrado:", spark.table(T).count())
    import time
    for intento in range(1, 6):            # en serverless puede coincidir con un OPTIMIZE automático
        try:
            spark.sql(f"RESTORE TABLE {T} TO VERSION AS OF {antes}")
            break
        except Exception as e:
            if "CONCURRENT" not in str(e).upper() or intento == 5:
                raise
            print(f"Escritura concurrente (intento {intento}); reintentamos en 3 s...")
            time.sleep(3)
    print("Tras RESTORE:", spark.table(T).count())
    spark.sql(f"DESCRIBE HISTORY {T}").select("version", "operation").orderBy(F.desc("version")).show(3)
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una tarea de Job idempotente

Escribe `cargar_dia(fecha)` que inserte en la tabla Delta `b20_ventas_diarias` las ventas de ese día **sin duplicar**
si se ejecuta dos veces (como un Job que se reintenta). Ejecútala para dos días y repite uno.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`replaceWhere` sobrescribe **solo** las filas que cumplen la condición: si la tarea se repite, el día se reemplaza en
lugar de duplicarse. Otra opción es `MERGE` por `id_venta`. La idempotencia es clave en Jobs con reintentos.
</details>""")
nb.code('''
TD = tabla("b20_ventas_diarias")


def cargar_dia(fecha):
    dia = ventas.filter(F.to_date("fecha_hora") == F.lit(fecha)).withColumn("dia", F.to_date("fecha_hora"))
    (dia.write.format("delta").mode("overwrite")
        .option("replaceWhere", f"dia = DATE'{fecha}'")
        .saveAsTable(TD))


if DELTA:
    spark.sql(f"DROP TABLE IF EXISTS {TD}")
    for f in ["2024-03-01", "2024-03-02", "2024-03-01"]:
        cargar_dia(f)
        print(f"Tras cargar {f}: {spark.table(TD).count()} filas")
''')

nb.md("Limpieza: borramos las tablas de este bloque.")
nb.code('''
for t in ["b20_ventas_web", "b20_ventas_diarias"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
if EN_DATABRICKS:
    dbutils.widgets.removeAll()  # noqa: F821
print("Tablas eliminadas")
''')

nb.md("""
## 13. Resumen

* Workspace: Workspace, Catalog, Compute, Jobs & Pipelines, SQL Editor.
* Notebooks: `%sql`, `%md`, `%pip`, `%run`, `%sh`, `%fs`; `dbutils.fs/widgets/notebook/secrets`; `display`.
* Cómputo: serverless, all-purpose, job compute, SQL warehouse; runtime, modo de acceso, autoescalado.
* Widgets = parámetros (texto). Git folders = Git en el workspace. Jobs = tareas + dependencias + disparadores.
* Unity Catalog: `catalogo.esquema.tabla`, volúmenes, tablas gestionadas/externas, `GRANT`.
* Delta: ACID, `UPDATE`/`DELETE`/`MERGE`, esquema obligatorio y `mergeSchema`, historial, *time travel*, `RESTORE`.

**Siguiente:** `B20_ejercicios.ipynb`, `B20_guia_teorica.pdf` y `B20_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
