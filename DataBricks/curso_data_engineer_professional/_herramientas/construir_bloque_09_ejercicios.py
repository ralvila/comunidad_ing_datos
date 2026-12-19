"""
Construye el cuaderno de ejercicios del Bloque 9 (pipelines declarativos): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B09
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(9) / "B09_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b09.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (52, 41, 20),
    'm2': (52, 68, 20),
    'm3': (2219.0, 'Bogotá'),
    'd1': (62, 18, 52.5),
    'd2': (44, 0, 84),
    's1': (4, 8),
    's2': (84, 20, 44),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 9, """La preparación define `llegar_lote(n)`, el código del pipeline
(`CODIGO_PIPELINE`), `CONFIGURACION`, `ejecutar_pipeline(full_refresh, seleccion, configuracion)`,
`borrar_pipeline()`, el diccionario `T` con las tablas del pipeline y la dimensión `TIENDAS`. En Databricks cada
`ejecutar_pipeline()` crea o actualiza un pipeline real y tarda unos minutos; en local se emula. **Hazlos en orden.**""",
                                "b09e", PREP_B09)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primera actualización", """
Haz llegar los lotes 1 y 2 y ejecuta el pipeline **una vez**.

Guarda `resultado_m1 = (filas_bronce, filas_plata, pedidos_historico_en_bronce)`.
""", ["`llegar_lote(1)`, `llegar_lote(2)` y `ejecutar_pipeline()`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "El histórico no se repite", """
Ejecuta el pipeline otra vez **sin** datos nuevos y después con el lote 3.

Guarda `resultado_m2 = (filas_bronce_tras_la_repeticion, filas_bronce_tras_el_lote_3, pedidos_historico_en_bronce)`.
""", ["El flujo del histórico es `once=True`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "La vista materializada", """
Con la tabla de oro, calcula el total vendido y la ciudad con más pedidos.

Guarda `resultado_m3 = (total_ventas, ciudad_con_mas_pedidos)` con el total redondeado a 2 decimales.
""", ["`T[\"ventas_ciudad\"]`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Subir el mínimo", """
Sube el parámetro `curso.monto_minimo` a `"40"` (modificando `CONFIGURACION`), haz llegar el lote 4 y ejecuta una
actualización **normal**.

Guarda `resultado_d1 = (filas_plata, pedidos_de_40_o_menos_en_plata, minimo_del_lote_4)`, donde el lote de un
pedido es `floor(id_pedido / 100)`.
""", ["Los lotes anteriores no se reprocesan."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Full refresh selectivo", """
Reprocesa **solo** la tabla de plata con un full refresh selectivo (mínimo 40).

Guarda `resultado_d2 = (filas_plata, pedidos_de_40_o_menos_en_plata, filas_bronce)`.
""", ["`ejecutar_pipeline(full_refresh=True, seleccion=[f\"{PREFIJO}_pedidos_plata\"])`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Cambiar la dimensión", """
La tienda de Lima (4) se **activa** en `TIENDAS`. Ejecuta una actualización normal (sin lotes nuevos).

Guarda `resultado_s1 = (ciudades_en_oro, pedidos_de_lima_en_oro)`.
""", ["`UPDATE` sobre `TIENDAS`.",
      "La vista materializada siempre refleja su consulta: los pedidos de Lima ya estaban en plata."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Full refresh completo", """
Ejecuta un full refresh de **todo** el pipeline (mínimo 40).

Guarda `resultado_s2 = (filas_bronce, pedidos_historico_en_bronce, filas_plata)`.
""", ["Un full refresh vuelve a ejecutar también los flujos `once`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el pipeline y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B09_evaluacion.pdf`).
""")
nb.code('''
borrar_pipeline()
spark.sql(f"DROP TABLE IF EXISTS {TIENDAS}")
print("🧹 Pipeline, tablas y archivos eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
