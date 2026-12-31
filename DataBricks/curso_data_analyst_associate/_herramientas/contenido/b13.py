from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(13, "modelado", "Modelar datos: estrella, copo de nieve, data vault y medallón",
    "Hechos y dimensiones, arquitectura medallón, dimensiones que cambian y metric views",
    "reconocer y diseñar modelos que respondan preguntas de negocio con consultas simples.",
    ["Distinguir **hechos** y **dimensiones** y definir el nivel de detalle.", "Comparar **estrella, copo de nieve y data vault**.", "Relacionar cada modelo con la arquitectura **medallón**.",
     "Manejar dimensiones que cambian (SCD).", "Definir métricas una sola vez con una **metric view**."],
    ["Medallón.", "Hechos y dimensiones.", "Copo de nieve y data vault.", "Cambios en dimensiones.", "Metric views."],
    {8: "modelos estrella, copo de nieve y data vault, y su relación con la arquitectura medallón", 1: "metric views"})
b.limpiar("DROP TABLE IF EXISTS b13_hechos_ventas", "DROP TABLE IF EXISTS b13_dim_producto", "DROP TABLE IF EXISTS b13_dim_tienda", "DROP TABLE IF EXISTS b13_dim_fecha", "DROP TABLE IF EXISTS b13_dim_cliente_h", "DROP VIEW IF EXISTS b13_metricas")

b.sec("La arquitectura medallón", """
Organiza los datos en capas de calidad creciente{{What is the medallion lakehouse architecture?|https://docs.databricks.com/aws/en/lakehouse/medallion}}:

| Capa | Contenido | Quién la usa | Tienda Andina |
|---|---|---|---|
| **Bronce** | Datos como llegaron, con su historial | Ingeniería | Archivos de pedidos sin cambios |
| **Plata** | Datos limpios, sin duplicados y conectados | Ingeniería y analistas avanzados | `clientes`, `pedidos`, `detalle_pedidos` |
| **Oro** | Datos listos para el negocio, modelados y agregados | Analistas, dashboards, Genie | `ventas`, tablas de hechos y dimensiones |

El medallón dice **cuánto se ha refinado** un dato. El modelo (estrella, copo, vault) dice **cómo se relacionan** las tablas. Se combinan: data vault suele estar en **plata** y la estrella en **oro**.
""")
b.fig(flujo, "Medallón y modelos habituales en cada capa.", ["Fuentes", "Bronce", "Plata", "Oro", "Dashboards y Genie"], colores=None,
      detalle=["archivos, bases, API", "sin transformar", "limpio; 3FN o data vault", "estrella y agregados", "consultas simples"])
b.casos("¿en qué capa va?",
    ("Una tabla de ventas mensuales por región que alimenta el tablero de gerencia.", "si", "En **oro**: está agregada y lista para el negocio."),
    ("Conectas un dashboard de gerencia directamente a bronce.", "no", "Bronce tiene duplicados y errores. Usa oro."),
    ("Un analista explora pedidos limpios, sin agregar.", "depende", "Plata es adecuada para explorar. Para informes oficiales, usa oro."))

b.sec("Modelo estrella: hechos y dimensiones", """
* **Tabla de hechos** (*fact*): lo que ocurre y se mide. Muchas filas, llaves y números. Ejemplo: cada línea vendida, con cantidad e importe.
* **Tabla de dimensión** (*dimension*): el contexto para filtrar y agrupar. Pocas filas y muchas columnas descriptivas. Ejemplo: producto, tienda, cliente, fecha.

En la **estrella**, los hechos están en el centro y cada dimensión se une con **un solo join**.

**Pasos de diseño:** 1) elige el proceso (ventas); 2) define el **nivel de detalle** (*grain*): una fila por línea de pedido; 3) elige las dimensiones; 4) elige las medidas.
""")
def estrella(destino, copo=False):
    from figuras import AQUA, AZUL, GRIS, NARANJA, VIOLETA, caja, guardar, lienzo
    fig, ax = lienzo(9.5, 3.3, (0, 40), (0, 14))
    centro = (16, 5.6)
    dims = [(4.5, 10.4, "dim_fecha\nfecha, mes, trimestre", NARANJA), (27.5, 10.4, "dim_producto\nproducto, precio" if copo else "dim_producto\nproducto, categoría", AQUA),
            (4.5, 0.8, "dim_cliente\nsegmento, ciudad", VIOLETA), (27.5, 0.8, "dim_tienda\ntienda, ciudad" if copo else "dim_tienda\ntienda, ciudad, región", AQUA)]
    for x, y, t, c in dims:
        ax.plot([x + 4, 20], [y + 1.4, 7.1], color="#9aa5b1", lw=1.4, zorder=0)
        caja(ax, x, y, 8, 2.8, t, c, tam=8)
    if copo:
        for y, t in ((10.4, "categoría"), (0.8, "región")):
            ax.plot([35, 37], [y + 1.4, y + 1.4], color="#9aa5b1", lw=1.4, zorder=0)
            caja(ax, 36.2, y + 0.4, 3.7, 2, t, "#6b7785", tam=7.5)
    caja(ax, *centro, 8, 3, "hechos_ventas\ncantidad, importe", AZUL, tam=9)
    guardar(fig, destino)
b.fig(estrella, "Modelo estrella de Tienda Andina.")
b.sql("""
CREATE OR REPLACE TABLE b13_dim_producto AS SELECT id_producto, producto, categoria, precio FROM productos;
CREATE OR REPLACE TABLE b13_dim_tienda AS SELECT id_tienda, tienda, ciudad, region FROM tiendas;
CREATE OR REPLACE TABLE b13_dim_fecha AS
SELECT f AS fecha, year(f) AS anio, quarter(f) AS trimestre, month(f) AS mes, dayofweek(f) IN (1, 7) AS fin_de_semana
FROM (SELECT explode(sequence(DATE '2025-01-01', DATE '2026-12-31', INTERVAL 1 DAY)) AS f);
CREATE OR REPLACE TABLE b13_hechos_ventas COMMENT 'Una fila por línea de pedido válido' AS
SELECT p.id_pedido, d.linea, CAST(p.fecha_pedido AS DATE) AS fecha, p.id_cliente, p.id_tienda, d.id_producto,
       d.cantidad, ROUND(d.cantidad * d.precio_unitario * (1 - d.descuento)) AS importe
FROM pedidos p JOIN detalle_pedidos d ON p.id_pedido = d.id_pedido WHERE p.estado IN ('entregado', 'enviado')""")
b.md("Con la estrella, casi todas las preguntas tienen la misma forma: hechos, joins a dimensiones, filtro y agregación.")
b.sql("""
SELECT f.trimestre, p.categoria, t.region, SUM(h.importe) AS importe
FROM b13_hechos_ventas h
JOIN b13_dim_fecha f ON h.fecha = f.fecha
JOIN b13_dim_producto p ON h.id_producto = p.id_producto
JOIN b13_dim_tienda t ON h.id_tienda = t.id_tienda
WHERE f.anio = 2026 AND p.categoria = 'Café'
GROUP BY ALL ORDER BY importe DESC LIMIT 5""")
b.md("""
**Restricciones informativas.** En Unity Catalog puedes declarar `PRIMARY KEY` y `FOREIGN KEY`. **No se comprueban**, pero documentan el modelo y ayudan a Genie y a las herramientas de BI a encontrar los joins{{Constraints on Databricks|https://docs.databricks.com/aws/en/tables/constraints}}.
""")
b.sql("""
ALTER TABLE b13_dim_producto ALTER COLUMN id_producto SET NOT NULL;
ALTER TABLE b13_dim_producto ADD CONSTRAINT pk_producto PRIMARY KEY (id_producto);
ALTER TABLE b13_hechos_ventas ADD CONSTRAINT fk_producto FOREIGN KEY (id_producto) REFERENCES b13_dim_producto""", dbx=True)
b.casos("¿hecho o dimensión?",
    ("Una tabla con una fila por visita a la web, con duración en segundos.", "si", "Es un **hecho**: un evento medible."),
    ("Una tabla de 60 clientes con ciudad y segmento es un hecho.", "no", "Es una **dimensión**: describe quién compra."),
    ("El precio del producto va en la dimensión.", "depende", "El precio de lista actual, sí. El precio cobrado en cada venta es una medida y va en los hechos, porque cambia."))

b.sec("Copo de nieve y data vault", """
**Copo de nieve** (*snowflake schema*): es una estrella con dimensiones **normalizadas**. La categoría sale de `dim_producto` a su propia tabla. Hay menos repetición y más joins.

**Data vault**: pensado para integrar muchas fuentes y auditar cambios. Tiene tres tipos de tabla:

| Tabla | Guarda | Ejemplo |
|---|---|---|
| **Hub** | La llave de negocio | `hub_cliente(id_cliente, fecha_carga, fuente)` |
| **Link** | Relaciones entre hubs | `link_pedido_cliente` |
| **Satellite** | Atributos y su historia | `sat_cliente(nombre, ciudad, fecha_carga)` |

| | Estrella | Copo de nieve | Data vault |
|---|---|---|---|
| Joins por consulta | Pocos | Más | Muchos |
| Repetición de datos | Alta en dimensiones | Baja | Baja |
| Facilidad para analistas | Alta | Media | Baja |
| Cambios de fuentes | Medio | Medio | Muy flexible |
| Historia y auditoría | Con SCD | Con SCD | Incluida |
| Capa habitual | Oro | Oro | Plata |

Referencia:{{Data warehousing architecture|https://docs.databricks.com/aws/en/lakehouse-architecture/reference}}.
""")
b.fig(estrella, "Copo de nieve: categoría y región pasan a tablas propias.", copo=True)
b.fig(arbol, "Qué modelo elegir.", [("Dashboards y Genie, consultas simples y rápidas", "Estrella (oro)"), ("Dimensiones enormes con jerarquías que se reutilizan", "Copo de nieve"), ("Muchas fuentes que cambian y auditoría completa", "Data vault (plata)"), ("Una sola tabla para un tablero concreto", "Tabla ancha agregada (oro)")])
b.casos("¿el modelo encaja?",
    ("Analistas con SQL básico construyen dashboards y el modelo propuesto es data vault.", "no", "Exige muchos joins. Deja data vault en plata y ofrece una estrella en oro."),
    ("Un banco integra 40 sistemas y debe demostrar de dónde vino cada valor.", "si", "Data vault guarda fuente, fecha de carga e historia."),
    ("Normalizas la dimensión tienda, con 6 filas, para ahorrar espacio.", "no", "El ahorro es mínimo y agregas joins. Déjala en estrella."))

b.sec("Dimensiones que cambian (SCD)", """
Un cliente se muda de Cali a Bogotá. ¿Sus compras anteriores se cuentan en Cali o en Bogotá?

* **SCD tipo 1**: se sobrescribe. Todas las compras pasan a Bogotá. Se pierde la historia.
* **SCD tipo 2**: se agrega una fila con fechas de vigencia. Cada compra conserva la ciudad del momento.
""")
b.sql("""
CREATE OR REPLACE TABLE b13_dim_cliente_h AS SELECT * FROM VALUES
  ('C001', 'Cali', DATE '2024-01-01', DATE '2026-02-28', false),
  ('C001', 'Bogotá', DATE '2026-03-01', NULL, true) AS t(id_cliente, ciudad, desde, hasta, actual);
SELECT c.ciudad, COUNT(DISTINCT h.id_pedido) AS pedidos, SUM(h.importe) AS importe
FROM b13_hechos_ventas h JOIN b13_dim_cliente_h c
  ON h.id_cliente = c.id_cliente AND h.fecha >= c.desde AND h.fecha <= COALESCE(c.hasta, DATE '9999-12-31')
GROUP BY c.ciudad""")
b.md("Si olvidas la condición de fechas, cada compra encuentra dos filas del cliente y el importe **se duplica**.")
b.casos("¿SCD tipo 2?",
    ("Corriges un error de escritura en el nombre de un cliente.", "no", "Es una corrección, no un cambio real: tipo 1."),
    ("Los vendedores cambian de región y se pagan comisiones según la región del momento.", "si", "Necesitas la región vigente en cada venta."),
    ("El informe solo usa la categoría actual del producto.", "depende", "Tipo 1 basta hoy. Si mañana piden comparar con la categoría histórica, necesitarás tipo 2."))

b.sec("Metric views: una sola definición de cada métrica", """
Si cinco tableros calculan "valor promedio del pedido" a su manera, tendrás cinco cifras. Una **metric view** guarda **dimensiones** y **medidas** en Unity Catalog. Quien la usa solo elige cómo agrupar{{Unity Catalog metric views|https://docs.databricks.com/aws/en/metric-views/}}.

Se consulta con la función **`MEASURE()`**. La medida se recalcula bien en cualquier agrupación, incluso los promedios y las razones, que no se pueden sumar.
""")
b.sql("""
CREATE OR REPLACE VIEW b13_metricas
WITH METRICS LANGUAGE YAML AS $$
version: 1.1
source: workspace.curso_analista.ventas
dimensions:
  - name: mes
    expr: date_trunc('MONTH', fecha)
  - name: region
    expr: region
measures:
  - name: ingresos
    expr: SUM(importe)
  - name: valor_promedio_pedido
    expr: SUM(importe) / COUNT(DISTINCT id_pedido)
$$""", dbx=True)
b.sql("""
SELECT region, MEASURE(ingresos) AS ingresos, MEASURE(valor_promedio_pedido) AS promedio
FROM b13_metricas GROUP BY region ORDER BY ingresos DESC""", dbx=True)
b.md("La consulta equivalente sin metric view obliga a repetir la fórmula cada vez:")
b.sql("""
SELECT region, SUM(importe) AS ingresos, ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS promedio
FROM ventas GROUP BY region ORDER BY ingresos DESC""")

b.consejos(["Escribe el nivel de detalle en el comentario de cada tabla de hechos.", "Ofrece a los analistas una estrella en oro.", "Crea una dimensión de fechas.", "Define las métricas clave en una metric view certificada."],
    ["Mezclar niveles de detalle en una misma tabla de hechos.", "Unir una dimensión tipo 2 sin las fechas de vigencia.", "Conectar dashboards a bronce.", "Creer que `PRIMARY KEY` impide duplicados en Databricks."],
    ["*Fact in the center, denormalized dimensions, few joins* → **star schema**.", "*Normalized dimensions* → **snowflake**.", "*Hubs, links, satellites* → **data vault**.", "*Business-ready, aggregated* → **gold**.", "*Consistent KPIs across tools* → **metric view** con `MEASURE()`."])

b.resuelto("🟢", "Fin de semana o entre semana", "Usa `b13_dim_fecha` para comparar el importe del fin de semana con el de los demás días.", "El atributo ya está en la dimensión; no hay que repetir la lógica.",
    "SELECT f.fin_de_semana, SUM(h.importe) AS importe FROM b13_hechos_ventas h JOIN b13_dim_fecha f ON h.fecha = f.fecha\nGROUP BY f.fin_de_semana ORDER BY f.fin_de_semana")
b.resuelto("🟡", "Validar el modelo", "Comprueba que la suma de los hechos coincide con `ventas` y que ningún hecho queda sin producto.", "Un `LEFT ANTI JOIN` encuentra hechos huérfanos. Es la verificación que la llave foránea no hace por ti.",
    "SELECT (SELECT SUM(importe) FROM b13_hechos_ventas) = (SELECT SUM(importe) FROM ventas) AS cuadra,\n       (SELECT COUNT(*) FROM b13_hechos_ventas h LEFT ANTI JOIN b13_dim_producto p ON h.id_producto = p.id_producto) AS huerfanos")
b.resuelto("🔴", "De estrella a copo", "Separa la categoría en una tabla con su propia llave y consulta el importe por categoría.", "Hay un join más para la misma pregunta. Ese es el costo de normalizar.",
    """
CREATE OR REPLACE TEMP VIEW dim_categoria AS
SELECT row_number() OVER (ORDER BY categoria) AS id_categoria, categoria FROM (SELECT DISTINCT categoria FROM productos);
CREATE OR REPLACE TEMP VIEW dim_producto_copo AS
SELECT p.id_producto, p.producto, c.id_categoria FROM productos p JOIN dim_categoria c ON p.categoria = c.categoria;
SELECT c.categoria, SUM(h.importe) AS importe FROM b13_hechos_ventas h
JOIN dim_producto_copo p ON h.id_producto = p.id_producto JOIN dim_categoria c ON p.id_categoria = c.id_categoria
GROUP BY c.categoria ORDER BY importe DESC""")
b.resuelto("🟣", "Mini data vault", "Construye un hub de clientes, un link pedido-cliente y un satélite, y reconstruye los pedidos por ciudad.", "Hacen falta dos joins para una pregunta que en la estrella usa uno. A cambio, el satélite puede guardar varias versiones con su fecha de carga.",
    """
CREATE OR REPLACE TEMP VIEW hub_cliente AS SELECT md5(id_cliente) AS hk_cliente, id_cliente, 'erp' AS fuente FROM clientes;
CREATE OR REPLACE TEMP VIEW link_pedido AS SELECT id_pedido, md5(id_cliente) AS hk_cliente FROM pedidos WHERE id_cliente IS NOT NULL;
CREATE OR REPLACE TEMP VIEW sat_cliente AS SELECT md5(id_cliente) AS hk_cliente, ciudad, DATE '2026-01-01' AS fecha_carga FROM clientes;
SELECT s.ciudad, COUNT(*) AS pedidos FROM link_pedido l JOIN hub_cliente h ON l.hk_cliente = h.hk_cliente
JOIN sat_cliente s ON h.hk_cliente = s.hk_cliente GROUP BY s.ciudad ORDER BY pedidos DESC""")

ESTR = """CREATE OR REPLACE TEMP VIEW hechos AS
SELECT p.id_pedido, d.linea, CAST(p.fecha_pedido AS DATE) AS fecha, p.id_cliente, p.id_tienda, d.id_producto,
       d.cantidad, ROUND(d.cantidad * d.precio_unitario * (1 - d.descuento)) AS importe
FROM pedidos p JOIN detalle_pedidos d ON p.id_pedido = d.id_pedido WHERE p.estado IN ('entregado', 'enviado');
"""
b.prep("Creamos la vista temporal `hechos`, una tabla de hechos con llaves, y `b13_dim_vendedor`, una dimensión tipo 2, para los ejercicios.", sql=ESTR + """CREATE OR REPLACE TABLE b13_dim_vendedor AS SELECT * FROM VALUES
  (1, 'Ana', DATE '2025-01-01', DATE '2025-12-31'), (1, 'Bruno', DATE '2026-01-01', NULL),
  (2, 'Carla', DATE '2025-01-01', NULL), (3, 'Diego', DATE '2025-01-01', DATE '2025-06-30'),
  (3, 'Elsa', DATE '2025-07-01', NULL) AS t(id_tienda, vendedor, desde, hasta)""")
b.borrar = b.borrar + ("DROP TABLE IF EXISTS b13_dim_vendedor",)
b.ejercicio("m1", "Una consulta en estrella", "Une `hechos` con `tiendas` y `productos`: unidades por `region` y `categoria`, solo de 2026. Columnas: `region`, `categoria`, `unidades`.", ["Dos joins, un filtro y un `GROUP BY`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT t.region, p.categoria, SUM(h.cantidad) AS unidades FROM hechos h JOIN tiendas t ON h.id_tienda = t.id_tienda\nJOIN productos p ON h.id_producto = p.id_producto WHERE h.fecha >= '2026-01-01' GROUP BY t.region, p.categoria")
b.ejercicio("m2", "Hecho o dimensión", """Clasifica con `hecho` o `dimension`. Columnas: `tabla`, `tipo`.

`pagos`, `empleados`, `calendario`, `clics_web`, `sucursales`""", ["¿Es un evento que se mide o un contexto que describe?"],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES ('pagos', 'hecho'), ('empleados', 'dimension'), ('calendario', 'dimension'), ('clics_web', 'hecho'),\n  ('sucursales', 'dimension') AS t(tabla, tipo)")
b.ejercicio("m3", "¿Qué modelo es?", """Escribe `estrella`, `copo de nieve` o `data vault`. Columnas: `caso`, `modelo`.

1. Hubs, links y satélites.
2. Hechos en el centro y una sola tabla por dimensión.
3. La dimensión producto apunta a otra tabla de categorías.""", ["Repasa la comparación."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT * FROM VALUES (1, 'data vault'), (2, 'estrella'), (3, 'copo de nieve') AS t(caso, modelo)")
b.ejercicio("d1", "Dimensión de fechas", "Crea una dimensión con todos los días del segundo trimestre de 2026. Columnas: `fecha`, `mes` (número), `dia_semana` (1 = domingo).", ["`explode(sequence(DATE '2026-04-01', DATE '2026-06-30', INTERVAL 1 DAY))`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT f AS fecha, month(f) AS mes, dayofweek(f) AS dia_semana\nFROM (SELECT explode(sequence(DATE '2026-04-01', DATE '2026-06-30', INTERVAL 1 DAY)) AS f)")
b.ejercicio("d2", "Ventas por vendedor vigente", "Une `hechos` con `b13_dim_vendedor` según la vigencia. Importe por vendedor. Columnas: `vendedor`, `importe`.", ["Tienda igual y `fecha` entre `desde` y `COALESCE(hasta, '9999-12-31')`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT v.vendedor, SUM(h.importe) AS importe FROM hechos h JOIN b13_dim_vendedor v\n  ON h.id_tienda = v.id_tienda AND h.fecha BETWEEN v.desde AND COALESCE(v.hasta, DATE '9999-12-31') GROUP BY v.vendedor")
b.ejercicio("s1", "De bronce a oro", """Los datos de bronce tienen duplicados y estados con mayúsculas distintas. Entrega una tabla de oro con el importe por estado normalizado (minúsculas, sin espacios), contando cada `id` una vez. Columnas: `estado`, `importe`.

```sql
SELECT * FROM VALUES (1, 'Entregado', 100), (1, 'Entregado', 100), (2, 'ENTREGADO ', 50), (3, 'cancelado', 80), (4, 'Cancelado', 20)
AS bronce(id, estado, importe)
```""", ["Plata: `DISTINCT` y `LOWER(TRIM(estado))`. Oro: `GROUP BY`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
WITH bronce AS (SELECT * FROM VALUES (1, 'Entregado', 100), (1, 'Entregado', 100), (2, 'ENTREGADO ', 50),
                (3, 'cancelado', 80), (4, 'Cancelado', 20) AS b(id, estado, importe)),
plata AS (SELECT DISTINCT id, LOWER(TRIM(estado)) AS estado, importe FROM bronce)
SELECT estado, SUM(importe) AS importe FROM plata GROUP BY estado""")
b.ejercicio("s2", "Medida que no se puede sumar", """Calcula el valor promedio del pedido de 2026 por región y el total general (`TOTAL`), como lo haría una metric view: recalculado en cada nivel, no como promedio de promedios. Redondea a pesos. Columnas: `region`, `promedio`.""", ["`GROUP BY ROLLUP(region)` con `SUM / COUNT(DISTINCT)`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT COALESCE(region, 'TOTAL') AS region, ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS promedio FROM ventas\nWHERE fecha >= '2026-01-01' GROUP BY ROLLUP(region)")

q = b.q
q("Medallón", "¿Qué capa contiene los datos como llegaron, sin transformar?", ("Bronce", "Conserva el original."), ("Plata", "Está limpia."), ("Oro", "Está lista para el negocio."), ("Platino", "No es una capa del medallón."))
q("Medallón", "¿A qué capa debe conectarse normalmente un dashboard de gerencia?", ("Oro", "Tiene datos modelados y agregados."), ("Bronce", "Puede tener duplicados y errores."), ("Plata", "Sirve más para explorar."), ("Al volumen de archivos", "No está gobernado como tabla."))
q("Medallón", "¿En qué capa se eliminan duplicados y se corrigen tipos?", ("Plata", "Es la capa de limpieza e integración."), ("Bronce", "Se guarda tal cual."), ("Oro", "Recibe datos ya limpios."), ("Marketplace", "No es una capa."))
q("Medallón", "¿Qué relación hay entre medallón y modelo estrella?", ("La estrella suele construirse en la capa oro", "Son conceptos complementarios."), ("Son dos nombres del mismo concepto", "Uno trata de calidad y otro de estructura."), ("La estrella reemplaza a la capa bronce", "No la reemplaza."), ("No se pueden usar juntos", "Se combinan."))
q("Estrella", "¿Qué contiene una tabla de hechos?", ("Eventos medibles y llaves hacia dimensiones", "Por ejemplo, ventas con cantidad e importe."), ("Descripciones de clientes y productos", "Eso son dimensiones."), ("Permisos por usuario", "Es gobierno."), ("Versiones de otras tablas", "Es el historial de Delta."))
q("Estrella", "¿Cuál de estas es una dimensión?", ("Tiendas, con ciudad y región", "Describe el contexto."), ("Pagos, con valor y fecha", "Es un hecho."), ("Clics, con duración", "Es un hecho."), ("Envíos, con peso y costo", "Es un hecho."))
q("Estrella", "¿Por qué la estrella facilita el análisis?", ("Cada dimensión se une con un solo join", "Las consultas son simples y rápidas."), ("No necesita ninguna llave", "Usa llaves."), ("Guarda todo el historial sin configurarlo", "Hace falta SCD tipo 2."), ("Elimina toda repetición de datos", "Las dimensiones repiten valores."))
q("Estrella", "¿Qué se decide primero al diseñar una tabla de hechos?", ("El nivel de detalle de cada fila", "Define qué medidas y dimensiones caben."), ("El color de los gráficos", "Es posterior."), ("El tamaño del warehouse", "No es del modelo."), ("El nombre de los usuarios", "No es del modelo."))
q("Copo de nieve", "¿Qué caracteriza al copo de nieve?", ("Dimensiones normalizadas en varias tablas", "Hay más joins y menos repetición."), ("Una sola tabla ancha", "Es una tabla desnormalizada."), ("Hubs, links y satélites", "Es data vault."), ("Hechos sin dimensiones", "No es un modelo dimensional."))
q("Copo de nieve", "¿Cuál es el costo principal del copo de nieve frente a la estrella?", ("Más joins por consulta", "Las jerarquías están en tablas separadas."), ("Más datos repetidos", "Tiene menos repetición."), ("Imposibilidad de agregar", "Se puede agregar."), ("No admite fechas", "Las admite."))
q("Data vault", "En data vault, ¿qué guarda un satélite?", ("Atributos descriptivos y su historia", "Con fecha de carga y fuente."), ("Solo la llave de negocio", "Eso es el hub."), ("Las relaciones entre entidades", "Eso es el link."), ("Los totales del dashboard", "No guarda agregados."))
q("Data vault", "¿En qué situación encaja mejor data vault?", ("Muchas fuentes cambiantes y necesidad de auditoría", "Es flexible y conserva la historia."), ("Un analista hace un gráfico para una reunión", "Es excesivo."), ("Una sola tabla pequeña de países", "Es excesivo."), ("Consultas simples con pocos joins", "Es el caso de la estrella."))
q("Data vault", "¿Qué tabla de data vault representa la relación entre cliente y pedido?", ("Link", "Conecta hubs."), ("Hub", "Guarda la llave de negocio."), ("Satellite", "Guarda atributos."), ("Fact", "Pertenece al modelo dimensional."))
q("Data vault", "¿Por qué se suele crear una estrella encima de un data vault?", ("Para que los analistas consulten con pocos joins", "Data vault integra; la estrella presenta."), ("Porque data vault no admite SQL", "Sí lo admite."), ("Porque data vault pierde el historial", "Lo conserva."), ("Porque Unity Catalog lo exige", "No lo exige."))
q("SCD", "¿Qué hace una dimensión SCD tipo 1 cuando cambia un atributo?", ("Sobrescribe el valor", "Se pierde el anterior."), ("Agrega una fila con vigencia", "Es tipo 2."), ("Rechaza el cambio", "Lo acepta."), ("Crea una tabla nueva", "No crea tablas."))
q("SCD", "Las comisiones se pagan por la región del vendedor en el momento de la venta. ¿Qué usas?", ("SCD tipo 2", "Conserva la región vigente en cada fecha."), ("SCD tipo 1", "Pierde la región anterior."), ("Una vista temporal", "No guarda historia."), ("UNION ALL de regiones", "No resuelve la vigencia."))
q("SCD", "Unes los hechos con una dimensión tipo 2 solo por id_cliente y el total se duplica. ¿Qué falta?", ("La condición de fechas de vigencia", "Cada cliente tiene varias versiones."), ("Un índice en la dimensión", "No corrige el resultado."), ("Un GROUP BY adicional", "Los datos ya están repetidos."), ("Un warehouse más grande", "No corrige el resultado."))
q("Metric views", "¿Con qué función se consulta una medida de una metric view?", ("MEASURE()", "Aplica la definición guardada."), ("SUM()", "La definición ya incluye la agregación."), ("METRIC()", "No es el nombre."), ("AGGREGATE()", "Es otra función, para arreglos."))
q("Metric views", "¿Qué problema resuelve una metric view?", ("Definiciones distintas del mismo indicador", "La fórmula vive en un solo lugar."), ("Archivos pequeños en Delta", "Eso es OPTIMIZE."), ("Falta de permisos en una tabla", "Eso es GRANT."), ("Ingesta lenta de archivos", "Eso es de ingesta."))
q("Metric views", "¿Qué define una metric view?", ("Dimensiones y medidas sobre una fuente", "Se escribe en YAML."), ("Usuarios y grupos con acceso", "Son permisos."), ("Clústeres y tamaños", "Es cómputo."), ("Colores y títulos de gráficos", "Es del dashboard."))
q("Metric views", "¿Por qué una razón como ingresos por pedido no debe sumarse entre regiones?", ("Hay que recalcularla en cada nivel", "Sumar o promediar razones da un valor incorrecto."), ("Porque los decimales se pierden", "No es la causa."), ("Porque Delta no admite divisiones", "Las admite."), ("Porque requiere data vault", "No tiene relación."))
q("Restricciones", "¿Qué hace PRIMARY KEY en una tabla de Unity Catalog?", ("Documenta la llave, sin impedir duplicados", "Es informativa."), ("Impide insertar duplicados", "No se comprueba."), ("Crea un índice para acelerar", "No crea índices."), ("Ordena la tabla por esa columna", "No la ordena."))
q("Restricciones", "¿Qué beneficio dan las llaves declaradas a Genie y a las herramientas de BI?", ("Les indican cómo unir las tablas", "Sirven como metadatos de relaciones."), ("Les dan permiso de lectura", "No conceden permisos."), ("Les permiten escribir datos", "No conceden permisos."), ("Reducen el tamaño de la tabla", "No la modifican."))
q("Elegir", "Analistas con SQL básico necesitan un modelo para varios dashboards de ventas. ¿Cuál eliges?", ("Estrella en oro", "Es el más simple de consultar."), ("Data vault en plata", "Requiere muchos joins."), ("Archivos JSON en bronce", "No están preparados."), ("Copo de nieve con 20 tablas", "Agrega complejidad."))
q("Elegir", "¿Qué dato va en la tabla de hechos y no en la dimensión producto?", ("El precio cobrado en cada venta", "Es una medida del evento."), ("La categoría del producto", "Describe al producto."), ("El nombre del producto", "Describe al producto."), ("La marca del producto", "Describe al producto."))
b.glosario(("Tabla de hechos", "Fact table", "Eventos medibles"), ("Dimensión", "Dimension", "Contexto para filtrar y agrupar"), ("Nivel de detalle", "Grain", "Lo que representa cada fila"), ("Esquema en estrella", "Star schema", "Hechos unidos a dimensiones desnormalizadas"),
    ("Copo de nieve", "Snowflake schema", "Estrella con dimensiones normalizadas"), ("Dimensión de cambio lento", "Slowly changing dimension (SCD)", "Dimensión cuyos atributos cambian"), ("Vista de métricas", "Metric view", "Medidas y dimensiones definidas una vez"))
b.resumen("Bronce: original. Plata: limpio. Oro: listo para el negocio.", "Estrella: hechos al centro y un join por dimensión. Copo: dimensiones normalizadas.", "Data vault: hubs, links y satélites; suele estar en plata.",
    "SCD 1 sobrescribe; SCD 2 guarda vigencias y se une por fechas.", "Metric view: medidas definidas una vez y consultadas con MEASURE().")
