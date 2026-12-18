"""
Construye el cuaderno de ejercicios del Bloque 6 (ventanas, joins y agregaciones): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B06
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(6) / "B06_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b06.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (60, 36069.5),
    'm2': (3, ('Lima',), 6),
    'm3': ((1, 1, 7700.0), (2, 1, 13000.0), (3, 1, 7400.0)),
    'd1': ((1, '2026-03-09', 3212.0), (2, '2026-03-10', 4409.0), (3, '2026-03-09', 3249.5)),
    'd2': ((0, 'Andina', 'Bogotá', 9925.0), (0, 'Andina', 'Medellín', 15226.0), (0, 'Pacífico', 'Cali', 9793.5),
 (1, 'Andina', None, 25151.0), (1, 'Pacífico', None, 9793.5), (3, None, None, 34944.5)),
    's1': (2, '2026-03-02'),
    's2': (('Andina', 22220.0, 1035.0, 1896.0), ('Pacífico', 8360.0, 397.5, 1036.0), ('TOTAL', 30580.0, 1432.5, 2932.0)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 6, """La preparación crea `TIENDAS` (4), `PRODUCTOS` (6), `PRECIOS` (historial;
los productos 1, 3 y 5 suben el 5 de marzo) y `VENTAS` (60, sin importe; las ventas 20, 40 y 60 son de una tienda 9
inexistente) y define `limpiar_bloque()`. Importa también `Window`. El importe de una venta es
`cantidad × precio vigente en su fecha`.""", "b06e", PREP_B06)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Valorar las ventas (join as-of)", """
Crea una vista temporal `ventas_valor` con todas las columnas de `VENTAS` más `precio` (el vigente en la fecha de la
venta) y `monto = cantidad * precio`. La usarás en el resto de ejercicios.

Guarda `resultado_m1 = (filas, total)` con `total` redondeado a 2 decimales.
""", ["Join con `p.desde <= v.fecha` y `row_number()` por `id_venta` ordenado por `desde` descendente.",
      "Comprueba que no pierdes ni duplicas ventas: deben quedar 60 filas."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Huérfanos, ausentes y división relacional", """
Calcula: cuántas ventas tienen una tienda inexistente, qué ciudades no tienen ventas y **cuántos productos se
vendieron en las tres tiendas 1, 2 y 3**.

Guarda `resultado_m2 = (ventas_huerfanas, ciudades_sin_ventas, productos_en_las_tres)` con `ciudades_sin_ventas` como
tupla ordenada.
""", ["`left_anti` en ambos sentidos.",
      "Para el tercero: agrupa por producto las ventas de las tiendas 1-3 y cuenta tiendas distintas (`= 3`)."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "El producto estrella de cada tienda", """
Para cada tienda 1, 2 y 3, el producto con mayor importe total. Si hay empate, el de menor `id_producto`.

Guarda `resultado_m3` como tupla de tuplas `(id_tienda, id_producto, total)` ordenada por tienda, con `total`
redondeado a 2 decimales.
""", ["Agrupa por (tienda, producto) y después `row_number()` por tienda ordenado por total descendente e id."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "El mayor salto diario", """
Para cada tienda 1, 2 y 3, calcula las ventas diarias y el día con el **mayor aumento** respecto al día anterior con
ventas de esa tienda.

Guarda `resultado_d1` como tupla de tuplas `(id_tienda, fecha_como_texto_yyyy-MM-dd, aumento)` ordenada por tienda, con
`aumento` redondeado a 2 decimales.
""", ["`lag` sobre una ventana por tienda ordenada por fecha.", "`max_by(fecha, aumento)` o `row_number()`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Subtotales por región y ciudad", """
Con un `ROLLUP` de (región, ciudad) sobre las ventas con tienda conocida, obtén el detalle, el subtotal por región y el
total.

Guarda `resultado_d2` como tupla de tuplas `(grouping_id, region, ciudad, ventas)` ordenada por `grouping_id`, región
y ciudad, con `ventas` redondeado a 2 decimales.
""", ["`grouping_id(region, ciudad)` vale 0, 1 o 3.", "Un `INNER JOIN` con `TIENDAS` deja fuera la tienda 9."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "La racha más larga", """
Con las ventas diarias de **toda la empresa** (todas las tiendas, incluida la 9), encuentra la racha más larga de días
consecutivos en que las ventas **aumentan** respecto al día anterior.

Guarda `resultado_s1 = (dias_de_la_racha, primer_dia_como_texto)`. Si hay empate, la racha que empieza antes.
""", ["Marca `sube = ventas > lag(ventas)`.",
      "Identificador de racha: acumulado de los días que **no** suben.",
      "Cuenta los días que suben por racha y quédate con la mayor."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Tabla cruzada con totales", """
Construye una tabla con una fila por región (más una fila `'TOTAL'`) y una columna por categoría (`tecnologia`,
`hogar`, `ropa`) con el importe vendido. Solo ventas con tienda conocida.

Guarda `resultado_s2` como tupla de tuplas `(region, tecnologia, hogar, ropa)` con las regiones en orden alfabético y
`'TOTAL'` al final, importes redondeados a 2 decimales.
""", ["Primero un `ROLLUP(region)` por categoría (o un `GROUPING SETS`), después `PIVOT` por categoría.",
      "`coalesce(region, 'TOTAL')` solo es seguro si ninguna región real es `NULL` entre las tiendas con ventas."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B06_evaluacion.pdf`).
""")
nb.code('''
limpiar_bloque()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
