"""
Construye el cuaderno de ejercicios del Bloque 23 (privacidad, PII y metadatos): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B23
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(23) / "B23_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b23.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('id', 'edad', 'ciudad', 'cod_postal', 'diagnostico', 'id_persona'), 8, 64),
    'm2': (8, 'TK-000001'),
    'm3': ((('CEDULA', 1), ('EMAIL', 1), ('TARJETA', 1), ('TELEFONO', 1)), 1),
    'd1': (1, 1, 4),
    'd2': (2, 4, 3),
    's1': (7, 7, True),
    's2': ('Facturar al NIT [NIT], contacto [EMAIL]', 'Mi cédula es [CEDULA] y mi teléfono [TELEFONO]',
 'Sin datos personales'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 23, """La preparación crea `T['clientes']` (8 personas) y deja `hash_con_sal(col)`,
`tokenizar(df, col)`, `detokenizar(df, col)`, `PATRONES`, `detectar(col)`, `enmascarar_texto(col, patrones)`,
`k_anonimato(df, cuasi)`, `escribir_mensajes(lote)` y `procesar_stream()`. Las tablas de trabajo están en `T`
(`clientes_seud`, `tokens`, `mensajes`, `mensajes_limpios`).""", "b23e", PREP_B23)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Tabla seudonimizada", """
Crea `T['clientes_seud']` a partir de `clientes` con `id_persona = hash_con_sal('cedula')` y **sin** nombre, email,
teléfono ni cédula.

Guarda `resultado_m1 = (columnas_como_tupla, id_persona_distintos, longitud_del_hash)`.
""", ["`withColumn` + `drop` + `saveAsTable`.", "Un SHA-256 en hexadecimal tiene 64 caracteres."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Tokenizar teléfonos", """
Tokeniza la columna `telefono` de `clientes` (seleccionando `id` y `telefono`).

Guarda `resultado_m2 = (filas_en_la_boveda, token_del_cliente_1)`.
""", ["`tokenizar(df, 'telefono')` escribe la bóveda en `T['tokens']`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "¿Qué PII hay en los mensajes?", """
Escribe los lotes 1 y 2 de mensajes y, con `detectar`, cuenta cuántos mensajes contienen cada etiqueta y cuántos no
contienen ninguna.

Guarda `resultado_m3 = (tupla_ordenada_de_(etiqueta, mensajes), mensajes_sin_pii)`.
""", ["`F.explode` del array de etiquetas."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Buscar el k", """
Calcula el k-anonimato de `clientes` con tres esquemas: `(edad, ciudad)`; `(rango20, ciudad)` con
`rango20 = floor(edad / 20) * 20`; y solo `(mitad)` con `mitad = '<40'` o `'40+'`.

Guarda `resultado_d1` como tupla con los tres k.
""", ["`F.floor`, `F.when`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Enmascarar en streaming", """
Con la tabla de mensajes vacía (bórrala si existe y vuelve a escribir solo el lote 1), ejecuta `procesar_stream()`;
escribe el lote 2 y vuelve a ejecutarlo. Cuenta los mensajes limpios tras cada ejecución y cuántos tenían PII al
final.

Guarda `resultado_d2 = (limpios_tras_lote_1, limpios_tras_lote_2, con_pii)`.
""", ["Si repites el ejercicio, borra antes `T['mensajes_limpios']`, `T['mensajes']` y la carpeta `CHECKPOINT`.",
      "`size(pii) > 0`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Derecho al olvido en dos tablas", """
La persona con cédula `80123456` pide el borrado. Asegúrate de que existe `T['clientes_seud']` (como en m1),
bórrala de `clientes` y, sin usar la cédula en `clientes_seud` (no la tiene), de la tabla seudonimizada usando su
hash. Comprueba si sigue apareciendo en la versión 0 de `clientes`.

Guarda `resultado_s1 = (filas_clientes, filas_clientes_seud, sigue_en_version_0)`.
""", ["Calcula el hash de `'80123456'` con `hash_con_sal` sobre un DataFrame de una fila."], "resultado_s1",
                   ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Un patrón para el NIT", """
Añade un patrón `NIT` para NIT colombianos con formato `900.123.456-7` con **prioridad máxima** y enmascara estos
textos (en este orden):

1. `"Facturar al NIT 900.123.456-7, contacto ana@empresa.co"`
2. `"Mi cédula es 1023456789 y mi teléfono 315 765 4321"`
3. `"Sin datos personales"`

Guarda `resultado_s2` como tupla con los tres textos enmascarados.
""", ["`{'NIT': r'...', **PATRONES}`.", "Escapa los puntos: `\\\\.`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B23_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas y checkpoint eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
