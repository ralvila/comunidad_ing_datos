"""
Construye el cuaderno de ejercicios del Bloque 23 (permisos): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B23
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_23_permisos" / "B23_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b23.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (True, False, 3),
    'm2': (False, False, True),
    'm3': (False, False, True, True),
    'd1': (True, True, False),
    'd2': (True, False, False, True),
    's1': (False, True, True, 'DENY_NOT_SUPPORTED'),
    's2': (5, ('jorge@empresa.example', 'marta@empresa.example', 'sofia@empresa.example')),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 23 · Cuaderno de ejercicios: permisos

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Practicas con el simulador de permisos de Unity Catalog del
bloque, escribiendo sentencias SQL reales.

1. Ejecuta las celdas de preparación: crean `uc = escenario_ventas()` (el mismo escenario de la teoría) con los
   métodos `uc.sql("GRANT ...")`, `uc.puede(usuario, accion, objeto)` → `(bool, motivo)`, `uc.explicar(...)` y
   `uc.show_grants(objeto)`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B23_teoria_permisos`.

> ⚠️ Los ejercicios van en orden y cambian el mismo escenario. Si te equivocas, vuelve a ejecutar la celda que crea
> `uc` y repite desde M1. Concede **solo** lo que pide cada enunciado.

Usuarios: `ana`, `luis` (grupo `ingenieria`); `marta`, `jorge` (grupo `analistas`; jorge también en
`analistas_senior`, que está dentro de `analistas`); `sofia` (`finanzas`). Todos `@empresa.example`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b23e"')
nb.code(PREP_B23)
nb.code('''
uc = escenario_ventas()
MARTA, JORGE, ANA, SOFIA = (f"{u}@empresa.example" for u in ("marta", "jorge", "ana", "sofia"))
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Leer todo el esquema de oro", """
Concede al grupo `analistas`, con el **mínimo** de privilegios, la lectura de todo lo que hay (y habrá) en
`ventas.oro`: `USE CATALOG` en el catálogo y `USE SCHEMA` y `SELECT` en el esquema.

Guarda `resultado_m1 = (marta_lee_ventas_diarias, marta_lee_plata_pedidos, filas_de_show_grants_de_ventas_diarias)`.
""", ["`uc.sql(\"GRANT USE CATALOG ON CATALOG ventas TO analistas\")`.",
      "`uc.puede(MARTA, \"SELECT\", \"ventas.oro.ventas_diarias\")[0]`.",
      "`len(uc.show_grants(\"ventas.oro.ventas_diarias\"))` cuenta también lo heredado."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "La cadena de acceso paso a paso", """
Sofía (`finanzas`) debe leer `ventas.oro.ventas_diarias`. Concede al grupo `finanzas`, **en este orden**,
`USE CATALOG` en `ventas`, `USE SCHEMA` en `ventas.oro` y `SELECT` en la **vista**, y anota tras cada paso si Sofía
ya puede leerla.

Guarda `resultado_m2` como la tupla de los tres booleanos.
""", ["La vista se concede con `ON VIEW ventas.oro.ventas_diarias`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Privilegios válidos", """
Intenta ejecutar estas cuatro sentencias y anota cuáles son **válidas** (el simulador lanza `ValueError` si el
privilegio no aplica al objeto):

1. `GRANT MODIFY ON VIEW ventas.oro.ventas_diarias TO finanzas`
2. `GRANT READ VOLUME ON TABLE ventas.plata.pedidos TO finanzas`
3. `GRANT EXECUTE ON FUNCTION ventas.plata.normalizar_ciudad TO analistas`
4. `GRANT CREATE TABLE ON SCHEMA ventas.plata TO ingenieria`

Guarda `resultado_m3` como la tupla de 4 booleanos (`True` = válida).
""", ["Usa `try: uc.sql(s); ok = True except ValueError: ok = False` para cada sentencia."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "REVOKE y herencia", """
1. Concede a `analistas` `USE SCHEMA` y `SELECT` en el **esquema** `ventas.plata`.
2. Ejecuta `REVOKE SELECT ON TABLE ventas.plata.clientes FROM analistas` y anota si Marta puede leer
   `ventas.plata.clientes`.
3. Arréglalo para que Marta lea `ventas.plata.pedidos` pero **no** `ventas.plata.clientes`, sin quitar
   `USE SCHEMA`.

Guarda `resultado_d1 = (lee_clientes_tras_paso_2, lee_pedidos_final, lee_clientes_final)`.
""", ["El SELECT de clientes venía del esquema: revocar en la tabla no lo quita.",
      "Quita el SELECT del esquema y concede SELECT solo en la tabla `pedidos`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Cambio de dueño", """
Transfiere la propiedad de `ventas.plata.pedidos` al grupo `analistas_senior`.

Guarda `resultado_d2 = (jorge_gestiona, marta_gestiona, ana_gestiona, jorge_lee)` usando la acción `"MANAGE"`
para gestionar y `"SELECT"` para leer.
""", ["`uc.sql(\"ALTER TABLE ventas.plata.pedidos OWNER TO analistas_senior\")`.",
      "Ana pertenece a `ingenieria`, el dueño anterior."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "DENY en el catálogo heredado", """
1. Concede a `account users` `USE CATALOG` en `hive_metastore` y `USE SCHEMA` y `SELECT` en
   `hive_metastore.default`.
2. Crea el grupo `becarios` con `pablo@empresa.example` (`uc.grupo(...)`) y niega con `DENY` el `SELECT` de
   `hive_metastore.default.ventas_antiguas` a `becarios`.
3. Anota si Pablo y Marta pueden leer esa tabla.
4. Quita el `DENY` y vuelve a comprobar a Pablo.
5. Intenta el mismo `DENY` sobre `ventas.plata.pedidos` y guarda el código de error (el texto entre corchetes del
   mensaje).

Guarda `resultado_s1 = (pablo_lee_con_deny, marta_lee_con_deny, pablo_lee_sin_deny, codigo_error)`.
""", ["El DENY se quita con `REVOKE SELECT ON TABLE ... FROM becarios`.",
      "`re.search(r\"\\[([A-Z_]+)\\]\", str(e)).group(1)`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Auditoría de accesos", """
Con el escenario como quedó, cuenta cuántos pares `(usuario, objeto)` permiten `SELECT` entre todos los usuarios de
`account users` y todas las **tablas y vistas** del catálogo `ventas`, y lista (ordenados) los usuarios que pueden
leer `ventas.oro.ventas_diarias`.

Guarda `resultado_s2 = (pares_con_acceso, usuarios_que_leen_ventas_diarias)`.
""", ["Usuarios: `uc.grupos[\"account users\"]`. Objetos: `uc.objetos` con tipo `TABLE` o `VIEW` que empiecen por "
      "`ventas.`.", "Devuelve los usuarios como tupla ordenada."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B23_evaluacion.pdf`).
""")

if __name__ == "__main__":
    nb.guardar(DESTINO)
