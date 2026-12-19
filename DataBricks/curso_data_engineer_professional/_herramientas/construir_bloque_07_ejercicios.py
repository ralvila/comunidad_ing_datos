"""
Construye el cuaderno de ejercicios del Bloque 7 (VARIANT y funciones de IA): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B07
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(7) / "B07_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b07.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (30, 1),
    'm2': (7, 1),
    'm3': (20, 1),
    'd1': (('CO', 292.5), ('MX', 300.0)),
    'd2': (30, 7, 7),
    's1': (('compra', ('id', 'items', 'tipo', 'ts', 'usuario')),
 ('reseña', ('estrellas', 'id', 'texto', 'tipo', 'ts', 'usuario')),
 ('visita', ('id', 'tipo', 'ts', 'usuario'))),
    's2': (10, 6, 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 7, """La preparación guarda en `CRUDOS` 31 eventos JSON como texto (columna
`json`; el último está roto) y define `RESENAS_TXT` y `limpiar_bloque()`. En Databricks puedes usar la sintaxis `:`;
las soluciones de referencia usan `variant_get`, que funciona en todas partes.""", "b07e", PREP_B07)
nb.code('''
EVENTOS = tabla("b07e_eventos")
PLATA = tabla("b07e_eventos_plata")
for t in (EVENTOS, PLATA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Bronce en VARIANT", """
Crea `EVENTOS (id_fila INT, datos VARIANT)` a partir de `CRUDOS` sin que el JSON roto haga fallar la carga.

Guarda `resultado_m1 = (eventos_validos, json_rotos)`.
""", ["`try_parse_json(json)`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Campos que faltan y campos nuevos", """
Con `EVENTOS`, cuenta los eventos válidos **sin** `dispositivo` y los que traen `cupon`.

Guarda `resultado_m2 = (sin_dispositivo, con_cupon)`.
""", ["Un campo inexistente devuelve `NULL`: `variant_get(datos, '$.dispositivo', 'variant') IS NULL`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Tipos que cambian", """
Desanida los `items` de las compras y cuenta las líneas y cuántas tienen el `precio` guardado como **texto**.

Guarda `resultado_m3 = (lineas, lineas_con_precio_texto)`.
""", ["`LATERAL variant_explode(variant_get(datos, '$.items', 'variant'))`.",
      "`schema_of_variant(variant_get(i.value, '$.precio', 'variant'))` devuelve `'STRING'` para los textos."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Ventas por país", """
Calcula el importe vendido (`Σ precio × cantidad` de los `items`) por país del usuario.

Guarda `resultado_d1` como tupla de tuplas `(pais, importe)` ordenada por país, con importe redondeado a 2 decimales.
""", ["Usa `try_variant_get(..., 'double')` para el precio.", "El país está en el evento, no en el ítem."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Plata tipada", """
Crea `PLATA` con `id_evento INT`, `tipo STRING`, `ts TIMESTAMP`, `pais STRING`, `so STRING`, `estrellas INT`,
`texto STRING` y `extras VARIANT` (el objeto completo), solo con eventos válidos.

Guarda `resultado_d2 = (filas, eventos_sin_so, resenas_de_1_o_2_estrellas)`.
""", ["`try_variant_get(datos, '$.ts', 'timestamp')`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Contrato de cada tipo de evento", """
Para cada `tipo`, obtén las claves de primer nivel presentes en **todos** los eventos de ese tipo (el "contrato" que
se puede extraer con seguridad a columnas).

Guarda `resultado_s1` como tupla de tuplas `(tipo, claves)` ordenada por tipo, con `claves` como tupla ordenada.
""", ["`LATERAL variant_explode(datos)` da una fila por clave.",
      "Una clave está en todos los eventos del tipo si su número de eventos = total de eventos del tipo."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Ahorrar llamadas al modelo", """
Antes de pasar las reseñas por `ai_mask`, quieres saber cuántas llamadas puedes ahorrar: cuenta las reseñas, cuántos
textos **distintos** hay (si se guarda el resultado por texto, solo se llama una vez por texto) y cuántos de esos
textos distintos contienen un correo o un teléfono según la regex `[\\w.]+@[\\w.]+|\\d{3} \\d{3} \\d{4}`.

Guarda `resultado_s2 = (resenas, textos_distintos, textos_con_pii)`.
""", ["`rlike` con la regex.", "Es la idea de filtrar y deduplicar **antes** de llamar a la IA."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B07_evaluacion.pdf`).
""")
nb.code('''
limpiar_bloque()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
