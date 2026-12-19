"""
Construye el cuaderno de ejercicios del Bloque 22 (seguridad: mínimo privilegio y ABAC): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B22
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(22) / "B22_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b22.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (True, True, False),
    'm2': (('SELECT',), True),
    'm3': (('ana@empresa.com', 3, 0), ('li@empresa.com', 2, 0), ('sofia@empresa.com', 5, 5)),
    'd1': ('***101', '***199', '***543', '***567', '***890'),
    'd2': (('filtro_dom',), ()),
    's1': (True, ('***.com', '***.com', '***.com', '***.com', '***.com')),
    's2': (('ana@empresa.com', True, 3, 0), ('bot-etl', False, 0, 0), ('li@empresa.com', True, 2, 0),
 ('sofia@empresa.com', True, 5, 5)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 22, """La preparación crea la tabla de clientes (en el emulador
`ventas.crm.clientes`) y el emulador de Unity Catalog: `GRUPOS`, `como(usuario)`, `es_miembro(grupo)` en SQL,
`conceder` / `revocar` / `tiene` / `puede_leer`, `TAGS`, `TAGS_COLUMNA`, `FUNCIONES`, `crear_politica(...)`,
`politicas_efectivas(...)`, `consultar(tabla_uc, usuario=...)` y `T_CLIENTES`. **Empieza cada ejercicio con
`reiniciar()`**.""", "b22e", PREP_B22)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Privilegios del service principal", """
El job de producción corre como `bot-etl` (grupo `sp_etl`): debe **leer** `ventas.crm.clientes` y **escribir** en
cualquier tabla del esquema `ventas.plata`, y nada más. Concede lo mínimo (a `sp_etl`).

Guarda `resultado_m1 = (puede_leer_clientes, modify_en_ventas.plata.resumen, modify_en_ventas.crm.clientes)`.
""", ["Leer exige tres privilegios; para escribir en el esquema basta `MODIFY` en `ventas.plata` (más los `USE`).",
      "`tiene('bot-etl', 'MODIFY', 'ventas.plata.resumen')`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "De todo el esquema a una tabla", """
Concede a `analistas_co` `USE CATALOG` en `ventas` y `USE SCHEMA` y `SELECT` en `ventas.crm`. Después restringe:
revoca el `SELECT` del esquema y concédelo solo en `ventas.crm.clientes`.

Guarda `resultado_m2 = (faltan_para_ventas.crm.contratos, puede_leer_clientes)` con lo que falta como tupla.
""", ["`puede_leer` devuelve `(ok, faltan)`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Vista dinámica por grupo", """
Crea la vista temporal `v_clientes_dinamica` sobre `T_CLIENTES` donde `admins_datos` ve todo, `analistas_co` solo
`CO`, `analistas_us` solo `US`, y el email solo es visible para `admins_datos` (si no, `'***'`). Consulta como Ana,
Li y Sofía.

Guarda `resultado_m3` como tupla de `(usuario, filas, emails_visibles)` en ese orden.
""", ["`como(usuario)` antes de cada consulta.", "Cuenta los emails distintos de `'***'`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Máscara de teléfonos con ABAC", """
Da a `analistas_co` lo necesario para leer la tabla. Crea en el catálogo `ventas` una política que enmascare las
columnas con `pii = telefono` usando `ultimos` con 3 dígitos, para `account users` excepto `admins_datos`. Consulta
como Ana.

Guarda `resultado_d1` como la tupla ordenada de teléfonos que ve Ana.
""", ["`usando=['t', 3]`.", "Sin política de filas, Ana ve las 5 filas."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Etiquetas heredadas en WHEN", """
Crea en el catálogo una política de filtro (`solo_region`, región `CO`) para `analistas_co` con
`cuando="has_tag_value('dominio', 'clientes')"` (la etiqueta está en el **esquema**). Obtén los nombres de las
políticas efectivas de Ana; luego quita la etiqueta del esquema y vuelve a obtenerlas.

Guarda `resultado_d2 = (politicas_con_etiqueta, politicas_sin_etiqueta)` como tuplas.
""", ["`TAGS['ventas.crm'].pop('dominio')`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Resolver un conflicto de máscaras", """
Con lectura para `analistas_co`, crea dos políticas de máscara sobre `pii = email`: `m_catalogo` en `ventas`
(`enmascarar_email`, para `account users`) y `m_esquema` en `ventas.crm` (`ultimos` con 4, para `analistas_co`).
Consulta como Ana (debe fallar). Resuélvelo añadiendo `analistas_co` al `EXCEPT` de `m_catalogo` y consulta otra vez.

Guarda `resultado_s1 = (fallo_inicial, emails_tras_resolver_ordenados)`.
""", ["`crear_politica` con el mismo nombre y alcance reemplaza la política."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Auditoría de acceso", """
Configura: lectura (catálogo, esquema y `SELECT` en la tabla) para `analistas_co` y `analistas_us`; la política de
emails `enmascarar_email` en el catálogo para `account users` excepto `admins_datos`; y filtros `solo_region` para
`analistas_co` (`CO`) y `analistas_us` (`US`). Para cada usuario de `GRUPOS` (orden alfabético), calcula si puede leer,
cuántas filas ve y cuántos emails ve **sin** enmascarar (0 si no puede leer).

Guarda `resultado_s2` como tupla de `(usuario, puede_leer, filas, emails_reales)`.
""", ["Un email real no empieza por `***`.", "Captura `PermissionError`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B22_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tabla y estado emulado eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
