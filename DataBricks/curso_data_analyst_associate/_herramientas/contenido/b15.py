from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(15, "dashboards", "Dashboards AI/BI: páginas, datasets, widgets y parámetros",
    "Construir un dashboard de varias páginas con filtros, parámetros y datos bien preparados",
    "construir desde cero un dashboard que responda preguntas y se pueda explorar.",
    ["Explicar las partes de un **dashboard AI/BI**: datasets, páginas y widgets.", "Crear un dashboard de **varias páginas**.", "Distinguir **filtros de campo** y **parámetros**, y usarlos bien.",
     "Escribir datasets eficientes.", "Usar Genie Code para crear gráficos con lenguaje natural."],
    ["Partes de un dashboard.", "Construirlo paso a paso.", "Filtros.", "Parámetros.", "Datasets eficientes."],
    {6: "dashboards con varias páginas, datasets y widgets; parámetros"})

b.sec("Las partes de un dashboard AI/BI", """
Un **dashboard AI/BI** es la herramienta de informes de Databricks{{Dashboards|https://docs.databricks.com/aws/en/dashboards/}}.

| Parte | Qué es |
|---|---|
| **Pestaña Data** | Aquí defines los **datasets**: consultas SQL, tablas, vistas o metric views |
| **Página** (*page*) | Un lienzo (*canvas*) con widgets. Un dashboard puede tener varias |
| **Widget** | Visualización, filtro, texto, imagen o enlace |
| **Borrador** (*draft*) | La versión que editas |
| **Versión publicada** | La que ven los usuarios. No cambia hasta que vuelves a publicar |

* Un dataset alimenta varios widgets, en cualquier página.
* Los datos no se copian al dashboard: las consultas corren en un **SQL warehouse**.
""")
b.fig(flujo, "De los datos al usuario.", ["Tablas oro", "Dataset", "Widgets en páginas", "Borrador", "Publicado"], detalle=["Unity Catalog", "consulta SQL", "gráficos y filtros", "solo editores", "usuarios"])

b.sec("Construir un dashboard de dos páginas", """
### Laboratorio en la interfaz

**Datos**

1. **Dashboards** → **Create dashboard**. Nómbralo `Ventas Tienda Andina`.
2. En la pestaña **Data** → **Create from SQL**, pega la primera consulta de abajo y llama al dataset `ventas_dia`.
3. Agrega la segunda como `resumen`.

**Página 1: Resumen**

4. Vuelve a la página y renómbrala `Resumen`.
5. **Add a visualization** → tipo **Counter**, dataset `resumen`, valor `importe`. Repite con `pedidos` y `valor_promedio`.
6. Agrega una **línea**: dataset `ventas_dia`, X = `fecha` agrupada por mes, Y = `SUM(importe)`.
7. Agrega **barras**: Y = `categoria`, X = `SUM(importe)`, ordenadas por valor.
8. **Add a filter** → **Date range picker** sobre `ventas_dia.fecha`.

**Página 2: Detalle**

9. Con **+** agrega una página `Detalle`, con una **tabla** o un **pivot** por tienda y categoría, y un filtro **Multiple values** sobre `region`.
10. Pulsa **Publish** (Bloque 16).

**Con ayuda de Genie Code:** al agregar una visualización puedes describirla, por ejemplo `barras de importe por región en 2026, de mayor a menor`. Revisa la agregación y los campos que eligió.
""")
b.sql("""
-- Dataset ventas_dia: detalle suficiente para filtrar por fecha, región, tienda y categoría
SELECT fecha, region, tienda, categoria, SUM(importe) AS importe, SUM(importe - costo) AS margen,
       SUM(cantidad) AS unidades
FROM workspace.curso_analista.ventas
GROUP BY ALL
ORDER BY fecha, region, tienda, categoria""")
b.sql("""
-- Dataset resumen: una fila para los contadores
SELECT SUM(importe) AS importe, COUNT(DISTINCT id_pedido) AS pedidos,
       ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS valor_promedio
FROM workspace.curso_analista.ventas""")
b.casos("¿está bien armado?",
    ("Un dashboard tiene 40 gráficos en una sola página.", "no", "Es difícil de leer y ejecuta muchas consultas. Divide por tema en páginas y deja lo principal en la primera."),
    ("Cinco gráficos usan el mismo dataset con distinta agregación.", "si", "Se reutiliza un dataset: menos consultas y cifras coherentes."),
    ("Un contador usa un dataset sin el campo `region` y el filtro de región no lo afecta.", "depende", "Es lo esperado: un filtro solo actúa sobre datasets conectados a él. Agrega el campo al dataset o indica que es el total."))

b.sec("Filtros", """
Un **filtro** es un widget con el que el usuario limita los datos{{Use dashboard filters|https://docs.databricks.com/aws/en/dashboards/manage/filters/}}.

| Alcance | Afecta a | Cuándo |
|---|---|---|
| **Global** | Todas las páginas | Fecha o región para todo el informe |
| **De página** | Los widgets de esa página conectados al mismo dataset | Un análisis concreto |
| **De widget** (estático) | Un gráfico, sin control visible | Un gráfico fijo, por ejemplo solo `Café` |

Tipos: un valor, varios valores, fecha, rango de fechas, texto y rango numérico. Además, al hacer clic en una barra u otro punto, el **filtrado cruzado** (*cross-filtering*) filtra los demás gráficos del mismo dataset.
""")

b.sec("Parámetros", """
Un **parámetro** es un valor que se inserta **en el SQL del dataset**. Se escribe `:nombre`{{Work with dashboard parameters|https://docs.databricks.com/aws/en/dashboards/manage/filters/parameters}}:

```sql
SELECT date_trunc(:grano, fecha) AS periodo, SUM(importe) AS importe
FROM workspace.curso_analista.ventas
WHERE fecha BETWEEN :rango.min AND :rango.max
  AND (:region = 'Todas' OR region = :region)
GROUP BY ALL
```

| | Filtro de campo | Parámetro |
|---|---|---|
| Actúa sobre | El **resultado** del dataset | El **SQL**, antes de ejecutar |
| Requiere | Un campo en el resultado | `:nombre` en la consulta |
| Bueno para | Explorar datos ya agregados | Reducir datos muy grandes, cambiar el nivel de detalle o simular un valor |

* **Tipos**: String, Date, Date and Time, Numeric, y rangos con `.min` y `.max`.
* **Varios valores**: `array_contains(:regiones, region)`.
* **Fechas relativas** como valor por defecto: `now-30d/d`.
* Un parámetro inserta un **valor**. Para un nombre de tabla o columna usa `IDENTIFIER(:tabla)`.
* La sintaxis `{{ }}` de los dashboards antiguos ya no se usa.
""")
b.md("En un notebook puedes probar la misma consulta con `args`. Cambia los valores y vuelve a ejecutar:")
b.py('''
consulta = """
SELECT date_trunc(:grano, fecha) AS periodo, SUM(importe) AS importe
FROM ventas
WHERE fecha BETWEEN :desde AND :hasta AND (:region = 'Todas' OR region = :region)
GROUP BY ALL ORDER BY periodo"""

for region in ("Todas", "Caribe"):
    df = spark.sql(consulta, args={"grano": "QUARTER", "desde": "2026-01-01", "hasta": "2026-06-30", "region": region})
    print(region, [(str(f.periodo)[:10], int(f.importe)) for f in df.collect()])
''')
b.casos("¿parámetro?",
    ("La tabla tiene 5000 millones de filas y el usuario siempre elige un día.", "si", "El parámetro lleva el filtro al SQL: se lee solo ese día."),
    ("El usuario quiere elegir entre ver por día, semana o mes.", "si", "`date_trunc(:grano, fecha)` cambia el cálculo. Un filtro no puede."),
    ("El dataset ya tiene 2000 filas con la columna `region` y quieres filtrarla.", "no", "Basta un filtro de campo: es más simple y no requiere tocar el SQL."))

b.sec("Datasets eficientes", """
* **Agrega en SQL.** Un dataset con 100 filas responde mejor que uno con 10 millones.
* Los datasets de hasta **100 000 filas y 100 MB** se procesan en el navegador: los filtros responden al instante. Los mayores vuelven al warehouse{{Dataset optimization and caching|https://docs.databricks.com/aws/en/dashboards/caching}}.
* Conserva las columnas por las que se va a filtrar. Si agregas de más, el filtro deja de ser posible.
* Cuidado con `COUNT(DISTINCT ...)` y los promedios: **no se pueden sumar**. Si el dataset trae los pedidos únicos por día, sumarlos cuenta dos veces a quien compró dos días. Usa una metric view o deja el nivel de detalle necesario.
* Puedes crear un **campo calculado** en el dataset, por ejemplo `SUM(margen) / SUM(importe)`, sin cambiar el SQL.
""")
b.sql("""
-- La trampa: sumar clientes únicos de cada mes no da los clientes únicos del año
WITH m AS (SELECT MONTH(fecha) AS mes, COUNT(DISTINCT id_cliente) AS clientes
           FROM ventas WHERE YEAR(fecha) = 2025 GROUP BY 1)
SELECT (SELECT SUM(clientes) FROM m) AS suma_de_meses,
       (SELECT COUNT(DISTINCT id_cliente) FROM ventas WHERE YEAR(fecha) = 2025) AS clientes_reales""")
b.casos("¿el dataset sirve?",
    ("Dataset agregado por mes; el usuario pide filtrar por día.", "no", "El día ya no existe en el resultado. Baja el nivel de detalle."),
    ("Dataset `SELECT *` de una tabla de 200 millones de filas para mostrar ventas por mes.", "no", "Agrega en SQL o usa una vista materializada."),
    ("El dataset trae `margen` e `importe` sumados por día y el gráfico calcula `SUM(margen) / SUM(importe)`.", "si", "La razón se recalcula bien en cualquier filtro."))

b.consejos(["Pon los indicadores principales arriba a la izquierda.", "Usa pocos datasets, bien pensados.", "Da valores por defecto a los parámetros.", "Agrega un texto con la definición de las métricas y la frecuencia de actualización."],
    ["Un dataset por cada gráfico.", "Sumar promedios o conteos únicos.", "Usar un parámetro para todo cuando basta un filtro.", "Olvidar publicar después de editar."],
    ["*Dataset, page, widget, canvas* son los términos oficiales.", "*Filter before the query runs* → **parameter**.", "`:param` es la sintaxis; en rangos, `:param.min` y `:param.max`.", "*Apply to all pages* → **global filter**.", "Los usuarios ven la versión **publicada**, no el borrador."])

b.resuelto("🟢", "Dataset para barras", "Escribe el dataset de importe por región y tienda.", "Con las dos columnas, el gráfico puede agrupar por una y filtrar por la otra.", "SELECT region, tienda, SUM(importe) AS importe FROM ventas GROUP BY ALL ORDER BY importe DESC")
b.resuelto("🟡", "Valores para un filtro", "Un parámetro necesita la lista de regiones con la opción `Todas` al principio.", "Es un parámetro basado en consulta: el control toma sus valores de este dataset.",
    "SELECT region FROM (SELECT 'Todas' AS region, 0 AS orden UNION ALL SELECT DISTINCT region, 1 FROM ventas)\nORDER BY orden, region")
b.resuelto("🔴", "Comparar con el periodo anterior", "Dataset con el importe de cada mes de 2026 y el del mismo mes de 2025.", "La condición de unión desplaza la fecha 12 meses. Con las dos medidas, un gráfico combinado o un contador muestra la variación.",
    """
WITH m AS (SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas GROUP BY ALL)
SELECT a.mes, a.importe, p.importe AS mismo_mes_2025, ROUND(100 * (a.importe / p.importe - 1), 1) AS variacion_pct
FROM m a LEFT JOIN m p ON p.mes = add_months(a.mes, -12) WHERE a.mes >= '2026-01-01' ORDER BY a.mes""")
b.resuelto("🟣", "Varios valores opcionales", "Escribe un filtro que acepte una lista de regiones o ninguna. Pruébalo con `Caribe` y `Centro`.", "`array_contains` acepta la lista; si es nula, se devuelven todas. En el dashboard, `lista` sería el parámetro `:regiones`.",
    """
WITH p AS (SELECT array('Caribe', 'Centro') AS lista)
SELECT v.region, SUM(v.importe) AS importe FROM ventas v CROSS JOIN p
WHERE p.lista IS NULL OR array_contains(p.lista, v.region) GROUP BY v.region ORDER BY v.region""")

b.ejercicio("m1", "Dataset de contadores", "Una fila con los datos de 2026: `importe`, `pedidos` distintos y `clientes` distintos. Columnas: `importe`, `pedidos`, `clientes`.", ["Sin `GROUP BY` obtienes una fila."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT SUM(importe) AS importe, COUNT(DISTINCT id_pedido) AS pedidos, COUNT(DISTINCT id_cliente) AS clientes FROM ventas WHERE fecha >= '2026-01-01'")
b.ejercicio("m2", "¿Filtro o parámetro?", """Escribe `filtro` o `parametro`. Columnas: `caso`, `opcion`.

1. Elegir una región que ya es columna de un dataset pequeño.
2. Cambiar entre semana y mes.
3. Simular un descuento de X % en el cálculo.
4. Limitar por fecha una tabla de miles de millones de filas antes de leerla.""", ["Pregúntate si cambia el SQL o solo el resultado."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'filtro'), (2, 'parametro'), (3, 'parametro'), (4, 'parametro') AS t(caso, opcion)")
b.ejercicio("m3", "Dataset con margen", "Importe y margen (importe menos costo) por `mes` (primer día, tipo fecha) y `categoria` en 2026. Columnas: `mes`, `categoria`, `importe`, `margen`.", ["Entrega sumas, no porcentajes."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, categoria, SUM(importe) AS importe, SUM(importe - costo) AS margen\nFROM ventas WHERE fecha >= '2026-01-01' GROUP BY ALL")
b.ejercicio("d1", "La consulta parametrizada", """Resuelve esta consulta de dashboard con `:grano = 'QUARTER'`, `:region = 'Todas'` y el rango de 2025. Columnas: `periodo` (tipo fecha), `importe`.

```sql
SELECT date_trunc(:grano, fecha) AS periodo, SUM(importe) AS importe
FROM ventas
WHERE fecha BETWEEN :rango.min AND :rango.max AND (:region = 'Todas' OR region = :region)
GROUP BY ALL
```""", ["Reemplaza cada parámetro por su valor."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT CAST(date_trunc('QUARTER', fecha) AS DATE) AS periodo, SUM(importe) AS importe FROM ventas\nWHERE fecha BETWEEN '2025-01-01' AND '2025-12-31' AND ('Todas' = 'Todas' OR region = 'Todas') GROUP BY ALL")
b.ejercicio("d2", "Días sin ventas", "Un gráfico diario omite los días sin ventas. Entrega **todos** los días de junio de 2026 para la región `Pacífico`, con 0 cuando no hubo ventas. Columnas: `fecha`, `importe`.", ["Genera el calendario con `sequence` y `explode`.", "La región va en el `ON`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nWITH d AS (SELECT explode(sequence(DATE '2026-06-01', DATE '2026-06-30', INTERVAL 1 DAY)) AS fecha)\nSELECT d.fecha, COALESCE(SUM(v.importe), 0) AS importe FROM d LEFT JOIN ventas v ON v.fecha = d.fecha AND v.region = 'Pacífico' GROUP BY d.fecha")
b.ejercicio("s1", "Simulador de descuento", """Dataset para un simulador: con un descuento adicional del 10 % sobre el importe y un aumento de 15 % en unidades, calcula el margen actual y el simulado por categoría en 2026, redondeados a pesos. Margen simulado = `importe * 0.90 * 1.15 - costo * 1.15`. Columnas: `categoria`, `margen_actual`, `margen_simulado`.""",
["En el dashboard, 0.10 y 0.15 serían parámetros numéricos."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT categoria, ROUND(SUM(importe - costo)) AS margen_actual, ROUND(SUM(importe * 0.90 * 1.15 - costo * 1.15)) AS margen_simulado\nFROM ventas WHERE fecha >= '2026-01-01' GROUP BY categoria")
b.ejercicio("s2", "Un dataset que no miente", """Para el año 2025, entrega por trimestre los clientes únicos y, en una fila adicional con `trimestre = 0`, los clientes únicos del año, sin sumar los trimestres. Columnas: `trimestre`, `clientes`.""", ["`GROUP BY ROLLUP`, o dos consultas con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT COALESCE(QUARTER(fecha), 0) AS trimestre, COUNT(DISTINCT id_cliente) AS clientes FROM ventas\nWHERE YEAR(fecha) = 2025 GROUP BY ROLLUP(QUARTER(fecha))")

q = b.q
q("Partes", "¿Dónde defines las consultas que alimentan un dashboard AI/BI?", ("En la pestaña Data", "Allí se crean los datasets."), ("En la configuración del warehouse", "Es cómputo."), ("En Query History", "Muestra ejecuciones."), ("En cada filtro", "Los filtros usan datasets."))
q("Partes", "¿Qué es un widget?", ("Un elemento de la página, como un gráfico o filtro", "Se coloca en el lienzo."), ("Una copia publicada del dashboard", "Es la versión publicada."), ("Una consulta guardada en un esquema de Unity Catalog", "Es una vista."), ("Un permiso sobre el dashboard", "No es un permiso."))
q("Partes", "¿Cuántos widgets pueden usar el mismo dataset?", ("Varios, en cualquier página", "Se reutiliza."), ("Solo uno", "Se puede reutilizar."), ("Uno por página", "No hay ese límite."), ("Solo los filtros", "También los gráficos."))
q("Partes", "Editas un dashboard y los usuarios no ven el cambio. ¿Qué falta?", ("Volver a publicarlo", "Los usuarios ven la versión publicada."), ("Reiniciar el warehouse", "No publica cambios."), ("Borrar la caché del navegador", "La versión publicada no cambió."), ("Dar SELECT a los usuarios", "Ya lo ven, pero sin el cambio."))
q("Partes", "Un informe tiene indicadores generales y un análisis detallado de inventario. ¿Cómo lo organizas?", ("En páginas distintas del mismo dashboard", "Cada página tiene un tema."), ("En un dashboard por gráfico", "Dispersa la información."), ("En una sola página muy larga, con desplazamiento", "Es difícil de leer."), ("En un notebook por usuario", "No es un informe compartido."))
q("Partes", "¿Qué ejecuta las consultas de un dashboard AI/BI?", ("Un SQL warehouse", "Es el cómputo de los datasets."), ("El navegador, sin cómputo", "Solo procesa resultados pequeños."), ("Unity Catalog", "Gestiona permisos."), ("Lakeflow Connect", "Ingiere datos."))
q("Filtros", "¿Qué filtro afecta a todas las páginas de un dashboard?", ("Global", "Se define una vez."), ("De página", "Solo a su página."), ("Estático de widget", "Solo a un gráfico."), ("Cruzado", "Se activa al hacer clic en un gráfico."))
q("Filtros", "Un filtro de región no cambia un gráfico. ¿Causa más probable?", ("El dataset del gráfico no está conectado al filtro", "Cada filtro actúa sobre los datasets elegidos."), ("El gráfico es de barras", "El tipo no influye."), ("El dashboard tiene más de una página publicada", "No influye."), ("El usuario tiene CAN VIEW", "Puede usar filtros."))
q("Filtros", "Haces clic en la barra Caribe y los demás gráficos muestran solo Caribe. ¿Qué es?", ("Filtrado cruzado", "Los gráficos del mismo dataset se filtran entre sí."), ("Un parámetro basado en consulta", "No requiere clic en gráficos."), ("Una alerta", "Notifica condiciones."), ("Un dataset nuevo", "No crea datasets."))
q("Filtros", "Un gráfico debe mostrar siempre solo Café, sin que el usuario lo cambie. ¿Qué usas?", ("Un filtro estático de widget", "Se fija en ese gráfico."), ("Un filtro global", "Afecta a todo y es visible."), ("Un permiso SELECT", "No filtra."), ("Una página nueva", "No filtra."))
q("Parámetros", "¿Cómo se escribe un parámetro en el SQL de un dataset?", (":region", "Dos puntos y el nombre."), ("{{region}}", "Es la sintaxis antigua."), ("$region", "No es la sintaxis."), ("#region#", "No es la sintaxis."))
q("Parámetros", "¿Qué diferencia principal hay entre un parámetro y un filtro de campo?", ("El parámetro cambia el SQL que se ejecuta", "El filtro actúa sobre el resultado."), ("El filtro solo funciona con números", "Funciona con varios tipos."), ("El parámetro solo lo usa el autor", "Lo pueden usar los usuarios."), ("No hay diferencia", "Actúan en momentos distintos."))
q("Parámetros", "El usuario quiere elegir si ve los datos por semana o por mes. ¿Qué usas?", ("Un parámetro en date_trunc(:grano, fecha)", "Cambia el cálculo."), ("Un filtro de rango sobre la columna fecha", "Solo limita filas."), ("Un ORDER BY fecha", "Solo ordena."), ("Dos warehouses", "No tiene relación."))
q("Parámetros", "¿Cómo usas un parámetro de rango de fechas llamado periodo?", ("fecha BETWEEN :periodo.min AND :periodo.max", "Los rangos tienen .min y .max."), ("fecha = :periodo", "Compara con un solo valor."), ("fecha IN :periodo.list", "No es la sintaxis."), ("fecha > :periodo[0]", "No es la sintaxis."))
q("Parámetros", "Un parámetro admite varios valores. ¿Qué condición usas?", ("array_contains(:regiones, region)", "Comprueba si está en la lista."), ("region = :regiones", "Compara con un valor."), ("region LIKE :regiones", "Compara un patrón."), ("region > :regiones", "Compara orden."))
q("Parámetros", "Quieres que el nombre de la tabla sea un parámetro. ¿Qué necesitas?", ("IDENTIFIER(:tabla)", "Convierte el texto en un nombre de objeto."), ("FROM :tabla", "Un parámetro es un valor, no un nombre."), ("FROM '{tabla}'", "No es válido."), ("CAST(:tabla AS TABLE)", "No existe esa conversión."))
q("Parámetros", "Una tabla enorme se consulta siempre por un día elegido. ¿Por qué usar un parámetro?", ("Reduce los datos leídos en la tabla", "El valor llega al WHERE."), ("Evita usar un SQL warehouse", "Siempre se necesita."), ("Oculta la tabla a los usuarios", "No es un control de acceso."), ("Convierte la tabla en externa", "No la modifica."))
q("Parámetros", "Un dashboard falla al abrirse porque el parámetro está vacío. ¿Qué configuras?", ("Un valor por defecto", "Se usa al abrir."), ("Un filtro global", "No da valor al parámetro."), ("Una alerta", "No da valor al parámetro."), ("Un LIMIT", "No da valor al parámetro."))
q("Datasets", "¿Cuál es el mejor dataset para un gráfico de ventas por mes sobre una tabla de 200 millones de filas?", ("Una consulta que agrega por mes", "Devuelve pocas filas."), ("SELECT * de la tabla completa", "Mueve datos innecesarios."), ("Un CSV descargado cada mes", "No se actualiza solo."), ("SELECT * con LIMIT 1000", "Los totales serían falsos."))
q("Datasets", "Un dataset de 5000 filas responde a los filtros al instante. ¿Por qué?", ("Se procesa en el navegador", "Hasta 100 000 filas y 100 MB."), ("El warehouse está siempre apagado", "Se usó para la primera carga."), ("Los filtros no hacen nada", "Sí filtran."), ("Está en formato CSV", "No tiene relación."))
q("Datasets", "Un dataset trae clientes únicos por mes y el gráfico los suma para el año. ¿Qué problema hay?", ("Cuenta varias veces al mismo cliente", "Los conteos únicos no se suman."), ("Pierde los clientes nuevos", "No los pierde."), ("El resultado es siempre cero", "Es mayor que el real."), ("No hay ningún problema", "El total queda inflado."))
q("Datasets", "¿Cómo calculas bien el margen porcentual al aplicar cualquier filtro?", ("SUM(margen) / SUM(importe) en el gráfico", "Se recalcula en cada nivel."), ("Promediar el margen de cada fila", "Da igual peso a filas distintas."), ("Sumar los porcentajes diarios", "No tiene sentido."), ("Usar MAX(margen)", "Es otra medida."))
q("Datasets", "El dataset está agregado por mes y piden un filtro por día. ¿Qué haces?", ("Agregar el dataset por día", "El filtro necesita ese detalle."), ("Usar un filtro de rango de meses", "No llega al día."), ("Crear una alerta diaria", "No filtra."), ("Dividir el importe entre 30", "Inventa datos."))
q("Genie Code", "¿Cómo ayuda Genie Code en un dashboard?", ("Crea visualizaciones a partir de una descripción", "Debes revisar campos y agregación."), ("Publica el dashboard y avisa a los usuarios", "Publicar es tu decisión."), ("Concede permisos a los usuarios", "No lo hace."), ("Sustituye al SQL warehouse", "No es cómputo."))
q("Datasets", "Además de SQL, ¿qué puede alimentar directamente un dataset?", ("Una metric view de Unity Catalog", "También tablas y vistas."), ("Un permiso", "No contiene datos."), ("Una external location", "Es una ruta autorizada."), ("Un perfil de consulta", "No contiene datos de negocio."))
b.glosario(("Lienzo", "Canvas", "Área donde se colocan los widgets"), ("Conjunto de datos", "Dataset", "Consulta o tabla que alimenta widgets"), ("Borrador", "Draft", "Versión en edición"), ("Filtrado cruzado", "Cross-filtering", "Filtrar al hacer clic en un gráfico"),
    ("Filtro global", "Global filter", "Filtro para todas las páginas"), ("Parámetro", "Parameter", "Valor que se inserta en el SQL"), ("Campo calculado", "Calculated field / custom calculation", "Cálculo definido sobre el dataset"))
b.resumen("Dataset en la pestaña Data; widgets en páginas; los usuarios ven lo publicado.", "Filtro: actúa sobre el resultado. Parámetro :nombre: cambia el SQL.", "Rangos con .min y .max; varios valores con array_contains.", "Agrega en SQL y conserva las columnas de filtro.", "No sumes conteos únicos ni promedios.")
