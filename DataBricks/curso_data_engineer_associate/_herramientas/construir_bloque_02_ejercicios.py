"""
Construye el cuaderno de ejercicios del Bloque 2 (cómputo): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import DATOS_EJ_B02, PREP_B02
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_computo" / "B02_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b02.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (477.0, 261.0, 189.0),
    'm2': ((32, 256), (32, 256), (32, 256), (64, 256), (64, 512)),
    'm3': (25, 1, 13, 1, 2),
    'd1': (0, 3, 4, 1, 3),
    'd2': ('serverless notebooks', 'serverless jobs standard', 'serverless jobs performance',
 'sql warehouse serverless', 'serverless pipelines', 'cluster dedicated', 'cluster dedicated',
 'sql warehouse serverless'),
    's1': ((2, 3, 8, 8, 8, 7, 6, 5, 4, 6, 5, 4), 66),
    's2': ((('agregar', 'serverless'), ('exportar', 'serverless'), ('ingestar', 'jobs compute'),
  ('limpiar', 'all-purpose'), ('refrescar_dashboard', 'sql warehouse'), ('reporte', 'all-purpose')),
 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 2 · Cuaderno de ejercicios: cómputo en Databricks

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B02_teoria_computo`.

> ℹ️ Como Free Edition no permite crear clusters clásicos, estos ejercicios trabajan con **definiciones en JSON** y
> **cálculos** de capacidad y costo: exactamente el razonamiento que pide el examen para *elegir* el cómputo. Las
> tarifas son **ficticias**.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B02)
nb.code(DATOS_EJ_B02)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Costo total de un Job", """
Un Job diario usa un cluster de **12 DBU/h** y dura **1,5 horas**, 30 días al mes. Calcula el costo mensual
**total** (DBU + máquinas) en tres escenarios:

1. cluster **all-purpose** (tarifa `"all_purpose"` + `COSTO_VM_USD_HORA` por cada hora de cluster);
2. **jobs compute** (tarifa `"jobs"` + `COSTO_VM_USD_HORA` por hora);
3. **serverless para jobs** (tarifa `"serverless_jobs"`; el precio por DBU ya incluye la infraestructura, así que
   **no** se suman máquinas).

Guarda `resultado_m1 = (all_purpose, jobs, serverless)` con cada valor redondeado a 2 decimales.
""", ["Horas al mes = 1,5 × 30.",
      "DBU = 12 × horas. Costo DBU = DBU × `TARIFA_DBU[tipo]`.",
      "Las máquinas solo se suman en el cómputo clásico: `COSTO_VM_USD_HORA × horas`."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "Capacidad total de un cluster", """
`CONFIGS` es una lista de configuraciones `(workers, cores_por_worker, GB_por_worker)`. Calcula, para cada una, los
cores totales y la memoria total de los **workers** (sin contar el driver).

Guarda `resultado_m2` como tupla de tuplas `(cores_totales, memoria_total_GB)`, en el mismo orden que `CONFIGS`.
""", ["Cores totales = workers × cores por worker.",
      "Fíjate en que configuraciones muy distintas pueden sumar lo mismo."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Oleadas de tareas", """
Spark ejecuta **una tarea por partición** y cada core ejecuta una tarea a la vez. Si hay más particiones que cores,
las tareas se ejecutan en varias **oleadas** (*waves*).

Para cada elemento `(particiones, workers, cores_por_worker)` de `ONDAS`, calcula el número de oleadas.

Guarda `resultado_m3` como tupla de enteros en el mismo orden.
""", ["Slots de tareas = workers × cores por worker.",
      "Oleadas = particiones / slots, **redondeado hacia arriba**: `math.ceil`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Revisor de clusters", """
Escribe `revisar_cluster(spec)` que devuelva la **lista** de advertencias de una definición de cluster all-purpose:

1. `autotermination_minutes` ausente o 0 → `"sin auto-terminación"`;
2. sin clave `autoscale` → `"sin autoescalado"`;
3. `spark_version` que contenga `"ml"` → `"runtime ML"`;
4. `spark_conf` con la clave `spark.executor.memory` → `"memoria fijada a mano"`;
5. `data_security_mode` igual a `"NONE"` (sin aislamiento ni Unity Catalog) → `"modo de acceso sin aislamiento"`.

Guarda `resultado_d1` como tupla con el **número** de advertencias de cada cluster de `CLUSTERS`.
""", ["Usa `spec.get(clave, valor_por_defecto)` para no fallar con claves ausentes.",
      "`not spec.get(\"autotermination_minutes\")` es `True` si falta o vale 0.",
      "`spec.get(\"spark_conf\", {})` devuelve un diccionario vacío si no hay configuración."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Recomendador de cómputo", """
Escribe `recomendar_computo(carga)` con las reglas del notebook de teoría (ejercicio 4):

* `necesita_rdd_o_r` verdadero → `"cluster dedicated"` (tiene prioridad sobre todo lo demás);
* `tipo == "bi"` → `"sql warehouse serverless"`; `tipo == "pipeline"` → `"serverless pipelines"`;
* `tipo == "job"` → `"serverless jobs standard"` si `puede_esperar`, si no `"serverless jobs performance"`;
* en otro caso → `"serverless notebooks"`.

Guarda `resultado_d2` como tupla con la recomendación para cada elemento de `CARGAS`.
""", ["Las claves pueden faltar: usa `carga.get(\"necesita_rdd_o_r\", False)`.",
      "El orden de los `if` importa: primero la regla que obliga a usar cómputo clásico."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Un analista se queja de que sus consultas en un SQL warehouse tardan mucho aunque es el único usuario. Otro equipo
   dice que sus consultas "hacen cola" a las 9:00 cuando entran 50 personas. ¿Qué ajuste propones en cada caso?
2. ¿Por qué un Job que usa la API de RDD falla en serverless? ¿Qué cómputo usarías?
3. ¿Qué ventaja tiene un *instance pool* para un Job de 3 minutos que se ejecuta cada 15 minutos en cómputo clásico?
4. Tu Job nocturno puede terminar a cualquier hora antes de las 6:00. ¿Qué modo de serverless eliges y por qué?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Simular el autoescalado", """
Simula un cluster con autoescalado entre **2** y **8** workers, donde cada worker atiende **4** tareas. Empieza con
2 workers. En cada minuto de `PENDIENTES`:

1. los workers **deseados** son `ceil(pendientes / 4)`, limitados al rango [2, 8];
2. si los deseados son **más** que los actuales, se sube **de golpe** a los deseados;
3. si son **menos**, se baja **como mucho 1 worker** por minuto (Databricks reduce con cautela);
4. se anota el número de workers de ese minuto.

Guarda `resultado_s1 = (tupla_de_workers_por_minuto, total_de_minutos_worker)`.
""", ["`deseados = min(8, max(2, math.ceil(p / 4)))`.",
      "Para bajar: `actuales = max(deseados, actuales - 1)`.",
      "El total es la suma de los workers de cada minuto."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Auditar el cómputo de un Job", """
`JOB_JSON` es la definición de un Job (como la devuelve la API de Lakeflow Jobs). Clasifica el cómputo de cada tarea:

* con `existing_cluster_id` → `"all-purpose"`;
* con `job_cluster_key` → `"jobs compute"`;
* con `sql_task` → `"sql warehouse"`;
* en cualquier otro caso (con `environment_key` o sin cómputo indicado) → `"serverless"`.

Guarda `resultado_s2 = (tupla_ordenada_de_(task_key, tipo), numero_de_tareas_en_all_purpose)`.
""", ["`json.loads(JOB_JSON)[\"tasks\"]`.",
      "Comprueba las claves con `in`: `\"existing_cluster_id\" in tarea`.",
      "Las tareas en all-purpose son una mala práctica en producción: ¡cuéntalas!"],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B02_evaluacion.pdf`).
""")

if __name__ == "__main__":
    nb.guardar(DESTINO)
