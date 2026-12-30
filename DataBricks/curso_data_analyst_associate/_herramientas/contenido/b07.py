from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(7, "limpieza", "Limpiar y transformar datos con SQL",
    "Nulos, texto, tipos, fechas, duplicados, valores inconsistentes y datos JSON",
    "convertir datos sucios en datos confiables usando solo SQL.",
    ["Tratar **nulos**, valores vacíos y divisiones por cero.", "Limpiar **texto** con `TRIM`, `UPPER`, `REPLACE`, `SPLIT` y expresiones regulares.",
     "Convertir tipos con `CAST` y `TRY_CAST`.", "Calcular con **fechas y marcas de tiempo**.", "Eliminar **duplicados** y normalizar categorías.", "Consultar **JSON**, arreglos y structs."],
    ["Perfilar antes de limpiar.", "Nulos.", "Texto y tipos.", "Fechas.", "Duplicados.", "JSON y arreglos."],
    {2: "técnicas de limpieza de datos con funciones SQL", 4: "escribir consultas SQL sobre datos reales", 5: "corregir consultas"})
b.prep("Creamos `b07_sucio`, un archivo de clientes con los problemas típicos de una carga manual, y `b07_eventos`, con JSON guardado como texto.", sql="""
CREATE OR REPLACE TABLE b07_sucio AS SELECT * FROM VALUES
  (1, '  ana ruiz ', 'ANA@CORREO.CO', '300-111-2233', 'Bogota', '2026-01-15', '1200.50', '2026-02-01'),
  (2, 'LUIS PEÑA', 'luis@correo.co', '(301) 222 3344', 'Bogotá', '2026-02-30', '850', '2026-02-01'),
  (3, 'Sara Gil', NULL, '3023334455', 'medellin ', '2026-03-10', 'n/a', '2026-02-01'),
  (4, 'jorge  díaz', '', '57 303 444 5566', 'MEDELLÍN', '2026-04-05', '0', '2026-02-01'),
  (1, 'Ana Ruiz', 'ana@correo.co', '3001112233', 'Bogotá', '2026-01-15', '1500', '2026-03-01'),
  (5, 'Marta Rey', 'marta@correo', '304555667', 'Cali', NULL, '-20', '2026-02-01'),
  (3, 'Sara Gil', 'sara@correo.co', '3023334455', 'Medellín', '2026-03-10', '640', '2026-03-01')
  AS t(id, nombre, email, telefono, ciudad, fecha_alta, saldo, actualizado);
CREATE OR REPLACE TABLE b07_eventos AS SELECT * FROM VALUES
  (1, '{"usuario":{"id":"C001","ciudad":"Cali"},"accion":"compra","valor":120000,"items":["P01","P05"]}'),
  (2, '{"usuario":{"id":"C002"},"accion":"visita","items":[]}'),
  (3, '{"usuario":{"id":"C001","ciudad":"Cali"},"accion":"compra","valor":45000,"items":["P03"]}'),
  (4, '{"usuario":{"id":"C007","ciudad":"Pasto"},"accion":"compra","valor":88000,"items":["P05","P05","P09"]}')
  AS t(id_evento, cuerpo)""")
b.limpiar("DROP TABLE IF EXISTS b07_sucio", "DROP TABLE IF EXISTS b07_eventos", "DROP TABLE IF EXISTS b07_limpio")

b.sec("Perfilar antes de limpiar", """
Antes de corregir, mide. Una sola consulta te dice cuántos problemas hay. También puedes usar **Data Profile** en la tabla de resultados.
""")
b.sql("SELECT * FROM b07_sucio ORDER BY id, actualizado")
b.sql("""
SELECT COUNT(*) AS filas, COUNT(DISTINCT id) AS ids, COUNT_IF(email IS NULL OR email = '') AS sin_email,
       COUNT_IF(TRY_CAST(saldo AS DOUBLE) IS NULL) AS saldo_invalido, COUNT(DISTINCT ciudad) AS formas_de_ciudad
FROM b07_sucio""")
b.fig(flujo, "Una limpieza ordenada.", ["Perfilar", "Texto y nulos", "Tipos y fechas", "Duplicados", "Validar"],
      detalle=["medir problemas", "TRIM, NULLIF", "TRY_CAST", "row_number", "contar otra vez"])

b.sec("Nulos y valores vacíos", """
`NULL` significa **desconocido**. No es cero ni texto vacío. `NULL = NULL` no es verdadero; por eso existe `IS NULL`{{NULL semantics|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-null-semantics}}.

| Función | Para qué |
|---|---|
| `COALESCE(a, b, c)` | Primer valor no nulo |
| `NULLIF(a, b)` | `NULL` si son iguales; convierte `''` en nulo |
| `nvl(a, b)` | Como `COALESCE` con dos argumentos |
| `a <=> b` | Igualdad que trata `NULL` como valor |
| `try_divide(a, b)` | `NULL` si `b` es cero, en lugar de error |
""")
b.sql("""
SELECT NULL = NULL AS igual, NULL <=> NULL AS igual_seguro, COALESCE(NULLIF('', ''), 'sin dato') AS vacio_tratado,
       try_divide(10, 0) AS division, 5 + NULL AS suma""")
b.md("""
**¿Imputar, dejar o descartar?** Depende del significado. Un descuento ausente puede ser 0; un saldo ausente **no** es 0. Si lo conviertes en cero,
el promedio baja sin razón.
""")
b.casos("¿reemplazo el nulo por cero?",
    ("Ventas de una tienda en un día sin ventas.", "si", "Se sabe que no vendió: cero es el valor real."),
    ("Temperatura de un sensor que no reportó.", "no", "Cero grados es un dato falso. Déjalo nulo y repórtalo."),
    ("Calificación que el cliente no respondió.", "no", "Un cero bajaría el promedio. `AVG` ya ignora los nulos."))

b.sec("Texto y conversión de tipos", """
| Función | Ejemplo | Resultado |
|---|---|---|
| `TRIM`, `LTRIM`, `RTRIM` | `TRIM('  ana ')` | `ana` |
| `UPPER`, `LOWER`, `INITCAP` | `INITCAP('ana ruiz')` | `Ana Ruiz` |
| `CONCAT`, operador de doble barra, `CONCAT_WS` | `CONCAT_WS('-', 'a', 'b')` | `a-b` |
| `SUBSTRING`, `LEFT`, `RIGHT` | `SUBSTRING('ABC123', 1, 3)` | `ABC` |
| `SPLIT`, `SPLIT_PART` | `SPLIT_PART('a@b.co', '@', 2)` | `b.co` |
| `REPLACE`, `TRANSLATE` | `REPLACE('1,5', ',', '.')` | `1.5` |
| `REGEXP_REPLACE`, `REGEXP_EXTRACT`, `RLIKE` | `REGEXP_REPLACE('300-11', '[^0-9]', '')` | `30011` |

`CONCAT` devuelve `NULL` si algún argumento es nulo; `CONCAT_WS` los omite{{Alphabetical list of built-in functions|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-functions-builtin-alpha}}.
""")
b.sql("""
SELECT id, INITCAP(REGEXP_REPLACE(TRIM(nombre), ' +', ' ')) AS nombre,
       NULLIF(LOWER(TRIM(email)), '') AS email,
       RIGHT(REGEXP_REPLACE(telefono, '[^0-9]', ''), 10) AS telefono,
       INITCAP(TRANSLATE(LOWER(TRIM(ciudad)), 'áéíóú', 'aeiou')) AS ciudad
FROM b07_sucio ORDER BY id, actualizado""")
b.md("""
### CAST y TRY_CAST

`CAST('n/a' AS DOUBLE)` **detiene la consulta** con un error en Databricks SQL, que usa el modo ANSI. **`TRY_CAST`** devuelve `NULL` y sigue{{try_cast function|https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast}}. Después
de usarlo, cuenta cuántos valores se volvieron nulos: no ocultes el problema.
""")
b.sql("""
SELECT id, saldo, TRY_CAST(saldo AS DOUBLE) AS saldo_num, fecha_alta, TRY_CAST(fecha_alta AS DATE) AS fecha
FROM b07_sucio
WHERE TRY_CAST(saldo AS DOUBLE) IS NULL OR TRY_CAST(fecha_alta AS DATE) IS NULL""")
b.casos("¿TRY_CAST?",
    ("Un archivo con algunos `n/a` en una columna numérica.", "si", "Conviertes lo válido y dejas nulo lo demás, para revisarlo aparte."),
    ("Un proceso contable donde un valor inválido debe detener la carga.", "no", "Usa `CAST`: el error es justo lo que quieres."),
    ("Quieres guardar la fecha `15/01/2026`.", "depende", "`TRY_CAST` devuelve nulo porque no es ISO. Usa `to_date(texto, 'dd/MM/yyyy')`."))

b.sec("Fechas y marcas de tiempo", """
`DATE` guarda el día. `TIMESTAMP` guarda un instante y se muestra en la **zona horaria de la sesión**{{Datetime patterns|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-datetime-pattern}}.

| Necesitas | Función |
|---|---|
| Texto a fecha | `to_date('15/01/2026', 'dd/MM/yyyy')`, `to_timestamp(...)` |
| Fecha a texto | `date_format(f, 'yyyy-MM')` |
| Inicio del mes o del trimestre | `date_trunc('MONTH', f)`, `date_trunc('QUARTER', f)` |
| Diferencia en días | `datediff(fin, inicio)` |
| Meses entre fechas | `months_between(fin, inicio)`, `timestampdiff(MONTH, inicio, fin)` |
| Sumar | `date_add(f, 7)`, `add_months(f, 1)`, `f + INTERVAL 3 HOURS` |
| Partes | `year`, `quarter`, `month`, `day`, `hour`, `dayofweek` (1 = domingo) |
| Cambiar de zona | `from_utc_timestamp(ts, 'America/Bogota')` |

En los formatos, `MM` es mes y `mm` es minuto.
""")
b.sql("""
SELECT to_date('15/01/2026', 'dd/MM/yyyy') AS fecha, date_format(DATE '2026-01-15', 'yyyy-MM') AS mes,
       date_trunc('QUARTER', DATE '2026-05-20') AS trimestre, datediff(DATE '2026-03-01', DATE '2026-02-01') AS dias,
       add_months(DATE '2026-01-31', 1) AS mes_siguiente, dayofweek(DATE '2026-06-07') AS dia_semana""")

b.sec("Duplicados y categorías inconsistentes", """
| Tipo de duplicado | Solución |
|---|---|
| Filas idénticas | `SELECT DISTINCT *` |
| Misma llave, distinta versión | `row_number()` por llave, ordenado por fecha, y quedarse con 1 |

En Databricks, `QUALIFY` filtra el resultado de la ventana sin subconsulta{{QUALIFY clause|https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-qualify}}:
""")
b.sql("""
SELECT id, nombre, saldo, actualizado FROM b07_sucio
QUALIFY row_number() OVER (PARTITION BY id ORDER BY actualizado DESC) = 1""", dbx=True)
b.md("La versión con subconsulta funciona en cualquier motor. Aquí juntamos toda la limpieza en una tabla nueva, sin tocar la original:")
b.sql("""
CREATE OR REPLACE TABLE b07_limpio COMMENT 'Clientes limpios: última versión por id' AS
WITH ultima AS (
  SELECT *, row_number() OVER (PARTITION BY id ORDER BY actualizado DESC) AS rn FROM b07_sucio)
SELECT id, INITCAP(REGEXP_REPLACE(TRIM(nombre), ' +', ' ')) AS nombre, NULLIF(LOWER(TRIM(email)), '') AS email,
       CASE TRANSLATE(LOWER(TRIM(ciudad)), 'áéíóú', 'aeiou')
            WHEN 'bogota' THEN 'Bogotá' WHEN 'medellin' THEN 'Medellín' ELSE INITCAP(TRIM(ciudad)) END AS ciudad,
       TRY_CAST(fecha_alta AS DATE) AS fecha_alta, TRY_CAST(saldo AS DOUBLE) AS saldo
FROM ultima WHERE rn = 1;
SELECT * FROM b07_limpio ORDER BY id""")
b.casos("¿basta con DISTINCT?",
    ("Un archivo se cargó dos veces y las filas son idénticas.", "si", "`DISTINCT` elimina las copias exactas."),
    ("El cliente 1 aparece dos veces con saldo distinto.", "no", "No son idénticas. Decide una regla, por ejemplo la más reciente, y usa `row_number()`."),
    ("Dos líneas iguales del mismo pedido, con número de línea distinto.", "no", "No son duplicados: el cliente pidió dos líneas. Borrarlas reduciría las ventas."))

b.sec("JSON, structs y arreglos", """
| Situación | Qué usar |
|---|---|
| JSON guardado como texto | `cuerpo:usuario.id` (dos puntos) o `get_json_object(cuerpo, '$.usuario.id')` |
| Convertirlo una vez con esquema | `from_json(cuerpo, 'usuario STRUCT<id STRING>, valor INT')` |
| JSON cambiante y consultas frecuentes | Tipo **`VARIANT`** con `parse_json` y `variant_get` |
| Un arreglo a filas | `explode(items)`, u `explode_outer` para conservar los vacíos |
| Campo de un struct | `usuario.id` |

La sintaxis con dos puntos es propia de Databricks{{Query JSON strings|https://docs.databricks.com/aws/en/semi-structured/json}}:
""")
b.sql("SELECT id_evento, cuerpo:usuario.id AS cliente, cuerpo:valor::INT AS valor FROM b07_eventos", dbx=True)
b.sql("""
WITH e AS (
  SELECT id_evento, from_json(cuerpo,
    'usuario STRUCT<id STRING, ciudad STRING>, accion STRING, valor INT, items ARRAY<STRING>') AS j
  FROM b07_eventos)
SELECT id_evento, j.usuario.id AS cliente, j.usuario.ciudad AS ciudad, j.accion, j.valor,
       size(j.items) AS n_items
FROM e""")
b.sql("""
-- Un producto por fila: explode crea una fila por elemento
SELECT id_evento, explode(from_json(get_json_object(cuerpo, '$.items'), 'ARRAY<STRING>')) AS id_producto
FROM b07_eventos""")
b.md("El evento 2 no aparece: su arreglo está vacío. Con `explode_outer` quedaría una fila con `NULL`.")

b.consejos(["Limpia en una tabla o vista nueva; conserva el dato original.", "Cuenta cuántos valores cambió o anuló cada regla.", "Escribe la regla de negocio de los duplicados antes de borrarlos.", "Usa `TRY_CAST` y revisa los nulos que genera."],
    ["Comparar con `= NULL`.", "Convertir todos los nulos en cero.", "Usar `DISTINCT` para esconder versiones distintas.", "Confundir `MM` (mes) con `mm` (minuto)."],
    ["`COALESCE` reemplaza nulos; `NULLIF` los crea.", "`TRY_CAST` y `try_divide` devuelven `NULL` en vez de error.", "Espacios al inicio o al final: `TRIM`. Uniones que no coinciden por mayúsculas: `UPPER` o `LOWER` en ambos lados.", "`explode` aumenta filas y descarta arreglos vacíos."])

b.resuelto("🟢", "Dominio del correo", "Muestra el dominio de cada correo de `clientes` y cuántos hay.", "`SPLIT_PART(email, '@', 2)` toma lo que está después de la arroba.",
    "SELECT SPLIT_PART(email, '@', 2) AS dominio, COUNT(*) AS clientes FROM clientes GROUP BY ALL ORDER BY clientes DESC")
b.resuelto("🟡", "Correos inválidos", "Encuentra en `b07_sucio` los correos ausentes o sin formato válido.", "`RLIKE` comprueba el patrón texto@texto.dominio. Los nulos se revisan aparte, porque `NOT (NULL RLIKE ...)` también es nulo.",
    "SELECT id, email FROM b07_sucio\nWHERE email IS NULL OR NOT email RLIKE '^[^@ ]+@[^@ ]+[.][a-zA-Z]{2,}$'\nORDER BY id")
b.resuelto("🔴", "Antigüedad en tramos", "Clasifica a los clientes por antigüedad al 2026-06-30: menos de 12 meses, de 12 a 24, y más de 24.",
    "`months_between` calcula los meses y `CASE` evalúa las condiciones en orden, por eso el segundo tramo no repite el límite inferior.",
    """
SELECT CASE WHEN months_between(DATE '2026-06-30', fecha_registro) < 12 THEN '1. menos de 12'
            WHEN months_between(DATE '2026-06-30', fecha_registro) <= 24 THEN '2. de 12 a 24'
            ELSE '3. más de 24' END AS tramo, COUNT(*) AS clientes
FROM clientes GROUP BY ALL ORDER BY tramo""")
b.resuelto("🟣", "Productos comprados según los eventos", "A partir de `b07_eventos`, cuenta cuántas veces se compró cada producto, con su nombre.",
    "Se filtran las compras, se convierte el arreglo con `from_json`, `explode` crea una fila por elemento y se une con `productos`.",
    """
WITH items AS (
  SELECT explode(from_json(get_json_object(cuerpo, '$.items'), 'ARRAY<STRING>')) AS id_producto
  FROM b07_eventos WHERE get_json_object(cuerpo, '$.accion') = 'compra')
SELECT p.producto, COUNT(*) AS veces FROM items i JOIN productos p USING (id_producto)
GROUP BY p.producto ORDER BY veces DESC, p.producto""")

b.ejercicio("m1", "Nombres presentables", "De `b07_sucio`, muestra `id` y el nombre sin espacios sobrantes (tampoco dobles) y con mayúscula inicial. Una fila por fila original. Columnas: `id`, `nombre`.",
["`TRIM`, `REGEXP_REPLACE(..., ' +', ' ')` e `INITCAP`."], "CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT id, INITCAP(REGEXP_REPLACE(TRIM(nombre), ' +', ' ')) AS nombre FROM b07_sucio")
b.ejercicio("m2", "Saldos utilizables", "Cuenta en `b07_sucio` los saldos válidos (numéricos y mayores o iguales a 0) y los inválidos (los demás). Columnas: `validos`, `invalidos`.",
["`TRY_CAST(saldo AS DOUBLE)`.", "Un valor nulo no cumple `>= 0`: trátalo con `COALESCE(..., false)`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT COUNT_IF(TRY_CAST(saldo AS DOUBLE) >= 0) AS validos,\n       COUNT(*) - COUNT_IF(TRY_CAST(saldo AS DOUBLE) >= 0) AS invalidos FROM b07_sucio")
b.ejercicio("m3", "Pedidos por día de la semana", "Número de pedidos de 2026 por día de la semana, con 1 = domingo. Columnas: `dia`, `pedidos`.", ["`dayofweek(fecha_pedido)`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT dayofweek(fecha_pedido) AS dia, COUNT(*) AS pedidos FROM pedidos WHERE fecha_pedido >= '2026-01-01' GROUP BY ALL")
b.ejercicio("d1", "La última versión de cada cliente", "De `b07_sucio`, una fila por `id` con la versión más reciente según `actualizado`. Columnas: `id`, `email` (nulo si está vacío), `actualizado`.",
["`row_number() OVER (PARTITION BY id ORDER BY actualizado DESC)`.", "Filtra en una consulta exterior."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT id, NULLIF(email, '') AS email, actualizado FROM (\n  SELECT *, row_number() OVER (PARTITION BY id ORDER BY actualizado DESC) AS rn FROM b07_sucio) WHERE rn = 1")
b.ejercicio("d2", "Compras por ciudad desde JSON", "De `b07_eventos`, suma `valor` de las compras por ciudad. Columnas: `ciudad`, `valor`.",
["`get_json_object(cuerpo, '$.usuario.ciudad')` funciona en cualquier motor.", "Convierte el valor a `INT` antes de sumar."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT get_json_object(cuerpo, '$.usuario.ciudad') AS ciudad, SUM(CAST(get_json_object(cuerpo, '$.valor') AS INT)) AS valor\nFROM b07_eventos WHERE get_json_object(cuerpo, '$.accion') = 'compra' GROUP BY ALL")
b.ejercicio("s1", "Ciudades unificadas", "En `b07_sucio` unifica las ciudades sin importar tildes, mayúsculas ni espacios, y cuenta los **clientes distintos** (`id`) de cada una. Escribe la ciudad en minúsculas y sin tildes. Columnas: `ciudad`, `clientes`.",
["`TRANSLATE(LOWER(TRIM(ciudad)), 'áéíóú', 'aeiou')`."], "CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT TRANSLATE(LOWER(TRIM(ciudad)), 'áéíóú', 'aeiou') AS ciudad, COUNT(DISTINCT id) AS clientes FROM b07_sucio GROUP BY ALL")
b.ejercicio("s2", "Informe de calidad", """Con `b07_sucio`, crea un informe con una fila por regla incumplida. Reglas: `email inválido` (nulo, vacío o sin el patrón texto@texto.dominio),
`fecha inválida` (nula o imposible de convertir) y `teléfono inválido` (distinto de 10 dígitos después de quitar símbolos y quedarse con los últimos 10). Columnas: `regla`, `filas`.""",
["Una consulta por regla, unidas con `UNION ALL`.", "`LENGTH(RIGHT(REGEXP_REPLACE(telefono, '[^0-9]', ''), 10)) <> 10`."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
SELECT 'email inválido' AS regla, COUNT(*) AS filas FROM b07_sucio
WHERE email IS NULL OR NOT email RLIKE '^[^@ ]+@[^@ ]+[.][a-zA-Z]{2,}$'
UNION ALL SELECT 'fecha inválida', COUNT(*) FROM b07_sucio WHERE TRY_CAST(fecha_alta AS DATE) IS NULL
UNION ALL SELECT 'teléfono inválido', COUNT(*) FROM b07_sucio
WHERE LENGTH(RIGHT(REGEXP_REPLACE(telefono, '[^0-9]', ''), 10)) <> 10""")

q = b.q
q("Nulos", "¿Qué función devuelve el primer valor no nulo de una lista?", ("COALESCE", "Evalúa de izquierda a derecha."), ("NULLIF", "Devuelve nulo si dos valores son iguales."), ("CONCAT", "Une textos."), ("ISNULL", "Devuelve verdadero o falso."))
q("Nulos", "¿Qué devuelve NULLIF(estado, '')?", ("NULL cuando estado es texto vacío", "Si son iguales devuelve NULL."), ("Texto vacío cuando estado es NULL", "Eso haría COALESCE."), ("Siempre NULL", "Solo si son iguales."), ("Verdadero o falso", "Devuelve el valor o NULL."))
q("Nulos", "¿Cuál es el resultado de `5 + NULL`?", ("NULL", "Una operación con un valor desconocido es desconocida."), ("5", "NULL no equivale a cero."), ("0", "No es cero."), ("Un error", "No falla."))
q("Nulos", "Quieres contar los clientes sin correo. ¿Qué condición usas?", ("email IS NULL", "Es la comparación correcta."), ("email = NULL", "Nunca es verdadera."), ("email == 'NULL'", "Compara con el texto NULL."), ("COUNT(email) = 0", "Es una agregación, no un filtro de fila."))
q("Nulos", "Un sensor no envió lectura. ¿Qué haces con el valor nulo antes de promediar?", ("Dejarlo nulo: AVG lo ignora", "Un cero falsearía el promedio."), ("Reemplazarlo por 0", "Baja el promedio."), ("Reemplazarlo por el máximo", "Lo sube sin razón."), ("Repetir la fila anterior siempre", "Inventa datos."))
q("Texto", "Un join por código falla porque unos valores tienen espacios al final. ¿Qué función lo corrige?", ("TRIM", "Quita espacios al inicio y al final."), ("LENGTH", "Mide el largo."), ("SPLIT", "Divide en partes."), ("CONCAT", "Une textos."))
q("Texto", "¿Qué devuelve SPLIT_PART('CO-ANT-05001', '-', 2)?", ("ANT", "Es la segunda parte."), ("CO", "Es la primera."), ("05001", "Es la tercera."), ("-", "Es el separador."))
q("Texto", "¿Qué expresión deja solo los dígitos de un teléfono?", ("REGEXP_REPLACE(tel, '[^0-9]', '')", "Elimina todo lo que no es dígito."), ("REPLACE(tel, '0-9', '')", "Busca ese texto literal."), ("TRIM(tel)", "Solo quita espacios de los extremos."), ("UPPER(tel)", "Cambia mayúsculas."))
q("Texto", "¿Qué pasa con CONCAT(nombre, ' ', apellido) si apellido es nulo?", ("Devuelve NULL", "CONCAT propaga los nulos."), ("Devuelve solo el nombre", "Eso haría CONCAT_WS."), ("Produce un error", "No falla."), ("Escribe el texto 'null'", "No escribe ese texto."))
q("Texto", "¿Qué devuelve SUBSTRING('BOG2026', 4, 4)?", ("2026", "Empieza en la posición 4 y toma 4 caracteres."), ("BOG2", "Empezaría en 1."), ("026", "Empezaría en 5."), ("G202", "Empezaría en 3."))
q("Tipos", "Una columna de texto tiene valores 'n/a' y necesitas convertirla a número sin que la consulta falle. ¿Qué usas?", ("TRY_CAST(col AS DOUBLE)", "Devuelve NULL en los inválidos."), ("CAST(col AS DOUBLE)", "Falla con 'n/a' en modo ANSI."), ("COALESCE(col, 0)", "No convierte el tipo."), ("ROUND(col)", "Requiere un número."))
q("Tipos", "¿Cuándo es preferible CAST a TRY_CAST?", ("Cuando un dato inválido debe detener el proceso", "El error es deseable."), ("Cuando hay muchos valores inválidos en la columna", "Fallaría."), ("Cuando se quiere ignorar errores", "Eso es TRY_CAST."), ("Cuando la columna ya es nula", "Da igual."))
q("Tipos", "¿Qué devuelve try_divide(100, 0)?", ("NULL", "Evita el error de división por cero."), ("0", "No es cero."), ("100", "No devuelve el dividendo."), ("Infinity", "No en esta función."))
q("Fechas", "¿Qué expresión convierte '15/01/2026' en fecha?", ("to_date('15/01/2026', 'dd/MM/yyyy')", "El formato describe el texto."), ("to_date('15/01/2026', 'dd/mm/yyyy')", "mm es minutos."), ("CAST('15/01/2026' AS DATE)", "CAST espera formato ISO."), ("date_format('15/01/2026', 'yyyy')", "Convierte fecha a texto."))
q("Fechas", "Necesitas agrupar ventas por mes conservando un valor de fecha. ¿Qué usas?", ("date_trunc('MONTH', fecha)", "Devuelve el primer día del mes."), ("month(fecha)", "Mezcla meses de años distintos."), ("dayofmonth(fecha)", "Devuelve el día."), ("datediff(fecha, 30)", "Calcula diferencias."))
q("Fechas", "¿Qué calcula datediff(fecha_entrega, fecha_pedido)?", ("Los días entre el pedido y la entrega", "Resta la segunda a la primera."), ("Las horas entre ambos", "Devuelve días."), ("La fecha promedio", "No promedia."), ("Los meses entre ambos", "Eso es months_between."))
q("Fechas", "Un dashboard en Bogotá muestra horas adelantadas 5 horas. ¿Qué es lo más probable?", ("La sesión muestra el instante en UTC", "Hay que convertir la zona horaria."), ("La tabla tiene duplicados", "No cambia la hora."), ("Falta un GROUP BY", "No cambia la hora."), ("El warehouse está sobrecargado", "No cambia la hora."))
q("Duplicados", "Un cliente aparece dos veces con datos distintos y quieres la versión más reciente. ¿Qué usas?", ("row_number() por cliente, ordenado por fecha descendente", "Conservas la fila número 1."), ("SELECT DISTINCT * sobre toda la tabla de clientes", "Las filas no son idénticas."), ("GROUP BY cliente con COUNT(*) mayor que uno", "Solo detecta los repetidos."), ("UNION de la tabla consigo misma", "Solo elimina filas idénticas."))
q("Duplicados", "¿Qué hace QUALIFY?", ("Filtra por el resultado de una función de ventana", "Evita la subconsulta."), ("Valida los tipos de las columnas", "No valida."), ("Filtra filas antes de agrupar", "Eso es WHERE."), ("Certifica una tabla", "No tiene relación."))
q("Duplicados", "¿Cómo encuentras los id repetidos?", ("GROUP BY id HAVING COUNT(*) > 1", "Deja los grupos con más de una fila."), ("WHERE COUNT(id) > 1", "WHERE no admite agregaciones."), ("ORDER BY id LIMIT 2", "Solo muestra dos filas."), ("SELECT DISTINCT id", "Quita los repetidos en vez de mostrarlos."))
q("JSON", "Una columna STRING llamada datos contiene JSON. ¿Qué sintaxis de Databricks extrae usuario.id?", ("datos:usuario.id", "Los dos puntos entran al JSON."), ("datos.usuario.id", "Es la notación para STRUCT."), ("datos->usuario->id", "No es la sintaxis de Databricks SQL."), ("datos[usuario][id]", "No funciona sobre texto."))
q("JSON", "¿Qué hace explode(items)?", ("Crea una fila por elemento del arreglo", "Convierte el arreglo en filas."), ("Une los elementos en un solo texto", "Eso es array_join."), ("Cuenta los elementos", "Eso es size."), ("Elimina los repetidos", "Eso es array_distinct."))
q("JSON", "Con explode desaparecen los pedidos sin artículos. ¿Cómo los conservas?", ("Con explode_outer", "Deja una fila con NULL."), ("Con INNER JOIN", "Descarta más filas."), ("Con array_sort", "Ordena el arreglo."), ("Con LIMIT", "Recorta filas."))
q("JSON", "¿Qué tipo de Databricks guarda JSON de estructura variable de forma eficiente?", ("VARIANT", "Se crea con parse_json."), ("DECIMAL", "Es numérico."), ("BINARY", "Guarda bytes."), ("BOOLEAN", "Es lógico."))
q("Limpieza", "¿Cuál es la mejor práctica al limpiar una tabla de origen?", ("Escribir el resultado en una tabla o vista nueva", "Conservas el original para auditar."), ("Actualizar el origen directamente", "Pierdes la evidencia."), ("Borrar todas las filas con algún nulo", "Puedes perder datos útiles."), ("Descargarla y corregirla en Excel", "No es repetible."))
b.glosario(("Nulo", "Null", "Valor desconocido"), ("Imputar", "Impute", "Asignar un valor a un dato ausente"), ("Perfilado", "Data profiling", "Medir la calidad de los datos"),
    ("Deduplicar", "Deduplicate", "Eliminar registros repetidos"), ("Expresión regular", "Regular expression", "Patrón para buscar texto"), ("Semiestructurado", "Semi-structured", "Datos como JSON, sin columnas fijas"),
    ("Marca de tiempo", "Timestamp", "Fecha con hora"))
b.resumen("NULL no es cero ni vacío; compáralo con IS NULL.", "COALESCE reemplaza nulos, NULLIF los crea.", "TRY_CAST y try_divide devuelven NULL en lugar de fallar.",
    "Filas idénticas: DISTINCT. Versiones distintas: row_number().", "JSON en texto: columna:campo. Arreglos: explode.")
