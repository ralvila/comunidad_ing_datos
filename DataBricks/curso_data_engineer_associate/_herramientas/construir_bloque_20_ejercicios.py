"""
Construye el cuaderno de ejercicios del Bloque 20 (monitoreo y diagnóstico): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B20
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_monitoreo" / "B20_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b20.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('clientes_cdc', 93, 7), ('inventario_horario', 744, 9), ('reporte_semanal', 6, 0), ('ventas_diario', 31, 4)),
    'm2': (17.5, 44.1),
    'm3': (18, 3, 'merge'),
    'd1': (('arranque', 'inventario_horario', 1), ('esquema', 'clientes_cdc', 6), ('libreria', 'inventario_horario', 8),
 ('oom', 'ventas_diario', 6), ('otro', 'clientes_cdc', 1), ('permisos', 'ventas_diario', 1)),
    'd2': ('2025-03-15 10:05', '2025-03-15 17:05', 8, '2025-03-15 18:05'),
    's1': (221200, 1, 126400),
    's2': (1337, 10, ('RUN_DURATION_SECONDS', 'GREATER_THAN', 1337)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 20 · Cuaderno de ejercicios: monitoreo y diagnóstico

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Eres la persona de guardia del equipo de datos: con el historial
de un mes de ejecuciones tienes que encontrar qué falló, por qué y desde cuándo.

1. Ejecuta las celdas de preparación: crean `JOBS`, `RUNS` (como `system.lakeflow.job_run_timeline`), `TAREAS`
   (como `system.lakeflow.job_task_run_timeline`, con `error_message`) y `VENTAS_SESGO`, y la función `plan(df)`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B20_teoria_monitoreo`.

> ℹ️ Las horas están en UTC. Duraciones: `timestampdiff(SECOND, period_start_time, period_end_time)`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b20e"')
nb.code(PREP_B20)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Tablero de fallos", """
Para cada job (por nombre), cuenta las ejecuciones y las que **no** terminaron en `SUCCEEDED`.

Guarda `resultado_m1` como una tupla de tuplas `(nombre, ejecuciones, no_exitosas)` ordenada por nombre.
""", ["Une `RUNS` con `JOBS` por `job_id`.", "`COUNT_IF(result_state <> 'SUCCEEDED')`.",
      "`tuple(tuple(r) for r in df.collect())`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "¿Se volvió más lento?", """
Para las ejecuciones **exitosas** del job `ventas_diario`, calcula la duración media en minutos (redondeada a 1
decimal) **antes** del 22 de marzo de 2025 y **desde** ese día.

Guarda `resultado_m2 = (media_antes, media_desde)` como números de Python (`float`).
""", ["`AVG(timestampdiff(SECOND, ...)) / 60` y `ROUND(..., 1)`.",
      "Separa con `period_start_time < '2025-03-22'` o con `AVG(...) FILTER (WHERE ...)`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Reintentos", """
En `TAREAS`, cuenta los intentos que son **reintentos** (`attempt_number > 1`), cuántos de ellos terminaron en
`SUCCEEDED` y qué `task_key` tiene más reintentos.

Guarda `resultado_m3 = (reintentos, reintentos_exitosos, tarea_con_mas_reintentos)`.
""", ["`COUNT(*)` y `COUNT_IF(result_state = 'SUCCEEDED')` filtrando `attempt_number > 1`.",
      "Para la tarea: agrupa por `task_key` y ordena por el conteo descendente."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Clasificar los errores", """
Clasifica cada intento de tarea **no exitoso** según su `error_message` (en este orden de reglas):

| Contiene (regex) | Categoría |
|---|---|
| `OutOfMemory\\|OUT_OF_MEMORY` | `oom` |
| `ModuleNotFoundError\\|ImportError` | `libreria` |
| `CLUSTER_ERROR` | `arranque` |
| `PERMISSION` | `permisos` |
| `UNRESOLVED_COLUMN` | `esquema` |
| cualquier otro | `otro` |

Guarda `resultado_d1` como una tupla de tuplas `(categoria, nombre_del_job, ejecuciones_afectadas)` ordenada por
categoría y nombre, donde *ejecuciones afectadas* es el número de `job_run_id` **distintos**.
""", ["`F.when(F.col(\"error_message\").rlike(\"...\"), \"oom\").when(...)...otherwise(\"otro\")`.",
      "`F.countDistinct(\"job_run_id\")`.", "Une con `JOBS` para tener el nombre."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Ventana del incidente de librerías", """
El job `inventario_horario` falló por una librería que faltaba. Encuentra la hora de inicio de la **primera** y la
**última** ejecución fallida por `ModuleNotFoundError`, cuántas fueron y la hora de inicio de la **primera ejecución
exitosa** después del incidente.

Guarda `resultado_d2 = (primera, ultima, ejecuciones, recuperacion)` con las horas como texto
`'yyyy-MM-dd HH:mm'`.
""", ["Las ejecuciones fallidas por ese error: `TAREAS` con `error_message LIKE 'ModuleNotFoundError%'`.",
      "`date_format(period_start_time, 'yyyy-MM-dd HH:mm')`.",
      "Recuperación: en `RUNS`, el mínimo `period_start_time` exitoso del job 102 posterior a la última falla."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Encontrar y corregir el sesgo", """
Reparte `VENTAS_SESGO` en **8** particiones por `id_cliente` (`repartition(8, "id_cliente")`) y mide las filas de la
partición más cargada. Identifica el cliente con más filas. Después añade una columna `sal` que valga
`id_venta % 4` **solo** para ese cliente (0 para el resto), reparte en 8 particiones por `id_cliente` y `sal` y
vuelve a medir la partición más cargada.

Guarda `resultado_s1 = (max_filas_sin_sal, cliente_caliente, max_filas_con_sal)`.
""", ["Filas por partición: `df.repartition(8, ...).groupBy(F.spark_partition_id()).count()`.",
      "Cliente caliente: `groupBy(\"id_cliente\").count().orderBy(F.desc(\"count\")).first()`.",
      "`F.when(F.col(\"id_cliente\") == caliente, F.col(\"id_venta\") % 4).otherwise(F.lit(0))`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Una regla de salud con datos", """
Define un umbral de duración para `ventas_diario`: el **percentil 95** (`percentile_approx`) de la duración en
**segundos** de sus ejecuciones exitosas **antes** del 22 de marzo, multiplicado por 1,2 y redondeado hacia arriba
(`math.ceil`). Cuenta cuántas ejecuciones del mes (con cualquier estado) superan ese umbral.

Guarda `resultado_s2 = (umbral, ejecuciones_sobre_umbral, regla)` donde `regla` es la tupla
`("RUN_DURATION_SECONDS", "GREATER_THAN", umbral)`.
""", ["`percentile_approx(timestampdiff(SECOND, period_start_time, period_end_time), 0.95)`.",
      "`import math; math.ceil(p95 * 1.2)`.",
      "La regla de salud de un job se escribe `health: {rules: [{metric: RUN_DURATION_SECONDS, op: GREATER_THAN, "
      "value: ...}]}`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas del cuaderno y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B20_evaluacion.pdf`).
""")
nb.code('''
for t in (JOBS, RUNS, TAREAS, VENTAS_SESGO):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
