"""
Construye el cuaderno de ejercicios del Bloque 21 (despliegue con bundles): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B21
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(21) / "B21_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b21.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': ('[dev luis_perez] ventas-diarias', 'ventas-diarias', 'PAUSED'),
    'm2': ("jobs.ventas_diarias: task_key repetido 'ingestar'", 'más de un target con default: true',
 'variable no declarada: esquema_plata'),
    'm3': ('dev_ventas', 'prod_ventas', 'env_ventas', 'cli_ventas'),
    'd1': (('create', 'jobs.limpieza'), ('update', 'jobs.ventas_diarias'), ('delete', 'pipelines.ventas_plata')),
    'd2': (True, 'ventas-diarias'),
    's1': ('update', 555, 'ventas-diarias'),
    's2': ((('prod_ventas', 'SUCCESS'), ('prod_ventas_ajustes', 'SUCCESS'), ('prod_ventas', 'SUCCESS')),
 'RESOURCE_DOES_NOT_EXIST'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 21, """La preparación trae `BUNDLE_YML` y el emulador: `cargar()`,
`validar(b, target)`, `resolver(b, target, usuario, rama, variables, force)`, `plan(b, target)`,
`desplegar(b, target)`, `vincular(target, clave, id, config)`, `destruir(target)`, `api(metodo, ruta, cuerpo, target)`
y `ESTADO`. Empieza cada ejercicio con `cargar()` para partir del bundle original.""", "b21e", PREP_B21)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Lo que cambia entre targets", """
Resuelve `dev` (usuario `luis.perez@empresa.com`) y `prod`, y obtén el nombre del job en cada uno y el
`pause_status` de su programación en `dev`.

Guarda `resultado_m1 = (nombre_job_dev, nombre_job_prod, pausa_dev)`.
""", ["`resolver(b, 'dev', usuario=...)['resources']['jobs']['ventas_diarias']`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Encontrar los errores", """
Al bundle original hazle estos cambios y valídalo: añade una tarea más con `task_key: ingestar` (repetida), haz que
el pipeline use `${var.esquema_plata}` como `schema` y marca también `prod` con `default: true`.

Guarda `resultado_m2` como la tupla **ordenada** de los errores.
""", ["`validar(b)` devuelve una lista de textos."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Prioridad de las variables", """
Obtén el catálogo del pipeline en estos casos: `dev` sin nada; `prod` sin nada; `prod` con la variable de entorno
`BUNDLE_VAR_catalogo=env_ventas`; y `prod` con esa variable de entorno **y** `--var catalogo=cli_ventas`. Borra la
variable de entorno al terminar.

Guarda `resultado_m3` como tupla con los cuatro catálogos.
""", ["`os.environ['BUNDLE_VAR_catalogo'] = ...` y `resolver(..., variables={...})`."], "resultado_m3",
                   ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "El plan de un cambio", """
Despliega `dev`. Después, sobre una copia del bundle, añade un job `limpieza` (nombre `limpieza-semanal`, una tarea
`borrar` con `notebook_task`), quita el pipeline y cambia la zona horaria del job a `UTC`. Calcula el plan.

Guarda `resultado_d1` como la tupla del plan **sin** las acciones `skip`.
""", ["`plan(b2, 'dev')` devuelve tuplas `(accion, 'tipo.clave')`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "La rama protege producción", """
Intenta resolver `prod` desde la rama `develop`: debe fallar. Luego hazlo con `force=True` y obtén el nombre del job.

Guarda `resultado_d2 = (fallo_sin_force, nombre_job_con_force)`.
""", ["Captura `ValueError`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Adoptar un job creado a mano", """
En `prod` existe un job creado a mano con id `555` (su configuración es la del bundle pero con el nombre
`ventas manual`). Vincúlalo a `jobs.ventas_diarias`, calcula el plan y despliega.

Guarda `resultado_s1 = (accion_del_plan_para_el_job, id_tras_desplegar, nombre_tras_desplegar)`.
""", ["`vincular('prod', 'jobs.ventas_diarias', 555, config)`."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Orquestar desde fuera con la REST API", """
Despliega `prod`. Busca el id del job por su nombre con `jobs/list`, lánzalo tres veces con `job_parameters`
`catalogo` = `prod_ventas`, `prod_ventas_ajustes` y `prod_ventas` y recoge, con `runs/get`, el catálogo y el
`result_state` de cada ejecución. Finalmente lanza el job `999` y guarda su `error_code`.

Guarda `resultado_s2 = (tupla_de_(catalogo, result_state), error_code)`.
""", ["`api('POST', '/api/2.2/jobs/run-now', {...}, target='prod')`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B21_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Estado emulado borrado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
