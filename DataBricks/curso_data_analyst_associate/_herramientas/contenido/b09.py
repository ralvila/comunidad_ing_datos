from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(9, "tablas_historial", "Tablas gestionadas y externas, historial y time travel",
    "Crear tablas desde CSV, Parquet y Delta, modificar datos, consultar el historial y volver a versiones anteriores",
    "crear tablas gobernadas y recuperar o comparar datos de versiones anteriores.",
    ["Crear tablas **gestionadas** y **externas** desde CSV, Parquet o Delta.", "Usar `CREATE OR REPLACE`, CTAS, `INSERT`, `UPDATE`, `DELETE` y `MERGE`.",
     "Leer el **historial** de una tabla Delta para auditar y validar.", "Consultar versiones con **time travel** y volver con `RESTORE`.", "Explicar qué hace **VACUUM** con las versiones antiguas."],
    ["Crear tablas.", "Gestionadas y externas.", "Modificar datos.", "Historial y time travel.", "RESTORE, VACUUM y CLONE."],
    {4: "creación de tablas gestionadas y externas desde CSV, Parquet y Delta; time travel", 5: "auditar, validar y comparar versiones con el historial de Delta", 9: "elección del almacenamiento"})
b.prep("Creamos `b09_precios`, una tabla con cuatro versiones: carga, corrección, borrado accidental e inserción.", sql="""
DROP TABLE IF EXISTS b09_precios;
CREATE TABLE b09_precios AS SELECT id_producto, producto, categoria, precio FROM productos;
UPDATE b09_precios SET precio = precio * 1.1 WHERE categoria = 'Café';
DELETE FROM b09_precios WHERE categoria = 'Equipos';
INSERT INTO b09_precios VALUES ('P21', 'Prensa francesa', 'Equipos', 95000)""")
b.limpiar("DROP TABLE IF EXISTS b09_precios", "DROP TABLE IF EXISTS b09_resumen", "DROP TABLE IF EXISTS b09_clientes_csv")

b.sec("Formas de crear una tabla", """
| Forma | Cuándo |
|---|---|
| `CREATE TABLE t (col TIPO, ...)` | Defines el esquema y cargas después |
| `CREATE TABLE t AS SELECT ...` (**CTAS**) | Creas y cargas con una consulta; hereda nombres y tipos |
| `CREATE OR REPLACE TABLE t ...` | Rehaces la tabla completa **conservando su historial**, permisos y nombre |
| `CREATE TABLE IF NOT EXISTS t ...` | No haces nada si ya existe |
| Interfaz: **Create or modify a table** | Subes un archivo (Bloque 3) |

Referencia:{{CREATE TABLE [USING]|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-table-using}}. El formato por defecto es **Delta**; no necesitas escribir `USING DELTA`.

> `CREATE OR REPLACE TABLE` es mejor que `DROP TABLE` y `CREATE TABLE`: es una sola operación atómica, nadie ve la tabla ausente y puedes volver a la versión anterior.
""")
b.sql("""
CREATE OR REPLACE TABLE b09_resumen COMMENT 'Ventas por mes y categoría' AS
SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, categoria, SUM(importe) AS importe
FROM ventas GROUP BY ALL;
SELECT * FROM b09_resumen ORDER BY mes, categoria LIMIT 5""")
b.md("**Desde archivos.** Primero exportamos los clientes a CSV para tener un archivo de ejemplo:")
b.py('''
ruta_csv = f"{RUTA_DATOS}/b09/clientes_csv"
(spark.table("clientes").select("id_cliente", "ciudad", "segmento").coalesce(1)
 .write.mode("overwrite").option("header", True).csv(ruta_csv))
print("Archivos CSV en", ruta_csv)
''')
b.sql("""
-- En Databricks, con read_files
CREATE OR REPLACE TABLE b09_clientes_csv AS
SELECT * EXCEPT (_rescued_data)
FROM read_files('/Volumes/workspace/curso_analista/datos/b09/clientes_csv/', format => 'csv', header => true)""", dbx=True)
b.md("""
Para otros formatos cambia una palabra: `format => 'parquet'` o `format => 'json'`. También puedes consultar una carpeta sin crear una tabla:

```sql
SELECT * FROM parquet.`/Volumes/workspace/curso_analista/datos/carpeta/`;
```
""")

b.sec("Gestionada o externa", """
La diferencia está en quién controla los **archivos**. Los permisos los controla Unity Catalog en ambos casos{{Unity Catalog managed tables|https://docs.databricks.com/aws/en/tables/managed}}.

```sql
-- Gestionada: sin LOCATION
CREATE TABLE prod.ventas.pedidos AS SELECT * FROM origen;

-- Externa: con LOCATION, dentro de una external location autorizada
CREATE TABLE prod.ventas.pedidos_ext
USING PARQUET
LOCATION 's3://empresa-datos/pedidos/';

-- Externa sobre CSV
CREATE TABLE prod.ventas.tarifas_ext
USING CSV OPTIONS (header 'true', delimiter ';')
LOCATION 's3://empresa-datos/tarifas/';
```

| | Gestionada | Externa |
|---|---|---|
| Se reconoce por | No tiene `LOCATION` | Tiene `LOCATION` |
| `DROP TABLE` | Los datos se eliminan (puedes recuperarla con `UNDROP` durante 7 días) | Los archivos siguen en S3 |
| Formato | Delta o Iceberg | Delta, Parquet, CSV, JSON, Avro, ORC, texto |
| *Predictive optimization* y clustering automático | Sí | No |
| Permiso adicional | Ninguno | `CREATE EXTERNAL TABLE` en la *external location* |
| Úsala cuando | Casi siempre | Otra herramienta escribe o lee esos archivos |

Una tabla externa en CSV o Parquet **no** tiene historial, `UPDATE` ni time travel: eso es de Delta.
""")
b.fig(arbol, "¿Gestionada o externa?", [("Tabla nueva para análisis en Databricks", "Gestionada (Delta)"), ("Otra herramienta escribe los archivos en S3", "Externa"), ("Quieres mantenimiento automático", "Gestionada"), ("Los archivos deben sobrevivir a DROP TABLE", "Externa")])
b.casos("¿tabla externa?",
    ("Un proceso de otra plataforma deja archivos Parquet en S3 cada hora y los sigue usando.", "si", "Ambas plataformas usan los mismos archivos en la ruta que tú controlas."),
    ("Quieres una tabla para tus dashboards y te preocupa el rendimiento.", "no", "La gestionada recibe optimización automática."),
    ("Borraste por error una tabla gestionada hace dos días.", "depende", "Puedes recuperarla con `UNDROP TABLE` si no han pasado 7 días. No hacía falta que fuera externa."))

b.sec("Modificar datos: INSERT, UPDATE, DELETE y MERGE", """
| Sentencia | Qué hace |
|---|---|
| `INSERT INTO` | Agrega filas |
| `INSERT OVERWRITE` | Reemplaza el contenido |
| `UPDATE ... SET ... WHERE` | Cambia filas |
| `DELETE FROM ... WHERE` | Borra filas |
| `MERGE INTO` | Inserta, actualiza o borra según coincidencias |

Cada sentencia es una transacción **ACID** y crea una **versión** nueva. Los lectores ven la versión anterior o la nueva, nunca una a medias.

`TRUNCATE TABLE t` vacía la tabla, pero la conserva. `DROP TABLE t` elimina la tabla.
""")

b.sec("Historial y time travel", """
Delta guarda cada cambio en su registro de transacciones. **`DESCRIBE HISTORY`** responde quién, cuándo y qué{{Work with table history|https://docs.databricks.com/aws/en/tables/history}}:
""")
b.sql("DESCRIBE HISTORY b09_precios")
b.md("""
En Databricks verás también `timestamp`, `userName`, `operationParameters` y `operationMetrics` (filas insertadas, borradas o actualizadas). En la interfaz
está en la pestaña **History** de Catalog Explorer.

**Time travel** consulta una versión anterior:

| Sintaxis | Ejemplo |
|---|---|
| Por versión | `SELECT * FROM t VERSION AS OF 2` o `t@v2` |
| Por fecha | `SELECT * FROM t TIMESTAMP AS OF '2026-12-01 08:00:00'` |
""")
b.sql("""
SELECT 'v0 carga' AS version, COUNT(*) AS filas, SUM(precio) AS suma FROM b09_precios VERSION AS OF 0
UNION ALL SELECT 'v1 sube café', COUNT(*), SUM(precio) FROM b09_precios VERSION AS OF 1
UNION ALL SELECT 'v2 borrado', COUNT(*), SUM(precio) FROM b09_precios VERSION AS OF 2
UNION ALL SELECT 'actual', COUNT(*), SUM(precio) FROM b09_precios""")
b.md("**Comparar versiones** para validar un cambio. `EXCEPT` muestra lo que estaba antes y ya no está, o cambió:")
b.sql("""
SELECT a.id_producto, a.producto, a.precio AS precio_v0, b.precio AS precio_actual,
       CASE WHEN b.id_producto IS NULL THEN 'borrado' ELSE 'cambió' END AS situacion
FROM b09_precios VERSION AS OF 0 a LEFT JOIN b09_precios b ON a.id_producto = b.id_producto
WHERE b.id_producto IS NULL OR a.precio <> b.precio
ORDER BY situacion, a.id_producto""")
b.casos("¿sirve time travel?",
    ("El informe de ayer daba otra cifra y quieres reproducirlo.", "si", "Consulta con `TIMESTAMP AS OF` la hora de ayer."),
    ("Auditoría exige consultar el estado de la tabla de hace 3 años.", "no", "Las versiones caducan. Guarda copias periódicas o una tabla histórica."),
    ("Alguien ejecutó `VACUUM` y pides una versión de hace 20 días.", "no", "`VACUUM` elimina los archivos de versiones antiguas (7 días por defecto). El historial la muestra, pero los datos ya no están."))

b.sec("RESTORE, VACUUM y CLONE", """
* **`RESTORE TABLE t TO VERSION AS OF n`** vuelve la tabla a esa versión. No borra el historial: crea una versión nueva. Requiere el permiso `MODIFY`.
* **`VACUUM t`** elimina de forma definitiva los archivos que ninguna versión reciente usa. La retención por defecto es de **7 días**{{Remove unused data files with vacuum|https://docs.databricks.com/aws/en/tables/operations/vacuum}}.
* **`CREATE TABLE copia DEEP CLONE t`** copia datos y metadatos; **`SHALLOW CLONE`** copia solo los metadatos y usa los archivos originales. Sirve para pruebas.

| Propiedad | Por defecto | Qué controla |
|---|---|---|
| `delta.logRetentionDuration` | 30 días | Cuánto se conserva el historial |
| `delta.deletedFileRetentionDuration` | 7 días | Cuánto se conservan los archivos que ya no se usan |

En la práctica, con los valores por defecto cuenta con **7 días** de time travel. Las versiones recientes del runtime ya bloquean consultas más allá de ese plazo.
""")
b.sql("""
-- Recuperar los equipos borrados sin perder el producto nuevo
INSERT INTO b09_precios
SELECT * FROM b09_precios VERSION AS OF 1 WHERE categoria = 'Equipos';
SELECT categoria, COUNT(*) AS productos FROM b09_precios GROUP BY categoria ORDER BY categoria""")
b.sql("""
-- Volver por completo a la versión 1: se pierde también el producto nuevo
RESTORE TABLE b09_precios TO VERSION AS OF 1;
SELECT COUNT(*) AS filas, COUNT_IF(id_producto = 'P21') AS producto_nuevo FROM b09_precios""")
b.casos("¿RESTORE?",
    ("Un `UPDATE` sin `WHERE` cambió toda la tabla hace 10 minutos y no hubo más cambios.", "si", "Es la forma más rápida de volver al estado anterior."),
    ("Tras el error entraron 5000 pedidos nuevos y válidos.", "depende", "`RESTORE` también los quitaría. Recupera solo las filas dañadas con `MERGE` o `INSERT` desde la versión anterior."),
    ("La tabla es externa en formato CSV.", "no", "No es Delta: no tiene versiones."))

b.consejos(["Usa tablas gestionadas por defecto.", "Usa `CREATE OR REPLACE` en lugar de borrar y crear.", "Revisa `DESCRIBE HISTORY` antes de un `RESTORE`.", "Ejecuta un `SELECT` con el mismo `WHERE` antes de un `DELETE`."],
    ["Creer que `VACUUM` acelera las consultas: solo libera almacenamiento.", "Contar con time travel como copia de seguridad a largo plazo.", "Pensar que `DROP` de una tabla externa borra S3.", "Usar `RESTORE` sin mirar los cambios válidos posteriores."],
    ["`LOCATION` en el `CREATE TABLE` indica tabla **externa**.", "*Atomically replace, keep history* = `CREATE OR REPLACE TABLE`.", "Time travel que falla después de `VACUUM`: los archivos ya no existen.", "`DESCRIBE HISTORY` audita; `VERSION AS OF` consulta; `RESTORE` revierte."])

b.resuelto("🟢", "¿Cuántas versiones?", "Muestra las operaciones de `b09_resumen`.", "Una tabla recién creada con CTAS tiene la versión 0. Si repites la celda de creación, `CREATE OR REPLACE` agrega versiones.", "DESCRIBE HISTORY b09_resumen")
b.resuelto("🟡", "Precio antes y después", "Precio promedio por categoría en la versión 0 y en la actual.", "Se consulta la misma tabla dos veces, con y sin `VERSION AS OF`.",
    "SELECT a.categoria, ROUND(AVG(a.precio)) AS v0, ROUND(AVG(b.precio)) AS actual\nFROM b09_precios VERSION AS OF 0 a LEFT JOIN b09_precios b ON a.id_producto = b.id_producto\nGROUP BY a.categoria ORDER BY a.categoria")
b.resuelto("🔴", "Actualizar con MERGE", "Aplica estos cambios: `P01` pasa a 40000 y `P30` es un producto nuevo.", "`MERGE` actualiza lo que existe e inserta lo que falta, en una sola transacción.",
    """
MERGE INTO b09_precios t
USING (SELECT * FROM VALUES ('P01', 'Café en grano 500 g', 'Café', 40000), ('P30', 'Termo', 'Hogar', 60000)
       AS c(id_producto, producto, categoria, precio)) c
ON t.id_producto = c.id_producto
WHEN MATCHED THEN UPDATE SET precio = c.precio
WHEN NOT MATCHED THEN INSERT *;
SELECT id_producto, producto, precio FROM b09_precios WHERE id_producto IN ('P01', 'P30') ORDER BY id_producto""")
b.resuelto("🟣", "Clonar para probar", "Crea una copia de `b09_precios`, prueba una subida de 5 % y compara sin tocar la original.",
    "En Databricks puedes usar `DEEP CLONE` o `SHALLOW CLONE`. Aquí usamos CTAS, que funciona en cualquier motor. Al final se borra la copia.",
    """
CREATE OR REPLACE TABLE b09_prueba AS SELECT * FROM b09_precios;
UPDATE b09_prueba SET precio = ROUND(precio * 1.05);
SELECT ROUND(SUM(o.precio)) AS original, ROUND(SUM(p.precio)) AS prueba
FROM b09_precios o JOIN b09_prueba p USING (id_producto);
DROP TABLE b09_prueba""")

b.ejercicio("m1", "Una tabla con CTAS", "Crea la tabla `b09_resumen` con una fila por `region` y las columnas `region`, `pedidos` (distintos) e `importe`. La vista `r_m1` debe leer esa tabla.", ["`CREATE OR REPLACE TABLE ... AS SELECT`."],
"CREATE OR REPLACE TABLE b09_resumen AS\nSELECT region, COUNT(DISTINCT id_pedido) AS pedidos, SUM(importe) AS importe FROM ventas GROUP BY region;\nCREATE OR REPLACE TEMP VIEW r_m1 AS SELECT region, pedidos, importe FROM b09_resumen")
b.ejercicio("m2", "Lo que se borró", "Productos de la versión 1 de `b09_precios` que no están en la versión 2. Columnas: `id_producto`, `producto`.", ["`VERSION AS OF 1` y `VERSION AS OF 2`.", "`EXCEPT` o `LEFT ANTI JOIN`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT id_producto, producto FROM b09_precios VERSION AS OF 1\nEXCEPT SELECT id_producto, producto FROM b09_precios VERSION AS OF 2")
b.ejercicio("m3", "Conteo por versión", "Filas de `b09_precios` en las versiones 0, 1, 2 y 3. Columnas: `version`, `filas`.", ["Cuatro consultas unidas con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT 0 AS version, COUNT(*) AS filas FROM b09_precios VERSION AS OF 0\nUNION ALL SELECT 1, COUNT(*) FROM b09_precios VERSION AS OF 1\nUNION ALL SELECT 2, COUNT(*) FROM b09_precios VERSION AS OF 2\nUNION ALL SELECT 3, COUNT(*) FROM b09_precios VERSION AS OF 3")
b.ejercicio("d1", "Impacto de la actualización", "Diferencia de precio entre la versión 1 y la 0 para los productos que cambiaron. Columnas: `id_producto`, `diferencia`.", ["Une las dos versiones por `id_producto`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT n.id_producto, n.precio - v.precio AS diferencia\nFROM b09_precios VERSION AS OF 1 n JOIN b09_precios VERSION AS OF 0 v ON n.id_producto = v.id_producto\nWHERE n.precio <> v.precio")
b.ejercicio("d2", "Recuperar sin perder lo nuevo", """Sin usar `RESTORE`, define una vista con el contenido que debería tener `b09_precios`: todo lo de la versión 3 más los productos borrados en la versión 2. Columnas: `id_producto`,
`producto`, `precio`.""", ["Versión 3 `UNION ALL` lo que está en la versión 1 y no en la 3."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT id_producto, producto, precio FROM b09_precios VERSION AS OF 3\nUNION ALL\nSELECT a.id_producto, a.producto, a.precio FROM b09_precios VERSION AS OF 1 a\nLEFT ANTI JOIN b09_precios VERSION AS OF 3 b ON a.id_producto = b.id_producto")
b.ejercicio("s1", "Diferencias completas", """Compara la versión 0 con la 3 y clasifica cada producto como `agregado`, `borrado`, `modificado` o `igual`. Columnas: `situacion`, `productos`.""", ["`FULL OUTER JOIN` entre las dos versiones."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
SELECT CASE WHEN a.id_producto IS NULL THEN 'agregado' WHEN b.id_producto IS NULL THEN 'borrado'
            WHEN a.precio <> b.precio THEN 'modificado' ELSE 'igual' END AS situacion, COUNT(*) AS productos
FROM b09_precios VERSION AS OF 0 a FULL OUTER JOIN b09_precios VERSION AS OF 3 b ON a.id_producto = b.id_producto
GROUP BY ALL""")
b.ejercicio("s2", "Decide la recuperación", """Para cada situación elige `RESTORE`, `INSERT desde versión`, `UNDROP` o `No es posible`. Columnas: `caso`, `accion`.

1. Un `DELETE` erróneo hace 5 minutos; nadie más escribió.
2. Un `DELETE` erróneo hace 3 horas; después entraron pedidos válidos.
3. `DROP TABLE` de una tabla gestionada, ayer.
4. Un cambio de hace 40 días en una tabla con retención por defecto y `VACUUM` diario.""", ["Piensa si hay cambios válidos posteriores y si los archivos aún existen."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT * FROM VALUES (1, 'RESTORE'), (2, 'INSERT desde versión'), (3, 'UNDROP'), (4, 'No es posible') AS t(caso, accion)")

q = b.q
q("Crear tablas", "¿Qué sentencia rehace una tabla en una sola operación atómica y conserva su historial?", ("CREATE OR REPLACE TABLE", "Reemplaza y mantiene las versiones."), ("DROP TABLE y luego CREATE TABLE", "Son dos operaciones y se pierde el historial."), ("CREATE TABLE IF NOT EXISTS", "No hace nada si ya existe."), ("TRUNCATE TABLE", "Solo la vacía."))
q("Crear tablas", "¿Qué hace un CTAS?", ("Crea una tabla y la carga con una consulta", "Hereda nombres y tipos del SELECT."), ("Crea una vista a partir de una tabla", "Eso es CREATE VIEW."), ("Copia permisos entre tablas", "No copia permisos."), ("Convierte una tabla a CSV", "No exporta."))
q("Crear tablas", "Ejecutas `CREATE TABLE IF NOT EXISTS t AS SELECT ...` y t ya existe con datos. ¿Qué pasa?", ("No cambia nada", "La sentencia se omite."), ("Se reemplazan los datos", "Eso es CREATE OR REPLACE."), ("Se agregan las filas nuevas", "Eso es INSERT INTO."), ("Se produce un error", "IF NOT EXISTS lo evita."))
q("Crear tablas", "¿Qué formato usa Databricks por defecto al crear una tabla gestionada?", ("Delta", "No hace falta indicarlo."), ("CSV", "Hay que indicarlo y solo sirve en externas."), ("Parquet", "Delta usa Parquet por dentro, pero agrega el registro."), ("JSON", "No es el formato por defecto."))
q("Gestionadas y externas", "¿Qué tipo de tabla crea esta sentencia?", ("Externa", "LOCATION indica una ruta controlada por ti."), ("Gestionada", "No llevaría LOCATION."), ("Temporal", "No dice TEMPORARY."), ("Vista materializada", "Es CREATE TABLE."),
  codigo="CREATE TABLE prod.ventas.tarifas\nUSING CSV OPTIONS (header 'true')\nLOCATION 's3://empresa/tarifas/';")
q("Gestionadas y externas", "Eliminas una tabla externa y vuelves a crearla con la misma LOCATION. ¿Qué encuentras?", ("Los mismos datos", "Los archivos nunca se borraron."), ("Una tabla vacía", "Los archivos siguen allí."), ("Un error permanente", "Se puede volver a registrar."), ("Solo el esquema, sin filas", "También están los datos."))
q("Gestionadas y externas", "¿Qué ventaja ofrecen las tablas gestionadas frente a las externas?", ("Mantenimiento automático con predictive optimization", "Solo aplica a las gestionadas."), ("Aceptan archivos escritos por cualquier programa", "Es el caso de las externas."), ("No necesitan permisos", "Los permisos aplican siempre."), ("Los archivos sobreviven a DROP TABLE", "Eso ocurre en las externas."))
q("Gestionadas y externas", "Borraste una tabla gestionada ayer. ¿Cómo la recuperas?", ("UNDROP TABLE", "Funciona dentro del plazo de 7 días."), ("RESTORE TABLE ... TO VERSION AS OF 0", "La tabla ya no existe."), ("VACUUM", "Elimina archivos."), ("DESCRIBE HISTORY", "Solo consulta."))
q("Gestionadas y externas", "¿Cuál de estas tablas NO admite time travel?", ("Una tabla externa en CSV", "Solo Delta (o Iceberg) guarda versiones."), ("Una tabla gestionada Delta", "Lo admite."), ("Una tabla externa Delta", "Lo admite."), ("Una tabla creada con CTAS", "Es Delta por defecto."))
q("Modificar", "¿Qué sentencia inserta las filas nuevas y actualiza las existentes a la vez?", ("MERGE INTO", "Compara por la llave."), ("INSERT INTO", "Solo agrega."), ("UPDATE", "Solo cambia las existentes."), ("COPY INTO", "Carga archivos."))
q("Modificar", "¿Qué diferencia hay entre TRUNCATE y DROP?", ("TRUNCATE vacía la tabla; DROP la elimina", "Tras TRUNCATE la tabla sigue existiendo."), ("TRUNCATE elimina la tabla; DROP la vacía", "Es al contrario."), ("Ninguna, son sinónimos", "Son distintos."), ("TRUNCATE solo borra columnas", "Borra filas."))
q("Modificar", "Mientras se ejecuta un UPDATE largo, otra persona consulta la tabla Delta. ¿Qué ve?", ("La última versión confirmada", "Las transacciones son ACID."), ("Una mezcla de filas nuevas y antiguas", "No hay lecturas parciales."), ("Un error hasta que termine", "Los lectores no se bloquean."), ("Una tabla vacía", "Ve la versión anterior."))
q("Historial", "¿Qué sentencia muestra quién modificó una tabla y cuándo?", ("DESCRIBE HISTORY t", "Lista versiones, usuarios y operaciones."), ("DESCRIBE EXTENDED t", "Muestra propiedades."), ("SHOW GRANTS ON t", "Muestra permisos."), ("SHOW COLUMNS IN t", "Lista columnas."))
q("Historial", "¿Cómo consultas la versión 3 de una tabla?", ("SELECT * FROM t VERSION AS OF 3", "También t@v3."), ("SELECT VERSION 3 FROM t", "No es sintaxis válida."), ("RESTORE t TO 3", "Modifica la tabla."), ("SELECT * FROM t LIMIT 3", "Devuelve tres filas."))
q("Historial", "Necesitas reproducir un informe con los datos del 1 de diciembre a las 8:00. ¿Qué usas?", ("TIMESTAMP AS OF '2026-12-01 08:00:00'", "Consulta el estado en ese momento."), ("WHERE fecha = '2026-12-01'", "Filtra filas, no versiones."), ("VACUUM con retención de 8 horas", "Borra archivos."), ("ORDER BY timestamp DESC", "Solo ordena."))
q("Historial", "¿Cómo encuentras las filas que estaban en la versión 5 y ya no están?", ("Versión 5 EXCEPT versión actual", "Resta el estado actual al anterior."), ("Versión actual EXCEPT versión 5", "Muestra lo agregado."), ("Versión 5 UNION versión actual", "Une todo."), ("Versión 5 INTERSECT versión actual", "Muestra lo común."))
q("RESTORE", "¿Qué hace RESTORE TABLE t TO VERSION AS OF 2 con el historial?", ("Agrega una versión nueva y lo conserva", "Puedes deshacer el RESTORE."), ("Borra las versiones posteriores", "Siguen en el historial."), ("Reinicia el historial en cero", "No se reinicia."), ("Mueve la tabla a otro esquema", "No la mueve."))
q("RESTORE", "¿Qué permiso se necesita para ejecutar RESTORE?", ("MODIFY", "Cambia los datos de la tabla."), ("BROWSE", "Solo permite descubrir."), ("SELECT", "Solo permite leer."), ("CREATE CATALOG", "No tiene relación."))
q("RESTORE", "Un DELETE erróneo ocurrió antes de que entraran pedidos válidos. ¿Cuál es la mejor recuperación?", ("Insertar las filas borradas desde la versión anterior", "Conserva los pedidos nuevos."), ("RESTORE a la versión anterior al borrado", "Quita también los pedidos nuevos."), ("Volver a crear la tabla vacía", "Pierde todo."), ("Ejecutar VACUUM de inmediato", "Elimina la posibilidad de recuperar."))
q("VACUUM", "Una consulta con time travel falla por archivos inexistentes. ¿Causa más probable?", ("VACUUM eliminó los archivos de esa versión", "Superaron la retención."), ("OPTIMIZE cambió el nombre de la tabla", "No cambia nombres."), ("El usuario no tiene permiso MODIFY", "Para leer basta SELECT."), ("El warehouse es serverless", "No tiene relación."))
q("VACUUM", "¿Cuál es la retención por defecto de los archivos que VACUUM puede eliminar?", ("7 días", "deletedFileRetentionDuration."), ("24 horas", "Es más corta que el valor por defecto."), ("30 días", "Es la del registro de transacciones."), ("1 año", "Es mayor."))
q("VACUUM", "¿Para qué sirve VACUUM?", ("Para liberar almacenamiento", "Elimina archivos sin uso."), ("Para acelerar las lecturas", "Eso hace OPTIMIZE."), ("Para borrar filas con nulos", "No toca filas actuales."), ("Para vaciar la caché", "No tiene relación."))
q("CLONE", "¿Qué copia un SHALLOW CLONE?", ("Solo los metadatos; usa los archivos originales", "Es rápido y barato para pruebas."), ("Datos y metadatos completos", "Eso es DEEP CLONE."), ("Solo los permisos", "No copia permisos."), ("Solo las primeras 1000 filas", "No es una muestra."))
q("Crear tablas", "Una carpeta de S3 tiene archivos Parquet. ¿Cómo creas una tabla gestionada con esos datos?", ("CTAS con read_files y format 'parquet'", "Copia los datos a una tabla Delta gestionada."), ("CREATE TABLE con LOCATION a la carpeta", "Crea una externa."), ("CREATE VIEW con LOCATION", "No es sintaxis válida."), ("DESCRIBE parquet y guardar", "DESCRIBE solo lee."))
q("Historial", "Quieres validar que la carga de anoche insertó las filas esperadas. ¿Dónde miras primero?", ("operationMetrics en DESCRIBE HISTORY", "Muestra las filas insertadas por operación."), ("La lista de permisos de la tabla", "No muestra filas."), ("El perfil del usuario", "No muestra cargas."), ("El tamaño del warehouse", "No muestra cargas."))
b.glosario(("Viaje en el tiempo", "Time travel", "Consultar versiones anteriores"), ("Registro de transacciones", "Transaction log", "Historial interno de Delta"), ("Retención", "Retention", "Tiempo que se conservan archivos o historial"),
    ("Clon profundo / superficial", "Deep / shallow clone", "Copia completa / copia de metadatos"), ("Ubicación externa", "External location", "Ruta de S3 autorizada en Unity Catalog"), ("Atómico", "Atomic", "Ocurre completo o no ocurre"))
b.resumen("Sin LOCATION: gestionada. Con LOCATION: externa.", "CREATE OR REPLACE es atómico y conserva el historial.", "DESCRIBE HISTORY audita, VERSION AS OF consulta, RESTORE revierte.",
    "Con valores por defecto cuenta con 7 días de time travel.", "VACUUM libera espacio y elimina versiones antiguas; no acelera consultas.")
