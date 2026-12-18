"""
Construye el cuaderno de ejercicios del Bloque 10 (AUTO CDC): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B10
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(10) / "B10_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b10.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (5, 8, 5),
    'm2': ('Lima', 3, False),
    'm3': ((2, 'Quito'), (3, 'Medellín'), (5, 'Bogotá'), (6, 'Cali'), (7, 'Lima')),
    'd1': ((1, 'Bogotá'), (2, 'Cali'), (3, 'Cali'), (4, 'Quito'), (5, 'Medellín'), (6, 'Cali')),
    'd2': (7, 4, 1),
    's1': (('Medellín', 6), ('Cali', 2), ('Lima', 21), ('Quito', 1)),
    's2': (True, 5),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 10, """La preparación define `llegar_lote(1|2|3)` (feed CDC de clientes y foto de
productos), `LOTES_CDC`, `FOTOS`, `CODIGO_PIPELINE`, `ejecutar_pipeline()`, `borrar_pipeline()` y el diccionario `T`
(`clientes_cdc_bronce`, `clientes_scd1`, `clientes_scd2`, `productos_scd2`). En Databricks cada ejecución crea o
actualiza un pipeline real; en local se emula. **Hazlos en orden.**""", "b10e", PREP_B10)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primera actualización", """
Haz llegar el lote 1 y ejecuta el pipeline.

Guarda `resultado_m1 = (filas_scd1, versiones_scd2, versiones_vigentes_scd2)`.
""", ["Vigente = `__END_AT IS NULL`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Eventos atrasados", """
Haz llegar el lote 2 y ejecuta el pipeline.

Guarda `resultado_m2 = (ciudad_del_cliente_2_en_scd1, versiones_del_cliente_2_en_scd2, cliente_4_en_scd1)` con el
último valor como booleano.
""", ["El cambio a Cali del cliente 2 tiene secuencia 8, menor que la del cambio a Lima."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Estado final", """
Haz llegar el lote 3 y ejecuta el pipeline.

Guarda `resultado_m3` como tupla de tuplas `(id_cliente, ciudad)` de la SCD 1 ordenada por cliente.
""", ["El cliente 1 se borra en el lote 3."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Foto en una secuencia", """
Con la SCD 2, obtén la ciudad de cada cliente **existente** en la secuencia 9.

Guarda `resultado_d1` como tupla de tuplas `(id_cliente, ciudad)` ordenada por cliente.
""", ["`__START_AT <= 9 AND (__END_AT IS NULL OR 9 < __END_AT)`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "CDC desde fotos", """
Con `productos_scd2`, cuenta las versiones, las vigentes y los productos que **desaparecieron y volvieron** (tienen
una versión cerrada y otra posterior).

Guarda `resultado_d2 = (versiones, vigentes, productos_que_reaparecen)`.
""", ["Un producto reaparece si una versión cierra en *v* y otra empieza **después** de *v*, sin una que empiece "
      "justo en *v*."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "¿Cuánto tiempo en cada ciudad?", """
Para el cliente 2, calcula cuántas unidades de secuencia pasó en cada ciudad. Para la versión vigente, usa como fin
la secuencia máxima de bronce.

Guarda `resultado_s1` como tupla de tuplas `(ciudad, duracion)` en orden de `__START_AT`.
""", ["`coalesce(__END_AT, secuencia_maxima) - __START_AT`."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "AUTO CDC frente a un cálculo manual", """
Calcula a mano, desde bronce, el estado actual de cada cliente (último evento por secuencia, sin los borrados) y
compáralo con la SCD 1.

Guarda `resultado_s2 = (iguales, clientes)`.
""", ["`max_by(struct(*), secuencia)` por cliente y filtra `operacion <> 'DELETE'`.",
      "Compara `(id_cliente, nombre, ciudad, secuencia)` con `exceptAll` en ambos sentidos."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el pipeline y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B10_evaluacion.pdf`).
""")
nb.code('''
borrar_pipeline()
print("🧹 Pipeline, tablas y archivos eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
