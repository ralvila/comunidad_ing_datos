"""
Construye el cuaderno de ejercicios del Bloque 12 (Lakeflow Connect y Lakehouse Federation): niveles medio, difícil
y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B12
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(12) / "B12_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b12.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (8, 8, 2000),
    'm2': (5, 8, 'Cali'),
    'm3': (1, 250.0, 1),
    'd1': (3, 3.0, 1),
    'd2': (15, 13, 2),
    's1': (13, 7, 3),
    's2': (True, 2, 1),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 12, """La preparación crea una base SQLite de origen (`clientes`, `pedidos`,
`cdc_clientes`) y define `cambios_en_origen(1|2)`, `consulta_origen(sql)`, `leer_tabla_origen(t)`, `gateway()`,
`pipeline_ingesta()`, `ingesta_por_cursor()`, `borrar_todo()`, `_ESTADO` y el diccionario `T` (`staging_cdc`,
`clientes`, `pedidos_qb`). **Hazlos en orden.**""", "b12e", PREP_B12)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primera sincronización", """
Ejecuta el gateway y el pipeline de ingesta, y arranca también el conector por cursor.

Guarda `resultado_m1 = (cambios_en_staging, clientes_en_destino, pedidos_en_destino)`.
""", ["`gateway()` y `ingesta_por_cursor()` devuelven cuántas filas trajeron."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Cambios en el origen", """
Aplica el lote 1 en el origen, ejecuta el gateway y el pipeline de ingesta.

Guarda `resultado_m2 = (cambios_nuevos_en_staging, clientes_en_destino, ciudad_del_cliente_3)`.
""", ["El cliente 3 cambia dos veces en el mismo lote: gana el LSN mayor."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Pushdown", """
Con **una sola** consulta en el origen, calcula el número de pedidos y el monto total (redondeado a 1 decimal) del
cliente 9.

Guarda `resultado_m3 = (pedidos, total, filas_transferidas)`.
""", ["`consulta_origen` actualiza `_ESTADO['transferidas']`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Lo que ve el conector por cursor", """
Ejecuta `ingesta_por_cursor()` después del lote 1.

Guarda `resultado_d1 = (filas_traidas, monto_del_pedido_3_en_destino, pedidos_fantasma)` donde los fantasmas son los
pedidos del destino que ya no existen en el origen.
""", ["Los fantasmas salen con un `left_anti` del destino contra el origen."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "El gateway no se detiene", """
Aplica el lote 2 en el origen y ejecuta **solo** el gateway (el pipeline de ingesta está parado).

Guarda `resultado_d2 = (lsn_extraido, lsn_aplicado, cambios_pendientes_en_staging)`.
""", ["Pendientes = cambios de staging con LSN mayor que el aplicado."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "SCD 2 desde staging", """
Ahora ejecuta el pipeline de ingesta. Después, con staging, construye una SCD 2 de clientes: cada cambio abre una
versión con `desde_lsn` y la cierra el siguiente cambio del mismo cliente (`hasta_lsn`). Los `DELETE` cierran la
versión anterior y no abren otra.

Guarda `resultado_s1 = (versiones, versiones_vigentes, clientes_con_mas_de_una_version)`.
""", ["`lead('lsn')` por cliente en orden de LSN da `hasta_lsn`.", "Quita las filas `DELETE` **después** de "
      "calcular `lead`."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Conciliar origen y destino", """
Compara los clientes del origen con los del destino de CDC y los pedidos del origen con los del conector por cursor.

Guarda `resultado_s2 = (clientes_iguales, pedidos_solo_en_destino, pedidos_con_monto_distinto)`.
""", ["Para los montos distintos, join por `id_pedido` y compara `monto`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B12_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas y base de origen eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
