"""Construye el notebook de teoría del Bloque 11 · Capa oro: agregaciones, ventanas y vistas materializadas."""
from pathlib import Path

from codigo_bloques import PREP_B11
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_capa_oro" / "B11_teoria_capa_oro.ipynb"
SQLREF = DBX + "sql/language-manual/"

nb = Notebook()
nb.md(f"""
# Bloque 11 · Capa oro: agregaciones, funciones de ventana y vistas materializadas

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere el Bloque 10)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué es la capa **oro** y cómo se modela (hechos, dimensiones y agregados).
2. Agregar datos con `GROUP BY`, `GROUP BY ALL`, `FILTER`, `HAVING`, `ROLLUP`, `CUBE` y `GROUPING SETS`.
3. Girar tablas con `PIVOT` y `UNPIVOT`.
4. Usar **funciones de ventana**: rankings, `lag`/`lead`, acumulados y medias móviles.
5. Elegir el objeto oro adecuado: **tabla, vista, vista materializada o streaming table**.

## 🧭 Relación con el examen

* Sección **3 · Data Transformation and Modeling (22 %)**: agregar (3.4) y crear objetos oro como vistas
  materializadas, vistas y streaming tables (3.6).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Qué es la capa oro
3. Agregaciones
4. Subtotales: `ROLLUP`, `CUBE` y `GROUPING SETS`
5. `PIVOT` y `UNPIVOT`
6. Funciones de ventana
7. Objetos oro: tablas, vistas, vistas materializadas y streaming tables
8. Buenas prácticas, malas prácticas y tips para el examen
9. Ejercicios con soluciones explicadas
10. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea las tablas plata del bloque: `TPE` (pedidos con `total`), `TIT` (ítems con `importe`), "
      "`TCL` (clientes), `TPR` (productos) y `TTI` (tiendas).")
nb.code(PREP_B11)

# 2
nb.md(f"""
## 2. Qué es la capa oro

La capa oro contiene datos **listos para el negocio**: métricas agregadas, tablas modeladas para BI y
*features* para ciencia de datos{sup(1)}. Dos formas típicas:

| Modelo | Qué es | Ejemplo |
|---|---|---|
| **Esquema en estrella** | Una tabla de **hechos** (eventos medibles) rodeada de **dimensiones** (contexto) | `hechos_ventas` + `dim_cliente`, `dim_producto`, `dim_fecha` |
| **Agregados / data marts** | Tablas ya resumidas para un uso concreto | `ventas_diarias_por_canal` |

Reglas prácticas: nombres de negocio, granularidad clara (¿una fila por qué?), métricas documentadas
(`COMMENT`) y actualización **incremental** cuando sea posible (vistas materializadas o pipelines declarativos).
""" + refs([(1, "Medallion architecture: gold layer", DBX + "lakehouse/medallion")]))

# 3
nb.md(f"""
## 3. Agregaciones

| Recurso | Ejemplo | Para qué |
|---|---|---|
| `GROUP BY ALL` | `SELECT canal, sum(total) FROM t GROUP BY ALL` | Agrupa por todas las columnas no agregadas |
| `HAVING` | `HAVING sum(total) > 1000` | Filtrar **después** de agregar |
| `FILTER` | `count(*) FILTER (WHERE estado = 'cancelado')` | Agregación condicional |
| `count_if`, `max_by`, `min_by` | `max_by(canal, total)` | Atajos útiles |
| `count(DISTINCT x)` / `approx_count_distinct(x)` | | Distintos exactos / aproximados (más barato) |
| `median`, `percentile_approx` | `percentile_approx(total, 0.9)` | Percentiles |

En Python: `df.groupBy(...).agg(F.sum(...).alias(...), ...)`{sup(2)}.
""" + refs([(2, "Aggregate functions", SQLREF + "sql-ref-functions-builtin#aggregate-functions")]))
nb.code('''
display(spark.sql(f"""
    SELECT canal,
           count(*)                                         AS pedidos,
           count(*) FILTER (WHERE estado = 'cancelado')     AS cancelados,
           round(sum(total) FILTER (WHERE estado = 'completado'), 2) AS ventas,
           round(percentile_approx(total, 0.5), 2)          AS ticket_mediano,
           count(DISTINCT id_cliente)                       AS clientes
    FROM {TPE}
    GROUP BY ALL
    ORDER BY ventas DESC"""))
''')
nb.code('''
ventas_dia = (spark.table(TPE).filter("estado = 'completado'")
              .groupBy("fecha", "canal")
              .agg(F.count("*").alias("pedidos"), F.round(F.sum("total"), 2).alias("ventas")))
display(ventas_dia.filter("ventas > 40000").orderBy("fecha", "canal"))   # equivale a HAVING
''')

# 4
nb.md(f"""
## 4. Subtotales: `ROLLUP`, `CUBE` y `GROUPING SETS`

Calculan varios niveles de agregación en una sola consulta{sup(3)}:

| Cláusula | Niveles para `(a, b)` |
|---|---|
| `ROLLUP(a, b)` | `(a, b)`, `(a)`, total general — jerárquico |
| `CUBE(a, b)` | `(a, b)`, `(a)`, `(b)`, total — todas las combinaciones |
| `GROUPING SETS ((a), (b))` | Exactamente los niveles que pidas |

En las filas de subtotal la columna agrupada vale `NULL`; `grouping(col)` devuelve 1 cuando es un subtotal (para
distinguirlo de un `NULL` real).
""" + refs([(3, "GROUP BY clause", SQLREF + "sql-ref-syntax-qry-select-groupby")]))
nb.code('''
display(spark.sql(f"""
    SELECT CASE WHEN g_canal = 1 THEN '(total)' ELSE canal END             AS canal,
           CASE WHEN g_metodo = 1 THEN '(subtotal)' ELSE metodo_pago END   AS metodo_pago,
           ventas
    FROM (SELECT canal, metodo_pago, grouping(canal) AS g_canal, grouping(metodo_pago) AS g_metodo,
                 round(sum(total), 2) AS ventas
          FROM {TPE} WHERE estado = 'completado'
          GROUP BY ROLLUP(canal, metodo_pago))
    ORDER BY g_canal, canal, g_metodo, metodo_pago"""))
''')

# 5
nb.md(f"""
## 5. `PIVOT` y `UNPIVOT`

* **`PIVOT`** convierte valores de filas en columnas (formato ancho, típico de informes).
* **`UNPIVOT`** hace lo contrario (formato largo, mejor para procesar y para gráficos){sup(4)}.

En Python: `df.groupBy("fecha").pivot("canal", ["app", "tienda", "web"]).sum("ventas")` y `df.unpivot(...)`. Dar la
lista de valores evita una pasada extra para descubrirlos.
""" + refs([(4, "PIVOT clause", SQLREF + "sql-ref-syntax-qry-select-pivot")]))
nb.code('''
TA = tabla("b11_ventas_ancho")
spark.sql(f"""
    CREATE OR REPLACE TABLE {TA} AS
    SELECT * FROM (SELECT fecha, canal, total FROM {TPE} WHERE estado = 'completado')
    PIVOT (round(sum(total), 2) FOR canal IN ('app' AS app, 'tienda' AS tienda, 'web' AS web))""")
display(spark.table(TA).orderBy("fecha").limit(5))

display(spark.sql(f"""
    SELECT * FROM {TA}
    UNPIVOT (ventas FOR canal IN (app, tienda, web))
    ORDER BY fecha, canal LIMIT 6"""))
''')

# 6
nb.md(f"""
## 6. Funciones de ventana

Una función de ventana calcula un valor **para cada fila** mirando un grupo de filas relacionadas (la *ventana*),
**sin colapsarlas** como hace `GROUP BY`{sup(5)}.

```sql
funcion(...) OVER (PARTITION BY grupo ORDER BY orden [ROWS BETWEEN inicio AND fin])
```

| Tipo | Funciones |
|---|---|
| Ranking | `row_number` (1,2,3), `rank` (1,1,3), `dense_rank` (1,1,2), `ntile(n)`, `percent_rank` |
| Desplazamiento | `lag(col, n)` (fila anterior), `lead(col, n)` (siguiente), `first_value`, `last_value` |
| Agregados | `sum`, `avg`, `count`... sobre la ventana: acumulados, medias móviles, % del total |

Marco (*frame*): con `ORDER BY` y sin marco, el predeterminado es "desde el inicio hasta la fila actual" (acumulado).
`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` = últimas 7 filas (media móvil de 7 días).
""" + refs([(5, "Window functions", SQLREF + "sql-ref-window-functions")]))
nb.code('''
diario = ventas_dia.groupBy("fecha").agg(F.sum("ventas").alias("ventas"))
w = Window.orderBy("fecha")
display(diario.select(
    "fecha", F.round("ventas", 2).alias("ventas"),
    F.round(F.lag("ventas").over(w), 2).alias("dia_anterior"),
    F.round(F.col("ventas") - F.lag("ventas").over(w), 2).alias("variacion"),
    F.round(F.sum("ventas").over(w), 2).alias("acumulado"),
    F.round(F.avg("ventas").over(w.rowsBetween(-2, 0)), 2).alias("media_movil_3d"),
    F.round(100 * F.col("ventas") / F.sum("ventas").over(Window.partitionBy()), 1).alias("pct_total"),
).orderBy("fecha"))
''')
nb.md("Top 3 productos por categoría (ranking dentro de cada partición):")
nb.code('''
display(spark.sql(f"""
    WITH ventas AS (
        SELECT p.categoria, p.nombre, sum(i.importe) AS ventas
        FROM {TIT} i JOIN {TPR} p USING (id_producto)
        GROUP BY ALL)
    SELECT * FROM (
        SELECT categoria, nombre, round(ventas, 2) AS ventas,
               dense_rank() OVER (PARTITION BY categoria ORDER BY ventas DESC) AS puesto
        FROM ventas)
    WHERE puesto <= 3
    ORDER BY categoria, puesto"""))
''')

# 7
nb.md(f"""
## 7. Objetos oro: tablas, vistas, vistas materializadas y streaming tables

| Objeto | ¿Guarda datos? | Actualización | Cuándo |
|---|---|---|---|
| **Vista** (`CREATE VIEW`) | No: se calcula en cada consulta | Siempre al día | Lógica ligera, seguridad, renombrar |
| **Tabla** (`CREATE TABLE AS` / `MERGE`) | Sí | La programas tú (Job) | Control total del proceso |
| **Vista materializada** (`CREATE MATERIALIZED VIEW`) | Sí (resultado precalculado) | `REFRESH` (manual, programado o al cambiar las fuentes), **incremental** cuando es posible | Agregados oro costosos y consultados a menudo |
| **Streaming table** (`CREATE STREAMING TABLE`) | Sí | Procesa solo lo **nuevo** (append) | Ingesta incremental, bronce/plata |

Las vistas materializadas y las streaming tables son objetos de **Lakeflow Spark Declarative Pipelines**{sup(6)}:
pueden crearse dentro de un pipeline (Bloque 14) o de forma independiente desde Databricks SQL o un notebook
serverless. Databricks gestiona su actualización con un pipeline serverless; para el refresco incremental, las
tablas de origen deben tener **row tracking** (activado por defecto en las tablas nuevas).

```sql
CREATE OR REPLACE MATERIALIZED VIEW ventas_diarias
  SCHEDULE EVERY 1 HOUR                          -- o TRIGGER ON UPDATE
  COMMENT 'Ventas completadas por día y canal'
AS SELECT fecha, canal, count(*) AS pedidos, sum(total) AS ventas
   FROM pedidos_plata WHERE estado = 'completado' GROUP BY ALL;

REFRESH MATERIALIZED VIEW ventas_diarias;         -- refresco manual
```

Las **metric views** de Unity Catalog añaden una capa semántica (medidas y dimensiones reutilizables) sobre las
tablas oro.
""" + refs([(6, "Use materialized views in Databricks SQL", DBX + "ldp/dbsql/materialized")]))
nb.code('''
VW = tabla("b11_v_ventas_canal")
spark.sql(f"""
    CREATE OR REPLACE VIEW {VW}
    COMMENT 'Ventas completadas por canal (siempre al día)'
    AS SELECT canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
       FROM {TPE} WHERE estado = 'completado' GROUP BY ALL""")
display(spark.table(VW))
''')
nb.code('''
MV = tabla("b11_mv_ventas_diarias")
if EN_DATABRICKS:
    try:
        spark.sql(f"""
            CREATE OR REPLACE MATERIALIZED VIEW {MV}
            COMMENT 'Ventas completadas por día y canal'
            AS SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
               FROM {TPE} WHERE estado = 'completado' GROUP BY ALL""")
        display(spark.table(MV).orderBy("fecha", "canal").limit(6))
        spark.sql(f"REFRESH MATERIALIZED VIEW {MV}")
        print("✅ Vista materializada creada y refrescada")
    except Exception as e:   # p. ej., si tu workspace no permite crearlas desde un notebook
        print("ℹ️ No se pudo crear la vista materializada desde este notebook:", str(e).splitlines()[0][:200])
        print("   Pruébala en el editor SQL (con el SQL warehouse) o dentro de un pipeline (Bloque 14).")
else:
    print("ℹ️ Las vistas materializadas solo existen en Databricks. En local creamos una tabla equivalente.")
    spark.sql(f"""CREATE OR REPLACE TABLE {MV} AS
                  SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
                  FROM {TPE} WHERE estado = 'completado' GROUP BY ALL""")
''')
nb.md("""
> 💡 Diferencia clave para el examen: una **vista** no guarda datos (se recalcula al consultarla); una **vista
> materializada** guarda el resultado y se **refresca**; una **streaming table** solo añade lo nuevo de una fuente
> que crece (append-only).
""")

# 8
nb.md("""
## 8. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Definir la **granularidad** de cada tabla oro y documentarla con `COMMENT`.
* Vistas materializadas para agregados costosos que se consultan mucho; vistas para lógica ligera.
* `FILTER` y `count_if` en lugar de varias consultas; `GROUP BY ALL` para no repetir columnas.
* Dar la lista de valores en `PIVOT` (más rápido y estable).

### ❌ Malas prácticas

* Dashboards que agregan millones de filas de plata en cada consulta.
* Funciones de ventana sin `PARTITION BY` sobre tablas grandes (todo va a una sola tarea).
* Confundir `rank` y `dense_rank` (huecos tras empates).
* `ROLLUP` sin `grouping()`: no se distinguen subtotales de valores `NULL` reales.

### 💡 Tips para el examen

* `row_number` (sin empates), `rank` (empates con huecos), `dense_rank` (empates sin huecos).
* `lag` = fila anterior, `lead` = siguiente; `ROWS BETWEEN n PRECEDING AND CURRENT ROW` = ventana móvil.
* `ROLLUP` jerárquico, `CUBE` todas las combinaciones, `GROUPING SETS` a medida.
* Vista = sin datos; vista materializada = precalculada + `REFRESH`; streaming table = incremental append.
""")

# 9
nb.md("## 9. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Ventas por segmento

Calcula las ventas completadas por `segmento` de cliente, de mayor a menor.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un *join* con la dimensión clientes y `GROUP BY ALL`. Los pedidos sin cliente quedan fuera con el `INNER JOIN`.
</details>""")
nb.code('''
display(spark.sql(f"""
    SELECT c.segmento, count(*) AS pedidos, round(sum(p.total), 2) AS ventas
    FROM {TPE} p JOIN {TCL} c USING (id_cliente)
    WHERE p.estado = 'completado'
    GROUP BY ALL ORDER BY ventas DESC"""))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Rank vs dense_rank

Ordena los productos por unidades vendidas y muestra `row_number`, `rank` y `dense_rank`. Busca un empate y explica
la diferencia.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Los productos 10 y 18 empatan en el puesto 15: `rank` da 15 a ambos y salta al 17; `dense_rank` les da 14 y sigue
con el 15 (sin huecos); `row_number` desempata de forma
arbitraria (añade más columnas al `ORDER BY` para que sea determinista).
</details>""")
nb.code('''
display(spark.sql(f"""
    SELECT * FROM (
        SELECT id_producto, sum(cantidad) AS unidades,
               row_number() OVER (ORDER BY sum(cantidad) DESC, id_producto) AS rn,
               rank()       OVER (ORDER BY sum(cantidad) DESC) AS rk,
               dense_rank() OVER (ORDER BY sum(cantidad) DESC) AS drk
        FROM {TIT} GROUP BY id_producto)
    WHERE rn BETWEEN 15 AND 30          -- una zona de la clasificación con empates
    ORDER BY rn"""))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Días entre compras

Para cada cliente, calcula los días entre un pedido y el anterior (`lag`) y la media de esos días por segmento.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`lag` dentro de `PARTITION BY id_cliente ORDER BY fecha_hora` da la compra anterior de **ese** cliente. La primera
compra tiene `NULL` y `avg` la ignora.
</details>""")
nb.code('''
w = Window.partitionBy("id_cliente").orderBy("fecha_hora")
entre = (spark.table(TPE).filter("estado = 'completado' AND id_cliente IS NOT NULL")
         .withColumn("dias", F.datediff("fecha", F.lag("fecha").over(w))))
display(entre.join(spark.table(TCL), "id_cliente")
        .groupBy("segmento").agg(F.round(F.avg("dias"), 2).alias("dias_entre_compras")).orderBy("segmento"))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una tabla de hechos en estrella

Crea `b11_hechos_ventas` (una fila por ítem vendido de pedidos completados) con las claves `id_pedido`, `fecha`,
`id_cliente`, `id_producto`, `id_tienda` (`NULL` en web y app) y las métricas `cantidad` e `importe`. Después
responde con una consulta en estrella: ventas por categoría de producto y país del cliente.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La tabla de hechos guarda solo claves y métricas; el contexto se obtiene uniéndola con las dimensiones al consultar.
`PIVOT` presenta el resultado en formato ancho (un país por columna).
</details>""")
nb.code('''
TH = tabla("b11_hechos_ventas")
spark.sql(f"""
    CREATE OR REPLACE TABLE {TH}
    COMMENT 'Hechos de ventas: una fila por ítem vendido de pedidos completados'
    AS SELECT i.id_pedido, i.fecha, p.id_cliente, i.id_producto, p.id_tienda, i.cantidad, i.importe
       FROM {TIT} i JOIN {TPE} p USING (id_pedido)
       WHERE p.estado = 'completado'""")
display(spark.sql(f"""
    SELECT * FROM (
        SELECT pr.categoria, c.codigo_pais, h.importe
        FROM {TH} h JOIN {TPR} pr USING (id_producto) JOIN {TCL} c USING (id_cliente))
    PIVOT (round(sum(importe), 0) FOR codigo_pais IN ('AR', 'CL', 'CO', 'ES', 'MX', 'PE'))
    ORDER BY categoria"""))
''')

nb.md("Limpieza: borramos las tablas, vistas y vistas materializadas del bloque.")
nb.code('''
spark.sql(f"DROP VIEW IF EXISTS {VW}")
if EN_DATABRICKS:
    try:
        spark.sql(f"DROP MATERIALIZED VIEW IF EXISTS {MV}")
    except Exception:
        pass
for t in [TPE, TIT, TCL, TPR, TTI, TA, TH, MV]:
    try:
        spark.sql(f"DROP TABLE IF EXISTS {t}")
    except Exception:
        pass
print("🧹 Objetos del Bloque 11 eliminados")
''')

nb.md("""
## 10. Resumen

* Oro = datos listos para el negocio: estrella (hechos + dimensiones) o agregados.
* Agregaciones: `GROUP BY ALL`, `HAVING`, `FILTER`, `count_if`, percentiles; subtotales con `ROLLUP`/`CUBE`/
  `GROUPING SETS` y `grouping()`.
* `PIVOT` (filas → columnas) y `UNPIVOT` (columnas → filas).
* Ventanas: `row_number`/`rank`/`dense_rank`, `lag`/`lead`, acumulados y medias móviles con `ROWS BETWEEN`.
* Objetos: vista (sin datos), tabla, **vista materializada** (precalculada, `REFRESH`), streaming table (incremental).

**Siguiente:** `B11_guia_teorica.pdf` → `B11_ejercicios.ipynb` → `B11_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
