"""
Construye el cuaderno de ejercicios del Bloque 11 (capa oro): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B11
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_capa_oro" / "B11_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b11.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('app', 286, 186351.58), ('tienda', 774, 520412.07), ('web', 458, 284882.97)),
    'm2': (('billetera', 272, 20), ('efectivo', 211, 15), ('tarjeta_credito', 516, 47), ('tarjeta_debito', 488, 39),
 ('transferencia', 220, 10)),
    'm3': (14, 4, 62),
    'd1': (13, 3, 1707),
    'd2': (('Alimentos', 30, 180), ('Deportes', 27, 194), ('Electrónica', 43, 150), ('Hogar', 8, 162),
 ('Libros', 16, 177), ('Moda', 17, 163)),
    's1': ('2025-01-02', 15608.51, 511746.51),
    's2': (469, 247, 100),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 11 · Cuaderno de ejercicios: capa oro

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean `TPE`, pedidos con `total`; `TIT`, ítems con `importe`; `TCL`,
   clientes; `TPR`, productos; y `TTI`, tiendas).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B11_teoria_capa_oro`.

> ℹ️ Salvo que se diga otra cosa, "ventas" = suma de `total` de los pedidos con `estado = 'completado'`, redondeada a
> 2 decimales **al final**.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B11)
nb.code('''
TG = tabla("b11e_resumen_clientes")
spark.sql(f"DROP TABLE IF EXISTS {TG}")
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Ventas por canal", """
Calcula, por canal, el número de pedidos completados y las ventas.

Guarda `resultado_m1` como la tupla, ordenada por canal, de ternas `(canal, pedidos, ventas)`.
""", ["`WHERE estado = 'completado' GROUP BY ALL` o `filter(...).groupBy(\"canal\").agg(...)`.",
      "`round(sum(total), 2)`; convierte con `float(...)` si sale un `Decimal`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Agregación condicional", """
Por `metodo_pago`, cuenta **todos** los pedidos y, en la misma consulta, los cancelados (usa `FILTER` o `count_if`).

Guarda `resultado_m2` como la tupla, ordenada por método, de ternas `(metodo_pago, pedidos, cancelados)`.
""", ["`count(*) FILTER (WHERE estado = 'cancelado')`.",
      "En Python: `F.count_if(F.col(\"estado\") == \"cancelado\")`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Formato ancho", """
Con `PIVOT`, crea un DataFrame con una fila por `fecha` y una columna por canal (`app`, `tienda`, `web`) con el
número de pedidos completados.

Guarda `resultado_m3 = (filas, columnas, maximo_de_pedidos_en_tienda_en_un_dia)`.
""", ["SQL: `PIVOT (count(*) FOR canal IN ('app' AS app, 'tienda' AS tienda, 'web' AS web))` sobre una subconsulta "
      "con `fecha` y `canal`.",
      "Python: `.groupBy(\"fecha\").pivot(\"canal\", [\"app\", \"tienda\", \"web\"]).count()`.",
      "`len(df.columns)` cuenta también la columna `fecha`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Subtotales con ROLLUP", """
Cuenta los pedidos (todos los estados) con `GROUP BY ROLLUP(canal, estado)`.

Guarda `resultado_d1 = (filas_del_resultado, filas_de_subtotal_por_canal, total_general)`. Una fila de subtotal por
canal es la que tiene `grouping(estado) = 1` y `grouping(canal) = 0`.
""", ["Incluye `grouping(canal) AS gc, grouping(estado) AS ge` en el `SELECT`.",
      "El total general es la fila con `gc = 1`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "El producto estrella de cada categoría", """
Con `TIT` y `TPR`, calcula las unidades vendidas por producto y quédate con el **primero de cada categoría** (si hay
empate, el de menor `id_producto`), usando una función de ventana.

Guarda `resultado_d2` como la tupla, ordenada por categoría, de ternas `(categoria, id_producto, unidades)`.
""", ["`row_number() OVER (PARTITION BY categoria ORDER BY unidades DESC, id_producto)`.",
      "Primero agrega (`GROUP BY categoria, id_producto`), después aplica la ventana y filtra `= 1`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Serie diaria con lag y acumulados", """
Calcula las ventas por día (todas las tiendas y canales). Con funciones de ventana obtén:

* el día con **mayor subida** respecto al día anterior y esa subida (redondeada a 2 decimales),
* el **acumulado** de ventas al final del 7 de enero (redondeado a 2 decimales).

Guarda `resultado_s1 = (dia_mayor_subida_como_texto, subida, acumulado_al_7_de_enero)`.
""", ["`Window.orderBy(\"fecha\")`; `F.col(\"ventas\") - F.lag(\"ventas\").over(w)`.",
      "`F.sum(\"ventas\").over(w)` da el acumulado; filtra la fila del `2025-01-07`.",
      "No redondees las ventas diarias antes de restar o acumular: redondea solo el resultado final."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Una tabla oro de clientes", """
Crea la tabla `TG` con una fila por cliente que tenga al menos un pedido completado: `id_cliente`, `segmento`,
`pedidos`, `ventas` (redondeadas a 2), `primera_compra`, `ultima_compra` y `puesto_en_segmento` (ranking por
ventas dentro del segmento con `dense_rank`, 1 = el que más compra).

Guarda `resultado_s2 = (filas, id_cliente_con_mas_ventas_en_total, clientes_con_5_o_mas_pedidos)`.
""", ["Primero agrega por `id_cliente` (pedidos completados) y une con `TCL` para tener el segmento.",
      "`dense_rank().over(Window.partitionBy(\"segmento\").orderBy(F.desc(\"ventas\")))`.",
      "`CREATE OR REPLACE TABLE ... AS` o `df.write.mode(\"overwrite\").saveAsTable(TG)`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B11_evaluacion.pdf`).
""")
nb.code('''
for t in [TPE, TIT, TCL, TPR, TTI, TG]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
