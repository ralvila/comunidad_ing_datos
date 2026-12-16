"""
Construye el cuaderno de ejercicios del Bloque 19 (Declarative Automation Bundles): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B19
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_bundles" / "B19_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b19.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': ('[dev ana] carga_inventario', '/Workspace/Users/ana@empresa.example/.bundle/inventario/dev',
 '/Workspace/Users/ana@empresa.example/.bundle/inventario/dev/files/src/leer'),
    'm2': ('inv_dev', 'inv', '/Workspace/Shared/.bundle/inventario/prod', 'carga_inventario'),
    'm3': ('inv_env', 'inv_cli', 'inv_local'),
    'd1': ('PAUSED', 'UNPAUSED', (('dev', 'ana'),)),
    'd2': ((('entorno', 'prod'), ('equipo', 'datos')), 1, None, ('leer',)),
    's1': ('[dev ana] limpieza_inv', True, 'limpieza_inv', 'inv_stg', ('dev', 'prod', 'staging')),
    's2': (('dev', '[dev ana] carga_inventario', 'PAUSED', 'inv_dev',
  '/Workspace/Users/ana@empresa.example/.bundle/inventario/dev'),
 ('prod', 'carga_inventario', 'UNPAUSED', 'inv', '/Workspace/Shared/.bundle/inventario/prod'),
 ('staging', 'carga_inventario', 'UNPAUSED', 'inv_stg', '/Workspace/Shared/.bundle/inventario/staging'),
 "El target 'qa' no existe. Targets: ['dev', 'prod', 'staging']"),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 19 · Cuaderno de ejercicios: Declarative Automation Bundles

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Escribes los archivos de un bundle y compruebas la
configuración **resuelta** con `validar_bundle`, la imitación de `databricks bundle validate` del bloque.

1. Ejecuta las celdas de preparación: definen `CARPETA_BUNDLES`, `escribir_bundle(carpeta, archivos)`,
   `validar_bundle(carpeta, target=None, variables=None, entorno=None, usuario=None)` y `yaml`, `json`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B19_teoria_bundles`.

> ⚠️ Los ejercicios construyen **un solo** bundle, `PROYECTO = CARPETA_BUNDLES / "inventario"`: hazlos en orden.
> Valida siempre con `usuario="ana@empresa.example"` (simulamos que despliega Ana), así los resultados no dependen
> de tu usuario.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b19e"')
nb.code(PREP_B19)
nb.code('''
PROYECTO = CARPETA_BUNDLES / "inventario"
ANA = "ana@empresa.example"
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primer bundle", """
Escribe con `escribir_bundle(PROYECTO, {...})` un bundle con:

* `databricks.yml`: bundle `inventario`, `include` de `resources/*.yml` y un target `dev` con
  `mode: development` y `default: true`.
* `resources/carga.job.yml`: un job con clave `carga`, nombre `carga_inventario` y una tarea `leer` con el notebook
  `../src/leer.py`.
* `src/leer.py`: `"# Databricks notebook source\\nprint('hola')\\n"`.

Valida el target por defecto como Ana y guarda
`resultado_m1 = (nombre_del_job, root_path, ruta_del_notebook_de_leer)`.
""", ["`c = validar_bundle(PROYECTO, usuario=ANA)`; el job está en `c[\"resources\"][\"jobs\"][\"carga\"]`.",
      "La ruta del notebook: `job[\"tasks\"][0][\"notebook_task\"][\"notebook_path\"]`.",
      "Cuidado con la sangría del YAML: `tasks` es una lista (`- task_key: leer`)."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Variables y un target de producción", """
Reescribe el bundle (todos los archivos) añadiendo:

* Una variable `esquema` con `default: inv_dev` y un parámetro del job `esquema` con valor `${var.esquema}`.
* Un target `prod` con `mode: production`, `workspace.root_path` igual a
  `/Workspace/Shared/.bundle/${bundle.name}/${bundle.target}` y la variable `esquema: inv`.

Guarda `resultado_m2 = (esquema_en_dev, esquema_en_prod, root_path_en_prod, nombre_del_job_en_prod)`.
""", ["El valor resuelto de una variable está en `c[\"variables\"][\"esquema\"]`.",
      "Parámetros de job: `parameters: [{name: esquema, default: ${var.esquema}}]` (en YAML, como lista)."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Precedencia de variables", """
Sin cambiar el YAML, calcula el esquema resuelto en tres casos:

1. `prod` con la variable de entorno `BUNDLE_VAR_esquema=inv_env`.
2. `prod` con la misma variable de entorno **y** `--var esquema=inv_cli`.
3. `dev` con el archivo `.databricks/bundle/dev/variable-overrides.json` que contiene `{"esquema": "inv_local"}`.

Guarda `resultado_m3` con los tres valores en ese orden. Al terminar, **borra** el archivo de sobrescritura.
""", ["`validar_bundle(PROYECTO, \"prod\", entorno={\"BUNDLE_VAR_esquema\": \"inv_env\"}, usuario=ANA)`.",
      "`--var` se pasa como `variables={\"esquema\": \"inv_cli\"}`.",
      "Crea la carpeta con `ruta.parent.mkdir(parents=True, exist_ok=True)` y escribe con `json.dumps`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Programación y modos", """
Añade al job una programación diaria a las 5:00 (`quartz_cron_expression: "0 0 5 * * ?"`,
`timezone_id: UTC`, `pause_status: UNPAUSED`).

Guarda `resultado_d1 = (pausa_en_dev, pausa_en_prod, etiquetas_del_job_en_dev)`; las etiquetas como tupla
ordenada de pares `(clave, valor)`.
""", ["Puedes leer el YAML con `yaml.safe_load`, cambiar el diccionario y escribirlo con `yaml.safe_dump`.",
      "Etiquetas: `tuple(sorted(job.get(\"tags\", {}).items()))`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Sobrescribir un recurso en un target", """
Pon al job (en la definición base) las etiquetas `{"equipo": "datos"}`. En el target `prod` sobrescribe **solo**
para ese job `max_concurrent_runs: 1` y la etiqueta `{"entorno": "prod"}`.

Guarda `resultado_d2 = (etiquetas_prod, max_concurrent_runs_prod, max_concurrent_runs_dev, tareas_prod)`:
etiquetas como tupla ordenada de pares, `None` si el campo no existe y las tareas como tupla de `task_key`.
""", ["En el target: `resources: {jobs: {carga: {max_concurrent_runs: 1, tags: {entorno: prod}}}}`.",
      "Los diccionarios del target se **fusionan** con los de la base: no repitas las tareas.",
      "`job.get(\"max_concurrent_runs\")` devuelve `None` si no existe."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Un pipeline y un target de staging", """
Añade el archivo `resources/limpieza.pipeline.yml` con un pipeline de clave `limpieza`, nombre `limpieza_inv`,
`serverless: true`, `catalog: workspace` y `schema: ${var.esquema}`. Añade además un target `staging` (sin modo) con
`root_path` `/Workspace/Shared/.bundle/${bundle.name}/staging` y la variable `esquema: inv_stg`.

Guarda `resultado_s1 = (nombre_pipeline_dev, development_en_dev, nombre_pipeline_staging, esquema_pipeline_staging,
targets_ordenados)`.
""", ["El pipeline resuelto está en `c[\"resources\"][\"pipelines\"][\"limpieza\"]`; en dev tiene `development`.",
      "Targets: `tuple(sorted(yaml.safe_load((PROYECTO / \"databricks.yml\").read_text())[\"targets\"]))`.",
      "En staging `development` no existe: no lo pidas con `[...]`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Plan de despliegue", """
Construye un resumen de lo que desplegaría cada target: para cada target (en orden alfabético) una tupla
`(target, nombre_del_job, pausa_de_la_programacion, esquema, carpeta_de_despliegue)`, validando como Ana.

Guarda `resultado_s2` como la tupla de esas tuplas. Después **intenta** validar el target `qa` y añade al final el
texto del error (`str(e)`) que da `validar_bundle`.
""", ["Recorre los targets del `databricks.yml` con `sorted(...)`.",
      "`try: validar_bundle(PROYECTO, \"qa\", usuario=ANA) except ValueError as e: ...`.",
      "Resultado: `tuple(filas) + (mensaje,)`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el proyecto y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B19_evaluacion.pdf`).
""")
nb.code('''
shutil.rmtree(PROYECTO, ignore_errors=True)
print("🧹 Proyecto eliminado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
