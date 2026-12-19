"""
Construye el cuaderno de ejercicios del Bloque 19 (pruebas de pipelines de datos): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B19
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(19) / "B19_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b19.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (3, ('ana@correo.com', 'luis@correo.com', 'sol@correo.com')),
    'm2': (True, False, True, False),
    'm3': (True, False, False),
    'd1': (1, 0),
    'd2': (0, 2),
    's1': ((), ('esquema', 'contenido')),
    's2': (0, 0, True),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 19, """La preparación crea el mini proyecto (`transformaciones.py` y
`conftest.py`) y deja `TRANSFORMACIONES` (el código del módulo), `escribir(nombre, código)`, `ejecutar_pytest(*args, archivo=None)`
(devuelve 0 si todo pasa, 1 si falla alguna prueba y 2 si un archivo de pruebas no se puede importar), `importar_transformaciones()`, `pedidos_crudos()`, `TABLA_SALIDA`, `assertDataFrameEqual`,
`assertSchemaEqual` y `PySparkAssertionError`. Si cambias `transformaciones.py`, vuelve a dejarlo como estaba con
`escribir("transformaciones.py", TRANSFORMACIONES)`.""", "b19e", PREP_B19)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "La salida de limpiar_pedidos", """
Aplica `limpiar_pedidos` a `pedidos_crudos()` y compara el resultado con `assertDataFrameEqual` contra el esperado que
construyas tú (pedidos 1, 2 y 4 ya limpios).

Guarda `resultado_m1 = (filas, emails_ordenados_como_tupla)`.
""", ["`t = importar_transformaciones()`.", "Los emails quedan en minúsculas y sin espacios."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "¿Iguales o no?", """
Escribe `es_igual(a, b, **opciones)` que devuelva `True` si `assertDataFrameEqual` pasa y `False` si lanza
`PySparkAssertionError`. Con `base = [(1, 10.0), (2, 20.0)]` (esquema `id INT, v DOUBLE`) compara contra:

1. `[(2, 20.0), (1, 10.0)]` sin opciones.
2. `[(2, 20.0), (1, 10.0)]` con `checkRowOrder=True`.
3. `[(1, 10.000001), (2, 20.0)]` sin opciones.
4. `[(1, 10.1), (2, 20.0)]` sin opciones.

Guarda `resultado_m2` como tupla de los cuatro booleanos.
""", ["Usa `orderBy('id')` en la base para el caso 2 (el orden de `createDataFrame` se conserva)."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Contrato de esquema", """
Con `contrato = ciudad STRING, total DOUBLE, pedidos BIGINT`, comprueba con `assertSchemaEqual` (sin opciones) tres
esquemas: el de `total_por_ciudad(limpiar_pedidos(pedidos_crudos()))`, el mismo con `pedidos` como `INT` y el mismo con
las columnas en otro orden (`pedidos, ciudad, total`).

Guarda `resultado_m3` como tupla de tres booleanos (cumple / no cumple).
""", ["`spark.createDataFrame([], 'ciudad STRING, ...').schema` construye un `StructType`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Una prueba parametrizada que falla", """
Escribe `test_impuesto_param.py` con una prueba parametrizada de `con_impuesto` sobre `monto = 100.0` con los casos
`(0.0, 100.0)`, `(0.19, 119.0)` y `(0.5, 151.0)` (este último está **mal**). Ejecuta pytest solo con `-k impuesto_param`
y guarda el código de salida. Corrige el caso a `150.0` y vuelve a ejecutar.

Guarda `resultado_d1 = (codigo_con_caso_mal, codigo_corregido)`.
""", ["`@pytest.mark.parametrize('tasa, esperado', [...])`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Una transformación nueva con su prueba", """
Añade al módulo una función `marcar_vip(umbral)` que devuelva una transformación que añade la columna booleana `vip`
(`monto >= umbral`). Escribe `test_vip.py` con una prueba y ejecútalo. Luego cuenta los VIP de
`pedidos_crudos().transform(limpiar_pedidos).transform(marcar_vip(80))`.

Guarda `resultado_d2 = (codigo_salida_pytest, vip)`.
""", ["`escribir('transformaciones.py', TRANSFORMACIONES + codigo_nuevo)`.", "Vuelve a `importar_transformaciones()`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Verificador de integración", """
Escribe `verificar_tabla(nombre, esperado, contrato)` que compruebe, **en este orden**, `esquema`, `contenido` y
`no_vacia`, y devuelva la tupla con los nombres de las comprobaciones que fallaron. Escribe en `TABLA_SALIDA` la salida
buena (`limpiar` + `total_por_ciudad`) y verifícala; luego sobrescríbela con `total` convertido a `STRING`
(`overwriteSchema`) y verifícala otra vez.

Guarda `resultado_s1 = (fallos_tabla_buena, fallos_tabla_mala)`.
""", ["Cada comprobación en su propio `try/except PySparkAssertionError`.",
      "`no_vacia` falla si la tabla no tiene filas."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Casos límite con nulos", """
Escribe `test_nulos.py` con pruebas para un pedido con `monto` nulo (debe desaparecer) y uno con `email` nulo y monto
positivo (debe conservarse con email nulo). Ejecuta pytest solo sobre ese archivo (`ejecutar_pytest(archivo="test_nulos.py")`) y comprueba lo mismo en
el notebook.

Guarda `resultado_s2 = (codigo_salida, filas_con_monto_nulo_tras_limpiar, email_nulo_se_conserva)`.
""", ["`NULL > 0` no es verdadero: `filter` descarta la fila.", "`lower(NULL)` es `NULL`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B19_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Proyecto y tablas eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
