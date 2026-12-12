"""
Construye el notebook de ejercicios del Bloque 11 (Spark SQL): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_spark_sql" / "B11_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h([("España", 96), ("Perú", 91)]),
    "m2": h((1290, 5, "id_tienda")),
    "m3": h((520, 6, 6, 0)),
    "d1": h((48, 28, 0)),
    "d2": h([("Bronce", 91), ("Oro", 34), ("Plata", 53), ("Platino", 10)]),
    "s1": h((6, 20000, "MANAGED", False)),
    "s2": h((16, 0, 480)),
}

nb = Notebook()
nb.md("""
# Bloque 11 · Cuaderno de ejercicios: Spark SQL

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B11_teoria_spark_sql`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
from pyspark.sql import functions as F


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
for nombre, df in [("ventas", ventas), ("clientes", clientes), ("tiendas", tiendas), ("productos", productos)]:
    df.createOrReplaceTempView(nombre)
ESQ = f"{CATALOGO}.{ESQUEMA}" if EN_DATABRICKS else "default"
print("Listo: vistas temporales ventas, clientes, tiendas y productos. Esquema para tablas:", ESQ)
''')


def ejercicio(codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado):
    nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
    nb.md("\n".join(
        f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
        for i, p in enumerate(pistas, 1)))
    nb.code("# ✍️ Tu solución\n\n")
    nb.code(f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")')


nb.md("""
> 💡 Las vistas temporales `ventas`, `clientes`, `tiendas` y `productos` ya están creadas. **Resuelve todo con
> `spark.sql(...)`** salvo que el enunciado diga otra cosa.
""")
nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "HAVING",
          """
Con SQL, obtén los países con **más de 85** clientes, ordenados por número de clientes descendente.

Guarda `resultado_m1` como lista de tuplas `(pais, clientes)`.
""",
          ["`GROUP BY pais HAVING COUNT(*) > 85`.",
           "`HAVING` filtra grupos; `WHERE` filtra filas antes de agrupar.",
           "`[tuple(r) for r in spark.sql(...).collect()]`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "SQL sobre archivos",
          """
Sin crear vistas:

1. Cuenta las ventas de `parquet/ventas.parquet` con canal `app` y método de pago `efectivo`.
2. Consulta `csv/tiendas.csv` con ``csv.`ruta` ``: ¿cuántas columnas tiene el resultado y qué valor tiene la primera
   columna de la primera fila?

Guarda `resultado_m2 = (ventas_app_efectivo, n_columnas, primer_valor)`.
""",
          ["``spark.sql(f\"SELECT ... FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet` WHERE ...\")``.",
           "Con `csv.` no hay opción `header`: la cabecera llega como una fila de datos.",
           "`df.first()[0]`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Operaciones de conjuntos",
          """
Con la columna `pais` de `clientes` y de `tiendas`, calcula con SQL el número de filas de:

1. `UNION ALL`  2. `UNION`  3. `INTERSECT`  4. `EXCEPT` (clientes menos tiendas)

Guarda `resultado_m3 = (n_union_all, n_union, n_intersect, n_except)`.
""",
          ["`SELECT COUNT(*) FROM (SELECT pais FROM clientes UNION ALL SELECT pais FROM tiendas)`.",
           "`UNION`, `INTERSECT` y `EXCEPT` eliminan duplicados.",
           "¿Hay algún país de clientes sin tienda?"],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Consulta parametrizada",
          """
Escribe `contar(pais, edad_min)` que devuelva cuántos clientes de ese país tienen `edad >= edad_min`, usando
**marcadores de parámetro** (nada de f-strings con los valores).

Guarda `resultado_d1 = (contar("Chile", 40), contar("Perú", 60), contar("x' OR '1'='1", 0))`.
""",
          ["`spark.sql(\"... WHERE pais = :pais AND edad >= :edad\", args={\"pais\": pais, \"edad\": edad_min})`.",
           "Con parámetros, el tercer valor se trata como texto, no como SQL.",
           "`.first()[0]` para obtener el número."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "CTE y subconsulta escalar",
          """
Con una **CTE** que calcule el gasto total de cada cliente (`cantidad * precio_unitario * (1 - descuento)`), cuenta
por `segmento` cuántos clientes gastaron **más que el promedio** de gasto de todos los clientes. Ordena por
segmento.

Guarda `resultado_d2` como lista de tuplas `(segmento, clientes)`.
""",
          ["`WITH g AS (SELECT id_cliente, SUM(...) AS total FROM ventas GROUP BY id_cliente)`.",
           "El promedio: `(SELECT AVG(total) FROM g)` dentro del `WHERE`.",
           "Une `g` con `clientes` con `USING (id_cliente)`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Alcance de las vistas (sin comprobación automática)

1. Crea `otra = spark.newSession()` y comprueba si ve la vista temporal `ventas`. ⚠️ `newSession()` no existe en
   Databricks serverless (Spark Connect): allí responde razonando, o hazlo en local o en un clúster clásico.
2. Intenta crear una vista temporal global con `tiendas`. ¿Funciona en tu entorno? Si funciona, ¿la ve `otra`?
3. ¿Por qué `CREATE VIEW esquema.v AS SELECT * FROM ventas` falla mientras `ventas` sea una vista temporal?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Ciclo de vida de una tabla",
          """
En el esquema `ESQ`:

1. Crea con **CTAS** la tabla `b11e_pagos` con el número de ventas (`n`) por `metodo_pago`.
2. Inserta la fila `('cripto', 0)`.
3. Calcula el número de filas y la suma de `n`.
4. Obtén el `Type` de la tabla con `DESCRIBE EXTENDED`.
5. Elimina la tabla y comprueba con `spark.catalog.tableExists` si sigue existiendo.

Guarda `resultado_s1 = (filas, suma_n, tipo, existe_tras_drop)`.
""",
          ["Empieza con `DROP TABLE IF EXISTS` para poder repetir el ejercicio.",
           "`DESCRIBE EXTENDED` devuelve filas `col_name` / `data_type`: filtra `col_name = 'Type'`.",
           "Usa el nombre completo `f\"{ESQ}.b11e_pagos\"` en todos los pasos."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "NOT EXISTS frente a NOT IN",
          """
1. Cuenta los productos que **no** tuvieron ninguna venta por la `app` entre el 1 y el 7 de diciembre de 2025
   (ambos incluidos), con `NOT EXISTS`.
2. Cuenta los clientes cuyo `id_cliente` **no está** en `SELECT id_tienda FROM ventas` usando `NOT IN`.
3. Repite el punto 2 con `NOT EXISTS` (`v.id_tienda = c.id_cliente`).

Guarda `resultado_s2 = (productos, con_not_in, con_not_exists)` y explica en Markdown por qué 2 y 3 difieren.
""",
          ["`to_date(to_timestamp(v.fecha_hora)) BETWEEN '2025-12-01' AND '2025-12-07'`.",
           "`id_tienda` tiene muchos nulos en las ventas online.",
           "Si la subconsulta de `NOT IN` contiene un `NULL`, la condición nunca es verdadera."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu explicación (S2):** ")

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B11_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
