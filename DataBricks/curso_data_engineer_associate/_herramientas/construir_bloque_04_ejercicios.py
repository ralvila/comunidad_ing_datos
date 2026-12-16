"""
Construye el cuaderno de ejercicios del Bloque 4 (bases de datos, tablas y vistas + Spark SQL/PySpark esencial):
niveles medio, difícil y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B04
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_tablas_vistas" / "B04_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b04.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (92, 'MANAGED', 4),
    'm2': ((('app', 286), ('tienda', 774), ('web', 458)), True),
    'm3': (6, 41, True),
    'd1': (6, 'Electrónica', 'oro'),
    'd2': (296, 123, 0),
    's1': (82, 71, ('clientes', 'clientes_co', 'clientes_mx', 'clientes_pe')),
    's2': (('clientes', 'MANAGED', 8), ('clientes_co', 'MANAGED', 8), ('clientes_mx', 'MANAGED', 4),
 ('clientes_pe', 'MANAGED', 8), ('v_clientes_pais', 'VIEW', 2), ('ventas_categoria', 'MANAGED', 2)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 4 · Cuaderno de ejercicios: bases de datos, tablas y vistas

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean las vistas temporales `src_clientes`, `src_productos` y `src_pedidos`,
   y el esquema de práctica `ESQ`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B04_teoria_tablas_vistas`.

> ⚠️ Todo se crea dentro del esquema `ESQ` (`b04e_practica`). Algunos ejercicios usan tablas de los anteriores:
> hazlos en orden. Al final, la última celda borra el esquema completo.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B04)
nb.code('''
ESQ = esquema("b04e_practica")
spark.sql(f"DROP SCHEMA IF EXISTS {ESQ} CASCADE")
print("Esquema de práctica:", ESQ)
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Esquema y tabla gestionada con CTAS", """
1. Crea el esquema `ESQ` con el comentario `'Práctica del Bloque 4'`.
2. Crea la tabla gestionada `ESQ.clientes_mx` con un CTAS que tome de `src_clientes` solo los clientes con
   `codigo_pais = 'MX'` y las columnas `id_cliente`, `nombre`, `ciudad` y `segmento`.

Guarda `resultado_m1 = (filas, tipo, numero_de_columnas)`, donde `tipo` es el valor de la fila `Type` de
`DESCRIBE EXTENDED`.
""", ["`CREATE SCHEMA IF NOT EXISTS {ESQ} COMMENT '...'`.",
      "`CREATE OR REPLACE TABLE {ESQ}.clientes_mx AS SELECT ... FROM src_clientes WHERE ...`.",
      "`spark.sql(f\"DESCRIBE EXTENDED {t}\").filter(\"col_name = 'Type'\").first()[\"data_type\"]`."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "La misma consulta en SQL y en DataFrames", """
Calcula, para los pedidos **completados** de `src_pedidos`, el número de pedidos por `canal`, ordenado por canal:

* una vez con **SQL** (`spark.sql`);
* otra con la **API de DataFrames** (`spark.table("src_pedidos")`).

Guarda `resultado_m2 = (tupla_de_pares_canal_pedidos, mismos_resultados)`, por ejemplo
`(("app", 10), ("tienda", 20), ...), True)`.
""", ["SQL: `SELECT canal, COUNT(*) AS pedidos FROM src_pedidos WHERE estado = 'completado' GROUP BY canal ORDER BY canal`.",
      "DataFrame: `.filter(...).groupBy(\"canal\").agg(F.count(\"*\").alias(\"pedidos\")).orderBy(\"canal\")`.",
      "`tuple((r.canal, r.pedidos) for r in df.collect())`; compara las dos tuplas con `==`."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Vista persistente y vista temporal", """
1. Crea la vista **persistente** `ESQ.v_clientes_pais` con el número de clientes por `codigo_pais`, leyendo de una
   **tabla** (no de una vista temporal): primero guarda `src_clientes` en la tabla `ESQ.clientes`.
2. Crea la vista **temporal** `tv_clientes_oro` con los clientes de `ESQ.clientes` cuyo segmento es `'oro'`.

Guarda `resultado_m3 = (filas_de_la_vista_persistente, clientes_oro, es_temporal_tv)`, donde `es_temporal_tv` es
el valor `isTemporary` de `tv_clientes_oro` en `SHOW VIEWS`.
""", ["`spark.table(\"src_clientes\").write.mode(\"overwrite\").saveAsTable(f\"{ESQ}.clientes\")`.",
      "`CREATE OR REPLACE VIEW {ESQ}.v_clientes_pais AS SELECT codigo_pais, COUNT(*) AS clientes FROM ... GROUP BY ...`.",
      "`CREATE OR REPLACE TEMP VIEW tv_clientes_oro AS ...`.",
      "`spark.sql(\"SHOW VIEWS\").filter(\"viewName = 'tv_clientes_oro'\").first()[\"isTemporary\"]`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Tabla oro documentada a partir de un join", """
Crea la tabla `ESQ.ventas_categoria` con **columnas explícitas** (`categoria STRING`, `ingresos DOUBLE`), un
`COMMENT` en la tabla y `TBLPROPERTIES ('capa' = 'oro')`. Después llénala con `INSERT INTO ... SELECT`:

* solo pedidos **completados**;
* una fila por artículo (`explode` de `items`) unida con `src_productos` por `id_producto`;
* `ingresos = ROUND(SUM(cantidad * precio_unitario), 2)` por `categoria`.

Guarda `resultado_d1 = (filas, categoria_con_mas_ingresos, valor_de_la_propiedad_capa)`.
""", ["En SQL: `FROM src_pedidos LATERAL VIEW explode(items) AS it` o `SELECT explode(items) AS it FROM src_pedidos` en una subconsulta.",
      "Une con `src_productos p ON it.id_producto = p.id_producto`.",
      "La propiedad: `spark.sql(f\"SHOW TBLPROPERTIES {t} ('capa')\").first()[\"value\"]`."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Consultas parametrizadas", """
Escribe `pedidos_por(canal, desde)` que devuelva cuántos pedidos de `src_pedidos` hay con ese `canal` y con
`fecha_hora >= desde`, usando **marcadores de parámetros** con nombre (`:canal`, `:desde`) y `args=` (nada de
*f-strings* con los valores).

Guarda `resultado_d2 = (pedidos_por("web", "2025-01-07"), pedidos_por("app", "2025-01-10"),
pedidos_por("web' OR '1'='1", "2025-01-01"))`.
""", ["`spark.sql(\"SELECT COUNT(*) FROM src_pedidos WHERE canal = :canal AND fecha_hora >= :desde\", args={...})`.",
      "`.first()[0]` devuelve el número.",
      "Con parámetros, el texto malicioso se trata como un **valor**: no hay ningún canal que se llame así."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Borras con `DROP TABLE` una tabla **externa** y otra **gestionada**. ¿Qué pasa con los archivos de cada una?
2. ¿Por qué no puedes crear una vista persistente sobre una vista temporal?
3. Un compañero crea una `GLOBAL TEMP VIEW` en un notebook serverless. ¿Qué ocurre y qué le recomiendas?
4. ¿Cuándo prefieres una **vista materializada** en lugar de una vista normal?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Tablas con nombres dinámicos e IDENTIFIER", """
Escribe `copiar_pais(pais)` que cree (o reemplace) la tabla `ESQ.clientes_<pais en minúsculas>` con los clientes de
`ESQ.clientes` de ese país, usando `IDENTIFIER(:destino)` para el nombre y `:pais` para el filtro. Llámala con
`"CO"` y `"PE"`.

Guarda `resultado_s1 = (filas_co, filas_pe, tablas_clientes)`, donde `tablas_clientes` es la tupla **ordenada**
de nombres de tablas no temporales de `ESQ` que empiezan por `clientes`.
""", ["`spark.sql(\"CREATE OR REPLACE TABLE IDENTIFIER(:destino) AS SELECT * FROM IDENTIFIER(:origen) WHERE codigo_pais = :pais\", args={...})`.",
      "El nombre completo lo armas en Python: `f\"{ESQ}.clientes_{pais.lower()}\"`.",
      "`SHOW TABLES IN {ESQ}` tiene las columnas `tableName` e `isTemporary`."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Inventario del esquema", """
Construye un inventario de **todos los objetos no temporales** de `ESQ`: para cada uno, su nombre, su tipo (fila
`Type` de `DESCRIBE EXTENDED`: `MANAGED`, `EXTERNAL` o `VIEW`) y su número de columnas.

Guarda `resultado_s2` como una tupla **ordenada por nombre** de tuplas `(nombre, tipo, columnas)`.
""", ["Recorre `spark.sql(f\"SHOW TABLES IN {ESQ}\").filter(\"NOT isTemporary\").collect()`.",
      "Para cada objeto: `DESCRIBE EXTENDED` filtrando `col_name = 'Type'`.",
      "Columnas: `len(spark.table(nombre_completo).columns)` (funciona también con vistas)."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el esquema de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B04_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP SCHEMA IF EXISTS {ESQ} CASCADE")
spark.catalog.dropTempView("tv_clientes_oro")
print("🧹 Esquema de práctica eliminado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
