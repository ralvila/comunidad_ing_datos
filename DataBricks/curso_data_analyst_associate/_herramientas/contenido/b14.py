from bloque import DBX, Bloque
from figuras import arbol

b = Bloque(14, "visualizaciones", "Visualizaciones: elegir, crear y leer gráficos",
    "Gráficos en notebooks y en el editor SQL, qué tipo usar según la pregunta y errores que confunden",
    "elegir el gráfico que responde la pregunta y crearlo en Databricks.",
    ["Elegir el **tipo de gráfico** según la pregunta.", "Crear visualizaciones en el **editor SQL** y en **notebooks**.", "Preparar con SQL los datos que cada gráfico necesita.", "Reconocer gráficos que **engañan** o no se leen."],
    ["De la pregunta al gráfico.", "Crear una visualización.", "Los tipos que debes conocer.", "Errores de lectura.", "Color y formato."],
    {6: "crear visualizaciones en notebooks y en el editor SQL; elegir la visualización adecuada"})
V = DBX + "dashboards/manage/visualizations/"

# Cifras de Tienda Andina en millones de pesos (las mismas que devuelven las consultas de este bloque)
MESES = [14.2, 9.2, 18.8, 16.7, 20.3, 16.8, 13.0, 17.7, 12.9, 13.2, 10.1, 41.7, 19.8, 14.0, 18.4, 15.7, 13.0, 15.4]
CATEGORIAS = [("Artesanías", 105.5), ("Equipos", 102.8), ("Hogar", 39.8), ("Café", 38.6), ("Despensa", 14.3)]
PEDIDOS = [323, 210, 155, 98, 63, 48, 40, 27, 19, 13, 19, 12, 7, 3, 2, 1, 0, 0, 1, 0, 0, 1]
DISPERSION = [(68, 229), (23, 274), (12, 294), (26, 226), (119, 198), (15, 208), (145, 174), (19, 297), (240, 160), (32, 289), (210, 187), (24, 202),
              (29, 189), (38, 506), (180, 186), (289, 159), (9, 269), (84, 164), (95, 168)]


def _limpio(ax, titulo, eje="y"):
    ax.set_title(titulo, fontsize=9, loc="left", fontweight="bold", pad=8)
    for lado in ("top", "right", "left" if eje == "y" else "bottom"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#d5dbe3")
    ax.grid(axis=eje, color="#e6eaef", lw=0.8); ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=7.5, colors="#666666")


def cuatro_graficos(destino):
    from figuras import AZUL, plt
    fig, axs = plt.subplots(2, 2, figsize=(9.5, 5.6), dpi=200)
    a = axs[0][0]; _limpio(a, "Línea: importe por mes (millones de pesos)")
    a.plot(range(18), MESES, color=AZUL, lw=2); a.set_ylim(0, 48)
    a.set_xticks([0, 5, 11, 17], ["ene 25", "jun 25", "dic 25", "jun 26"]); a.annotate("41,7", (11, 41.7), (0, 5), textcoords="offset points", ha="center", fontsize=8)
    a = axs[0][1]; _limpio(a, "Barras: importe por categoría (millones de pesos)", "x")
    n, v = zip(*CATEGORIAS[::-1]); a.barh(n, v, color=AZUL, height=0.5)
    for i, x in enumerate(v):
        a.text(x + 1.5, i, f"{x:.1f}".replace(".", ","), va="center", fontsize=7.5)
    a.set_xlim(0, 120)
    a = axs[1][0]; _limpio(a, "Histograma: pedidos según su valor (cientos de miles)")
    a.bar(range(22), PEDIDOS, color=AZUL, width=0.88, align="edge"); a.set_xticks([0, 5, 10, 15, 20]); a.set_xlabel("Valor del pedido", fontsize=7.5, color="#666666")
    a = axs[1][1]; _limpio(a, "Dispersión: precio (miles) y unidades vendidas")
    a.scatter(*zip(*DISPERSION), s=42, color=AZUL, edgecolor="white", lw=1.2); a.set_ylim(0, 560); a.set_xlabel("Precio de lista", fontsize=7.5, color="#666666")
    a.annotate("Café en grano", (38, 506), (8, -3), textcoords="offset points", fontsize=7.5)
    fig.tight_layout(h_pad=2, w_pad=2); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def eje_enganoso(destino):
    from figuras import AZUL, plt
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 2.5), dpi=200)
    n, v = ["Artesanías", "Equipos"], [105.5, 102.8]
    for a, t, y in ((axs[0], "Engaña: el eje empieza en 102", (102, 106)), (axs[1], "Correcto: el eje empieza en 0", (0, 120))):
        _limpio(a, t); a.bar(n, v, color=AZUL, width=0.35); a.set_ylim(*y); a.set_xlim(-0.6, 1.6)
        for i, x in enumerate(v):
            a.text(i, x + (y[1] - y[0]) * 0.02, f"{x:.1f}".replace(".", ","), ha="center", fontsize=8)
    fig.tight_layout(w_pad=3); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


b.sec("De la pregunta al gráfico", """
No empieces por el gráfico. Empieza por la pregunta{{AI/BI dashboard visualization types|https://docs.databricks.com/aws/en/dashboards/manage/visualizations/types}}:

| Pregunta | Gráfico | En Databricks |
|---|---|---|
| ¿Cuánto es hoy? | Un número grande, con comparación | **Counter** |
| ¿Cómo cambia en el tiempo? | Líneas | **Line** o **Area** |
| ¿Qué categoría es mayor? | Barras ordenadas | **Bar** |
| ¿Qué parte del total es? (2 a 5 partes) | Circular o barras apiladas al 100 % | **Pie**, **Bar** |
| ¿Cómo se distribuyen los valores? | Histograma o cajas | **Histogram**, **Box** |
| ¿Hay relación entre dos medidas? | Dispersión | **Scatter**, **Bubble** |
| ¿Cómo se combinan dos categorías? | Mapa de calor | **Heatmap** |
| ¿Dónde ocurre? | Mapa | **Choropleth** (regiones), **Point map** (coordenadas) |
| ¿Dónde se pierden usuarios en un proceso? | Embudo | **Funnel** |
| ¿Qué sumó y qué restó? | Cascada | **Waterfall** |
| ¿Cómo fluye entre etapas? | Flujo | **Sankey** |
| ¿Cuál es el valor exacto? | Tabla | **Table**, **Pivot** |
""")
b.fig(cuatro_graficos, "Cuatro preguntas, cuatro gráficos, con los datos de Tienda Andina.")
b.casos("¿es el gráfico correcto?",
    ("Un gráfico circular con 19 productos.", "no", "No se distinguen las partes. Usa barras ordenadas, o los 10 primeros y \"Otros\"."),
    ("Una línea que une las ventas de Centro, Caribe y Pacífico.", "no", "Las regiones no tienen orden: la línea sugiere una evolución que no existe. Usa barras."),
    ("Un contador con las ventas del mes y la variación frente al mes anterior.", "si", "Responde \"cuánto es\" y da contexto."))

b.sec("Crear una visualización en el editor SQL y en un notebook", """
En los dos lugares el camino es el mismo{{Visualizations in Databricks notebooks and SQL editor|https://docs.databricks.com/aws/en/visualizations/}}:

1. Ejecuta la consulta.
2. En los resultados pulsa **+** → **Visualization**.
3. Elige el tipo, el eje **X**, el eje **Y** y su agregación, y si quieres **Group by**, que crea una serie por valor.
4. Ajusta título, formato de los ejes y colores. Pulsa **Save**.
5. Desde el menú de la visualización puedes agregarla a un dashboard.

* Una consulta puede tener **varias** visualizaciones: cambian la forma de ver, no los datos.
* Si vuelves a ejecutar la consulta, la visualización se actualiza.
* El **filtro** de la tabla de resultados actúa sobre las filas mostradas; para filtrar toda la tabla usa `WHERE`.
* En un notebook de Python, `display(df)` muestra la tabla y el mismo botón **+**.

### Laboratorio en la interfaz

Ejecuta las cuatro consultas de este bloque en el editor SQL y crea con cada una el gráfico indicado: línea, barras, histograma y dispersión.
""")
b.sql("""
-- 1. Línea. X: mes, Y: importe
SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe
FROM ventas GROUP BY ALL ORDER BY mes""")
b.sql("""
-- 2. Barras horizontales. Y: categoría, X: importe
SELECT categoria, SUM(importe) AS importe FROM ventas GROUP BY categoria ORDER BY importe DESC""")
b.sql("""
-- 3. Histograma. X: valor_pedido. El gráfico cuenta los pedidos por intervalo: no agregues tú
SELECT id_pedido, SUM(importe) AS valor_pedido FROM ventas GROUP BY id_pedido ORDER BY id_pedido""")
b.sql("""
-- 4. Dispersión. X: precio, Y: unidades. Un punto por producto
SELECT p.producto, p.precio, SUM(v.cantidad) AS unidades
FROM ventas v JOIN productos p ON v.producto = p.producto GROUP BY ALL ORDER BY unidades DESC""")

b.sec("Tipos que aparecen en el examen", """
| Gráfico | Datos que necesita | Detalle |
|---|---|---|
| **Counter** | Una fila con el valor; opcional, el objetivo o el valor anterior | Colores por condición |
| **Combo** | Una medida en barras y otra en línea | Úsalo cuando comparten unidad o la relación es clara |
| **Stacked bar** | Categoría, serie y valor | Compara totales; las series intermedias se leen mal |
| **Heatmap** | Dos categorías y un valor | Una sola escala de color |
| **Pivot** | Filas, columnas y valor | Para leer cifras exactas, con totales |
| **Box** | Valores individuales | Muestra mediana, cuartiles y valores extremos |
| **Funnel** | Etapa y conteo | Etapas en orden |
| **Cohort** | Grupo inicial, periodo y retención | Típico de clientes que vuelven |
| **Sankey** | Origen, destino y valor | Flujo entre etapas |
| **Choropleth** | Nombre o código de región y valor | Compara mejor tasas que totales |
""")
b.sql("""
-- Mapa de calor: X trimestre, Y región, color importe
SELECT region, CONCAT('T', QUARTER(fecha)) AS trimestre, SUM(importe) AS importe
FROM ventas WHERE YEAR(fecha) = 2025 GROUP BY ALL ORDER BY region, trimestre""")
b.sql("""
-- Counter: el valor de junio de 2026 y el del mes anterior
SELECT SUM(importe) FILTER (WHERE fecha >= '2026-06-01') AS actual,
       SUM(importe) FILTER (WHERE fecha < '2026-06-01') AS anterior
FROM ventas WHERE fecha >= '2026-05-01'""")
b.casos("¿sirve este tipo?",
    ("Quieres ver si los precios altos se venden menos unidades.", "si", "**Scatter**: relaciona dos medidas, un punto por producto."),
    ("Quieres mostrar la distribución de tiempos de entrega con un promedio en un contador.", "no", "El promedio oculta la dispersión. Usa histograma o cajas."),
    ("Un mapa muestra ventas totales por departamento.", "depende", "Suele reflejar la población. Considera ventas por habitante, o barras."))

b.sec("Gráficos que confunden", """
* **Eje recortado en barras.** La longitud de la barra es el dato: el eje debe empezar en cero. En una línea sí puedes acercarte, si lo indicas.
* **Dos ejes verticales** con escalas distintas: sugieren relaciones que no existen. Usa dos gráficos.
* **Demasiadas series.** Más de 5 o 6 líneas no se siguen. Agrupa el resto en "Otros" o filtra.
* **Barras sin orden.** Ordena por valor, salvo que la categoría tenga un orden propio (meses, tallas).
* **Periodo incompleto.** El mes en curso siempre parece una caída. Exclúyelo o márcalo.
""")
b.fig(eje_enganoso, "Los mismos datos con dos ejes. La diferencia real es de 2,6 %.")
b.casos("¿el gráfico es honesto?",
    ("Un gráfico de barras empieza en 90 porque \"así se ve la diferencia\".", "no", "Exagera la diferencia. Empieza en 0, o muestra la diferencia como otra medida."),
    ("Una línea de temperatura entre 18 y 24 grados, con el eje de 15 a 25.", "si", "En una línea se lee la posición, no la longitud. El eje está rotulado."),
    ("Una línea mensual incluye el mes actual, con 3 días de datos.", "depende", "Es válido solo si se marca como parcial."))

b.sec("Color y formato", """
* **Categorías**: un color por valor, el **mismo** en todo el dashboard.
* **Magnitud**: un solo tono, de claro a oscuro.
* **Bien o mal**: verde y rojo solo para estados, siempre con texto o icono, porque hay personas que no los distinguen.
* **Números**: formato con unidad (`$ 41,7 M`), sin decimales que no aportan.
* **Título**: di qué se ve. "Importe mensual por región, millones de pesos" es mejor que "Gráfico 1".
""")
b.consejos(["Escribe la pregunta antes de elegir el gráfico.", "Ordena las barras por valor.", "Usa el mismo color para la misma categoría.", "Agrega título, unidad y periodo."],
    ["Circular con muchas partes.", "Barras con eje recortado.", "Líneas entre categorías sin orden.", "Mostrar 12 decimales en un contador."],
    ["*Trend over time* → **line**.", "*Compare categories* → **bar**.", "*Distribution* → **histogram** o **box**.", "*Correlation between two measures* → **scatter**.", "*Single KPI* → **counter**.", "*Exact values* → **table** o **pivot**."])

b.resuelto("🟢", "Datos para un contador", "Calcula para un contador el número de pedidos de 2026 y el porcentaje cancelado.", "Un contador necesita **una fila**. Cada columna puede alimentar un contador distinto.",
    "SELECT COUNT(*) AS pedidos, ROUND(100 * COUNT_IF(estado = 'cancelado') / COUNT(*), 1) AS pct_cancelado\nFROM pedidos WHERE fecha_pedido >= '2026-01-01'")
b.resuelto("🟡", "Los 5 primeros y Otros", "Prepara un gráfico de barras con los 5 productos de mayor importe y el resto agrupado.", "Se numera cada producto y se cambia el nombre de los que quedan después del quinto.",
    """
WITH p AS (SELECT producto, SUM(importe) AS importe, RANK() OVER (ORDER BY SUM(importe) DESC) AS r FROM ventas GROUP BY producto)
SELECT IF(r <= 5, producto, 'Otros') AS producto, SUM(importe) AS importe FROM p GROUP BY ALL
ORDER BY producto = 'Otros', importe DESC""")
b.resuelto("🔴", "Barras apiladas al 100 %", "Participación de cada región por trimestre de 2025, para comparar la composición.", "La ventana calcula el total de cada trimestre. En Databricks también puedes elegir la opción de apilar al 100 % y entregar solo los importes.",
    """
SELECT QUARTER(fecha) AS trimestre, region, ROUND(100 * SUM(importe) / SUM(SUM(importe)) OVER (PARTITION BY QUARTER(fecha)), 1) AS pct
FROM ventas WHERE YEAR(fecha) = 2025 GROUP BY ALL ORDER BY trimestre, pct DESC""")
b.resuelto("🟣", "Cascada entre dos años", "Compara el primer semestre de 2025 y de 2026: qué categorías suman y cuáles restan.", "La cascada necesita el cambio por categoría. El primer y el último valor son los totales.",
    """
WITH s AS (SELECT categoria, SUM(importe) FILTER (WHERE YEAR(fecha) = 2025) AS a, SUM(importe) FILTER (WHERE YEAR(fecha) = 2026) AS b
           FROM ventas WHERE MONTH(fecha) <= 6 GROUP BY categoria)
SELECT 1 AS orden, 'Semestre 1 de 2025' AS concepto, SUM(a) AS valor FROM s
UNION ALL SELECT 2, categoria, b - a FROM s
UNION ALL SELECT 3, 'Semestre 1 de 2026', SUM(b) FROM s ORDER BY orden, valor DESC""")

b.ejercicio("m1", "Elige el gráfico", """Usa `linea`, `barras`, `histograma`, `dispersion` o `counter`. Columnas: `caso`, `grafico`.

1. Evolución diaria de pedidos.
2. Ventas por tienda.
3. Relación entre descuento y cantidad.
4. Distribución del valor de los pedidos.
5. Total de clientes activos.""", ["Repasa la tabla de la sección 1."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT * FROM VALUES (1, 'linea'), (2, 'barras'), (3, 'dispersion'), (4, 'histograma'), (5, 'counter') AS t(caso, grafico)")
b.ejercicio("m2", "Línea con dos series", "Importe mensual de 2026 de las categorías `Café` y `Equipos`, en formato largo. Columnas: `mes` (primer día, tipo fecha), `categoria`, `importe`.", ["Una fila por mes y categoría; `categoria` será **Group by**."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, categoria, SUM(importe) AS importe FROM ventas\nWHERE fecha >= '2026-01-01' AND categoria IN ('Café', 'Equipos') GROUP BY ALL")
b.ejercicio("m3", "Embudo de estados", "Prepara un embudo con pedidos: `1. creados` (todos), `2. no cancelados` y `3. entregados`. Columnas: `etapa`, `pedidos`.", ["Tres consultas con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT '1. creados' AS etapa, COUNT(*) AS pedidos FROM pedidos\nUNION ALL SELECT '2. no cancelados', COUNT(*) FROM pedidos WHERE estado <> 'cancelado'\nUNION ALL SELECT '3. entregados', COUNT(*) FROM pedidos WHERE estado = 'entregado'")
b.ejercicio("d1", "Histograma a mano", "Cuenta pedidos de `ventas` por intervalos de 200 000 pesos según su valor. Columnas: `desde` (inicio del intervalo), `pedidos`.", ["Primero el valor por pedido.", "`floor(valor / 200000) * 200000`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT floor(valor / 200000) * 200000 AS desde, COUNT(*) AS pedidos\nFROM (SELECT id_pedido, SUM(importe) AS valor FROM ventas GROUP BY id_pedido) GROUP BY ALL")
b.ejercicio("d2", "Datos para una caja", "Para un gráfico de cajas del valor del pedido por región, calcula la mediana (`percentile_cont` interpolado, función `median`), y los valores mínimo y máximo. Columnas: `region`, `minimo`, `mediana`, `maximo`.", ["Agrega primero por pedido."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT region, MIN(v) AS minimo, median(v) AS mediana, MAX(v) AS maximo\nFROM (SELECT region, id_pedido, SUM(importe) AS v FROM ventas GROUP BY region, id_pedido) GROUP BY region")
b.ejercicio("s1", "Cohorte de clientes", """Agrupa a los clientes por el **trimestre** de su primera compra y calcula cuántos compraron en el trimestre 0 (el mismo), 1 y 2 después. Columnas: `cohorte` (primer día del trimestre, tipo fecha), `periodo`, `clientes`. Incluye solo periodos 0, 1 y 2.""",
["`MIN(trimestre) OVER (PARTITION BY id_cliente)`.", "Periodo = `months_between(trimestre, cohorte) / 3`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
WITH t AS (SELECT DISTINCT id_cliente, CAST(date_trunc('QUARTER', fecha) AS DATE) AS tri FROM ventas WHERE id_cliente IS NOT NULL),
c AS (SELECT id_cliente, tri, MIN(tri) OVER (PARTITION BY id_cliente) AS cohorte FROM t)
SELECT cohorte, CAST(months_between(tri, cohorte) / 3 AS INT) AS periodo, COUNT(DISTINCT id_cliente) AS clientes
FROM c WHERE months_between(tri, cohorte) / 3 <= 2 GROUP BY ALL""")
b.ejercicio("s2", "Base común", """Dos categorías muy distintas en tamaño no se comparan bien en una línea. Calcula para `Artesanías` y `Despensa` un índice por trimestre con base 100 en el primer trimestre de 2025, con un decimal. Columnas: `categoria`, `trimestre` (primer día, tipo fecha), `indice`.""",
["`FIRST_VALUE(importe) OVER (PARTITION BY categoria ORDER BY trimestre)`."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
WITH t AS (SELECT categoria, CAST(date_trunc('QUARTER', fecha) AS DATE) AS trimestre, SUM(importe) AS importe
           FROM ventas WHERE categoria IN ('Artesanías', 'Despensa') GROUP BY ALL)
SELECT categoria, trimestre,
       ROUND(100 * importe / FIRST_VALUE(importe) OVER (PARTITION BY categoria ORDER BY trimestre), 1) AS indice FROM t""")

q = b.q
q("Elegir", "Quieres mostrar la evolución de las ventas diarias durante un año. ¿Qué gráfico usas?", ("Línea", "Muestra la tendencia en el tiempo."), ("Circular", "Muestra partes de un total."), ("Dispersión", "Relaciona dos medidas."), ("Embudo", "Muestra etapas."))
q("Elegir", "¿Qué gráfico compara mejor las ventas de 12 tiendas?", ("Barras ordenadas por valor", "La longitud se compara con facilidad."), ("Circular con 12 partes", "Las partes se confunden."), ("Línea que une las tiendas", "No hay orden entre ellas."), ("Mapa de calor de una fila", "El color es menos preciso que la longitud."))
q("Elegir", "¿Qué visualización muestra si el precio se relaciona con las unidades vendidas?", ("Scatter", "Un punto por producto con dos medidas."), ("Counter", "Muestra un valor."), ("Funnel", "Muestra etapas."), ("Choropleth", "Muestra regiones."))
q("Elegir", "¿Qué gráfico muestra la distribución de los tiempos de entrega?", ("Histograma", "Cuenta casos por intervalo."), ("Circular", "Muestra partes de un total."), ("Sankey", "Muestra flujos."), ("Counter", "Muestra un solo número."))
q("Elegir", "Gerencia quiere un único número con los ingresos del mes frente a la meta. ¿Qué usas?", ("Counter con valor y objetivo", "Es el indicador directo."), ("Tabla con todos los pedidos", "Obliga a sumar."), ("Línea de tres años", "Responde otra pregunta."), ("Box plot por tienda", "Muestra dispersión."))
q("Elegir", "¿Qué visualización muestra en qué paso del registro abandonan los usuarios?", ("Funnel", "Muestra el conteo por etapa."), ("Heatmap", "Cruza dos categorías."), ("Area", "Muestra evolución."), ("Pivot", "Muestra cifras cruzadas."))
q("Elegir", "¿Cuándo es adecuado un gráfico circular?", ("Con pocas partes de un mismo total", "Entre 2 y 5 partes se leen bien."), ("Con una serie diaria de un año", "Usa una línea."), ("Con 30 productos", "No se distinguen."), ("Con dos medidas distintas", "Usa dispersión."))
q("Elegir", "¿Qué visualización muestra qué categorías aumentaron o redujeron el total entre dos años?", ("Waterfall", "Muestra aportes positivos y negativos."), ("Pie", "No muestra negativos."), ("Histogram", "Muestra distribución."), ("Point map", "Muestra ubicaciones."))
q("Elegir", "Quieres ver ventas por día de la semana y hora en una sola vista. ¿Qué usas?", ("Heatmap", "Dos categorías y un valor en color."), ("Counter", "Un solo valor."), ("Pie", "Partes de un total."), ("Funnel", "Etapas."))
q("Elegir", "El usuario necesita leer cifras exactas por región y trimestre. ¿Qué usas?", ("Pivot", "Muestra los valores con totales."), ("Scatter", "No muestra cifras exactas."), ("Area apilada", "Las series se leen mal."), ("Sankey", "Muestra flujos."))
q("Elegir", "¿Qué gráfico resume mediana, cuartiles y valores extremos por grupo?", ("Box", "Permite comparar distribuciones."), ("Bar", "Muestra un valor por grupo."), ("Line", "Muestra evolución."), ("Counter", "Muestra un valor."))
q("Elegir", "Tienes latitud y longitud de cada tienda. ¿Qué visualización usas?", ("Point map", "Ubica cada punto por coordenadas."), ("Choropleth", "Colorea regiones por nombre o código."), ("Scatter 3D", "No es un mapa."), ("Heatmap", "Cruza categorías."))
q("Crear", "¿Cómo creas una visualización desde los resultados del editor SQL?", ("Con el botón + y Visualization", "Aparece junto a los resultados."), ("Con CREATE VISUALIZATION en SQL", "No existe esa sentencia."), ("Exportando a CSV y subiéndolo", "No hace falta."), ("Desde la pestaña Permissions", "Muestra privilegios."))
q("Crear", "¿Cuántas visualizaciones puede tener una misma consulta?", ("Varias", "Comparten los mismos datos."), ("Solo una", "Puedes agregar más."), ("Una por usuario", "No hay ese límite."), ("Ninguna si usa JOIN", "Los joins no lo impiden."))
q("Crear", "Creas una línea y quieres una serie por región. ¿Qué configuras?", ("Group by: region", "Crea una serie por valor."), ("Y: region", "El eje Y es la medida."), ("Un filtro por region", "Deja solo una."), ("LIMIT 5 en la consulta", "Recorta filas."))
q("Crear", "Vuelves a ejecutar la consulta con datos nuevos. ¿Qué pasa con su visualización?", ("Se actualiza", "Usa el resultado de la consulta."), ("Se borra", "Se conserva."), ("Queda con los datos antiguos", "Toma el resultado nuevo."), ("Se convierte en tabla", "Conserva su tipo."))
q("Crear", "¿Qué función muestra en un notebook de Python un DataFrame con opción de graficarlo?", ("display(df)", "Agrega el botón + para visualizar."), ("print(df)", "Muestra texto."), ("df.explain()", "Muestra el plan."), ("df.cache()", "Guarda en memoria."))
q("Crear", "Para un histograma del valor de los pedidos, ¿qué entrega la consulta?", ("Una fila por pedido con su valor", "El gráfico calcula los intervalos."), ("Una sola fila con el promedio", "Pierde la distribución."), ("El total por mes", "Es para una línea."), ("La lista de clientes", "No tiene la medida."))
q("Errores", "Un gráfico de barras tiene el eje Y desde 95 hasta 100. ¿Qué problema tiene?", ("Exagera las diferencias", "En barras el eje debe empezar en 0."), ("Oculta los nulos", "No es el problema."), ("Consume más cómputo", "No tiene relación."), ("No admite categorías", "Las admite."))
q("Errores", "¿Por qué evitar dos ejes Y con escalas distintas?", ("Sugieren relaciones que dependen de la escala", "Es mejor usar dos gráficos."), ("Databricks no los permite", "Existe el gráfico combinado."), ("Hacen más lenta la consulta", "No es la razón."), ("Solo funcionan con fechas", "No es la razón."))
q("Errores", "Un gráfico de líneas tiene 25 series y no se entiende. ¿Qué haces?", ("Mostrar las principales y agrupar el resto", "Se lee lo importante."), ("Agregar 25 colores más vivos", "Sigue sin leerse."), ("Pasarlo a un circular", "Es peor."), ("Reducir el tamaño del gráfico", "Es peor."))
q("Errores", "La línea de ventas mensuales cae mucho en el último mes, que va por el día 3. ¿Qué haces?", ("Excluir o marcar el mes incompleto", "Evita una conclusión falsa."), ("Avisar que las ventas se desplomaron", "El mes no ha terminado."), ("Multiplicar el valor por 10", "Inventa datos."), ("Borrar todos los meses anteriores", "Pierde la tendencia."))
q("Formato", "En un dashboard, la región Caribe es azul en un gráfico y roja en otro. ¿Qué corriges?", ("Usar el mismo color para la misma categoría", "Evita confusiones."), ("Quitar todos los colores", "No es necesario."), ("Usar un color al azar en cada gráfico", "Empeora."), ("Cambiar el nombre de la región", "No resuelve."))
q("Formato", "¿Qué escala de color conviene para representar una magnitud de baja a alta?", ("Un solo tono, de claro a oscuro", "El orden se percibe con facilidad."), ("Arcoíris", "No tiene un orden claro."), ("Verde y rojo alternados", "Sugieren bueno y malo."), ("Colores aleatorios", "No comunican magnitud."))
q("Formato", "¿Cuál es el mejor título para un gráfico?", ("Importe mensual por región, millones de pesos", "Dice medida, detalle y unidad."), ("Gráfico 1", "No describe nada."), ("Datos", "Es muy general."), ("Resultado de la consulta final", "No dice qué se mide."))
b.glosario(("Contador", "Counter", "Un indicador en un número"), ("Dispersión", "Scatter plot", "Relación entre dos medidas"), ("Mapa de calor", "Heatmap", "Valor en color para dos categorías"), ("Cascada", "Waterfall", "Aportes que suman y restan"),
    ("Embudo", "Funnel", "Conteo por etapas"), ("Mapa coroplético", "Choropleth map", "Regiones coloreadas por valor"), ("Serie", "Series", "Conjunto de puntos de una categoría"))
b.resumen("Pregunta primero, gráfico después.", "Tiempo: línea. Categorías: barras. Distribución: histograma. Relación: dispersión. Un valor: counter.", "En barras, el eje empieza en cero.", "Se crean con + → Visualization en el editor SQL y en notebooks.", "Un color por categoría en todo el dashboard.")
