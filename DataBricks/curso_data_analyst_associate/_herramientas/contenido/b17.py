from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

G = DBX + "genie-agents/"
b = Bloque(17, "genie_crear", "Genie I: crear y configurar un Genie Agent",
    "Qué es Genie, qué necesita, cómo se construye y cómo se le enseña el lenguaje del negocio",
    "crear un Genie Agent (antes Genie Space) que responda bien las preguntas de un equipo.",
    ["Explicar **para qué sirve** Genie y cuáles son sus componentes.", "Crear un Genie Agent con datos, warehouse e instrucciones.", "Escribir **instrucciones, consultas de ejemplo, expresiones SQL y joins**.",
     "Crear **trusted assets** con funciones de Unity Catalog.", "Preparar los metadatos que Genie necesita."],
    ["Qué es Genie.", "Preparar los datos.", "Crear el agente.", "Enseñarle: contexto e instrucciones.", "Trusted assets."],
    {7: "propósito y componentes; creación con preguntas de ejemplo, instrucciones, warehouse, datasets de Unity Catalog y trusted assets"})

b.sec("Qué es Genie y para quién es", """
Un **Genie Agent** permite que personas de negocio pregunten en lenguaje natural sobre datos de Unity Catalog. Genie escribe el SQL, lo ejecuta y responde con texto, tabla y gráfico{{What is a Genie Agent?|https://docs.databricks.com/aws/en/genie-agents/}}.

> **Nombres:** hasta 2026 se llamaba **Genie Space** (y antes, *AI/BI Genie*). La guía del examen y muchas preguntas dicen *Genie space*. Es lo mismo.

| Producto | Para quién | Qué hace |
|---|---|---|
| **Genie Agent** (*Genie space*) | Usuarios de negocio | Responde sobre un tema curado por ti |
| **Genie Code** (*Databricks Assistant*) | Quien escribe código | Ayuda a escribir y corregir SQL y Python |
| **Genie One** | Toda la organización | Punto de entrada para preguntar sobre datos y encontrar dashboards y agentes |

**Componentes de un Genie Agent**

| Componente | Función |
|---|---|
| **Datos** | Tablas, vistas o metric views de Unity Catalog (hasta 50) |
| **SQL warehouse** | Ejecuta las consultas; pro o **serverless** (recomendado) |
| **Contexto** (*knowledge store*) | Descripciones, sinónimos, joins y expresiones SQL |
| **Instrucciones** | Reglas de negocio en texto y consultas de ejemplo |
| **Preguntas comunes** | Ejemplos visibles para que el usuario sepa por dónde empezar |

Genie solo **lee**: genera consultas `SELECT`. No modifica tablas.
""")
b.fig(flujo, "Qué ocurre cuando alguien pregunta.", ["Pregunta", "Contexto e instrucciones", "SQL generado", "SQL warehouse", "Respuesta"],
      detalle=["lenguaje natural", "metadatos y reglas", "visible para revisar", "permisos del usuario", "texto, tabla, gráfico"])
b.casos("¿Genie Agent?",
    ("El equipo comercial hace preguntas distintas cada día y el analista es un cuello de botella.", "si", "Las preguntas cambian: un dashboard fijo no las cubre todas."),
    ("Gerencia mira los mismos cinco indicadores cada mañana.", "no", "Un dashboard es más directo. Puedes agregarle Genie para preguntas adicionales."),
    ("Quieres que los usuarios corrijan datos preguntando a Genie.", "no", "Genie solo genera consultas de lectura."))

b.sec("Preparar los datos antes de crear el agente", """
La calidad de Genie depende sobre todo de los **metadatos y del modelo**{{Curate an effective Genie Agent|https://docs.databricks.com/aws/en/genie-agents/best-practices}}:

* Empieza con **pocas tablas** (5 o menos) y de un solo tema.
* Prefiere tablas **oro**, ya limpias y unidas. Una vista con los joins resueltos evita errores.
* Usa nombres claros: `importe` es mejor que `amt_2_fnl`.
* Agrega **comentarios** a tablas y columnas en Unity Catalog. Los aprovechan todos los agentes y también Genie Code.
* Oculta columnas que confunden (identificadores técnicos, versiones viejas).
* Una **metric view** define las métricas una sola vez.
""")
b.sql("""
-- Vista preparada para Genie: nombres claros, joins resueltos y sin datos personales
CREATE OR REPLACE VIEW workspace.curso_analista.genie_ventas
COMMENT 'Ventas válidas de Tienda Andina. Una fila por línea de pedido. Excluye cancelados y devueltos.' AS
SELECT fecha, id_pedido, COALESCE(segmento, 'Sin cliente') AS segmento, tienda, region, producto, categoria,
       cantidad AS unidades, importe, costo, importe - costo AS margen
FROM workspace.curso_analista.ventas;
SELECT * FROM workspace.curso_analista.genie_ventas ORDER BY id_pedido LIMIT 3""")
b.limpiar("DROP VIEW IF EXISTS workspace.curso_analista.genie_ventas")
b.sql("""
COMMENT ON COLUMN workspace.curso_analista.genie_ventas.importe
IS 'Valor cobrado en pesos colombianos, después del descuento';
COMMENT ON COLUMN workspace.curso_analista.genie_ventas.region
IS 'Región comercial. Nacional corresponde al canal en línea'""", dbx=True)

b.sec("Crear el agente, paso a paso", """
**Requisitos:** poder usar Databricks SQL, **CAN USE** en un warehouse y `SELECT` en los datos{{Set up and manage a Genie Agent|https://docs.databricks.com/aws/en/genie-agents/set-up}}.

### Laboratorio en la interfaz

1. En la barra lateral abre **Genie Agents** → **New**.
2. Elige la vista `genie_ventas` y pulsa **Create**.
3. En **Configure** → **About**: título `Ventas Tienda Andina`, descripción, warehouse y **preguntas comunes**:
   `¿Cuánto vendimos por región este año?`, `¿Cuáles son los 5 productos con mayor margen?`.
4. En **Configure** → **Data**: revisa las descripciones de las columnas, agrega **sinónimos** (`importe`: ventas, ingresos, facturación) y oculta columnas que no aporten.
5. Pregunta: `¿Cuál fue la región con más ventas en 2026?`. Abre **Show code** y compara con la consulta de abajo.
6. Prueba una pregunta ambigua: `¿Cómo va la tienda buena?`. Un buen agente pide una aclaración.
""")
b.sql("""
-- Respuesta de control para: ¿Cuál fue la región con más ventas en 2026?
SELECT region, SUM(importe) AS ventas FROM workspace.curso_analista.genie_ventas
WHERE fecha >= '2026-01-01' GROUP BY region ORDER BY ventas DESC LIMIT 1""")
b.md("""
**¿Con qué permisos se ejecuta?** Con el **warehouse** que eligió el autor, pero con los permisos de **datos** del usuario que pregunta. Si no tiene `SELECT`, no obtiene respuesta. Los filtros de fila y las máscaras se aplican a cada quien.
""")

b.sec("Enseñarle el lenguaje del negocio", """
Genie no sabe que en tu empresa "cliente activo" significa "compró en los últimos 90 días". Hay varias formas de enseñárselo. **Usa la más estructurada posible**{{Tune Genie Agent quality|https://docs.databricks.com/aws/en/genie-agents/tune-quality}}:

| Prioridad | Herramienta | Para qué | Ejemplo |
|---|---|---|---|
| 1 | **Expresión SQL** | Medidas, filtros y dimensiones reutilizables | Medida `margen %` = `SUM(margen) / SUM(importe)` |
| 2 | **Join** | Cómo unir dos tablas | `ventas.id_cliente = clientes.id_cliente` |
| 3 | **Consulta de ejemplo** | Preguntas complejas o frecuentes | Variación mensual con `LAG` |
| 4 | **Instrucción de texto** | Reglas generales que no caben arriba | "Si no indican el año, usa el año en curso" |

* El límite es de **100 instrucciones** por agente. Cada consulta de ejemplo y cada función cuentan una; todo el texto cuenta como una.
* **Prompt matching** ayuda a relacionar lo que escribe el usuario ("medellin") con los valores reales (`Medellín`).
* Lo que escribes en el agente **no cambia** Unity Catalog. Si un comentario sirve para todos, ponlo en Unity Catalog.

| Instrucción débil | Instrucción útil |
|---|---|
| "Sé preciso con las ventas" | "Ventas significa `SUM(importe)`. No uses `cantidad`" |
| "Pregunta si hay dudas" | "Si preguntan por ventas sin indicar periodo, pregunta: ¿qué periodo quieres ver?" |
| Tres páginas de texto | Una consulta de ejemplo |
""")
b.sql("""
-- Consulta de ejemplo. Título: ¿Cómo cambió la venta mes a mes?
WITH m AS (SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS ventas
           FROM workspace.curso_analista.genie_ventas GROUP BY ALL)
SELECT mes, ventas, ROUND(100 * (ventas / LAG(ventas) OVER (ORDER BY mes) - 1), 1) AS variacion_pct
FROM m ORDER BY mes DESC LIMIT 6""")
b.fig(arbol, "¿Dónde pongo esta regla?", [("Una fórmula: margen % o ticket promedio", "Expresión SQL (medida)"), ("Cómo se relacionan dos tablas", "Join"), ("Una pregunta compleja que se repite", "Consulta de ejemplo"),
    ("Una respuesta que debe ser idéntica siempre", "Trusted asset (función o parámetro)"), ("Una regla general de estilo o de aclaración", "Instrucción de texto"), ("El significado de una columna para toda la empresa", "Comentario en Unity Catalog")])
b.casos("¿instrucción de texto?",
    ("Definir la fórmula de margen porcentual.", "no", "Una expresión SQL es exacta y reutilizable."),
    ("Indicar que las respuestas incluyan siempre el periodo consultado.", "si", "Es una regla general de respuesta que no cabe en SQL."),
    ("Explicar cómo unir ventas con clientes.", "no", "Define el join. Además, si las llaves están declaradas en Unity Catalog, Genie las aprovecha."))

b.sec("Trusted assets: respuestas verificadas", """
Un **trusted asset** es una lógica ya revisada que Genie usa tal cual. La respuesta se marca como **Trusted**{{Add example SQL queries and functions|https://docs.databricks.com/aws/en/genie-agents/tune-quality#example-queries}}. Hay dos tipos:

* **Consulta de ejemplo con parámetros**, por ejemplo `WHERE region = :region`.
* **Función de tabla de Unity Catalog** agregada al agente.

```sql
CREATE OR REPLACE FUNCTION workspace.curso_analista.top_productos(
  region_buscada STRING COMMENT 'Región comercial, por ejemplo Centro',
  cuantos INT DEFAULT 5 COMMENT 'Número de productos')
RETURNS TABLE (producto STRING, ventas DECIMAL(18, 0))
COMMENT 'Productos con más ventas en una región. Úsala cuando pregunten por los más vendidos de una región.'
RETURN
  SELECT producto, ventas FROM (
    SELECT producto, SUM(importe) AS ventas, ROW_NUMBER() OVER (ORDER BY SUM(importe) DESC) AS r
    FROM workspace.curso_analista.genie_ventas WHERE region = region_buscada GROUP BY producto)
  WHERE r <= cuantos;
```

* El usuario final necesita **EXECUTE** sobre la función, además de `SELECT` sobre los datos.
* El **comentario** de la función y de sus parámetros le dice a Genie cuándo usarla.
* Una función puede ocultar el detalle de su lógica: el usuario recibe el resultado, no el código.
""")
b.sql("""
-- La misma lógica, para comprobar el resultado que debe dar la función
SELECT producto, SUM(importe) AS ventas FROM workspace.curso_analista.genie_ventas
WHERE region = 'Centro' GROUP BY producto ORDER BY ventas DESC LIMIT 5""")
b.casos("¿trusted asset?",
    ("Finanzas exige que \"ingreso neto\" se calcule siempre igual, con cinco reglas.", "si", "Una función revisada elimina la variación."),
    ("Un usuario hace una pregunta exploratoria única.", "no", "Deja que Genie genere el SQL. No puedes crear un asset para cada pregunta."),
    ("La función existe, pero los usuarios reciben un error de permisos.", "depende", "Es la solución correcta, pero falta dar `EXECUTE` sobre la función."))

b.consejos(["Un agente por tema, con pocas tablas.", "Escribe primero comentarios en Unity Catalog.", "Prefiere SQL a texto.", "Empieza pequeño, prueba y agrega solo lo que haga falta."],
    ["Agregar 40 tablas \"por si acaso\".", "Instrucciones contradictorias o repetidas.", "Olvidar el `EXECUTE` de las funciones.", "Creer que el agente da acceso a los datos."],
    ["*Genie space* en el examen = *Genie Agent* en la interfaz actual.", "*Verified answers* → **trusted assets**.", "*Improve accuracy* → metadatos de Unity Catalog, joins, expresiones y consultas de ejemplo antes que texto.", "Datos del usuario, warehouse del autor.", "*Ad hoc questions by business users* → Genie; *fixed KPIs* → dashboard."])

b.resuelto("🟢", "Medida de ticket promedio", "Escribe el SQL de la medida `ticket promedio` y su valor en 2026.", "La medida es `SUM(importe) / COUNT(DISTINCT id_pedido)`. Con `AVG(importe)` Genie promediaría líneas.", "SELECT ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS ticket_promedio\nFROM workspace.curso_analista.genie_ventas WHERE fecha >= '2026-01-01'")
b.resuelto("🟡", "Filtro reutilizable", "Define el filtro `temporada navideña` (noviembre y diciembre) y calcula su participación en 2025.", "La condición `MONTH(fecha) IN (11, 12)` se guarda como expresión SQL de tipo filtro, con el sinónimo \"navidad\".", "SELECT ROUND(100 * SUM(importe) FILTER (WHERE MONTH(fecha) IN (11, 12)) / SUM(importe), 1) AS pct_navidad\nFROM workspace.curso_analista.genie_ventas WHERE YEAR(fecha) = 2025")
b.resuelto("🔴", "Revisar el SQL de Genie", """A la pregunta "¿cuántos pedidos hubo en Caribe en 2026?" Genie respondió con `COUNT(*)`. Compara con la respuesta correcta y di qué agregarías.""",
    "`COUNT(*)` cuenta líneas. Agrega la medida `pedidos` = `COUNT(DISTINCT id_pedido)` y, en el comentario de la vista, que hay una fila por línea.",
    "SELECT COUNT(*) AS respuesta_de_genie, COUNT(DISTINCT id_pedido) AS correcta\nFROM workspace.curso_analista.genie_ventas WHERE region = 'Caribe' AND fecha >= '2026-01-01'")
b.resuelto("🟣", "¿Está lista la tabla?", "Puntúa la preparación de unas columnas para Genie: nombre claro (sin abreviaturas ni números) y con comentario.", "Es una revisión que puedes hacer sobre `information_schema.columns` antes de crear el agente.",
    """
WITH c AS (SELECT * FROM VALUES ('importe', 'Valor cobrado en pesos'), ('amt_2', NULL), ('region', 'Región comercial'), ('flg_x1', 'Indicador'),
           ('fecha', NULL) AS t(columna, comentario))
SELECT columna, NOT columna RLIKE '[0-9]' AS nombre_claro, comentario IS NOT NULL AS con_comentario,
       CASE WHEN columna RLIKE '[0-9]' THEN 'renombrar u ocultar' WHEN comentario IS NULL THEN 'agregar comentario' ELSE 'lista' END AS accion
FROM c ORDER BY accion, columna""")

b.prep("Creamos `b17_columnas`, el inventario de metadatos de unas tablas candidatas para un Genie Agent.", sql="""
CREATE OR REPLACE TABLE b17_columnas AS SELECT * FROM VALUES
  ('oro.ventas', 'fecha', 'Fecha de la venta'), ('oro.ventas', 'importe', 'Valor cobrado en pesos'),
  ('oro.ventas', 'region', 'Región comercial'), ('oro.ventas', 'margen', NULL),
  ('oro.clientes', 'id_cliente', 'Identificador'), ('oro.clientes', 'segmento', NULL), ('oro.clientes', 'cd_x7', NULL),
  ('bronce.log_raw', 'payload', NULL), ('bronce.log_raw', 'ts2', NULL) AS t(tabla, columna, comentario)""")
b.borrar = b.borrar + ("DROP TABLE IF EXISTS b17_columnas",)
b.ejercicio("m1", "Cobertura de comentarios", "Porcentaje de columnas con comentario por tabla, con un decimal. Columnas: `tabla`, `pct`.", ["`COUNT(comentario) / COUNT(*)`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT tabla, ROUND(100 * COUNT(comentario) / COUNT(*), 1) AS pct FROM b17_columnas GROUP BY tabla")
b.ejercicio("m2", "¿Dónde va la regla?", """Elige `expresion SQL`, `join`, `consulta de ejemplo`, `texto` o `trusted asset`. Columnas: `caso`, `lugar`.

1. "Ticket promedio es importe total entre pedidos".
2. "Si no indican periodo, pregunta cuál".
3. Ventas se une con clientes por id.
4. Pregunta frecuente con variación anual y ventanas.
5. Cálculo oficial de comisión que debe ser idéntico siempre.""", ["Repasa el árbol de decisión."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'expresion SQL'), (2, 'texto'), (3, 'join'), (4, 'consulta de ejemplo'), (5, 'trusted asset') AS t(caso, lugar)")
b.ejercicio("m3", "Una vista para Genie", "Prepara una vista con una fila por pedido de `ventas`: `id_pedido`, `fecha`, `region`, `importe` del pedido y `unidades`. Columnas en ese orden.", ["Agrupa por pedido, fecha y región."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT id_pedido, fecha, region, SUM(importe) AS importe, SUM(cantidad) AS unidades FROM ventas GROUP BY id_pedido, fecha, region")
b.ejercicio("d1", "La consulta de ejemplo", "Escribe la consulta de ejemplo para: «¿Qué categorías crecieron en el primer semestre de 2026 frente al de 2025?». Columnas: `categoria`, `crecimiento_pct` (un decimal), solo las que crecieron.", ["Dos sumas con `FILTER` por año.", "Limita a los meses 1 a 6."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nWITH s AS (SELECT categoria, SUM(importe) FILTER (WHERE YEAR(fecha) = 2025) AS a, SUM(importe) FILTER (WHERE YEAR(fecha) = 2026) AS b\n           FROM ventas WHERE MONTH(fecha) <= 6 GROUP BY categoria)\nSELECT categoria, ROUND(100 * (b / a - 1), 1) AS crecimiento_pct FROM s WHERE b > a")
b.ejercicio("d2", "Sinónimos", """El usuario escribe nombres informales. Une cada término con la región oficial y calcula sus ventas de 2026. Columnas: `termino`, `region`, `ventas`.

```sql
SELECT * FROM VALUES ('costa', 'Caribe'), ('online', 'Nacional'), ('antioquia', 'Noroccidente') AS s(termino, region)
```""", ["Un join por `region`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT s.termino, s.region, SUM(v.importe) AS ventas\nFROM VALUES ('costa', 'Caribe'), ('online', 'Nacional'), ('antioquia', 'Noroccidente') AS s(termino, region)\nJOIN ventas v ON v.region = s.region WHERE v.fecha >= '2026-01-01' GROUP BY s.termino, s.region")
b.ejercicio("s1", "La lógica de un trusted asset", "Escribe la lógica de una función que devuelve los `3` productos con mayor margen porcentual de una categoría, con al menos 100 unidades vendidas. Pruébala con `Hogar`. Columnas: `producto`, `margen_pct` (un decimal).", ["`HAVING SUM(cantidad) >= 100`.", "`ORDER BY` y `LIMIT 3`."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT producto, ROUND(100 * SUM(importe - costo) / SUM(importe), 1) AS margen_pct FROM ventas WHERE categoria = 'Hogar'\nGROUP BY producto HAVING SUM(cantidad) >= 100 ORDER BY margen_pct DESC LIMIT 3")
b.ejercicio("s2", "Informe de preparación", """Con `b17_columnas`, decide por tabla: `no incluir` si está en `bronce`; `completar metadatos` si tiene alguna columna sin comentario; `lista` en los demás casos. Agrega cuántas columnas faltan por comentar. Columnas: `tabla`, `faltan`, `decision`.""", ["`COUNT_IF(comentario IS NULL)`.", "`tabla LIKE 'bronce.%'`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT tabla, COUNT_IF(comentario IS NULL) AS faltan,\n       CASE WHEN tabla LIKE 'bronce.%' THEN 'no incluir' WHEN COUNT_IF(comentario IS NULL) > 0 THEN 'completar metadatos' ELSE 'lista' END AS decision\nFROM b17_columnas GROUP BY tabla")

q = b.q
q("Propósito", "¿Cuál es el propósito principal de un Genie space (Genie Agent)?", ("Responder preguntas de negocio en lenguaje natural", "Genera y ejecuta SQL sobre datos curados."), ("Entrenar modelos de lenguaje con datos propios", "No entrena modelos."), ("Programar pipelines de ingesta", "Eso es Lakeflow."), ("Editar tablas mediante conversación", "Solo lee."))
q("Propósito", "¿En qué caso Genie es mejor que un dashboard?", ("Las preguntas cambian y no se pueden anticipar", "Es para análisis ad hoc."), ("Siempre se miran los mismos cinco indicadores", "Un dashboard es más directo."), ("Se necesita imprimir un informe fijo", "Es una suscripción."), ("Se quiere avisar cuando cae un valor", "Es una alerta."))
q("Propósito", "¿Quién aprovecha más un Genie Agent?", ("Un gerente que no escribe SQL y pregunta por sus ventas", "Está pensado para usuarios de negocio."), ("Un ingeniero que corrige el código de un pipeline en Python", "Para eso sirve Genie Code."), ("Un administrador que concede permisos sobre los catálogos", "Genie no administra permisos."), ("Una aplicación que registra miles de compras por segundo", "Eso es trabajo de una base transaccional."))
q("Componentes", "¿Qué tipo de sentencias genera Genie sobre tus tablas?", ("Consultas de solo lectura", "Usa SELECT."), ("INSERT y UPDATE", "No modifica datos."), ("GRANT y REVOKE", "No cambia permisos."), ("CREATE TABLE", "No crea tablas."))
q("Componentes", "¿Qué warehouse recomienda Databricks para Genie?", ("Serverless", "Arranca rápido; también admite pro."), ("Classic", "No es compatible."), ("Ninguno", "Se necesita cómputo."), ("Un clúster de un nodo", "Se usa un SQL warehouse."))
q("Componentes", "¿Qué datos se pueden agregar a un Genie Agent?", ("Tablas, vistas y metric views de Unity Catalog", "Hasta 50 objetos."), ("Solo archivos CSV guardados en el computador", "Los datos deben estar gobernados."), ("Solo tablas del hive_metastore", "Usa Unity Catalog."), ("Solo dashboards publicados", "No son un origen de datos."))
q("Crear", "¿Para qué sirven las preguntas comunes que agregas al agente?", ("Mostrar al usuario ejemplos para empezar", "Aparecen al abrir el agente."), ("Limitar lo que se puede preguntar", "No limitan."), ("Medir la precisión del agente", "Eso hacen los benchmarks."), ("Dar permisos a los usuarios", "No conceden permisos."))
q("Crear", "¿Qué necesitas sobre los datos para crear un Genie Agent con ellos?", ("SELECT", "Además de CAN USE en un warehouse."), ("MODIFY", "No se modifican."), ("Ser dueño del catálogo", "Es excesivo."), ("MANAGE en el metastore", "Es excesivo."))
q("Crear", "Un usuario pregunta y Genie ejecuta el SQL. ¿De quién son los permisos sobre los datos?", ("Del usuario que pregunta", "Se aplican sus filtros y máscaras."), ("Del autor del agente", "El autor aporta el warehouse, no el acceso a datos."), ("Del administrador", "No se usan."), ("De ninguno", "Siempre se comprueban."))
q("Crear", "¿Cuántas tablas conviene incluir al empezar?", ("Cinco o menos, de un mismo tema", "Reduce la ambigüedad."), ("Todas las del catálogo", "Confunde al agente."), ("Exactamente cincuenta", "Es el máximo, no lo recomendable."), ("Ninguna, Genie las busca", "Debes elegirlas."))
q("Preparar", "¿Qué mejora más la comprensión de una columna llamada amt_2 en todos los agentes?", ("Renombrarla y comentarla en Unity Catalog", "Los metadatos se comparten."), ("Aumentar el warehouse", "No ayuda a entender."), ("Ponerla al final de la tabla y ordenarla", "El orden no importa."), ("Convertirla en STRING", "No aclara su significado."))
q("Preparar", "Genie une mal tres tablas normalizadas. ¿Cuál es la solución más robusta?", ("Ofrecer una vista con los joins resueltos", "Elimina la posibilidad de error."), ("Pedir a los usuarios que expliquen el join", "No es su función."), ("Agregar más tablas", "Aumenta la confusión."), ("Usar una tabla de bronce", "Empeora la calidad."))
q("Enseñar", "¿Dónde defines la fórmula de margen porcentual para que Genie la use siempre?", ("En una expresión SQL de tipo medida", "Es exacta y reutilizable."), ("En el título del agente", "No se usa como fórmula."), ("En las preguntas comunes", "Son ejemplos para el usuario."), ("En el nombre del warehouse del agente", "No tiene relación."))
q("Enseñar", "Los usuarios escriben «facturación», pero la columna se llama importe. ¿Qué agregas?", ("Un sinónimo de la columna", "Relaciona los dos términos."), ("Una nueva tabla", "No es necesario."), ("Una alerta", "No tiene relación."), ("Un filtro de fila", "Es de seguridad."))
q("Enseñar", "¿Qué instrucción de texto es más útil?", ("Si no indican el periodo, pregunta cuál quieren ver", "Es concreta y dice qué hacer."), ("Responde siempre bien", "No es accionable."), ("Ten mucho cuidado con los datos de las ventas", "Es ambigua."), ("Usa las tablas correctas", "No dice cuáles."))
q("Enseñar", "Una pregunta compleja se repite cada semana y Genie falla. ¿Qué agregas primero?", ("Una consulta SQL de ejemplo", "Le muestra el patrón correcto."), ("Tres páginas de instrucciones", "El texto largo es menos fiable."), ("Más usuarios al agente", "No mejora la respuesta."), ("Otro warehouse", "No mejora la respuesta."))
q("Enseñar", "¿Cuál es el límite de instrucciones de un Genie Agent?", ("100", "Cuentan ejemplos, funciones y el bloque de texto."), ("10", "Es mayor."), ("1000", "Es menor."), ("No hay límite", "Sí lo hay."))
q("Enseñar", "Cambias la descripción de una columna dentro del agente. ¿Qué pasa en Unity Catalog?", ("No cambia", "El contexto del agente es propio."), ("Se actualiza la descripción", "Hay que hacerlo en Unity Catalog."), ("Se borra la columna", "No modifica la tabla."), ("Se crea una vista", "No crea objetos."))
q("Enseñar", "¿Qué función ayuda a Genie a relacionar «medellin» con el valor «Medellín»?", ("Prompt matching", "Relaciona lo escrito con los valores reales."), ("Time travel", "Consulta versiones."), ("Liquid clustering", "Organiza archivos."), ("Cross-filtering", "Es de dashboards."))
q("Trusted assets", "¿Qué es un trusted asset en Genie?", ("Una lógica verificada que Genie usa tal cual", "Consulta con parámetros o función."), ("Una tabla con respaldo diario automático", "No tiene relación."), ("Un usuario con permisos altos", "No es un usuario."), ("Un dashboard certificado", "No es un trusted asset."))
q("Trusted assets", "¿Cuáles pueden ser trusted assets?", ("Consultas con parámetros y funciones de Unity Catalog", "Son los dos tipos."), ("Alertas y suscripciones", "Son notificaciones."), ("Clústeres y warehouses", "Son cómputo."), ("Notebooks de Python", "No lo son."))
q("Trusted assets", "Un usuario recibe un error al usar una función agregada al agente. ¿Qué permiso falta?", ("EXECUTE sobre la función", "Es necesario para llamarla."), ("CREATE FUNCTION", "Es para crearla."), ("CAN MANAGE sobre el agente", "Es para administrarlo."), ("MODIFY sobre la tabla", "Es para escribir."))
q("Trusted assets", "¿Cómo sabe Genie cuándo usar una función?", ("Por su comentario y el de sus parámetros", "Describe para qué sirve."), ("Por su fecha de creación y su dueño", "No influye."), ("Por el número de líneas", "No influye."), ("Por orden alfabético", "No influye."))
q("Trusted assets", "¿Qué ve el usuario cuando Genie responde con un trusted asset?", ("Una marca que indica que es una respuesta verificada", "Da confianza en el resultado."), ("Un error de permisos", "Solo si falta un permiso."), ("Un archivo CSV", "No es automático."), ("El plan de ejecución", "No lo muestra."))
q("Preparar", "¿Qué capa del medallón es mejor para alimentar un Genie Agent de negocio?", ("Oro", "Datos limpios, modelados y con nombres claros."), ("Bronce", "Datos sin limpiar."), ("El volumen de archivos", "No son tablas."), ("Cualquiera, sin diferencia", "La calidad influye."))
b.glosario(("Agente de Genie", "Genie Agent / Genie space", "Espacio curado para preguntar en lenguaje natural"), ("Almacén de conocimiento", "Knowledge store", "Contexto propio del agente"), ("Recurso de confianza", "Trusted asset", "Lógica verificada"),
    ("Consulta de ejemplo", "Example SQL query", "Patrón que enseña a responder"), ("Sinónimo", "Synonym", "Término equivalente a una columna"), ("Pregunta común", "Sample / common question", "Ejemplo visible para el usuario"))
b.resumen("Genie Agent (antes Genie Space): preguntas de negocio en lenguaje natural, solo lectura.", "Pocas tablas oro, nombres claros y comentarios en Unity Catalog.", "Primero expresiones SQL, joins y ejemplos; el texto al final.",
    "Trusted assets: consultas con parámetros y funciones; requieren EXECUTE.", "Warehouse del autor, permisos de datos del usuario.")
