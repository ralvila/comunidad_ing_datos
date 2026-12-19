"""
Construye el cuaderno de ejercicios del Bloque 18 (Query Profile, Spark UI y caché): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B18
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(18) / "B18_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b18.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (225160, 4.5),
    'm2': (103324, True),
    'm3': (('Bogotá', 6638270.81), ('Cali', 6634146.81), ('Lima', 6644966.47), ('Medellín', 6641424.45),
 ('Quito', 6638814.75)),
    'd1': (200000, 33186634.33, True),
    'd2': (5004, True),
    's1': (((0, 0.5),), ()),
    's2': (80000, True, 'Bogotá'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 18, """La preparación crea `T['ventas']`, `T['ventas_ordenadas']`, `T['clientes']`
y `T['ventas_sesgo']` (el cliente 0 tiene la mitad de las filas), y deja `plan(df)`, `estrategia_join(df)`,
`particiones(df)`, `fijar(clave, valor)` y `cronometrar(fn)`. Las comprobaciones miran **resultados**, no planes ni
tiempos, porque estos cambian entre motores (por ejemplo Photon) y ejecuciones: los planes y tiempos se imprimen para
que los analices.""", "b18e", PREP_B18)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Medir el sesgo", """
Reparte `T['ventas_sesgo']` en 8 particiones por `id_cliente` y mide la partición más grande y cuántas veces la media
es (redondeado a 1 decimal).

Guarda `resultado_m1 = (filas_particion_mayor, veces_la_media)`.
""", ["`df.repartition(8, 'id_cliente')` y `particiones(df)`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Un filtro que no rompa el pruning", """
La consulta `WHERE year(fecha) = 2026 AND month(fecha) = 3` no salta archivos. Reescríbela con un rango sobre
`fecha` en `T['ventas']`, imprime los `PushedFilters` de las dos versiones y comprueba que devuelven las mismas filas.

Guarda `resultado_m2 = (filas_de_marzo, mismas_filas)`.
""", ["`fecha >= '2026-03-01' AND fecha < '2026-04-01'`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Broadcast de la dimensión", """
Con broadcast de `T['clientes']`, calcula el total vendido a clientes VIP por ciudad (redondeado a 2 decimales).
Imprime la estrategia de join.

Guarda `resultado_m3` como tupla de tuplas `(ciudad, total)` ordenada por ciudad.
""", ["`F.broadcast(clientes)` y `filter('vip')`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Separar la clave caliente", """
Calcula el total por cliente de `T['ventas_sesgo']` procesando el cliente 0 aparte. Devuelve las filas del cliente 0,
su total (2 decimales) y si el resultado unido coincide con el `groupBy` directo.

Guarda `resultado_d1 = (filas_cliente_0, total_cliente_0, coincide)`.
""", ["Redondea los dos totales a 2 decimales antes de comparar con `exceptAll`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Salting en dos pasos", """
Agrega `T['ventas_sesgo']` por cliente con salting `sal = id_venta % 8` en dos pasos. Devuelve cuántas filas tiene el
paso 1 y si el resultado final coincide con el directo (totales a 2 decimales).

Guarda `resultado_d2 = (filas_paso_1, coincide)`.
""", ["Paso 1: `groupBy('id_cliente', 'sal')`. Paso 2: `groupBy('id_cliente')`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Detector de claves calientes", """
Escribe una función `claves_calientes(df, columna, umbral)` que devuelva las claves cuya proporción de filas supera
el umbral, con esa proporción redondeada a 3 decimales. Aplícala a `T['ventas_sesgo']` y a `T['ventas']` con umbral
`0.05`.

Guarda `resultado_s1 = (calientes_en_ventas_sesgo, calientes_en_ventas)`, cada una como tupla de tuplas
`(clave, proporcion)`.
""", ["`groupBy(columna).count()` y divide por el total."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Join con salting", """
Haz el join de `T['ventas_sesgo']` con `T['clientes']` usando salting: en ventas `sal = id_venta % 8`; en clientes
replica cada fila 8 veces (una por valor de `sal`). Calcula el total por ciudad y compáralo con el join normal.

Guarda `resultado_s2 = (filas_de_clientes_replicada, coincide, ciudad_con_mas_ventas)`.
""", ["`F.explode(F.sequence(F.lit(0), F.lit(7)))` replica las filas.", "Únelos por `id_cliente` y `sal`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B18_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
