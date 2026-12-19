"""
Construye el cuaderno de ejercicios del Bloque 13 (OpenSharing y Clean Rooms): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B13
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(13) / "B13_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b13.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (200, 42500.0),
    'm2': (('consultora_externa', 200), ('distribuidor_norte', 200), ('distribuidor_sur', 200)),
    'm3': (2, True),
    'd1': (200, 180),
    'd2': (('delete', 20),),
    's1': (('familia', False, 27), ('joven', False, 27), ('senior', False, 26)),
    's2': (100, 80, 20),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 13, """La preparación emula OpenSharing y Clean Rooms: `RECEPTORES`, `SHARES`,
`crear_share`, `agregar_tabla(share, tabla, alias, con_historia, particion, columnas)`, `conceder`, `revocar`,
`leer_compartida(receptor, share, alias, version)`, `cambios_compartidos(...)`, `aprobar`, `ejecutar_en_clean_room`
y el diccionario `T` (`ventas`, `clientes_tienda`, `clientes_banco`, `salida_clean_room`). **Hazlos en orden.**""",
                                "b13e", PREP_B13)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Un share con una partición", """
Crea el share `sur`, añade la tabla de ventas filtrada a `region = 'Sur'` con el alias `ventas_sur` y concédelo a
`distribuidor_sur`.

Guarda `resultado_m1 = (filas_que_ve, monto_total_redondeado_a_2)`.
""", ["`particion={'region': 'Sur'}`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Un share para todos", """
Crea el share `todos` con la tabla filtrada por `CURRENT_RECIPIENT().region`, **sin** la columna `margen`, y
concédelo a los tres receptores.

Guarda `resultado_m2` como tupla de tuplas `(receptor, filas)` ordenada por receptor.
""", ["`columnas=[...]` sin `margen`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Revocar", """
Revoca `todos` a `consultora_externa` e intenta leer de nuevo.

Guarda `resultado_m3 = (receptores_restantes, la_lectura_fallo)`.
""", ["`leer_compartida` lanza `PermissionError`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Historia compartida", """
Añade a `todos` la tabla con historia (`alias = 'ventas_hist'`, mismo filtro por receptor). Anota la versión actual
de la tabla y, como proveedor, borra las ventas de `id_producto = 3`.

Guarda `resultado_d1 = (filas_sur_antes, filas_sur_ahora)` leídas por `distribuidor_sur`.
""", ["`DESCRIBE HISTORY` da la versión; `version=` en `leer_compartida`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "CDF compartido", """
Con `cambios_compartidos`, cuenta los cambios que ve `distribuidor_norte` desde la versión siguiente a la anotada
en d1, por tipo de cambio.

Guarda `resultado_d2` como tupla de tuplas `(tipo, cambios)` ordenada por tipo.
""", ["El borrado de d1 genera `delete` en las tres regiones, pero cada receptor ve solo la suya."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Clean room con umbral", """
Escribe un notebook de clean room que calcule, por segmento y por `tiene_tarjeta`, los clientes en común, y elimine
los grupos con menos de 20 clientes. Haz que lo aprueben los dos colaboradores y ejecútalo.

Guarda `resultado_s1` como tupla de tuplas `(segmento, tiene_tarjeta, clientes)` ordenada por segmento y tarjeta.
""", ["Join por `email_hash` y `groupBy('segmento', 'tiene_tarjeta')`."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "¿Cuánto se filtró por el umbral?", """
Con la salida de s1 y sabiendo el total de clientes en común (calcúlalo con otro notebook aprobado que devuelva solo
el conteo total), calcula cuántos clientes quedaron ocultos por el umbral.

Guarda `resultado_s2 = (total_comunes, en_la_salida, ocultos)`.
""", ["Un notebook que devuelve una sola fila con el conteo total es agregado y se puede aprobar."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B13_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
