"""
Construye el cuaderno de ejercicios del Bloque 15 (monitoreo y alertas): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B15
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(15) / "B15_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b15.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (5, 30, 1010029),
    'm2': (('ingesta_6h', 4), ('ventas_diarias', 2)),
    'm3': (10100122, 'transformar', '[UNRESOLVED_COLUMN] '),
    'd1': (('ingestar', 232.1), ('publicar', 116.4), ('transformar', 349.3)),
    'd2': (4, 7),
    's1': ('2026-06-20',),
    's2': (1, 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 15, """La preparación define `api_get(ruta, **params)` (Jobs API 2.2 y Pipelines
API con datos del curso: `/api/2.2/jobs/runs/list`, `/runs/get`, `/runs/get-output`, `/api/2.0/pipelines/<id>/events`),
`JOBS`, `Alerta(nombre, sql, columna, operador, umbral, agregacion, estado_vacio, notificar_al_volver, renotificar)`
con `.evaluar(**params)`, `.historial` y `.notificaciones`, `perfilar(tabla, columna_tiempo, columnas)` y el
diccionario `T`. **Hazlos en orden.**""", "b15e", PREP_B15)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Todas las páginas", """
Recorre todas las páginas de `runs/list` del job 101 con `limit=7`.

Guarda `resultado_m1 = (paginas, ejecuciones, run_id_de_la_mas_reciente)`.
""", ["Mientras `has_more`, pide la siguiente página con `page_token`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Fallos de cada job", """
Con todas las ejecuciones (de los dos jobs), cuenta las que no terminaron en `SUCCESS` por job.

Guarda `resultado_m2` como tupla de tuplas `(nombre_del_job, no_exitosas)` ordenada por nombre.
""", ["`r['state']['result_state']`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "El error de la segunda caída", """
Toma la **segunda** ejecución fallida (en orden cronológico) del job 101, encuentra su tarea fallida y lee su error.

Guarda `resultado_m3 = (run_id_de_la_tarea, task_key, primeras_20_letras_del_error)`.
""", ["`runs/get` y luego `runs/get-output` con el `run_id` de la tarea."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Duración por tarea", """
Con `expand_tasks=True`, calcula la duración media (en segundos, redondeada a 1 decimal) de cada tarea del job 101,
considerando solo las tareas que terminaron en `SUCCESS`.

Guarda `resultado_d1` como tupla de tuplas `(task_key, media_s)` ordenada por tarea.
""", ["`execution_duration` está en milisegundos."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Una alerta de timeouts", """
Crea una alerta sobre las ejecuciones de `ingesta_6h` de cada día que cuente los `TIMEDOUT` (agregación `sum`) y se
dispare si hay al menos uno, con aviso al volver a OK. Evalúala del 1 al 30 de junio.

Guarda `resultado_d2 = (dias_disparada, notificaciones)`.
""", ["Registra las ejecuciones como vista temporal con una columna `dia`.",
      "Las notificaciones incluyen los avisos de vuelta a OK."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Ejecuciones anómalamente lentas", """
Para el job 101, marca como anómala una ejecución que dure más de la media **más 2 desviaciones estándar** de las
ejecuciones exitosas del job.

Guarda `resultado_s1` como tupla de las fechas (`'AAAA-MM-DD'`, en UTC) de las ejecuciones anómalas.
""", ["`F.mean` y `F.stddev` sobre las exitosas; luego filtra todas."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Perfil y deriva", """
Perfila `pedidos` por `fecha` para `monto` y `email`. Cuenta las ventanas en las que `frac_nulos` de `email` supera
0.1 y las filas de deriva en las que `|delta_media|` de `monto` supera 100.

Guarda `resultado_s2 = (ventanas_con_nulos, saltos_de_media)`.
""", ["`perfil_metricas` y `perfil_deriva` quedan en `T`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B15_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
