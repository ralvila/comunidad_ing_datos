"""
Construye el cuaderno de ejercicios del Bloque 14 (Lakeflow Jobs): niveles medio, difícil y súper difícil, con pistas
y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B14
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(14) / "B14_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b14.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': ('SUCCESS', 'EXCLUDED', 3),
    'm2': ('EXCLUDED', 'SUCCESS', 'SUCCESS'),
    'm3': ('Bogotá', 'Cali'),
    'd1': ('SUCCESS_WITH_FAILURES', 3, 'SUCCESS', 4),
    'd2': ('SUCCESS_WITH_FAILURES', 'FAILED', 'UPSTREAM_FAILED'),
    's1': ('SUCCESS_WITH_FAILURES', 'SUCCESS', ('auditar', 'por_ciudad')),
    's2': (6, 1, ('SUCCESS',)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 14, """La preparación define `JOB` (JSON de la API 2.2), `Motor(job)` con
`.ejecutar(parametros)`, `.reparar()`, `.estados`, `.valores`, `.intentos` y `.resultado_condicion`, `MOTOR_FALLOS`
(`{"intentos": {tarea: n}, "ciudades_que_fallan": {...}}`), `NOTEBOOKS`, `orden_topologico`, `tareas_hoja` y el
diccionario `T`. Usa `copy.deepcopy(JOB)` para modificar el job. **Hazlos en orden.**""", "b14e", PREP_B14)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Una ejecución normal", """
Ejecuta el job con `fecha = '2026-06-02'`.

Guarda `resultado_m1 = (estado_final, estado_de_avisar_sin_datos, filas_en_ventas_ciudad)`.
""", ["Los estados quedan en `m.estados`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "La otra rama", """
Ejecuta el job con `fecha = '2026-06-07'` (no llegan ventas).

Guarda `resultado_m2 = (estado_de_por_ciudad, estado_de_avisar_sin_datos, estado_de_auditar)`.
""", ["`por_ciudad` depende de la rama `true`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Más ciudades", """
Ejecuta el job pasando el parámetro `ciudades` con `["Bogotá", "Cali"]`.

Guarda `resultado_m3` como tupla ordenada de las ciudades de `ventas_ciudad` (borra la tabla antes).
""", ["`ciudades` es una cadena JSON: usa `json.dumps`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Reintentos", """
Haz que `ingestar` falle 3 veces. Ejecuta el job original y después una copia con `max_retries = 3`.

Guarda `resultado_d1 = (estado_original, intentos_original, estado_con_3_reintentos, intentos_con_3_reintentos)`.
""", ["`m.intentos['ingestar']`.", "Cada `Motor` cuenta sus propios intentos."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Una hoja que no oculte el fallo", """
Copia el job y cambia `run_if` de `auditar` a `ALL_SUCCESS`. Con Medellín fallando, ejecuta el original y la copia.

Guarda `resultado_d2 = (estado_original, estado_copia, estado_de_auditar_en_la_copia)`.
""", ["Con `ALL_SUCCESS`, `auditar` queda en *Upstream failed* y es hoja."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Reparar con otro parámetro", """
Con Cali fallando, ejecuta el job. Corrige el fallo y **repara** la ejecución pasando `ciudades = ["Cali"]`.

Guarda `resultado_s1 = (estado_antes, estado_despues, tareas_reparadas)` con las tareas reparadas como tupla
ordenada.
""", ["Las reparadas son las fallidas y sus dependientes.", "Guarda los estados antes de reparar."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Una condición nueva", """
Copia el job y cambia `hay_datos` para que solo procese si hay **más de 50** filas. Ejecútalo para los días 1 a 7.

Guarda `resultado_s2 = (veces_rama_true, veces_rama_false, estados_finales_distintos)` con los estados como tupla
ordenada sin repetir.
""", ["`right` es una cadena: `'50'`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B14_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
