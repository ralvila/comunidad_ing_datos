"""
Construye el cuaderno de ejercicios del Bloque 16 (tablas del sistema): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B16
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(16) / "B16_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b16.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (1241.08, 250),
    'm2': (('ventas_diarias', 'ingesta_crm_v2', 'modelo_churn', 'reporte_finanzas'), 1),
    'm3': 21.1,
    'd1': (30, 160),
    'd2': (('modelo_churn', 4.8), ('reporte_finanzas', 0.743), ('ingesta_crm_v2', 0.688), ('ventas_diarias', 0.686)),
    's1': (('becario@empresa.com', 8, 2, True),),
    's2': (3, 4),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 16, """La preparación crea copias de las tablas del sistema con datos del curso y
el diccionario `SIS` (`SIS['billing.usage']`, `SIS['billing.list_prices']`, `SIS['lakeflow.jobs']`,
`SIS['lakeflow.job_run_timeline']`, `SIS['access.audit']`, `SIS['access.table_lineage']`, `SIS['query.history']`).
Los resultados esperados son los de esas copias: deja `USAR_SISTEMA_REAL = False`.""", "b16e", PREP_B16)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Costo total", """
Calcula el costo total del mes en USD (redondeado a 2 decimales) con el join completo, y el número de filas que
saldrían si unieras solo por `sku_name`.

Guarda `resultado_m1 = (costo_total, filas_con_join_solo_por_sku)`.
""", ["Vigencia: `usage_end_time >= price_start_time AND (price_end_time IS NULL OR usage_end_time < price_end_time)`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Nombre actual de cada job", """
Obtén el nombre más reciente de cada job y cuántos están borrados.

Guarda `resultado_m2 = (nombres_ordenados_por_job_id, jobs_borrados)` con los nombres como tupla.
""", ["`row_number()` por `job_id` ordenado por `change_time` descendente."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Gasto sin etiqueta", """
Calcula el porcentaje del costo total que no tiene la etiqueta `equipo` (redondeado a 1 decimal).

Guarda `resultado_m3` con ese porcentaje.
""", ["`custom_tags['equipo'] IS NULL`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Ejecuciones largas", """
Con `job_run_timeline`, cuenta las ejecuciones que ocupan más de una fila y la duración máxima (en minutos) de una
ejecución.

Guarda `resultado_d1 = (ejecuciones_con_varias_filas, duracion_maxima_min)`.
""", ["Agrupa por `run_id`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Costo por ejecución de cada job", """
Calcula el costo medio por ejecución de cada job (redondeado a 3 decimales), con su nombre actual.

Guarda `resultado_d2` como tupla de tuplas `(nombre, costo_medio)` ordenada por costo descendente.
""", ["Agrupa el costo por `usage_metadata.job_run_id` y luego por job."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Investigación de seguridad", """
Para cada usuario con accesos denegados (403), calcula los intentos, los días distintos en que lo intentó y si
**después** de su primer intento alguien concedió permisos sobre esa misma tabla.

Guarda `resultado_s1` como tupla de tuplas `(usuario, intentos, dias, hubo_grant_despues)`.
""", ["Compara `request_params['full_name_arg']` con `request_params['securable_full_name']`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Impacto aguas abajo", """
Cuenta cuántas tablas se ven afectadas (directa o indirectamente) si cambia cada una de las tablas de origen
`main.bronce.pedidos` y `main.bronce.crm`.

Guarda `resultado_s2 = (afectadas_por_pedidos, afectadas_por_crm)`.
""", ["Recorre el grafo en bucle hasta que no aparezcan tablas nuevas."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B16_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
