"""
Construye el cuaderno de ejercicios del Bloque 4 (CDC y SCD): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B04
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(4) / "B04_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b04.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (19, 11, 32),
    'm2': (11, (4, 11)),
    'm3': (9, 'Medellín'),
    'd1': ((1, 'Medellín'), (2, 'Lima'), (3, 'Bogotá'), (5, 'Bogotá'), (6, 'Medellín'), (7, 'Cali'), (8, 'Lima'),
 (9, 'Quito'), (10, 'Bogotá')),
    'd2': (15, 9, 3),
    's1': ((1, 'Medellín'), (2, 'Lima'), (3, 'Cali'), (5, 'Bogotá'), (6, 'Medellín'), (7, 'Cali'), (8, 'Lima'),
 (9, 'Quito'), (10, 'Bogotá'), (11, 'Medellín')),
    's2': (16, 9, ('Lima', 'Quito', 'Cali', 'Bogotá')),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 4, """La preparación define `llegar_lote(0|1|2)` (feed CDC de clientes),
`stream_cdc()` (streaming, un lote por micro-lote), `feed()` (batch), `ESQ_CDC`, `LOTES_CDC` (los cambios de cada
lote como diccionarios), `RUTA_CHK` y `reiniciar_bloque()`. Importa también `Window`.""", "b04e", PREP_B04)
nb.code('''
INGENUA = tabla("b04e_scd1_ingenua")
SCD1 = tabla("b04e_scd1")
SCD2 = tabla("b04e_scd2")
SCD2_COMPLETA = tabla("b04e_scd2_completa")
for t in (INGENUA, SCD1, SCD2, SCD2_COMPLETA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
for i in range(3):
    llegar_lote(i)
DDL_SCD1 = "id_cliente INT, nombre STRING, email STRING, ciudad STRING, secuencia BIGINT, ts_cambio TIMESTAMP"
DDL_SCD2 = ("id_cliente INT, nombre STRING, ciudad STRING, secuencia BIGINT, vigente_desde TIMESTAMP, "
            "vigente_hasta TIMESTAMP, es_actual BOOLEAN")
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Explorar el feed", """
Con `feed()`, calcula el número de cambios, el de claves distintas y la secuencia máxima del cliente 3.

Guarda `resultado_m1 = (cambios, claves, secuencia_max_cliente_3)`.
""", ["`F.max(\"secuencia\")` filtrando `id_cliente = 3`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Último cambio por clave", """
Con `max_by`, quédate con el último cambio (mayor `secuencia`) de cada cliente en todo el feed.

Guarda `resultado_m2 = (claves, borrados)` donde `borrados` es la tupla ordenada de los `id_cliente` cuyo último
cambio es un `DELETE`.
""", ["`feed().groupBy(\"id_cliente\").agg(F.max_by(F.struct(\"*\"), \"secuencia\").alias(\"u\")).select(\"u.*\")`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "El MERGE ingenuo", """
Crea `INGENUA` con `DDL_SCD1`. Aplica **en batch**, lote por lote (archivos `lote_000`, `lote_001`, `lote_002` en
orden), un `MERGE` que borre si la operación es `DELETE`, actualice si coincide y, si no coincide, inserte salvo
borrados. Deduplica cada lote por clave (mayor secuencia), pero **no** compares secuencias con el destino.

Guarda `resultado_m3 = (filas, ciudad_del_cliente_2)`.
""", ["Lee cada archivo con `spark.read.schema(ESQ_CDC).json(f\"{RUTA_CDC}/lote_00{i}.json\")`.",
      "Este `MERGE` tiene un error a propósito: el cliente 2 recibe un cambio atrasado en el lote 2."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "SCD tipo 1 correcta en streaming", """
Crea `SCD1` con `DDL_SCD1` y aplica el feed con un stream (`stream_cdc()`, checkpoint `f"{RUTA_CHK}/scd1"`) y
`foreachBatch`: un cambio por clave y un `MERGE` que solo aplique cambios con `s.secuencia > t.secuencia`.

Guarda `resultado_d1` como tupla de tuplas `(id_cliente, ciudad)` ordenada por `id_cliente`.
""", ["`WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE`.",
      "Recuerda usar `df.sparkSession` dentro de la función."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "SCD tipo 2", """
Crea `SCD2` con `DDL_SCD2` y aplica el feed en streaming (checkpoint `f"{RUTA_CHK}/scd2"`) con el truco de la clave
de merge nula, **un cambio por cliente y lote**, ignorando cambios con secuencia menor o igual a la vigente.

Guarda `resultado_d2 = (versiones, vigentes, versiones_del_cliente_3)`.
""", ["Origen = cambios con `clave_merge = id_cliente` ∪ cambios (no `DELETE`) con `clave_merge = NULL`.",
      "`ON t.id_cliente = o.clave_merge AND t.es_actual`.",
      "Inserta solo cuando `o.clave_merge IS NULL`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Foto a una fecha", """
Con `SCD2`, obtén la ciudad de cada cliente existente a las **09:30** del 1 de mayo de 2026.

Guarda `resultado_s1` como tupla de tuplas `(id_cliente, ciudad)` ordenada por `id_cliente`.
""", ["`vigente_desde <= t AND (vigente_hasta IS NULL OR t < vigente_hasta)`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "SCD tipo 2 con toda la historia", """
Mejora la SCD2: dentro de cada micro-lote, aplica **todos** los cambios de cada cliente en orden de secuencia (no solo
el último), para que el cliente 3 tenga también su versión de **Quito**. Crea `SCD2_COMPLETA` con `DDL_SCD2` y usa
el checkpoint `f"{RUTA_CHK}/scd2_completa"`.

Guarda `resultado_s2 = (versiones, vigentes, ciudades_del_cliente_3)` con `ciudades_del_cliente_3` como tupla en
orden de `vigente_desde`.
""", ["Numera los cambios de cada cliente dentro del lote con `row_number()` **ascendente** por secuencia.",
      "Aplica el `MERGE` de la SCD2 una vez por cada número (1, 2, ...), filtrando solo los cambios con ese número.",
      "Antes de cada `MERGE`, vuelve a leer la versión vigente para descartar cambios atrasados."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B04_evaluacion.pdf`).
""")
nb.code('''
for t in (INGENUA, SCD1, SCD2, SCD2_COMPLETA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Tablas, archivos y checkpoints eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
