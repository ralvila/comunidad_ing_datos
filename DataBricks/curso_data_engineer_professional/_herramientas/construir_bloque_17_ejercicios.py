"""
Construye el cuaderno de ejercicios del Bloque 17 (diseño y mantenimiento de tablas): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B17
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(17) / "B17_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b17.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('canal',), 3, 100002),
    'm2': (('fecha', 'canal'), 'CLUSTER BY'),
    'm3': (True, True),
    'd1': (0, True, 600),
    'd2': (600, 300000, 'RESTORE'),
    's1': (('canal', 3, 100000, True), ('fecha', 60, 5000, False), ('id_cliente', 500, 600, False)),
    's2': (5000.0, 150000.0, 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 17, """La preparación escribe `T['eventos_pequenos']` (300 000 eventos en 200 archivos)
y deja las funciones `generar_eventos()`, `archivos(t)`, `archivos_con(t, condicion)`, `historial(t)` y `metricas(t)`.
Crea tus tablas con los nombres de `T` (`T['eventos_por_fecha']`, `T['eventos_lc']`, `T['eventos_dv']`) para que la
limpieza final las borre. Los resultados esperados no dependen del número de archivos, que cambia entre entornos.""",
                                "b17e", PREP_B17)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Tabla particionada", """
Crea `T['eventos_por_fecha']` con los datos de `T['eventos_pequenos']`, **particionada por `canal`**. Con
`DESCRIBE DETAIL` y una consulta, obtén las columnas de partición, el número de particiones y las filas de `app`.

Guarda `resultado_m1 = (columnas_particion_como_tupla, num_particiones, filas_app)`.
""", ["`CREATE TABLE ... PARTITIONED BY (canal) AS SELECT ...`.", "`DESCRIBE DETAIL` tiene `partitionColumns`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Cambiar las claves de clustering", """
Crea `T['eventos_lc']` con `CLUSTER BY (id_cliente)` a partir de `T['eventos_pequenos']` y luego cambia las claves a
`(fecha, canal)` sin reescribir.

Guarda `resultado_m2 = (claves_actuales_como_tupla, ultima_operacion_del_historial)`.
""", ["`DESCRIBE DETAIL` tiene `clusteringColumns`.", "`historial(t)[-1]`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Compactar sin cambiar los datos", """
Ejecuta `OPTIMIZE` sobre `T['eventos_pequenos']` y comprueba que hay menos archivos que antes y que la versión anterior
tiene exactamente las mismas filas que la actual.

Guarda `resultado_m3 = (hay_menos_archivos, mismas_filas)` (dos booleanos).
""", ["`spark.read.option('versionAsOf', v)`.", "`exceptAll` en los dos sentidos."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "DELETE con deletion vectors", """
Crea `T['eventos_dv']` desde `T['eventos_pequenos']` con `'delta.enableDeletionVectors' = 'true'` en el mismo
`CREATE TABLE ... TBLPROPERTIES (...) AS SELECT`. Borra los eventos del cliente 7 y, con las métricas del `DELETE`,
obtén las filas copiadas, si se añadió algún deletion vector y las filas borradas.

Guarda `resultado_d1 = (filas_copiadas, hubo_deletion_vectors, filas_borradas)`.
""", ["`metricas(t)` devuelve las `operationMetrics` del último commit.",
      "Las claves son `numCopiedRows`, `numDeletionVectorsAdded` y `numDeletedRows` (texto: conviértelas a `int`)."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Deshacer el borrado", """
Sobre `T['eventos_dv']` (después del d1), cuenta cuántas filas hay de diferencia entre la versión 0 y la 1, y luego
**restaura** la tabla a la versión 0.

Guarda `resultado_d2 = (diferencia_v0_v1, filas_tras_restaurar, ultima_operacion)`.
""", ["`RESTORE TABLE t TO VERSION AS OF 0`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Elegir la columna de partición", """
Para cada candidata (`canal`, `fecha`, `id_cliente`), calcula el número de valores distintos, las filas medias por
valor (entero) y si sería una partición razonable. Como la tabla es diminuta, usa **50 000 filas por partición** como
sustituto de "al menos 1 GB".

Guarda `resultado_s1` como tupla de tuplas `(columna, valores, filas_medias, razonable)` en el orden
`canal`, `fecha`, `id_cliente`.
""", ["`countDistinct` y `count`; razonable = filas medias ≥ 50 000."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "¿Particionar por día o por mes?", """
Calcula las filas medias por día y por mes de `T['eventos_pequenos']` (los meses con `date_format(fecha, 'yyyy-MM')`),
y cuántos meses hay.

Guarda `resultado_s2 = (filas_medias_por_dia, filas_medias_por_mes, meses)` con las medias como `float`.
""", ["Agrupa, cuenta y promedia los conteos."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B17_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
