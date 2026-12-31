from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(12, "optimizacion", "Optimizar tablas: predictive optimization, liquid clustering, OPTIMIZE y Z-ORDER",
    "Archivos pequeños, organización de los datos y mantenimiento automático",
    "lograr que las tablas se lean rápido, dejando que Databricks haga el mantenimiento siempre que sea posible.",
    ["Explicar el problema de los **archivos pequeños** y qué hace **OPTIMIZE**.", "Comparar **particiones, Z-ORDER y liquid clustering**.",
     "Explicar **predictive optimization** y **automatic liquid clustering**.", "Elegir columnas de clustering a partir de las consultas."],
    ["Archivos pequeños y OPTIMIZE.", "Z-ORDER y particiones.", "Liquid clustering.", "Predictive optimization.", "Elegir la estrategia."],
    {5: "predictive optimization y automatic liquid clustering para velocidad, almacenamiento y mantenimiento"})
b.prep("Creamos `b12_eventos` con muchas cargas pequeñas, para que tenga muchos archivos.", py='''
spark.sql("DROP TABLE IF EXISTS b12_eventos")
spark.sql("CREATE TABLE b12_eventos (id INT, fecha DATE, region STRING, importe INT)")
base = spark.table("ventas").selectExpr("id_pedido * 10 + linea AS id", "fecha", "region",
                                        "CAST(importe AS INT) AS importe")
for i in range(8):                       # ocho cargas pequeñas = al menos ocho archivos
    base.where(f"id % 8 = {i}").coalesce(1).write.mode("append").saveAsTable("b12_eventos")
print("Archivos:", spark.sql("DESCRIBE DETAIL b12_eventos").first()["numFiles"])
''')
b.limpiar("DROP TABLE IF EXISTS b12_eventos", "DROP TABLE IF EXISTS b12_liquid", "DROP TABLE IF EXISTS b12_consultas", "DROP TABLE IF EXISTS b12_tablas")

b.sec("Archivos pequeños y OPTIMIZE", """
Una tabla Delta es un conjunto de archivos Parquet. Muchas cargas pequeñas crean **miles de archivos pequeños** y abrir cada uno tiene un costo. **`OPTIMIZE`** los compacta en
archivos más grandes{{Optimize data file layout|https://docs.databricks.com/aws/en/tables/operations/optimize}}. No cambia los datos ni el resultado de tus consultas.
""")
b.sql("DESCRIBE DETAIL b12_eventos")
b.py('''
def archivos(tabla):
    d = spark.sql(f"DESCRIBE DETAIL {tabla}").first()
    return d["numFiles"], d["sizeInBytes"]

antes = archivos("b12_eventos")
spark.sql("OPTIMIZE b12_eventos")
despues = archivos("b12_eventos")
print(f"Antes: {antes[0]} archivos ({antes[1]:,} bytes). Después: {despues[0]} ({despues[1]:,} bytes).")
''')
b.md("""
* Los archivos antiguos siguen existiendo hasta que **`VACUUM`** los elimine: por eso time travel sigue funcionando.
* `OPTIMIZE` mejora la **lectura**. `VACUUM` reduce el **almacenamiento**. `ANALYZE TABLE ... COMPUTE STATISTICS` actualiza las estadísticas que usa el planificador.
""")
b.casos("¿ejecuto OPTIMIZE?",
    ("Una tabla externa recibe 2000 archivos de 20 KB por día y las consultas son lentas.", "si", "Es el caso típico. Al ser externa, no tiene mantenimiento automático: prográmalo."),
    ("Quieres reducir la factura de almacenamiento.", "no", "`OPTIMIZE` deja los archivos viejos. Para liberar espacio está `VACUUM`."),
    ("Una tabla gestionada con predictive optimization activo.", "no", "Databricks decide cuándo hacerlo. Ejecutarlo a mano suele sobrar."))

b.sec("Agrupar los datos: particiones y Z-ORDER", """
Leer rápido depende de **saltar archivos** (*data skipping*). Si las ventas de junio están repartidas en todos los archivos, hay que leerlos todos. Si están juntas, se leen pocos.

* **Particiones** (`PARTITIONED BY`): una carpeta por valor. Funciona con pocos valores y tablas enormes. Con una columna de muchos valores crea miles de carpetas pequeñas.
* **Z-ORDER** (`OPTIMIZE t ZORDER BY (a, b)`): recorre los datos con una **curva Z** para que valores cercanos de varias columnas queden en los mismos archivos. Hay que repetirlo después de cada carga y reescribe mucho.

```sql
OPTIMIZE ventas_historicas ZORDER BY (fecha, id_cliente);
```

Ambos son métodos **anteriores**. Para tablas nuevas, Databricks recomienda **liquid clustering**.
""")
b.fig(columnas, "Cómo se reparten las filas de junio.", [
    ("Sin organizar", ["Archivo 1: ene a dic", "Archivo 2: ene a dic", "Archivo 3: ene a dic", "Se leen los 3"]),
    ("Agrupados por fecha", ["Archivo 1: ene a abr", "Archivo 2: may a ago", "Archivo 3: sep a dic", "Se lee 1"]),
    ("Particionado por fecha", ["365 carpetas al año", "Archivos muy pequeños", "Bueno solo en tablas enormes"])], alto=2.7)
b.md("Comprobemos el efecto. Escribimos los mismos datos desordenados y ordenados por fecha, y contamos cuántos archivos contienen ventas de junio de 2026:")
b.py('''
from pyspark.sql import functions as F

def archivos_con_junio(df):
    """Reparte el DataFrame en 12 grupos (archivos) y cuenta los que tienen alguna fecha de junio de 2026."""
    g = df.groupBy("archivo").agg(F.min("fecha").alias("min"), F.max("fecha").alias("max"))
    return g.where("max >= '2026-06-01' AND min < '2026-07-01'").count()

e = spark.table("b12_eventos")
desordenado = e.withColumn("archivo", F.col("id") % 12)
ordenado = e.selectExpr("*", "ntile(12) OVER (ORDER BY fecha) AS archivo")
print("Archivos que habría que leer, desordenado:", archivos_con_junio(desordenado))
print("Archivos que habría que leer, ordenado:", archivos_con_junio(ordenado))
''')

b.sec("Liquid clustering", """
**Liquid clustering** agrupa los datos por las columnas que eliges y se mantiene de forma **incremental**{{Use liquid clustering for tables|https://docs.databricks.com/aws/en/tables/clustering}}.

```sql
CREATE TABLE pedidos_lc CLUSTER BY (fecha, id_cliente) AS SELECT * FROM pedidos;   -- tabla nueva
ALTER TABLE pedidos_lc CLUSTER BY (id_tienda);                                     -- cambiar las llaves
ALTER TABLE pedidos_lc CLUSTER BY NONE;                                            -- desactivar
CREATE OR REPLACE TABLE pedidos_auto CLUSTER BY AUTO AS SELECT * FROM pedidos;     -- Databricks elige
```

| Característica | Detalle |
|---|---|
| Llaves | De 1 a **4** columnas; el orden no importa |
| Cambiar llaves | Sí, sin reescribir los datos existentes |
| Compatibilidad | **No** se combina con particiones ni con `ZORDER` |
| Cuándo se aplica | Al escribir (según el tamaño) y con `OPTIMIZE` |
| Reagrupar todo | `OPTIMIZE t FULL` |
| Buenas candidatas | Columnas que aparecen en filtros y joins |

Con **`CLUSTER BY AUTO`** (*automatic liquid clustering*), Databricks analiza las consultas y elige y ajusta las llaves. Requiere una tabla **gestionada** y *predictive optimization*{{Automatic liquid clustering|https://docs.databricks.com/aws/en/tables/automatic-liquid-clustering}}.
""")
b.sql("""
CREATE OR REPLACE TABLE b12_liquid CLUSTER BY (fecha, region) AS SELECT * FROM b12_eventos;
OPTIMIZE b12_liquid;
SELECT COUNT(*) AS filas FROM b12_liquid""")
b.sql("ALTER TABLE b12_liquid CLUSTER BY AUTO", dbx=True)
b.casos("¿liquid clustering?",
    ("Tabla nueva de 500 millones de filas que se filtra por fecha y cliente.", "si", "`CLUSTER BY (fecha, id_cliente)`, o `AUTO` si es gestionada."),
    ("Tabla particionada por fecha a la que quieres agregar `CLUSTER BY`.", "no", "No son compatibles. Crea la tabla sin particiones y con clustering."),
    ("Tabla de países con 200 filas.", "no", "Cabe en un archivo: no hay nada que saltar."))

b.sec("Predictive optimization: mantenimiento automático", """
**Predictive optimization** ejecuta el mantenimiento por ti, cuando conviene, en tablas **gestionadas** de Unity Catalog{{Predictive optimization for Unity Catalog managed tables|https://docs.databricks.com/aws/en/optimizations/predictive-optimization}}:

| Operación | Beneficio |
|---|---|
| `OPTIMIZE` | Compacta archivos y aplica liquid clustering. No ejecuta `ZORDER` |
| `VACUUM` | Elimina archivos sin uso y reduce el almacenamiento |
| `ANALYZE` | Actualiza estadísticas para mejores planes |

* Está **activo por defecto** en las cuentas nuevas. Se controla por catálogo o esquema:

```sql
ALTER SCHEMA prod.ventas ENABLE PREDICTIVE OPTIMIZATION;   -- también DISABLE o INHERIT
```

* Usa cómputo serverless y se factura aparte. Lo que hizo queda en `system.storage.predictive_optimization_operations_history`.
* **No** funciona en tablas externas.
""")
b.sql("""
SELECT table_name, operation_type, start_time, usage_quantity
FROM system.storage.predictive_optimization_operations_history
WHERE catalog_name = 'workspace' ORDER BY start_time DESC LIMIT 10""", dbx=True)
b.casos("¿lo cubre predictive optimization?",
    ("Un equipo mantiene 300 jobs nocturnos de `OPTIMIZE` y `VACUUM` sobre tablas gestionadas.", "si", "Puede eliminarlos y dejar que la plataforma decida."),
    ("Las tablas son externas en S3.", "no", "Solo cubre gestionadas. Conviértelas o programa el mantenimiento."),
    ("La consulta es lenta porque un join multiplica filas.", "no", "El mantenimiento no corrige una consulta mal escrita."))

b.sec("Elegir la estrategia", "Empieza por lo automático. Interviene solo si los datos de uso lo justifican.")
b.fig(arbol, "Decisión rápida.", [("Tabla gestionada nueva, sin conocer las consultas", "CLUSTER BY AUTO"), ("Tabla nueva con filtros conocidos y estables", "CLUSTER BY (columnas)"), ("Tabla externa con muchos archivos pequeños", "Job con OPTIMIZE"),
    ("Tabla antigua con particiones y Z-ORDER que funciona", "Mantener y planear el cambio"), ("Reducir almacenamiento de versiones viejas", "VACUUM")])
b.md("""
| Objetivo | Herramienta |
|---|---|
| Leer menos archivos | Liquid clustering |
| Archivos de mejor tamaño | `OPTIMIZE` |
| Menos almacenamiento | `VACUUM` |
| Mejores planes | `ANALYZE` |
| No ocuparte de nada de lo anterior | Tabla gestionada + *predictive optimization* |
""")
b.consejos(["Usa tablas gestionadas y deja activa *predictive optimization*.", "Usa liquid clustering en tablas nuevas y grandes.", "Elige llaves por los filtros reales, no por intuición.", "Mide antes y después sin caché."],
    ["Particionar por una columna con muchos valores, como `id_cliente`.", "Combinar `CLUSTER BY` con `PARTITIONED BY` o `ZORDER`.", "Ejecutar `VACUUM` esperando consultas más rápidas.", "Optimizar tablas de pocos megabytes."],
    ["*Small files* → `OPTIMIZE`.", "*Replaces partitioning and Z-ORDER* → **liquid clustering**.", "*Automatically chooses clustering keys* → `CLUSTER BY AUTO`.", "*Reduces maintenance on managed tables* → **predictive optimization**.", "Máximo 4 llaves y el orden no importa."])

b.resuelto("🟢", "Tamaño promedio de archivo", "Calcula mentalmente el tamaño promedio de archivo de `b12_liquid` con `DESCRIBE DETAIL`.", "Divide `sizeInBytes` entre `numFiles`. En una tabla de producción, muchos archivos de pocos KB son una señal de alerta.", "DESCRIBE DETAIL b12_liquid")
b.resuelto("🟡", "¿Qué hizo OPTIMIZE?", "Revisa las operaciones de `b12_eventos`.", "`OPTIMIZE` aparece como una versión nueva: reescribe archivos sin cambiar los datos.", "DESCRIBE HISTORY b12_eventos")
b.resuelto("🔴", "Elegir llaves con datos", "Con `b12_consultas`, propone las 2 mejores columnas para clustering.", "Solo cuentan los filtros y los joins. Una columna que aparece mucho en el `SELECT` no ayuda a saltar archivos.",
    "SELECT columna, SUM(veces) AS usos FROM b12_consultas WHERE uso IN ('filtro', 'join')\nGROUP BY columna ORDER BY usos DESC LIMIT 2")
b.resuelto("🟣", "Cuánto se lee", "Estima cuántas filas se leerían para junio de 2026 con archivos de unas 190 filas, según los datos estén desordenados u ordenados por fecha.",
    "`ntile(12)` simula 12 archivos. Se leen completos los archivos cuyo rango de fechas incluye junio.",
    """
WITH d AS (SELECT 'desordenado' AS orden, id % 12 AS archivo, fecha FROM b12_eventos
           UNION ALL SELECT 'por fecha', ntile(12) OVER (ORDER BY fecha), fecha FROM b12_eventos),
a AS (SELECT orden, archivo, COUNT(*) AS filas, MIN(fecha) AS mi, MAX(fecha) AS ma FROM d GROUP BY ALL)
SELECT orden, COUNT(*) AS archivos, SUM(filas) AS filas_leidas FROM a
WHERE ma >= '2026-06-01' AND mi < '2026-07-01' GROUP BY orden ORDER BY orden""")
TAB = """SELECT * FROM VALUES
  ('pedidos', 'MANAGED', 12000, 90, NULL, 'fecha'), ('clics', 'EXTERNAL', 85000, 40, NULL, 'fecha'),
  ('paises', 'MANAGED', 1, 0.01, NULL, 'pais'), ('facturas', 'MANAGED', 900, 230, 'anio', 'id_cliente'),
  ('sensores', 'EXTERNAL', 300, 75, NULL, 'id_sensor')
  AS t(tabla, tipo, archivos, gb, particion, filtro_frecuente)"""
b.preparacion = (b.preparacion[0] + " También `b12_consultas` (uso de columnas) y `b12_tablas` (inventario) para los ejercicios.", """
CREATE OR REPLACE TABLE b12_consultas AS SELECT * FROM VALUES
  ('fecha', 'filtro', 420), ('id_cliente', 'filtro', 130), ('id_cliente', 'join', 210), ('region', 'filtro', 60),
  ('importe', 'select', 900), ('id_pedido', 'join', 45), ('observaciones', 'select', 300) AS t(columna, uso, veces);
CREATE OR REPLACE TABLE b12_tablas AS """ + TAB, b.preparacion[2])

b.ejercicio("m1", "Archivos demasiado pequeños", "Tamaño promedio de archivo en MB (1 GB = 1024 MB, con 2 decimales) de las tablas de `b12_tablas` con más de 1000 archivos. Columnas: `tabla`, `mb_archivo`.", ["`gb * 1024 / archivos`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT tabla, ROUND(gb * 1024 / archivos, 2) AS mb_archivo FROM b12_tablas WHERE archivos > 1000")
b.ejercicio("m2", "¿Quién hace el mantenimiento?", "Para cada tabla de `b12_tablas`: `automático` si es gestionada, `programar job` si es externa. Columnas: `tabla`, `mantenimiento`.", ["*Predictive optimization* solo cubre gestionadas."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT tabla, IF(tipo = 'MANAGED', 'automático', 'programar job') AS mantenimiento FROM b12_tablas")
b.ejercicio("m3", "La operación correcta", """Elige `OPTIMIZE`, `VACUUM`, `ANALYZE` o `CLUSTER BY`. Columnas: `caso`, `operacion`.

1. Compactar archivos pequeños.
2. Borrar archivos de versiones antiguas.
3. Actualizar estadísticas del planificador.
4. Agrupar filas por las columnas de los filtros.""", ["Repasa la tabla de objetivos."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT * FROM VALUES (1, 'OPTIMIZE'), (2, 'VACUUM'), (3, 'ANALYZE'), (4, 'CLUSTER BY') AS t(caso, operacion)")
b.ejercicio("d1", "Puntaje de columnas", "Con `b12_consultas`, porcentaje de uso (solo filtros y joins) de cada columna, con un decimal. Columnas: `columna`, `pct`.", ["Filtra antes de calcular el total.", "`SUM(SUM(veces)) OVER ()`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT columna, ROUND(100 * SUM(veces) / SUM(SUM(veces)) OVER (), 1) AS pct FROM b12_consultas\nWHERE uso IN ('filtro', 'join') GROUP BY columna")
b.ejercicio("d2", "Valores distintos por columna", "Para `b12_eventos`, número de valores distintos de `region` y de `fecha`, y si sirven para **particionar** con la regla: `si` cuando hay menos de 100 valores. Columnas: `columna`, `valores`, `particionar`.", ["Dos consultas con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nWITH v AS (SELECT 'region' AS columna, COUNT(DISTINCT region) AS valores FROM b12_eventos\n           UNION ALL SELECT 'fecha', COUNT(DISTINCT fecha) FROM b12_eventos)\nSELECT columna, valores, IF(valores < 100, 'si', 'no') AS particionar FROM v")
b.ejercicio("s1", "Archivos que se leen", """Simula 10 archivos de `b12_eventos` ordenados por `region, fecha, id` (`ntile(10)`). ¿Cuántos archivos hay que leer para la región `Centro`? ¿Y para `fecha >= '2026-06-01'`? Un archivo se lee si el rango mínimo a máximo de esa columna puede contener el valor.
Columnas: `filtro` (`region` o `fecha`), `archivos`.""", ["Calcula mínimo y máximo de `region` y `fecha` por archivo.", "`'Centro' BETWEEN min_region AND max_region`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
WITH d AS (SELECT *, ntile(10) OVER (ORDER BY region, fecha, id) AS archivo FROM b12_eventos),
a AS (SELECT archivo, MIN(region) AS r1, MAX(region) AS r2, MAX(fecha) AS f2 FROM d GROUP BY archivo)
SELECT 'region' AS filtro, COUNT_IF('Centro' BETWEEN r1 AND r2) AS archivos FROM a
UNION ALL SELECT 'fecha', COUNT_IF(f2 >= '2026-06-01') FROM a""")
b.ejercicio("s2", "Plan de optimización", """Para cada tabla de `b12_tablas` recomienda, en este orden: `nada` si pesa menos de 1 GB; `migrar particiones a clustering` si tiene partición; `CLUSTER BY AUTO` si es gestionada; `job OPTIMIZE` en los demás casos. Columnas: `tabla`, `plan`.""", ["Un `CASE` respetando el orden."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT tabla, CASE WHEN gb < 1 THEN 'nada' WHEN particion IS NOT NULL THEN 'migrar particiones a clustering'\n                   WHEN tipo = 'MANAGED' THEN 'CLUSTER BY AUTO' ELSE 'job OPTIMIZE' END AS plan FROM b12_tablas")

q = b.q
q("OPTIMIZE", "¿Qué hace OPTIMIZE?", ("Compacta archivos pequeños en otros más grandes", "Mejora la lectura."), ("Elimina versiones antiguas de la tabla", "Eso es VACUUM."), ("Reescribe la consulta para que sea más rápida", "No toca la consulta."), ("Aumenta el tamaño del SQL warehouse", "No cambia el cómputo."))
q("OPTIMIZE", "¿Cambian los resultados de tus consultas después de OPTIMIZE?", ("No, solo cambia la organización de los archivos", "Los datos son los mismos."), ("Sí, se eliminan duplicados", "No los elimina."), ("Sí, se redondean los decimales", "No modifica valores."), ("Sí, el orden queda garantizado", "Sin ORDER BY no hay orden garantizado."))
q("OPTIMIZE", "¿Qué síntoma indica que hace falta compactar?", ("Miles de archivos de pocos KB", "Abrir cada archivo cuesta."), ("Pocas columnas en la tabla", "No es un problema."), ("Muchos usuarios con CAN USE", "Es un tema de concurrencia."), ("Un comentario ausente", "Es documentación."))
q("OPTIMIZE", "¿Qué hace ZORDER BY en OPTIMIZE?", ("Agrupa valores cercanos en los mismos archivos", "Mejora el data skipping en varias columnas."), ("Ordena el resultado de las consultas", "No garantiza orden en la salida."), ("Crea una carpeta por valor", "Eso son las particiones."), ("Elimina columnas no usadas", "No las elimina."))
q("VACUUM", "Quieres reducir el costo de almacenamiento de versiones antiguas. ¿Qué usas?", ("VACUUM", "Elimina archivos sin uso fuera de la retención."), ("OPTIMIZE", "Crea archivos nuevos y deja los viejos."), ("ANALYZE", "Calcula estadísticas."), ("CLUSTER BY", "Agrupa datos."))
q("Particiones", "¿Qué columna es mala candidata para particionar?", ("id_cliente, con 5 millones de valores", "Crearía millones de carpetas pequeñas."), ("anio, con 4 valores", "Tiene pocos valores."), ("pais, con 12 valores, en una tabla enorme", "Puede funcionar."), ("ninguna, todas sirven", "La cantidad de valores importa."))
q("Particiones", "¿Qué recomienda Databricks para tablas nuevas en lugar de particiones y Z-ORDER?", ("Liquid clustering", "Es más flexible e incremental."), ("Vistas temporales", "No organizan archivos."), ("Tablas externas en CSV", "Empeoran la lectura."), ("Índices B-tree", "Delta no los usa."))
q("Liquid clustering", "¿Qué sentencia crea una tabla con liquid clustering por fecha?", ("CREATE TABLE t CLUSTER BY (fecha) AS SELECT ...", "Es la sintaxis correcta."), ("CREATE TABLE t PARTITIONED BY (fecha) AS SELECT ...", "Crea particiones."), ("CREATE TABLE t ORDER BY (fecha) AS SELECT ...", "No define clustering."), ("CREATE TABLE t ZORDER BY (fecha) AS SELECT ...", "ZORDER va en OPTIMIZE."))
q("Liquid clustering", "¿Cuántas columnas admite como máximo la llave de liquid clustering?", ("4", "Se eligen por los filtros más usados."), ("1", "Admite más."), ("16", "Admite menos."), ("32", "32 es el número de columnas con estadísticas por defecto."))
q("Liquid clustering", "¿Importa el orden de las columnas en CLUSTER BY (a, b)?", ("No", "Las dos se tratan de forma conjunta."), ("Sí, la primera es la única usada", "Se usan todas."), ("Sí, deben ir en orden alfabético", "No hay esa regla."), ("Sí, la fecha va siempre al final", "No hay esa regla."))
q("Liquid clustering", "¿Con qué NO se puede combinar liquid clustering?", ("Con particiones", "Tampoco con ZORDER."), ("Con time travel", "Es compatible."), ("Con tablas gestionadas", "Es compatible."), ("Con OPTIMIZE", "OPTIMIZE lo aplica."))
q("Liquid clustering", "Cambian los filtros de los usuarios. ¿Cómo adaptas una tabla con liquid clustering?", ("ALTER TABLE t CLUSTER BY (nueva_columna)", "No obliga a reescribir los datos existentes."), ("Borrar la tabla y volver a cargarla", "No es necesario."), ("Agregar una partición", "No son compatibles."), ("No se puede cambiar", "Sí se puede."))
q("Liquid clustering", "¿Qué logra CLUSTER BY AUTO?", ("Databricks elige y ajusta las llaves según el uso", "Analiza las consultas."), ("La tabla se ordena en cada SELECT", "No ordena resultados."), ("Se crean particiones automáticas por fecha", "No crea particiones."), ("Se crea una vista materializada", "No crea otros objetos."))
q("Liquid clustering", "¿Qué requisito tiene automatic liquid clustering?", ("Tabla gestionada con predictive optimization", "La plataforma analiza y mantiene la tabla."), ("Tabla externa en formato CSV", "No es compatible."), ("Un warehouse classic dedicado", "No es un requisito."), ("Al menos 10 columnas de clustering", "El máximo es 4."))
q("Predictive optimization", "¿Qué tablas cubre predictive optimization?", ("Gestionadas de Unity Catalog", "Es una ventaja de las gestionadas."), ("Externas en S3", "No las cubre."), ("Tablas de bases federadas", "Están en otro sistema."), ("Vistas temporales", "No tienen archivos."))
q("Predictive optimization", "¿Qué operaciones ejecuta predictive optimization?", ("OPTIMIZE, VACUUM y ANALYZE", "Cubre lectura, almacenamiento y estadísticas."), ("INSERT, UPDATE y DELETE", "No modifica tus datos."), ("GRANT, REVOKE y DENY", "No administra permisos."), ("ZORDER, CLONE y RESTORE", "No ejecuta ZORDER."))
q("Predictive optimization", "¿Cuál es el principal beneficio de predictive optimization?", ("Menos mantenimiento manual", "Decide cuándo y sobre qué tablas actuar."), ("Resultados aproximados más rápidos", "Los resultados son exactos."), ("Permisos asignados automáticamente", "No gestiona permisos."), ("Consultas sin SQL warehouse", "Se necesita cómputo."))
q("Predictive optimization", "¿Dónde ves las operaciones que ejecutó predictive optimization?", ("En una tabla de sistema de system.storage", "predictive_optimization_operations_history."), ("En la pestaña Sample Data", "Muestra filas."), ("En el editor SQL, sección Alerts", "Muestra alertas."), ("No se registran", "Sí se registran."))
q("Predictive optimization", "¿Cómo activas predictive optimization en un esquema?", ("ALTER SCHEMA s ENABLE PREDICTIVE OPTIMIZATION", "También admite DISABLE e INHERIT."), ("GRANT OPTIMIZE ON SCHEMA s", "No es un privilegio."), ("OPTIMIZE SCHEMA s AUTO", "No es sintaxis válida."), ("SET photon.enabled = true", "Es otra función."))
q("Elegir", "Una consulta filtra siempre por fecha e id_cliente en una tabla de 2 TB. ¿Qué mejora más la lectura?", ("Liquid clustering por fecha e id_cliente", "Se saltan más archivos."), ("Convertir la tabla a CSV", "Empeora la lectura."), ("Agregar comentarios a las columnas", "Es documentación."), ("Crear una vista normal", "No cambia los archivos."))
q("Elegir", "¿Qué columnas son mejores para clustering?", ("Las más usadas en filtros y joins", "Permiten saltar archivos."), ("Las más usadas en el SELECT", "No ayudan a filtrar."), ("Las que tienen comentarios largos", "No tiene relación."), ("Las últimas de la tabla", "Deben tener estadísticas."))
q("Elegir", "Una tabla tiene 300 filas y se consulta rápido. ¿Qué optimización aplicas?", ("Ninguna", "Cabe en un archivo."), ("Particionar por fecha", "Crearía archivos diminutos."), ("Z-ORDER por todas las columnas", "No aporta."), ("Liquid clustering con 4 llaves", "No hay archivos que saltar."))
q("Elegir", "Un equipo mantiene decenas de jobs nocturnos con OPTIMIZE y VACUUM sobre tablas gestionadas. ¿Qué propones?", ("Activar predictive optimization y retirar los jobs", "La plataforma hace ese trabajo."), ("Ejecutar los jobs cada hora", "Aumenta el costo."), ("Pasar las tablas a externas", "Perderían la automatización."), ("Desactivar las estadísticas", "Empeora los planes."))
q("Data skipping", "¿Qué información usa Delta para saltar archivos?", ("Mínimo y máximo por columna en cada archivo", "Se guardan en el registro de transacciones."), ("El comentario de cada columna", "Es documentación."), ("El nombre del usuario", "No tiene relación."), ("La fecha de la última consulta", "No tiene relación."))
q("Estadísticas", "¿Para qué sirve ANALYZE TABLE ... COMPUTE STATISTICS?", ("Para que el optimizador elija mejores planes", "Conoce tamaños y distribución."), ("Para ver filas de ejemplo de la tabla", "No muestra filas."), ("Para compactar archivos pequeños", "Eso es OPTIMIZE."), ("Para calcular la media y la mediana en un informe", "Usa funciones de agregación."))
b.glosario(("Problema de archivos pequeños", "Small files problem", "Demasiados archivos diminutos"), ("Compactación", "Compaction / bin-packing", "Unir archivos pequeños"), ("Agrupación líquida", "Liquid clustering", "Organización flexible por llaves"),
    ("Optimización predictiva", "Predictive optimization", "Mantenimiento automático"), ("Cardinalidad", "Cardinality", "Número de valores distintos"), ("Llave de agrupación", "Clustering key", "Columna usada para agrupar"))
b.resumen("OPTIMIZE compacta, VACUUM libera espacio y ANALYZE mejora los planes.", "Liquid clustering reemplaza a particiones y Z-ORDER: hasta 4 llaves, se pueden cambiar.", "CLUSTER BY AUTO elige las llaves en tablas gestionadas.",
    "Predictive optimization hace el mantenimiento de las tablas gestionadas.", "Las llaves se eligen por filtros y joins, no por el SELECT.")
