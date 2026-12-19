"""Construye el notebook de teoría del Bloque 24 · Modelado: dimensional, vistas materializadas y metric views."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B24
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 24
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Diseñar un **esquema en estrella**: declarar el **grano**, separar **hechos** y **dimensiones**.",
    "Generar **claves sustitutas** con columnas `IDENTITY` y gestionar miembros desconocidos y llegadas tardías.",
    "Usar **restricciones informativas** `PRIMARY KEY` / `FOREIGN KEY` (con `RELY`) y las que sí se validan.",
    "Construir la capa oro con **vistas materializadas** y saber cuándo y cómo se refrescan.",
    "Definir **metric views** en YAML y consultarlas con `MEASURE()` para que las medidas se reagreguen bien.",
], [
    "Preparación del entorno",
    "Modelado dimensional y grano",
    "Claves sustitutas con IDENTITY",
    "Restricciones: informativas y validadas",
    "La tabla de hechos y la dimensión fecha",
    "Vistas materializadas",
    "Metric views",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b24", PREP_B24, """
La preparación crea tres tablas de origen: `clientes_crm` (6 clientes), `productos_erp` (5 productos) y
`pedidos_crudos` (83 líneas de 41 pedidos de enero y febrero de 2026). El pedido 41 es de un cliente, `C99`, que
todavía no existe en el CRM, y el **envío** es un dato del pedido que el sistema de origen repite en cada línea.

Herramientas: `cargar_dimension` (emula `IDENTITY`), `dimension_fecha`, `construir_hechos`, `construir_estrella`,
`verificar_pk` / `verificar_fk`, `crear_vista_materializada` / `refrescar` (emulan las vistas materializadas) y
`crear_metric_view` / `consultar_metricas` (emulan las metric views traduciendo el YAML a SQL).

En local, Delta Lake de código abierto no admite columnas `IDENTITY` ni `PRIMARY KEY` / `FOREIGN KEY` (son de
Unity Catalog), así que el SQL real va en el texto y en celdas protegidas con `EN_DATABRICKS`.
""")

# 2
nb.md(f"""
## 2. Modelado dimensional y grano

El modelo dimensional (Kimball){sup(1)} organiza la capa de consumo en:

| Pieza | Qué guarda | Ejemplo |
|---|---|---|
| **Hecho** | Medidas numéricas de un proceso de negocio, al grano declarado | `fact_ventas`: cantidad, importe, costo |
| **Dimensión** | Contexto descriptivo para filtrar y agrupar | `dim_cliente`, `dim_producto`, `dim_fecha` |
| **Clave sustituta** | Entero sin significado que une hecho y dimensión | `sk_cliente` |
| **Grano** | Qué representa una fila del hecho | "una línea de pedido" |

Los cuatro pasos: **1)** elegir el proceso de negocio, **2)** declarar el grano, **3)** identificar las dimensiones,
**4)** identificar los hechos (medidas). El grano va primero porque decide qué medidas caben en la tabla.

* **Estrella**: dimensiones desnormalizadas (la categoría va dentro de `dim_producto`). Es lo habitual en el
  lakehouse: pocos joins, consultas fáciles para BI y para Genie.
* **Copo de nieve**: dimensiones normalizadas en varias tablas. Más joins; solo compensa con jerarquías grandes
  compartidas.
* **Medidas aditivas** (importe), **semiaditivas** (saldo: se suma por cliente pero no por fecha) y **no aditivas**
  (porcentajes: no se suman ni se promedian, se recalculan).

En la arquitectura medallón, el modelo dimensional suele vivir en **oro**; plata guarda los datos limpios y
conformados{sup(2)}.
""" + refs([(1, "Data modeling on Databricks", DBX + "transform/data-modeling"),
            (2, "What is the medallion lakehouse architecture?", DBX + "lakehouse/medallion")]))
nb.code('''
crudos = spark.table(T["pedidos_crudos"])
crudos.filter("id_pedido IN (1, 2)").show()
mal = crudos.agg(F.sum("envio_pedido")).first()[0]
bien = crudos.groupBy("id_pedido").agg(F.first("envio_pedido").alias("envio")).agg(F.sum("envio")).first()[0]
print(f"Envío sumado por línea: {mal:,}  |  envío real (una vez por pedido): {bien:,}")
''')
nb.md("""
El envío es un hecho de grano **pedido**: sumado en una tabla de grano **línea** se cuenta tantas veces como líneas
tiene el pedido (aquí, el doble). Soluciones: un segundo hecho `fact_pedidos` con grano pedido, o **repartir** el
envío entre las líneas (por ejemplo, proporcional al importe) para que sume bien al grano línea.
""")
casos(nb, N, "modelo")

# 3
nb.md(f"""
## 3. Claves sustitutas con IDENTITY

Una **clave sustituta** (*surrogate key*) es un entero generado por el almacén, independiente de los identificadores
de los sistemas de origen (la **clave natural**, `id_cliente`, queda como atributo). Ventajas: joins con enteros,
aislamiento de cambios en el origen, varias fuentes sin choques, historial SCD tipo 2 (varias filas por cliente).

En Databricks se generan con una **columna identidad**{sup(3)}:

```sql
CREATE TABLE oro.dim_cliente (
  sk_cliente BIGINT GENERATED ALWAYS AS IDENTITY,      -- o GENERATED BY DEFAULT AS IDENTITY
  id_cliente STRING NOT NULL,
  nombre STRING, ciudad STRING, segmento STRING,
  CONSTRAINT pk_dim_cliente PRIMARY KEY (sk_cliente) RELY
);
INSERT INTO oro.dim_cliente (id_cliente, nombre, ciudad, segmento)
SELECT id_cliente, nombre, ciudad, segmento FROM plata.clientes;   -- sk_cliente se genera solo
```

* `GENERATED ALWAYS`: no se puede escribir el valor a mano. `BY DEFAULT`: se puede (útil para el miembro `-1`).
* Opciones `START WITH` e `INCREMENT BY`. Los valores son **únicos y crecientes, pero no consecutivos** (puede haber
  huecos).
* Declarar una columna identidad **impide las transacciones concurrentes** sobre la tabla, y no se puede añadir a
  una tabla existente: hay que definirla al crear la tabla.
* Alternativas sin IDENTITY: `row_number()` + máximo actual (lo que emula `cargar_dimension`), o un hash de la clave
  natural (`xxhash64`, estable pero con riesgo de colisión).

**Miembro desconocido**: una fila con `sk = -1` ("Desconocido") recibe los hechos cuya dimensión aún no llegó
(*late-arriving dimension*). Cuando llega, se actualizan esos hechos.
""" + refs([(3, "Use identity columns in Delta Lake", DBX + "delta/generated-columns#identity")]))
nb.code('''
DESCONOCIDO = {"id_cliente": "?", "nombre": "Desconocido", "ciudad": "Desconocida", "segmento": "Desconocido"}
print("Clientes nuevos:", cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente", DESCONOCIDO))
print("Productos nuevos:", cargar_dimension(spark.table(T["productos_erp"]), T["dim_producto"], "id_producto", "sk_producto"))
spark.table(T["dim_cliente"]).orderBy("sk_cliente").show()
# Una segunda carga con los mismos clientes no añade nada: solo entran claves naturales nuevas
print("Recarga:", cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente"))
''')
nb.code('''
USAR_UC_REAL = False   # True en Databricks con Unity Catalog para crear una dimensión con IDENTITY real
if EN_DATABRICKS and USAR_UC_REAL:
    spark.sql(f"""CREATE OR REPLACE TABLE {tabla('b24_dim_demo')} (
                    sk BIGINT GENERATED ALWAYS AS IDENTITY, id_cliente STRING NOT NULL,
                    CONSTRAINT pk_demo PRIMARY KEY (sk) RELY)""")
    spark.sql(f"INSERT INTO {tabla('b24_dim_demo')} (id_cliente) SELECT id_cliente FROM {T['clientes_crm']}")
    spark.table(tabla("b24_dim_demo")).show()
else:
    try:
        spark.sql("CREATE TABLE b24_identidad (sk BIGINT GENERATED ALWAYS AS IDENTITY, id STRING) USING delta")
    except Exception as e:
        print("En local (Delta OSS):", type(e).__name__, "→ se emula con cargar_dimension")
''')
casos(nb, N, "claves")

# 4
nb.md(f"""
## 4. Restricciones: informativas y validadas

| Restricción | ¿Se valida? | Para qué |
|---|---|---|
| `NOT NULL` | **Sí**: la escritura falla | Calidad de datos |
| `CHECK (expr)` | **Sí**: la escritura falla | Reglas de negocio (`cantidad > 0`) |
| `PRIMARY KEY` | **No** (informativa) | Documentar el modelo, herramientas de BI, optimizador con `RELY` |
| `FOREIGN KEY ... REFERENCES` | **No** (informativa) | Documentar relaciones hecho → dimensión |

```sql
ALTER TABLE oro.dim_producto ADD CONSTRAINT pk_producto PRIMARY KEY (sk_producto) RELY;
ALTER TABLE oro.fact_ventas  ADD CONSTRAINT fk_venta_producto
  FOREIGN KEY (sk_producto) REFERENCES oro.dim_producto (sk_producto);
ALTER TABLE oro.fact_ventas  ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0);
```

* PK y FK requieren **Unity Catalog** (no `hive_metastore`); las columnas de la PK son `NOT NULL`, una PK por tabla,
  y la tabla padre de una FK debe tener PK{sup(4)}.
* **`RELY`** (por defecto `NORELY`) indica al optimizador que puede **confiar** en la restricción para reescribir
  consultas, por ejemplo eliminar un join con una dimensión de la que no se usa ninguna columna, o simplificar un
  `DISTINCT`. Requiere SQL warehouse Pro/serverless o cómputo serverless. Si declaras `RELY` y los datos no la
  cumplen, **los resultados pueden ser incorrectos**.
* Como Databricks no impide duplicados ni huérfanos, verifícalos en el pipeline (MERGE por clave, expectations).
""" + refs([(4, "CONSTRAINT clause", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-constraint")]))
nb.code('''
dp = T["dim_producto"]
spark.sql(f"ALTER TABLE {dp} ADD CONSTRAINT costo_positivo CHECK (costo_unitario > 0)")
try:
    spark.sql(f"INSERT INTO {dp} VALUES (99, 'P99', 'Regalo', 'Accesorios', 0)")
except Exception as e:
    print("CHECK validado: la escritura falla →", "CHECK constraint" in str(e))
# Una PK no lo impediría: insertamos un duplicado de sk_producto y lo detectamos nosotros
spark.sql(f"INSERT INTO {dp} VALUES (5, 'P06', 'Filtros grandes', 'Accesorios', 4000)")
print("verificar_pk:", verificar_pk(dp, ["sk_producto"]))
spark.sql(f"DELETE FROM {dp} WHERE id_producto = 'P06'")
print("Tras corregir:", verificar_pk(dp, ["sk_producto"]))
''')

# 5
nb.md("""
## 5. La tabla de hechos y la dimensión fecha

* `dim_fecha` se **genera** (no viene de un sistema): una fila por día con clave entera `aaaammdd`, año, mes,
  día de la semana, festivos… Así cualquier consulta puede agrupar por mes o filtrar fines de semana sin funciones.
* `fact_ventas` guarda claves sustitutas + medidas al grano línea. Las claves se buscan por clave natural en las
  dimensiones; si no se encuentra, `-1`.
* Llegada tardía: cuando el cliente aparece en el CRM, se carga en la dimensión (recibe su nueva clave) y se
  **actualizan** los hechos que apuntaban a `-1`.
""")
nb.code('''
dimension_fecha(date(2026, 1, 1), date(2026, 3, 31)).write.saveAsTable(T["dim_fecha"])
construir_hechos().write.saveAsTable(T["fact_ventas"])
(spark.table(T["pedidos_crudos"]).groupBy("id_pedido").agg(F.first("envio_pedido").alias("envio"))
 .write.saveAsTable(T["fact_pedidos"]))
f = spark.table(T["fact_ventas"])
print("Filas del hecho:", f.count(), "| con cliente desconocido (-1):", f.filter("sk_cliente = -1").count())
print("Huérfanos de sk_cliente:", verificar_fk(T["fact_ventas"], "sk_cliente", T["dim_cliente"]))
spark.sql(f"""
  SELECT d.anio_mes, c.ciudad, SUM(f.importe) AS ingresos
  FROM {T['fact_ventas']} f
  JOIN {T['dim_fecha']} d   ON f.sk_fecha = d.sk_fecha
  JOIN {T['dim_cliente']} c ON f.sk_cliente = c.sk_cliente
  GROUP BY d.anio_mes, c.ciudad ORDER BY d.anio_mes, c.ciudad""").show()
''')
nb.code('''
# Llega C99 al CRM: entra en la dimensión con la siguiente clave y se corrigen los hechos con -1
spark.createDataFrame([("C99", "Gina Rojas", "Cali", "mayorista")], "id_cliente STRING, nombre STRING, ciudad STRING, segmento STRING") \\
    .write.mode("append").saveAsTable(T["clientes_crm"])
cargar_dimension(spark.table(T["clientes_crm"]), T["dim_cliente"], "id_cliente", "sk_cliente")
construir_hechos().createOrReplaceTempView("hechos_nuevos")
spark.sql(f"""
  MERGE INTO {T['fact_ventas']} t USING hechos_nuevos s
  ON t.id_pedido = s.id_pedido AND t.linea = s.linea
  WHEN MATCHED AND t.sk_cliente = -1 THEN UPDATE SET t.sk_cliente = s.sk_cliente""")
print("Clave de C99:", spark.table(T["dim_cliente"]).filter("id_cliente = 'C99'").first().sk_cliente,
      "| hechos con -1:", spark.table(T["fact_ventas"]).filter("sk_cliente = -1").count())
''')

# 6
nb.md(f"""
## 6. Vistas materializadas

Una **vista materializada** guarda el resultado precalculado de una consulta y se **refresca** para incorporar los
cambios de sus fuentes{sup(5)}. Es la forma habitual de construir agregados de la capa oro.

```sql
CREATE OR REPLACE MATERIALIZED VIEW oro.ventas_mes
  SCHEDULE EVERY 1 HOUR                    -- o SCHEDULE CRON '0 0 6 * * ?' AT TIME ZONE 'America/Bogota'
                                           -- o TRIGGER ON UPDATE [AT MOST EVERY INTERVAL 5 MINUTES]
  COMMENT 'Ingresos y margen por mes y ciudad'
AS SELECT d.anio_mes, c.ciudad, SUM(f.importe) AS ingresos, SUM(f.importe - f.costo) AS margen
   FROM oro.fact_ventas f JOIN oro.dim_fecha d USING (sk_fecha) JOIN oro.dim_cliente c USING (sk_cliente)
   GROUP BY ALL;

REFRESH MATERIALIZED VIEW oro.ventas_mes;          -- manual (FULL fuerza recálculo completo)
ALTER MATERIALIZED VIEW oro.ventas_mes ALTER SCHEDULE EVERY 2 HOURS;
```

* Se crean en un SQL warehouse **Pro o serverless** o en un **pipeline declarativo**; el refresco lo ejecuta un
  **pipeline serverless** gestionado. Se puede programar, disparar al cambiar las fuentes (`TRIGGER ON UPDATE`),
  lanzar con `REFRESH` o desde una tarea de un job.
* El refresco es **incremental** cuando la consulta y las fuentes lo permiten (fuentes Delta con seguimiento de
  filas); si no, se recalcula todo. El resultado siempre es el mismo que daría la consulta.
* Entre refrescos los datos pueden estar **desactualizados**. El refresco se ejecuta con los permisos del **dueño**.
* No admiten `OPTIMIZE`, `VACUUM` ni `CLONE` (mantenimiento automático), ni columnas identidad.
* Permisos: `CREATE MATERIALIZED VIEW` en el esquema para crear; dueño o `REFRESH` para refrescar; `SELECT` para leer.

| | Vista | Vista materializada | Streaming table |
|---|---|---|---|
| Guarda datos | No | Sí (resultado) | Sí (filas añadidas) |
| Frescura | Siempre al día | Hasta el último refresco | Hasta el último micro-lote |
| Ideal para | Lógica ligera, seguridad | Agregados, joins costosos | Ingesta incremental *append* |
""" + refs([(5, "Materialized views", DBX + "views/materialized")]))
nb.code('''
MV = T["oro_ventas_mes"]
CONSULTA_MV = f"""
  SELECT d.anio_mes, c.ciudad, SUM(f.importe) AS ingresos, SUM(f.importe - f.costo) AS margen
  FROM {T['fact_ventas']} f JOIN {T['dim_fecha']} d ON f.sk_fecha = d.sk_fecha
                            JOIN {T['dim_cliente']} c ON f.sk_cliente = c.sk_cliente
  GROUP BY d.anio_mes, c.ciudad"""
print("Filas materializadas:", crear_vista_materializada(MV, CONSULTA_MV))
# Llega una venta nueva de marzo: la vista materializada no la ve hasta el siguiente refresco
spark.sql(f"INSERT INTO {T['fact_ventas']} VALUES (42, 1, 20260302, 1, 4, 1, 120000, 80000)")
print("Antes del REFRESH, marzo:", spark.table(MV).filter("anio_mes = '2026-03'").count(), "filas")
refrescar(MV)
print("Después del REFRESH, marzo:", spark.table(MV).filter("anio_mes = '2026-03'").count(), "fila(s)")
spark.table(MV).orderBy("anio_mes", "ciudad").show()
''')
nb.code('''
if EN_DATABRICKS and USAR_UC_REAL:
    spark.sql(f"CREATE OR REPLACE MATERIALIZED VIEW {tabla('b24_mv_real')} AS {CONSULTA_MV}")
    spark.sql(f"REFRESH MATERIALIZED VIEW {tabla('b24_mv_real')}")
else:
    print("En Databricks: CREATE MATERIALIZED VIEW ... AS <consulta> y REFRESH MATERIALIZED VIEW")
''')

# 7
nb.md(f"""
## 7. Metric views

Una **metric view** de Unity Catalog es una **capa semántica**: define una vez las **dimensiones** y **medidas** del
negocio en YAML, y cualquier herramienta (SQL, tableros AI/BI, Genie) las consulta con la misma lógica{sup(6)}.

```sql
CREATE OR REPLACE VIEW oro.ventas_metricas WITH METRICS LANGUAGE YAML AS $$
version: 1.1
source: oro.fact_ventas
filter: sk_cliente <> -1                      # opcional: se aplica a todas las consultas
joins:
  - name: cliente
    source: oro.dim_cliente
    on: source.sk_cliente = cliente.sk_cliente   # source = la tabla de origen
  - name: fecha
    source: oro.dim_fecha
    on: source.sk_fecha = fecha.sk_fecha
dimensions:                                   # 'fields' es el sinónimo más reciente
  - name: ciudad
    expr: cliente.ciudad
  - name: mes
    expr: fecha.anio_mes
measures:
  - name: ingresos
    expr: SUM(importe)
  - name: margen
    expr: SUM(importe - costo)
  - name: margen_pct
    expr: MEASURE(margen) * 100.0 / MEASURE(ingresos)    # una medida puede usar otras
$$;

SELECT ciudad, MEASURE(ingresos), MEASURE(margen_pct)
FROM oro.ventas_metricas
WHERE mes = '2026-01'
GROUP BY ciudad;
```

* **Dimensiones**: expresiones sin agregación (columnas, `date_trunc`, `CASE`…). **Medidas**: expresiones **con**
  agregación; se calculan al grano que pida la consulta. Por eso una medida de ratio es correcta por ciudad, por mes
  o en total, sin pre-agregar nada.
* Se consultan con `MEASURE(nombre)` y `GROUP BY` de las dimensiones; `SELECT *` no está permitido.
* Requieren Unity Catalog y DBR 16.4+ (o SQL warehouse reciente); los joins siguen relaciones muchos-a-uno hacia las
  dimensiones (estrella o copo de nieve). También admiten medidas de ventana (acumulados, últimos N días) y
  materialización opcional.
* Diferencia con una vista materializada: la metric view **no guarda datos** (salvo que actives su materialización),
  guarda la **definición** de las métricas para reagregarlas bien.
""" + refs([(6, "Unity Catalog metric views", DBX + "metric-views/")]))
nb.code('''
METRICAS = f"""
version: 1.1
source: {T['fact_ventas']}
joins:
  - name: cliente
    source: {T['dim_cliente']}
    on: source.sk_cliente = cliente.sk_cliente
  - name: fecha
    source: {T['dim_fecha']}
    on: source.sk_fecha = fecha.sk_fecha
  - name: producto
    source: {T['dim_producto']}
    on: source.sk_producto = producto.sk_producto
dimensions:
  - name: ciudad
    expr: cliente.ciudad
  - name: mes
    expr: fecha.anio_mes
  - name: categoria
    expr: producto.categoria
measures:
  - name: ingresos
    expr: SUM(importe)
  - name: margen
    expr: SUM(importe - costo)
  - name: margen_pct
    expr: ROUND(MEASURE(margen) * 100.0 / MEASURE(ingresos), 2)
  - name: pedidos
    expr: COUNT(DISTINCT id_pedido)
"""
print("Errores:", crear_metric_view("ventas_metricas", METRICAS))
print(sql_metricas("ventas_metricas", ["ciudad"], ["ingresos", "margen_pct"], "mes = '2026-01'"), "\\n")
consultar_metricas("ventas_metricas", ["mes", "categoria"], ["ingresos", "margen_pct"]).show()
consultar_metricas("ventas_metricas", [], ["ingresos", "margen_pct", "pedidos"]).show()
''')
nb.code('''
# El error clásico: promediar los porcentajes ya calculados
por_celda = consultar_metricas("ventas_metricas", ["mes", "categoria"], ["margen_pct"])
promedio_de_ratios = round(por_celda.agg(F.avg("margen_pct")).first()[0], 2)
total = consultar_metricas("ventas_metricas", [], ["margen_pct"]).first().margen_pct
print(f"Promedio de los % por mes y categoría: {promedio_de_ratios}  |  margen % real (reagregado): {total}")
print("Errores de un YAML mal escrito:", crear_metric_view("mala", f"""
version: 1.1
source: {T['fact_ventas']}
dimensions:
  - name: total
    expr: SUM(importe)
measures:
  - name: importe_bruto
    expr: importe
"""))
''')
nb.md("""
El promedio de los porcentajes da más peso a las celdas pequeñas (accesorios, con mucho margen y poco volumen): el
resultado no es el margen real. La metric view reagrega `SUM(margen) / SUM(ingresos)` al nivel de cada consulta.
""")
casos(nb, N, "consumo")

# 8
nb.md("""
## 8. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Declarar el grano antes que nada; un hecho por proceso y grano.
* Claves sustitutas `IDENTITY` (o equivalentes) y miembro desconocido `-1`.
* PK/FK informativas documentadas, con `RELY` solo si el pipeline garantiza la unicidad.
* `NOT NULL` y `CHECK` para reglas que deben validarse.
* Vistas materializadas para agregados costosos; metric views para métricas reutilizables.

**❌ Malas prácticas**

* Mezclar granos en un hecho (envío del pedido en cada línea).
* Confiar en que la PK impide duplicados.
* `RELY` sobre datos que no cumplen la restricción.
* Promediar ratios pre-agregados.
* Esperar IDENTITY consecutivos o escribir en paralelo sobre una tabla con IDENTITY.

**🎯 Tips para el examen**

* Estrella: hecho + dimensiones desnormalizadas; copo de nieve: normalizadas.
* `GENERATED ALWAYS AS IDENTITY` vs `BY DEFAULT`; no consecutivos; sin concurrencia.
* PK/FK informativas (UC, `RELY` para optimizar); `NOT NULL`/`CHECK` se validan.
* `CREATE MATERIALIZED VIEW ... SCHEDULE` / `TRIGGER ON UPDATE`, `REFRESH`; refresco incremental en serverless.
* Metric view: `CREATE VIEW ... WITH METRICS LANGUAGE YAML`, `source`, `joins`, `dimensions`, `measures`,
  consulta con `MEASURE()` + `GROUP BY`.
""")

# 9
nb.md("## 9. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Atributos de calendario", """
¿Cuántos días de fin de semana hay en `dim_fecha` en febrero de 2026?
""", """
La dimensión fecha precalcula los atributos: no hace falta `dayofweek` en cada consulta.
""", '''
print(spark.table(T["dim_fecha"]).filter("anio_mes = '2026-02' AND es_fin_de_semana").count())
''')
resuelto(nb, "🟡", 2, "Envío repartido", """
Reparte el envío de cada pedido entre sus líneas en proporción al importe y comprueba que el total coincide con el de
`fact_pedidos`.
""", """
`importe / SUM(importe) OVER (PARTITION BY id_pedido)` da la proporción de cada línea; así el envío es aditivo al
grano línea. Puede haber diferencias mínimas de redondeo.
""", '''
from pyspark.sql import Window
w = Window.partitionBy("id_pedido")
lineas = (spark.table(T["pedidos_crudos"]).withColumn("importe", F.col("cantidad") * F.col("precio_unitario"))
          .withColumn("envio_linea", F.col("envio_pedido").cast("double") * F.col("importe") / F.sum("importe").over(w)))
print(round(lineas.agg(F.sum("envio_linea")).first()[0]), spark.table(T["fact_pedidos"]).agg(F.sum("envio")).first()[0])
''')
resuelto(nb, "🔴", 3, "Una medida nueva", """
Añade a la metric view la medida `ticket_medio = MEASURE(ingresos) / MEASURE(pedidos)` (redondeada) y consúltala por
ciudad.
""", """
Las medidas compuestas reutilizan otras con `MEASURE()`: el ticket medio por ciudad divide los ingresos de la
ciudad entre sus pedidos distintos, no promedia tickets.
""", '''
y = METRICAS + "  - name: ticket_medio\\n    expr: ROUND(MEASURE(ingresos) / MEASURE(pedidos))\\n"
print(crear_metric_view("ventas_metricas", y))
consultar_metricas("ventas_metricas", ["ciudad"], ["pedidos", "ticket_medio"]).show()
''')
resuelto(nb, "🟣", 4, "Join que sobra", """
Con `RELY` en la PK de `dim_cliente`, el optimizador de Databricks puede eliminar el join de esta consulta. ¿Por qué
el resultado es el mismo con o sin el join? Compruébalo.

`SELECT SUM(f.importe) FROM fact_ventas f LEFT JOIN dim_cliente c ON f.sk_cliente = c.sk_cliente`
""", """
Es un LEFT JOIN a una clave **única** de la que no se usa ninguna columna: cada fila del hecho encuentra como mucho
una fila, así que el join no cambia el número de filas. Si `sk_cliente` tuviera duplicados (la PK no se valida), el
join duplicaría filas y la optimización con `RELY` daría un resultado distinto al real.
""", '''
con = spark.sql(f"SELECT SUM(f.importe) s FROM {T['fact_ventas']} f LEFT JOIN {T['dim_cliente']} c ON f.sk_cliente = c.sk_cliente").first().s
sin = spark.table(T["fact_ventas"]).agg(F.sum("importe")).first()[0]
print(con, sin, con == sin)
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Grano primero; hechos con medidas al grano, dimensiones desnormalizadas (estrella).",
    "Claves sustitutas con IDENTITY (únicas, no consecutivas, sin concurrencia) y miembro desconocido -1.",
    "PK y FK informativas en Unity Catalog; RELY optimiza si se cumplen; NOT NULL y CHECK sí se validan.",
    "Vistas materializadas para la capa oro: precalculadas, refresco programado, por eventos o manual.",
    "Metric views: dimensiones y medidas en YAML, consulta con MEASURE() y reagregación correcta.",
])
nb.guardar(notebook_teoria(N))
