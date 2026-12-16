"""
Construye el cuaderno de ejercicios del Bloque 16 (Lakeflow Jobs I): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_JOBS
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_lakeflow_jobs" / "B16_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b16.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('ingesta_clientes', 'ingesta_productos', 'ingesta_ventas'),
 ('dim_clientes', 'dim_productos', 'limpiar_ventas'), ('hechos',), ('calidad', 'dashboard')),
    'm2': (20.0, 3),
    'm3': (('calidad', 'dashboard', 'hechos'), 5),
    'd1': ('ingesta_ventas', 'limpiar_ventas', 'hechos', 'calidad'),
    'd2': ((('bronce_pedidos', 'EXITOSA'), ('clientes_plata', 'EXITOSA'), ('oro_ventas', 'EXITOSA'),
  ('pedidos_plata', 'EXITOSA'), ('validar', 'EXITOSA')),
 9, 980596.39),
    's1': ('EXITOSA', 'OMITIDA'),
    's2': (36.0, 'EXITOSA', 28.0, 'OMITIDA'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

SPEC_E = '''
# Job de ejemplo para los ejercicios M1 a D1 (solo se simula: sus notebooks no existen)
def t(clave, *deps):
    return {"task_key": clave, "notebook_task": {"notebook_path": clave},
            "depends_on": [{"task_key": d} for d in deps]}


SPEC_E = {"name": "ventas_diarias", "tasks": [
    t("ingesta_ventas"), t("ingesta_clientes"), t("ingesta_productos"),
    t("limpiar_ventas", "ingesta_ventas"), t("dim_clientes", "ingesta_clientes"),
    t("dim_productos", "ingesta_productos"),
    t("hechos", "limpiar_ventas", "dim_clientes", "dim_productos"),
    t("dashboard", "hechos"), t("calidad", "hechos")]}
DURACIONES_E = {"ingesta_ventas": 5, "ingesta_clientes": 3, "ingesta_productos": 2, "limpiar_ventas": 7,
                "dim_clientes": 4, "dim_productos": 2, "hechos": 6, "dashboard": 1, "calidad": 2}
print("Tareas:", [x["task_key"] for x in SPEC_E["tasks"]])
'''

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 16 · Cuaderno de ejercicios: Lakeflow Jobs I

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación. Tienes las funciones del bloque (`orden_topologico`, `simular`,
   `ver_simulacion`, `ejecutar_local`, `crear_job`, `ejecutar_job`, `borrar_job`), el código de las tareas
   (`CODIGO_TAREAS`), los parámetros (`PARAMETROS`) y un job de ejemplo `SPEC_E` con sus `DURACIONES_E` (minutos).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B16_teoria_lakeflow_jobs`.

> ℹ️ En los ejercicios D2 a S2 ejecutas un job: en Databricks se crea y ejecuta de verdad (tarda unos minutos);
> en local se ejecuta con `ejecutar_local`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b16e"')
nb.code(PREP_JOBS)
nb.code(SPEC_E)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Niveles del grafo", """
Calcula los niveles de `SPEC_E` (tareas que pueden correr a la vez).

Guarda `resultado_m1` como una tupla de tuplas, un nivel por tupla, con las tareas ordenadas alfabéticamente.
""", ["`orden_topologico(SPEC_E)` ya devuelve listas ordenadas; conviértelas en tuplas."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Duración y paralelismo", """
Simula `SPEC_E` con `DURACIONES_E`. Calcula la duración total y el **máximo** de tareas ejecutándose a la vez en algún
momento (una tarea está en ejecución en el intervalo `[inicio, fin)`).

Guarda `resultado_m2 = (duracion_total, maximo_en_paralelo)`.
""", ["Basta comprobar cada instante de inicio: cuántas tareas cumplen `inicio <= t < fin`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Una tarea que falla", """
Simula `SPEC_E` cuando `dim_productos` falla (un intento fallido, sin reintentos).

Guarda `resultado_m3 = (tareas_omitidas_ordenadas, tareas_exitosas)` donde la primera es una tupla y la segunda un
número.
""", ["`simular(SPEC_E, DURACIONES_E, fallos={\"dim_productos\": 1})`.",
      "Las tareas que dependen (directa o indirectamente) de una fallida quedan `OMITIDA`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Camino crítico", """
Encuentra el **camino crítico** de `SPEC_E`: parte de la tarea que acaba más tarde (si empatan, la primera
alfabéticamente) y retrocede eligiendo cada vez la dependencia que acaba más tarde.

Guarda `resultado_d1` como la tupla de tareas del camino, **desde la primera hasta la última**.
""", ["Haz un diccionario `fin[tarea]` con la simulación y otro `deps[tarea]` con las dependencias.",
      "Retrocede mientras la tarea tenga dependencias: `max(deps[k], key=lambda d: fin[d])`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Crear y ejecutar el job del curso", """
Define un job `SPEC` con las tareas `bronce_pedidos`, `clientes_plata`, `pedidos_plata`, `oro_ventas` y `validar`
(notebooks con el mismo nombre de `CODIGO_TAREAS`), con las dependencias del bloque y los `PARAMETROS` como parámetros
del job. Ejecútalo (en Databricks con `crear_job` y `ejecutar_job`; en local con `ejecutar_local`).

Guarda `resultado_d2 = (estados_ordenados, filas_en_oro, ventas_totales_en_oro)` donde `estados_ordenados` es la
tupla ordenada de pares `(tarea, estado)` y las ventas están redondeadas a 2. La tabla de oro es
`tabla(PREFIJO + "_oro_ventas")`.
""", ["`\"parameters\": [{\"name\": k, \"default\": v} for k, v in PARAMETROS.items()]`.",
      "`estados = ejecutar_job(crear_job(SPEC)) if EN_DATABRICKS else ejecutar_local(SPEC, PARAMETROS)`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Tarea de aviso cuando algo falla", """
Copia `SPEC` y añade una tarea `avisar` (notebook `avisar_fallo`) que dependa de `validar` y tenga
`"run_if": "AT_LEAST_ONE_FAILED"`. Ejecuta el job con `forzar_fallo = "si"` y después otra vez con `"no"`.

Guarda `resultado_s1 = (estado_avisar_con_fallo, estado_avisar_sin_fallo)`.
""", ["En Databricks: `ejecutar_job(job_id, {\"forzar_fallo\": \"si\"})`; en local: "
      "`ejecutar_local(spec, {**PARAMETROS, \"forzar_fallo\": \"si\"})`.",
      "`run_if` decide si una tarea se ejecuta según el estado de sus dependencias (lo verás a fondo en el Bloque 17)."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Reintentos en la simulación", """
En una copia de `SPEC_E`, pon a `limpiar_ventas` `"max_retries": 2` y `"min_retry_interval_millis": 60000`
(1 minuto). Simula dos casos: falla 2 veces (y la tercera funciona) y falla 3 veces.

Guarda `resultado_s2 = (duracion_total_caso_1, estado_hechos_caso_1, duracion_total_caso_2, estado_hechos_caso_2)`.
""", ["Con 2 fallos hay 3 intentos de 7 minutos más 2 esperas de 1 minuto.",
      "La duración total es el mayor `fin`, aunque haya tareas omitidas."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el job y las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B16_evaluacion.pdf`).
""")
nb.code('''
borrar_job()
for n in ["pedidos_bronce", "clientes_plata", "pedidos_plata", "oro_ventas"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_' + n)}")
print("🧹 Job y tablas de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
