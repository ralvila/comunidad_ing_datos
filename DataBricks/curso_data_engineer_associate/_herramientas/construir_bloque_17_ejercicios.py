"""
Construye el cuaderno de ejercicios del Bloque 17 (Lakeflow Jobs II): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_JOBS, SPEC_B17
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_jobs_control_flujo" / "B17_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b17.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': ('ALL_DONE', 'AT_LEAST_ONE_SUCCESS', 'NONE_FAILED'),
    'm2': ('EXITOSA', 'OMITIDA', 5),
    'm3': ('avisar_fallo', 'inestable', 'oro_por_canal', 'oro_ventas', 'pedidos_plata', 'validar'),
    'd1': ('EXITOSA', False, True),
    'd2': ('EXITOSA', 'EXITOSA'),
    's1': ('FALLIDA', 'OMITIDA', 'OMITIDA', 'EXITOSA', 'EXITOSA', 'OMITIDA'),
    's2': ('FALLIDA', 'OMITIDA', 'EXITOSA'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

AYUDA = '''
# Ayudas para los ejercicios
from pathlib import Path
MARCA = Path(PARAMETROS["ruta_salidas"], PREFIJO + "_marca_reintento")


def correr(spec, parametros=None):
    """Ejecuta un job (en Databricks lo crea y lo ejecuta; en local con ejecutar_local) y devuelve los estados."""
    parametros = parametros or {}
    if EN_DATABRICKS:
        return ejecutar_job(crear_job(spec), parametros)
    return ejecutar_local(spec, {**PARAMETROS, **parametros})


def reparar(parametros=None):
    """Repara la última ejecución de correr()."""
    parametros = parametros or {}
    if EN_DATABRICKS:
        return reparar_job(parametros)
    return ejecutar_local(ULTIMO_SPEC, {**PARAMETROS, **parametros}, previos=ejecutar_local.ultima)


def copia(spec):
    return json.loads(json.dumps(spec))


def tarea(spec, clave):
    return next(t for t in spec["tasks"] if t["task_key"] == clave)


MARCA.unlink(missing_ok=True)
'''

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 17 · Cuaderno de ejercicios: Lakeflow Jobs II

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación. Tienes las funciones de los Bloques 16 y 17, el job del bloque en `SPEC`
   (con if/else, For each, reintentos y `run_if`) y estas ayudas: `correr(spec, parametros)`,
   `reparar(parametros)` (repara la última ejecución; en local necesita `ULTIMO_SPEC = spec` antes de `correr`),
   `copia(spec)`, `tarea(spec, clave)` y `MARCA` (si existe, la tarea `inestable` ya no falla).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B17_teoria_jobs_control_flujo`.

> ℹ️ En Databricks cada `correr` crea y ejecuta un job real (unos minutos). En local se ejecuta con `ejecutar_local`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b17e"')
nb.code(PREP_JOBS)
nb.code(SPEC_B17)
nb.code(AYUDA)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "¿Qué run_if une dos ramas?", """
Una tarea depende de dos tareas: una terminó con éxito y la otra quedó **excluida** (rama no tomada de un if/else).
Usa `_cumple(regla, estados)` para averiguar con qué reglas se ejecutaría.

Guarda `resultado_m1` como la tupla ordenada de reglas que la ejecutan, de entre `ALL_SUCCESS`,
`AT_LEAST_ONE_SUCCESS`, `NONE_FAILED`, `ALL_DONE`, `AT_LEAST_ONE_FAILED` y `ALL_FAILED`.
""", ["Estados: `[\"EXITOSA\", \"OMITIDA\"]`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Parámetro desde", """
Ejecuta `SPEC` con `desde = "2025-01-10"`.

Guarda `resultado_m2 = (estado_pedidos_plata, estado_sin_datos, dias_en_oro_canal_web)`. La tabla es
`tabla(PREFIJO + "_oro_canal_web")`.
""", ["`correr(SPEC, {\"desde\": \"2025-01-10\"})`.",
      "La tarea `oro_canal` solo incluye fechas mayores o iguales que `desde`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "La otra rama", """
Ejecuta `SPEC` con `desde = "2025-03-01"` (no hay pedidos).

Guarda `resultado_m3` como la tupla ordenada de tareas **omitidas**.
""", ["Filtra el diccionario de estados por `== \"OMITIDA\"`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "For each con lista fija", """
Borra la tabla `tabla(PREFIJO + "_oro_canal_web")`. En una copia de `SPEC`, haz que `oro_por_canal` recorra la lista
fija `["app", "tienda"]` con `concurrency = 1` y ejecútala.

Guarda `resultado_d1 = (estado_oro_por_canal, existe_tabla_web, existe_tabla_tienda)`.
""", ["`tarea(s, \"oro_por_canal\")[\"for_each_task\"][\"inputs\"] = json.dumps([\"app\", \"tienda\"])`.",
      "`spark.catalog.tableExists(nombre)`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Registrar tras cualquier rama", """
En una copia de `SPEC`, añade una tarea `registrar` (notebook `avisar_sin_datos`) que dependa de `pedidos_plata` y
de `sin_datos` y se ejecute tome la rama que tome el if/else. Ejecútala con los parámetros por defecto y con
`desde = "2025-03-01"`.

Guarda `resultado_d2 = (estado_registrar_con_datos, estado_registrar_sin_datos)`.
""", ["Con `ALL_SUCCESS` nunca se ejecutaría: una de las dos ramas siempre queda excluida.",
      "`\"run_if\": \"NONE_FAILED\"`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Sin reintentos y reparación", """
Borra `MARCA`. En una copia de `SPEC`, quita los reintentos de `inestable` (`max_retries = 0`), guarda la copia en
`ULTIMO_SPEC` y ejecútala. Después **repara** la ejecución (como la marca ya existe, `inestable` funcionará).

Guarda `resultado_s1 = (inestable_1, validar_1, avisar_fallo_1, inestable_2, validar_2, avisar_fallo_2)` con los
estados antes (1) y después (2) de la reparación.
""", ["`MARCA.unlink(missing_ok=True)` antes de ejecutar.",
      "Fíjate en `avisar_fallo`: solo depende de `validar`, que quedó **omitida**, no fallida."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Un aviso que sí avisa", """
El aviso de S1 no se ejecutó. Corrígelo: en una copia de `SPEC` sin reintentos en `inestable`, haz que
`avisar_fallo` dependa de `inestable` **y** de `validar` con `AT_LEAST_ONE_FAILED`. Borra `MARCA` y ejecútala.

Guarda `resultado_s2 = (estado_inestable, estado_validar, estado_avisar_fallo)`.
""", ["`tarea(s, \"avisar_fallo\")[\"depends_on\"] = [{\"task_key\": \"inestable\"}, {\"task_key\": \"validar\"}]`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el job, las tablas y la marca, y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B17_evaluacion.pdf`).
""")
nb.code('''
borrar_job()
for n in ["pedidos_bronce", "clientes_plata", "pedidos_plata", "oro_ventas", "oro_canal_app", "oro_canal_tienda",
          "oro_canal_web"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(PREFIJO + '_' + n)}")
MARCA.unlink(missing_ok=True)
print("🧹 Job, tablas y marca de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
