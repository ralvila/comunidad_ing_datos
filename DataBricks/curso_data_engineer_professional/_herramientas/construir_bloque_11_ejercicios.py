"""
Construye el cuaderno de ejercicios del Bloque 11 (expectations, cuarentena y event log): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B11
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(11) / "B11_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b11.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (20, 16, 4),
    'm2': (('email_con_arroba', 4), ('id_informado', 0), ('moneda_valida', 2), ('monto_positivo', 2)),
    'm3': (('COP', 4, 364.0), ('PEN', 6, 636.0), ('USD', 6, 636.0)),
    'd1': (True, 16),
    'd2': (31, 9, 1),
    's1': (1, 2, 9),
    's2': ('email_con_arroba', 20.0),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 11, """La preparación define `llegar_lote(n, con_id_nulo=False)`, `REGLAS`,
`REGLA_AVISO`, `REGLA_ID`, `CONFIGURACION`, `CODIGO_PIPELINE`, `ejecutar_pipeline()`, `event_log()`, `calidad()`,
`borrar_pipeline()` y el diccionario `T` (`pedidos_bronce`, `pedidos_plata`, `pedidos_cuarentena`, `ventas_moneda`).
En Databricks cada ejecución crea o actualiza un pipeline real; en local se emula. **Hazlos en orden.**""",
                                "b11e", PREP_B11)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primera actualización", """
Haz llegar el lote 1 y ejecuta el pipeline.

Guarda `resultado_m1 = (filas_bronce, filas_plata, filas_cuarentena)`.
""", ["Los correos sin `@` no se descartan."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Métricas por regla", """
Con `calidad()`, obtén las filas que **fallaron** cada regla.

Guarda `resultado_m2` como tupla de tuplas `(regla, failed)` ordenada por regla.
""", ["`calidad()` ya suma `passed` y `failed` por regla."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Ventas por moneda", """
Lee `ventas_moneda`.

Guarda `resultado_m3` como tupla de tuplas `(moneda, pedidos, ventas)` ordenada por moneda.
""", ["`EUR` no debería aparecer."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Una regla que detiene todo", """
Haz llegar el lote 2 **con un id nulo** (`con_id_nulo=True`) y ejecuta el pipeline capturando el error.

Guarda `resultado_d1 = (fallo, filas_plata)` con `fallo` como booleano.
""", ["`try: ... except RuntimeError: ...`", "La tabla con `expect_or_fail` no confirma nada de esa actualización."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Cambiar la acción sin tocar el código", """
Cambia `CONFIGURACION["curso.modo_id"]` a `"drop"` y vuelve a ejecutar el pipeline.

Guarda `resultado_d2 = (filas_plata, filas_cuarentena, pedidos_sin_id_en_cuarentena)`.
""", ["El lote 2 se procesa entero porque la actualización anterior no avanzó el checkpoint."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Historia de las actualizaciones", """
Con `event_log()`, cuenta las actualizaciones **fallidas** (`update_progress` con estado `FAILED`), los
`flow_progress` **completados** de `pedidos_plata` y la suma de `dropped_records` de esos `flow_progress`.

Guarda `resultado_s1 = (fallidas, completadas, descartadas)`.
""", ["`details` es un JSON: `get_json_object(details, '$.update_progress.state')`.",
      "Filtra `dataset` por el nombre de la tabla de plata: `f'{PREFIJO}_pedidos_plata'`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "La regla que más falla", """
Calcula la tasa de fallo de cada regla (`failed / (passed + failed) * 100`, redondeada a 1 decimal) y quédate con
la más alta; en empate, la de nombre menor.

Guarda `resultado_s2 = (regla, tasa)`.
""", ["Ordena por tasa descendente y nombre ascendente."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el pipeline y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B11_evaluacion.pdf`).
""")
nb.code('''
borrar_pipeline()
spark.sql(f"DROP TABLE IF EXISTS {EVENTOS_LOCAL}")
print("🧹 Pipeline, tablas y archivos eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
