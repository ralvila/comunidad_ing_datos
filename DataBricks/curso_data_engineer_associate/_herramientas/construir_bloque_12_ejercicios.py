"""
Construye el cuaderno de ejercicios del Bloque 12 (Databricks SQL): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B12
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_databricks_sql" / "B12_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b12.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (168, 113017.36),
    'm2': (('b12_clientes', 500), ('b12_items', 4238), ('b12_pedidos', 1707), ('b12_productos', 60),
 ('b12_tiendas', 20)),
    'm3': (750, 177),
    'd1': 480,
    'd2': (42, 47411.88),
    's1': 8,
    's2': (991646.62, 654.12, 7.7, 469),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 12 · Cuaderno de ejercicios: Databricks SQL

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean `TPE`, `TIT`, `TCL`, `TPR` y `TTI`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B12_teoria_databricks_sql`.

> ℹ️ Usa `spark.sql(consulta, args={...})` para los parámetros. Cuando puedas, prueba también las consultas en el
> **SQL Editor** con el SQL warehouse (allí los parámetros aparecen como controles).
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B12)
nb.code('''
VD = tabla("b12e_v_ventas_dia")
TK = tabla("b12e_kpis")
spark.sql(f"DROP VIEW IF EXISTS {VD}")
spark.sql(f"DROP TABLE IF EXISTS {TK}")
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Consulta con parámetros", """
Escribe **una** consulta con los parámetros `:canal` y `:desde` que devuelva el número de pedidos completados y las
ventas (`round(sum(total), 2)`) de ese canal desde esa fecha (incluida). Ejecútala con `canal = 'app'` y
`desde = '2025-01-07'`.

Guarda `resultado_m1 = (pedidos, ventas)`.
""", ["`WHERE estado = 'completado' AND canal = :canal AND fecha >= :desde`.",
      "`spark.sql(q, args={\"canal\": \"app\", \"desde\": \"2025-01-07\"}).first()`.",
      "Convierte las ventas con `float(...)`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "IDENTIFIER", """
Con **una sola** consulta parametrizada que use `IDENTIFIER(:t)`, cuenta las filas de `TPE`, `TIT`, `TCL`, `TPR` y
`TTI`.

Guarda `resultado_m2` como la tupla, ordenada por nombre corto de la tabla (lo que va después del último punto), de
pares `(nombre_corto, filas)`.
""", ["`spark.sql(\"SELECT count(*) AS n FROM IDENTIFIER(:t)\", args={\"t\": t})`.",
      "`t.split(\".\")[-1]` da el nombre corto."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Variables de sesión", """
Declara la variable `umbral DOUBLE DEFAULT 500`. Cuenta los pedidos con `total > umbral`; cambia el umbral a 1500
con `SET VAR` y vuelve a contar **con la misma consulta**.

Guarda `resultado_m3 = (pedidos_mayores_de_500, pedidos_mayores_de_1500)`.
""", ["`spark.sql(\"DECLARE OR REPLACE VARIABLE umbral DOUBLE DEFAULT 500\")`.",
      "La consulta usa `umbral` como si fuera una columna."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "SQL dinámico", """
Declara las variables `sentencia STRING` y `clientes BIGINT`. Construye en `sentencia` (con `SET VAR` y un parámetro
para el nombre de la tabla) la consulta que cuenta los `id_cliente` **distintos** de `TPE`, ejecútala con
`EXECUTE IMMEDIATE ... INTO clientes` y lee la variable.

Guarda `resultado_d1 = clientes` (un número).
""", ["`SET VAR sentencia = 'SELECT count(DISTINCT id_cliente) FROM ' || :t`.",
      "`spark.sql(\"EXECUTE IMMEDIATE sentencia INTO clientes\")`.",
      "`spark.sql(\"SELECT clientes\").first()[0]`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "La vista del dashboard", """
Crea la vista `VD` con las ventas completadas por `fecha` y `canal` (`pedidos` y `ventas` redondeadas a 2). Después,
con una consulta parametrizada sobre la vista, obtén las ventas de `tienda` el `2025-01-14`.

Guarda `resultado_d2 = (filas_de_la_vista, ventas_tienda_14_enero)`.
""", ["`CREATE OR REPLACE VIEW {VD} AS SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas ...`.",
      "`SELECT ventas FROM IDENTIFIER(:v) WHERE canal = :canal AND fecha = :fecha`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "La consulta de una alerta", """
Sobre `VD`, cuenta las combinaciones (canal, día) en las que las ventas fueron **menores que el 80 %** de la media
de los **3 días anteriores** de ese canal (sin contar el propio día). Los días sin 3 días previos no cuentan.

Guarda `resultado_s1 = numero_de_caidas`.
""", ["`avg(ventas) OVER (PARTITION BY canal ORDER BY fecha ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING)`.",
      "Para exigir 3 días previos: `count(*) OVER (... ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING) = 3`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Tabla de KPI", """
Crea la tabla `TK` con **una fila** y estas columnas, calculadas en **una sola consulta** sobre `TPE`:

* `ventas`: suma de `total` de los completados (redondeada a 2),
* `ticket_medio`: media de `total` de los completados (redondeada a 2),
* `pct_cancelados`: % de pedidos cancelados sobre el total (redondeado a 1),
* `clientes_activos`: clientes distintos con algún pedido completado.

Guarda `resultado_s2 = (ventas, ticket_medio, pct_cancelados, clientes_activos)`.
""", ["`sum(total) FILTER (WHERE estado = 'completado')`, `avg(total) FILTER (...)`.",
      "`round(100 * count_if(estado = 'cancelado') / count(*), 1)`.",
      "`count(DISTINCT id_cliente) FILTER (WHERE estado = 'completado')`. Convierte con `float`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra los objetos de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B12_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP VIEW IF EXISTS {VD}")
for t in [TPE, TIT, TCL, TPR, TTI, TK]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Objetos de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
