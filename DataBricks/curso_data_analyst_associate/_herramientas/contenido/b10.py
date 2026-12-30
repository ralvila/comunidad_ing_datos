from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(10, "vistas", "Vistas, vistas dinámicas, vistas materializadas y streaming tables",
    "Elegir el objeto adecuado para reutilizar lógica, proteger datos, acelerar tableros y procesar datos que llegan",
    "decidir entre vista, vista dinámica, vista materializada, streaming table y tabla, y crear cada una.",
    ["Crear **vistas** y **vistas temporales**.", "Proteger datos con una **vista dinámica**.", "Acelerar un tablero con una **vista materializada** y programar su actualización.",
     "Explicar cuándo usar una **streaming table**.", "Comparar los cuatro objetos."],
    ["Vistas y vistas temporales.", "Vistas dinámicas.", "Vistas materializadas.", "Streaming tables.", "Comparación."],
    {4: "beneficios de vistas materializadas, streaming tables y vistas dinámicas", 9: "proteger datos personales"})

b.sec("Vistas y vistas temporales", """
Una **vista** es una consulta guardada con nombre. **No almacena datos**: cada lectura ejecuta la consulta y muestra los datos actuales{{What is a view?|https://docs.databricks.com/aws/en/views/}}.

| | Vista | Vista temporal | CTE |
|---|---|---|---|
| Dónde vive | En un esquema de Unity Catalog | En tu sesión | En una consulta |
| Quién la usa | Quien tenga `SELECT` | Solo tú | Solo esa consulta |
| Para qué | Reutilizar y gobernar lógica | Pasos intermedios | Ordenar el código |

Una vista también **limita lo que se comparte**: con `SELECT` sobre la vista, un usuario no necesita permiso sobre las tablas que hay detrás (sí necesita `USE CATALOG` y `USE SCHEMA` donde está la vista).
""")
b.sql("""
CREATE OR REPLACE VIEW b10_ventas_mes COMMENT 'Importe por mes y región' AS
SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, region, SUM(importe) AS importe,
       COUNT(DISTINCT id_pedido) AS pedidos
FROM ventas GROUP BY ALL;
SELECT * FROM b10_ventas_mes WHERE mes = '2026-06-01' ORDER BY importe DESC""")
b.limpiar("DROP VIEW IF EXISTS b10_ventas_mes", "DROP VIEW IF EXISTS b10_clientes_seguros", "DROP TABLE IF EXISTS b10_mv", "DROP TABLE IF EXISTS b10_lecturas", "DROP TABLE IF EXISTS b10_permisos")
b.casos("¿una vista?",
    ("La definición de \"venta válida\" se repite en 15 consultas.", "si", "Un solo lugar para corregirla."),
    ("Un tablero tarda 2 minutos porque la vista une cinco tablas enormes.", "no", "Una vista no acelera: recalcula cada vez. Prueba una vista materializada."),
    ("Necesitas un resultado intermedio solo para tu notebook de hoy.", "depende", "Una vista funciona, pero una temporal o una CTE no deja objetos en el catálogo."))

b.sec("Vistas dinámicas: el resultado depende de quién consulta", """
Una **vista dinámica** usa funciones que conocen al usuario{{Create a dynamic view|https://docs.databricks.com/aws/en/views/dynamic}}:

| Función | Devuelve |
|---|---|
| `current_user()` o `session_user()` | El correo de quien consulta |
| `is_account_group_member('grupo')` | Verdadero si pertenece al grupo de la cuenta |

Sirve para **ocultar columnas** y **filtrar filas**:

```sql
CREATE OR REPLACE VIEW clientes_seguros AS
SELECT id_cliente, segmento, ciudad,
       CASE WHEN is_account_group_member('servicio_cliente') THEN email ELSE '***' END AS email
FROM clientes
WHERE is_account_group_member('gerencia') OR ciudad = 'Medellín';
```

Alternativa en Unity Catalog: **filtros de fila y máscaras de columna** sobre la propia tabla (Bloque 19). La vista protege solo a quien entra por la vista; el filtro de fila protege la tabla para todos.
""")
b.md("Como los grupos son de la cuenta, aquí simulamos la regla con una tabla de permisos:")
b.sql("""
CREATE OR REPLACE TABLE b10_permisos AS SELECT current_user() AS usuario, 'Medellín' AS ciudad, false AS ve_email;
CREATE OR REPLACE VIEW b10_clientes_seguros AS
SELECT c.id_cliente, c.segmento, c.ciudad, IF(p.ve_email, c.email, regexp_replace(c.email, '^[^@]+', '***')) AS email
FROM clientes c JOIN b10_permisos p ON p.usuario = current_user() AND c.ciudad = p.ciudad;
SELECT * FROM b10_clientes_seguros ORDER BY id_cliente LIMIT 3""")

b.sec("Vistas materializadas: resultados ya calculados", """
Una **vista materializada** (MV) **guarda** el resultado y lo actualiza. Los tableros leen datos ya calculados{{Use materialized views in Databricks SQL|https://docs.databricks.com/aws/en/views/materialized}}.

```sql
CREATE OR REPLACE MATERIALIZED VIEW ventas_diarias_mv
SCHEDULE EVERY 1 HOUR              -- o: TRIGGER ON UPDATE
COMMENT 'Alimenta el tablero comercial'
AS SELECT fecha, region, SUM(importe) AS importe FROM ventas GROUP BY fecha, region;

REFRESH MATERIALIZED VIEW ventas_diarias_mv;      -- actualización manual
```

* Cuando es posible, la actualización es **incremental**: procesa solo los cambios.
* Entre actualizaciones, los datos pueden estar **atrasados**.
* `TRIGGER ON UPDATE` la actualiza cuando cambian las tablas de origen.
* Se crea desde un SQL warehouse **pro o serverless** con Unity Catalog. La actualización usa cómputo serverless.
* No puedes hacer `INSERT` ni `UPDATE` sobre ella: su contenido sale de la consulta.
""")
b.sql("""
CREATE OR REPLACE MATERIALIZED VIEW ventas_diarias_mv AS
SELECT fecha, region, SUM(importe) AS importe FROM ventas GROUP BY fecha, region""", dbx=True)
b.md("Para ver la idea en cualquier motor, comparamos una vista (siempre actual) con un resultado guardado (se atrasa hasta que lo actualizas):")
b.sql("""
CREATE OR REPLACE TABLE b10_lecturas AS SELECT * FROM VALUES (1, 20.5), (2, 21.0) AS t(sensor, valor);
CREATE OR REPLACE TEMP VIEW lecturas_v AS SELECT COUNT(*) AS n, AVG(valor) AS media FROM b10_lecturas;
CREATE OR REPLACE TABLE b10_mv AS SELECT COUNT(*) AS n, AVG(valor) AS media FROM b10_lecturas;
INSERT INTO b10_lecturas VALUES (3, 30.0);
SELECT 'vista' AS objeto, n, ROUND(media, 2) AS media FROM lecturas_v
UNION ALL SELECT 'resultado guardado', n, ROUND(media, 2) FROM b10_mv""")
b.casos("¿vista materializada?",
    ("Un tablero ejecuta 500 veces al día la misma agregación costosa sobre datos que cambian cada hora.", "si", "Se calcula una vez por hora y se lee ya resuelta."),
    ("El tablero debe reflejar cada cambio al instante.", "no", "La MV puede ir atrasada. Usa una vista o la tabla."),
    ("Cada usuario ve filas distintas según su grupo.", "no", "La MV guarda un solo resultado. Usa una vista dinámica o filtros de fila."))

b.sec("Streaming tables: datos que llegan sin parar", """
Una **streaming table** procesa **cada fila nueva una sola vez** y la agrega. Está pensada para ingesta incremental: archivos nuevos, Kafka, sensores{{Use streaming tables in Databricks SQL|https://docs.databricks.com/aws/en/tables/streaming}}.

```sql
CREATE OR REFRESH STREAMING TABLE lecturas_bronce
SCHEDULE EVERY 1 HOUR
AS SELECT *, _metadata.file_name AS archivo
FROM STREAM read_files('/Volumes/workspace/curso_analista/datos/sensores/', format => 'json');
```

* La palabra **`STREAM`** indica que se leen solo los datos nuevos.
* No recalcula el pasado: si cambias la consulta, solo afecta a las filas futuras, salvo que hagas una actualización completa.
* Combinación habitual: **streaming table** para ingerir, **vista materializada** para agregar y alimentar el tablero.
""")
b.fig(flujo, "Combinación habitual en Databricks SQL.", ["Archivos o Kafka", "Streaming table", "Vista materializada", "Dashboard"], colores=None,
      detalle=["datos nuevos", "cada fila una vez", "agregado ya calculado", "lectura rápida"])
b.casos("¿streaming table?",
    ("Sensores envían archivos JSON cada minuto y solo se agregan.", "si", "Es ingesta incremental de datos que solo crecen."),
    ("Un resumen mensual debe corregirse cuando cambian pedidos antiguos.", "no", "Necesitas recalcular el pasado: usa una vista materializada."),
    ("El origen es un CSV que se reemplaza completo cada día con el mismo nombre.", "no", "La streaming table espera datos que se agregan. Usa `CREATE OR REPLACE TABLE`."))

b.sec("Comparación", """
| | Vista | Vista dinámica | Vista materializada | Streaming table |
|---|---|---|---|---|
| Guarda datos | No | No | Sí | Sí |
| Actualidad | Inmediata | Inmediata | Según la actualización | Según la actualización |
| Procesa | Todo, en cada lectura | Todo, en cada lectura | Resultado completo, incremental si puede | Solo filas nuevas |
| Beneficio principal | Reutilizar lógica | Seguridad por usuario | Tableros rápidos | Ingesta incremental |
| Escritura directa | No | No | No | La alimenta su consulta |
""")
b.fig(arbol, "¿Qué objeto necesito?", [("Reutilizar una definición, siempre actual", "Vista"), ("Que cada grupo vea datos distintos", "Vista dinámica"), ("Un tablero rápido sobre agregaciones costosas", "Vista materializada"), ("Ingerir archivos o eventos nuevos", "Streaming table"), ("Un paso intermedio de mi sesión", "Vista temporal")])

b.consejos(["Empieza con una vista. Pasa a materializada cuando el tiempo o el costo lo justifiquen.", "Programa la actualización según la frescura que el negocio necesita.", "Comenta las vistas: Genie y tus colegas usan esos comentarios.", "Da `SELECT` sobre la vista, no sobre las tablas con datos sensibles."],
    ["Creer que una vista normal acelera las consultas.", "Usar una MV cuando se exige el dato del instante.", "Usar una streaming table para datos que se corrigen hacia atrás.", "Encadenar diez vistas y perder el control de qué se ejecuta."],
    ["*Precomputed*, *BI dashboard*, *aggregations* → **materialized view**.", "*Append-only*, *IoT*, *process each record once* → **streaming table**.", "*Different users see different rows* → **dynamic view** o filtro de fila.", "Las MV se crean con un warehouse **pro o serverless**."])

b.resuelto("🟢", "Vista de pedidos cancelados", "Crea una vista temporal con los pedidos cancelados y cuenta sus filas.", "Una vista temporal desaparece al cerrar la sesión y no necesita permisos sobre el esquema.",
    "CREATE OR REPLACE TEMP VIEW cancelados AS SELECT * FROM pedidos WHERE estado = 'cancelado';\nSELECT COUNT(*) AS filas FROM cancelados")
b.resuelto("🟡", "Una vista que oculta columnas", "Crea una vista temporal de clientes sin nombre, correo ni teléfono, y cuenta los clientes por segmento.", "La forma más simple de proteger una columna es no incluirla. `SELECT * EXCEPT` lo hace en una línea.",
    "CREATE OR REPLACE TEMP VIEW clientes_publica AS SELECT * EXCEPT (nombre, email, telefono) FROM clientes;\nSELECT segmento, COUNT(*) AS clientes FROM clientes_publica GROUP BY segmento ORDER BY segmento")
b.resuelto("🔴", "Vista sobre vista", "Con `b10_ventas_mes`, calcula la participación de cada región en junio de 2026.", "La vista ya resolvió la agregación. La consulta solo agrega el porcentaje.",
    "SELECT region, importe, ROUND(100 * importe / SUM(importe) OVER (), 1) AS pct\nFROM b10_ventas_mes WHERE mes = '2026-06-01' ORDER BY importe DESC")
b.resuelto("🟣", "¿Cuánto se atrasó?", "Un resultado se guardó con las ventas hasta el 31 de mayo de 2026. Calcula cuánto importe le falta frente a la vista actual.", "Es el control que harías sobre una vista materializada: comparar su contenido con el origen.",
    """
WITH guardado AS (SELECT SUM(importe) AS importe, MAX(fecha) AS hasta FROM ventas WHERE fecha <= '2026-05-31'),
actual AS (SELECT SUM(importe) AS importe, MAX(fecha) AS hasta FROM ventas)
SELECT g.hasta AS guardado_hasta, a.hasta AS actual_hasta, a.importe - g.importe AS falta FROM guardado g CROSS JOIN actual a""")

b.ejercicio("m1", "Vista de ventas por tienda", "Crea la vista `r_m1` con `tienda`, `pedidos` (distintos) e `importe` por tienda.", ["Es una vista temporal con `GROUP BY`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT tienda, COUNT(DISTINCT id_pedido) AS pedidos, SUM(importe) AS importe FROM ventas GROUP BY tienda")
b.ejercicio("m2", "Elige el objeto", """Usa `vista`, `vista dinámica`, `vista materializada`, `streaming table` o `vista temporal`. Columnas: `caso`, `objeto`.

1. Un tablero lento con agregaciones que toleran una hora de atraso.
2. Un paso intermedio que solo usarás en esta sesión.
3. Registros de aplicaciones que llegan cada minuto.
4. Una definición de cliente activo compartida, siempre actual.
5. Cada gerente debe ver solo su región.""", ["Repasa la tabla de comparación."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'vista materializada'), (2, 'vista temporal'), (3, 'streaming table'), (4, 'vista'), (5, 'vista dinámica')\n  AS t(caso, objeto)")
b.ejercicio("m3", "Correo parcialmente oculto", "Vista con `id_cliente` y el correo con solo la primera letra visible antes de la arroba, por ejemplo `a***@correo.co`. Columnas: `id_cliente`, `email`.", ["`CONCAT(LEFT(email, 1), '***@', SPLIT_PART(email, '@', 2))`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT id_cliente, CONCAT(LEFT(email, 1), '***@', SPLIT_PART(email, '@', 2)) AS email FROM clientes")
b.ejercicio("d1", "Filas según el usuario", """La tabla de reglas dice qué región ve cada usuario. Construye el resultado para `ana@andina.co`: importe por región permitida. Columnas: `region`, `importe`.

```sql
SELECT * FROM VALUES ('ana@andina.co', 'Centro'), ('ana@andina.co', 'Caribe'), ('luis@andina.co', 'Pacífico') AS t(usuario, region)
```""", ["Une `ventas` con las reglas filtradas por usuario.", "En una vista real usarías `current_user()`."],
"""
CREATE OR REPLACE TEMP VIEW r_d1 AS
WITH reglas AS (SELECT * FROM VALUES ('ana@andina.co', 'Centro'), ('ana@andina.co', 'Caribe'),
                ('luis@andina.co', 'Pacífico') AS t(usuario, region))
SELECT v.region, SUM(v.importe) AS importe FROM ventas v JOIN reglas r ON v.region = r.region
WHERE r.usuario = 'ana@andina.co' GROUP BY v.region""")
b.ejercicio("d2", "Actualización incremental a mano", """Un agregado guardado contiene las ventas por categoría hasta el 2026-05-31. Actualízalo sin recalcular el pasado: suma lo guardado más lo nuevo. Columnas: `categoria`, `importe`.""",
["Una CTE con lo guardado (`fecha <= '2026-05-31'`) y otra con lo nuevo.", "`UNION ALL` y vuelve a sumar."],
"""
CREATE OR REPLACE TEMP VIEW r_d2 AS
WITH guardado AS (SELECT categoria, SUM(importe) AS importe FROM ventas WHERE fecha <= '2026-05-31' GROUP BY categoria),
nuevo AS (SELECT categoria, SUM(importe) AS importe FROM ventas WHERE fecha > '2026-05-31' GROUP BY categoria)
SELECT categoria, SUM(importe) AS importe FROM (SELECT * FROM guardado UNION ALL SELECT * FROM nuevo) GROUP BY categoria""")
b.ejercicio("s1", "Solo archivos nuevos", """Simula una streaming table. Ya se procesó hasta el pedido 1100. Muestra por `estado` cuántos pedidos **nuevos** hay y el primer `id_pedido` nuevo de cada uno. Columnas: `estado`, `nuevos`, `primero`.""",
["El punto de control es el mayor `id_pedido` procesado."], "CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT estado, COUNT(*) AS nuevos, MIN(id_pedido) AS primero FROM pedidos WHERE id_pedido > 1100 GROUP BY estado")
b.ejercicio("s2", "¿Vale la pena materializar?", """Con los datos, calcula los segundos de cómputo diarios como vista (`ejecuciones * seg_consulta`) y como MV (`actualizaciones * seg_consulta + ejecuciones * 1`). Recomienda `materializar` si la MV usa
menos de la mitad del tiempo; si no, `vista`. Columnas: `tablero`, `seg_vista`, `seg_mv`, `recomendacion`.

```sql
SELECT * FROM VALUES ('comercial', 500, 40, 24), ('rrhh', 10, 5, 24), ('logistica', 60, 90, 48)
AS t(tablero, ejecuciones, seg_consulta, actualizaciones)
```""", ["Compara `seg_mv < seg_vista / 2`."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
WITH c AS (SELECT tablero, ejecuciones * seg_consulta AS seg_vista, actualizaciones * seg_consulta + ejecuciones AS seg_mv
           FROM VALUES ('comercial', 500, 40, 24), ('rrhh', 10, 5, 24), ('logistica', 60, 90, 48)
           AS t(tablero, ejecuciones, seg_consulta, actualizaciones))
SELECT *, CASE WHEN seg_mv < seg_vista / 2 THEN 'materializar' ELSE 'vista' END AS recomendacion FROM c""")

q = b.q
q("Vistas", "¿Qué almacena una vista normal?", ("La definición de la consulta", "Los datos se leen al consultarla."), ("Una copia de los datos", "Eso es una vista materializada."), ("Los permisos de la tabla", "No los almacena."), ("Las estadísticas de uso", "No las almacena."))
q("Vistas", "¿Quién puede usar una vista temporal?", ("Solo la sesión que la creó", "Desaparece al cerrarla."), ("Todo el metastore", "No se registra en Unity Catalog."), ("Quien tenga SELECT en el esquema", "No pertenece a un esquema."), ("Solo los administradores", "La usa quien la creó."))
q("Vistas", "Un analista tiene SELECT sobre una vista, pero no sobre la tabla de origen. ¿Puede consultar la vista?", ("Sí, le basta la vista", "También necesita USE CATALOG y USE SCHEMA donde está la vista."), ("No, siempre necesita SELECT en la tabla", "Ese es el beneficio de la vista."), ("Solo si la vista está certificada", "No influye."), ("Solo desde un warehouse classic", "No influye."))
q("Vistas", "Actualizas la tabla de origen de una vista normal. ¿Qué muestra la vista?", ("Los datos actualizados", "Se ejecuta en cada lectura."), ("Los datos antiguos hasta un REFRESH", "Eso ocurre con las materializadas."), ("Un error de versión", "No falla."), ("Una mezcla de versiones", "Lee una versión consistente."))
q("Dinámicas", "¿Qué función comprueba si el usuario pertenece a un grupo de la cuenta?", ("is_account_group_member()", "Es la recomendada con Unity Catalog."), ("current_catalog()", "Devuelve el catálogo activo."), ("has_schema()", "No existe para esto."), ("user_group_count()", "No existe."))
q("Dinámicas", "¿Qué logra esta vista?", ("Solo el grupo finanzas ve el salario", "Los demás ven NULL."), ("Nadie ve la columna salario", "El grupo finanzas sí."), ("Solo finanzas puede consultar la vista", "Todos con permiso la consultan."), ("Cifra la columna en la tabla", "La tabla no cambia."),
  codigo="CREATE VIEW empleados_v AS\nSELECT nombre,\n  CASE WHEN is_account_group_member('finanzas')\n       THEN salario END AS salario\nFROM empleados;")
q("Dinámicas", "Cada gerente regional debe ver solo las filas de su región en la misma vista. ¿Qué usas?", ("Vista dinámica por usuario", "El resultado depende de quién consulta."), ("Vista materializada por gerente", "Es difícil de mantener."), ("Streaming table por región", "No controla el acceso."), ("Vista temporal compartida", "No se comparte."))
q("Materializadas", "¿Cuál es el beneficio principal de una vista materializada en BI?", ("Lecturas rápidas de resultados", "No recalcula en cada consulta."), ("Datos actualizados al instante", "Puede ir atrasada."), ("Resultados distintos por usuario", "Guarda un solo resultado."), ("Escritura directa con INSERT", "No se puede."))
q("Materializadas", "¿Qué sentencia actualiza una vista materializada de forma manual?", ("REFRESH MATERIALIZED VIEW v", "Recalcula o aplica los cambios."), ("UPDATE v SET *", "No admite UPDATE."), ("OPTIMIZE v", "No actualiza el contenido."), ("INSERT INTO v", "No admite INSERT."))
q("Materializadas", "Quieres que una MV se actualice cuando cambien sus tablas de origen. ¿Qué agregas?", ("TRIGGER ON UPDATE", "La actualiza al detectar cambios."), ("CLUSTER BY AUTO", "Organiza los datos."), ("WITH SCHEMA BINDING", "Trata sobre el esquema de vistas."), ("USING DELTA", "Indica el formato."))
q("Materializadas", "¿Desde qué cómputo creas una MV en Databricks SQL?", ("Warehouse pro o serverless", "Requiere también Unity Catalog."), ("Solo warehouse classic", "No lo admite."), ("Cualquier warehouse sin Unity Catalog", "Unity Catalog es necesario."), ("Solo desde un notebook de Python", "Se crea con SQL."))
q("Materializadas", "Un tablero exige el dato del último segundo. ¿Por qué no usar una MV?", ("Puede mostrar datos atrasados", "Tiene un atraso."), ("No se puede consultar desde un dashboard", "Sí se puede."), ("No admite agregaciones", "Es su uso principal."), ("Solo funciona con datos externos", "Funciona con tablas Delta."))
q("Streaming", "Sensores generan archivos JSON que solo se agregan. ¿Qué objeto ingiere cada registro una vez?", ("Streaming table", "Procesa solo datos nuevos."), ("Vista materializada", "Está pensada para resultados que se recalculan."), ("Vista dinámica", "Controla el acceso."), ("Vista temporal", "No guarda datos."))
q("Streaming", "¿Qué indica la palabra STREAM en `FROM STREAM read_files(...)`?", ("Que se leen solo los datos nuevos", "Es una lectura incremental."), ("Que el resultado se envía por correo", "No envía correos."), ("Que los archivos están comprimidos", "No indica compresión."), ("Que se borra el archivo leído", "No borra archivos."))
q("Streaming", "Cambias la consulta de una streaming table. ¿Qué pasa con las filas ya procesadas?", ("No cambian por defecto", "Procesa cada fila una vez; solo una actualización completa las recalcula."), ("Se recalculan todas de inmediato", "No ocurre por defecto."), ("Se eliminan", "Permanecen."), ("Se mueven a otra tabla", "No se mueven."))
q("Streaming", "Los pedidos antiguos se corrigen y el resumen mensual debe reflejarlo. ¿Qué objeto conviene?", ("Vista materializada", "Su resultado equivale a recalcular la consulta."), ("Streaming table", "No vuelve a procesar filas anteriores."), ("Volumen", "Guarda archivos."), ("Alerta", "Notifica condiciones."))
q("Comparación", "¿Qué combinación es habitual para un tablero sobre eventos que llegan continuamente?", ("Streaming table para ingerir y MV para agregar", "Cada objeto hace lo que mejor sabe."), ("Vista temporal para ingerir y vista para agregar", "No ingieren datos."), ("MV para ingerir y streaming table para agregar", "Está invertido."), ("Volumen para agregar y alerta para mostrar", "No sirven para eso."))
q("Comparación", "¿Cuál de estos objetos guarda datos?", ("Vista materializada", "Almacena el resultado."), ("Vista", "Solo la consulta."), ("Vista dinámica", "Solo la consulta."), ("CTE", "No persiste."))
q("Comparación", "Una vista tarda 90 segundos y se consulta 300 veces al día; los datos cambian una vez al día. ¿Qué haces?", ("Convertirla en vista materializada", "Se calcula una vez al día."), ("Convertirla en vista temporal", "Tardaría lo mismo."), ("Convertirla en vista dinámica", "No acelera."), ("Dividirla en 300 vistas", "No reduce el trabajo."))
q("Comparación", "Un paso intermedio se usa en varias celdas de tu notebook y no debe quedar en el catálogo. ¿Qué creas?", ("Vista temporal", "Vive en la sesión."), ("Tabla gestionada", "Queda en el catálogo."), ("Vista materializada", "Queda en el catálogo."), ("CTE", "Solo existe en una consulta."))
q("Dinámicas", "¿Qué diferencia a una vista dinámica de un filtro de fila en la tabla?", ("La vista protege solo a quien entra por ella", "El filtro de fila protege la tabla para todas las consultas."), ("El filtro de fila copia los datos", "No los copia."), ("La vista dinámica exige una MV", "No la exige."), ("No hay ninguna diferencia", "El alcance es distinto."))
q("Dinámicas", "¿Qué devuelve current_user()?", ("El correo de quien ejecuta la consulta", "Permite filtrar por usuario."), ("El dueño de la tabla", "Eso está en los metadatos."), ("El administrador del workspace", "No lo devuelve."), ("El nombre del warehouse", "No lo devuelve."))
q("Materializadas", "¿Qué cláusula programa la actualización de una MV cada hora?", ("SCHEDULE EVERY 1 HOUR", "Se escribe al crearla o con ALTER."), ("LIMIT 1 HOUR", "No es válida."), ("PARTITION BY HOUR", "Organiza datos."), ("INTERVAL REFRESH 1", "No es válida."))
q("Vistas", "¿Qué sentencia cambia la definición de una vista existente sin borrarla antes?", ("CREATE OR REPLACE VIEW", "La reemplaza en un paso."), ("UPDATE VIEW", "No existe."), ("REFRESH VIEW", "No cambia la definición."), ("INSERT INTO VIEW", "No aplica."))
q("Materializadas", "¿Qué ocurre si intentas `DELETE FROM mi_mv WHERE ...`?", ("Falla: no admite DELETE", "Cambia el origen o la definición."), ("Borra las filas también en el origen", "No escribe en el origen."), ("Borra las filas hasta el siguiente REFRESH", "No permite DELETE."), ("La convierte en tabla", "No cambia de tipo."))
b.glosario(("Vista", "View", "Consulta guardada sin datos"), ("Vista dinámica", "Dynamic view", "Vista cuyo resultado depende del usuario"), ("Vista materializada", "Materialized view", "Resultado guardado que se actualiza"),
    ("Tabla de streaming", "Streaming table", "Tabla que procesa cada fila nueva una vez"), ("Atraso de los datos", "Staleness", "Diferencia con el origen"), ("Solo agregar", "Append-only", "Datos que se añaden y no se modifican"))
b.resumen("Una vista reutiliza lógica y siempre muestra datos actuales; no acelera.", "La vista dinámica usa current_user() e is_account_group_member().", "La vista materializada acelera tableros y puede ir atrasada.",
    "La streaming table ingiere solo datos nuevos.", "MV: warehouse pro o serverless, SCHEDULE o TRIGGER ON UPDATE.")
