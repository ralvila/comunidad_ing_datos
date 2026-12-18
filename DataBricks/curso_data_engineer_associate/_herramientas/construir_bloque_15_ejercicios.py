"""
Construye el cuaderno de ejercicios del Bloque 15 (calidad de datos): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B15
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_calidad_datos" / "B15_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b15.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (21, 25, 32),
    'm2': (500, 0, '2020-01-05', 0),
    'm3': (('estado_valido', 0), ('fecha_valida', 0), ('monto_positivo', 0), ('pedido_existe', 17)),
    'd1': (283, 17, 153519.55),
    'd2': (283, 283, 2, True),
    's1': ((('cantidades_positivas',), 14), (('cliente_informado',), 22)),
    's2': (17, 17, 10043.14),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 15 · Cuaderno de ejercicios: calidad de datos

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean las tablas bronce `CB` clientes, `PB` pedidos y `PGB` pagos, y definen
   los nombres `CP`, `CQ` y `PP` y la función `guardar(df, tabla)`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B15_teoria_calidad_datos`.

> ℹ️ Los pagos (`PGB`) llegan en formato europeo: separador `;`, coma decimal (`1475,79`) y fechas `dd/MM/yyyy`.
> Todas sus columnas son texto.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b15e"')
nb.code(PREP_B15)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Perfilar clientes", """
En `CB`, cuenta los emails nulos, las edades nulas y las fechas de registro con formato `dd/MM/yyyy`.

Guarda `resultado_m1 = (emails_nulos, edades_nulas, fechas_dd_mm_yyyy)`.
""", ["`F.col(\"email\").isNull()`.", "Formato: `fecha_registro LIKE '__/__/____'`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Limpiar lo corregible", """
A partir de `CB`: quita duplicados exactos (sin `_archivo`), normaliza `email` (minúsculas y sin espacios) y convierte
`fecha_registro` a fecha aceptando los dos formatos. Guarda el resultado en la variable `clientes`.

Guarda `resultado_m2 = (filas, fechas_nulas_tras_convertir, fecha_minima_como_texto, emails_con_mayusculas)`.
""", ["`F.coalesce(F.to_date(F.try_to_timestamp(\"fecha_registro\", F.lit(\"yyyy-MM-dd\"))), ...)` con el otro "
      "formato.",
      "Emails con mayúsculas tras limpiar: `email <> lower(email)` (debería ser 0)."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Medir reglas de pagos", """
Convierte los pagos de `PGB`: `monto` a número (cambia la coma por punto), `fecha` a fecha (`dd/MM/yyyy`) y
`id_pedido` a `BIGINT`. Guarda el resultado en la variable `pagos`. Mide estas reglas (un `NULL` cuenta como fallo):

* `monto_positivo`: `monto > 0`
* `fecha_valida`: `fecha IS NOT NULL`
* `estado_valido`: `estado IN ('aprobado', 'rechazado')`
* `pedido_existe`: el `id_pedido` está en `PB`

Guarda `resultado_m3` como la tupla, ordenada por regla, de pares `(regla, fallidas)`.
""", ["`F.regexp_replace(\"monto\", \",\", \".\").cast(\"double\")`.",
      "Para `pedido_existe`, une `pagos` con los `id_pedido` distintos de `PB` (con una marca) mediante un `left` join.",
      "`F.coalesce(F.expr(regla), F.lit(False))` convierte los `NULL` en fallo."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Cuarentena de pagos", """
Separa los pagos: los que cumplen **todas** las reglas de M3 van a una tabla plata `tabla("b15e_pagos_plata")` y los
demás a `tabla("b15e_pagos_cuarentena")` con una columna `reglas_fallidas` (array con los nombres de las reglas que
fallaron).

Guarda `resultado_d1 = (filas_plata, filas_cuarentena, monto_aprobado_en_plata)` con el monto redondeado a 2.
""", ["Construye un array con `F.when(~cumple, F.lit(nombre))` por regla y quita los nulos con "
      "`F.filter(..., lambda x: x.isNotNull())`.",
      "Monto aprobado: suma de `monto` donde `estado = 'aprobado'`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Restricciones de Delta", """
Añade a la tabla plata de pagos dos restricciones `CHECK`: `monto_positivo` (`monto > 0`) y `estado_valido`
(`estado IN ('aprobado', 'rechazado')`). Después intenta insertar **en una sola sentencia** dos filas copiadas de la
tabla: una tal cual y otra con `monto = -1`.

Guarda `resultado_d2 = (filas_antes, filas_despues, restricciones_en_tblproperties, inserto_fallo)`.
""", ["`ALTER TABLE ... ADD CONSTRAINT nombre CHECK (...)`.",
      "`SHOW TBLPROPERTIES` y filtra las claves que empiezan por `delta.constraints.`.",
      "Usa `try/except`: si una fila incumple, **ninguna** se escribe."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Combinaciones de fallos en pedidos", """
Para los pedidos de `PB` sin duplicados (por `id_pedido`), evalúa las reglas `cliente_informado`
(`id_cliente IS NOT NULL`) y `cantidades_positivas` (todas las cantidades de `items` > 0) y cuenta los pedidos por
**combinación** de reglas fallidas (solo los que fallan alguna).

Guarda `resultado_s1` como la tupla, ordenada, de pares `(tupla_de_reglas_fallidas, pedidos)`.
""", ["`forall(items, x -> x.cantidad > 0)`.",
      "Agrupa por la columna array y convierte cada array en tupla al recoger los resultados."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "¿Huérfanos o datos tardíos?", """
Los pagos sin pedido pueden ser **datos que llegan tarde**: pagos de pedidos que todavía no hemos recibido. Cuenta los
pagos huérfanos, cuántos tienen un `id_pedido` **mayor** que el mayor `id_pedido` de `PB` (probablemente tardíos) y
el monto total de los huérfanos **aprobados**.

Guarda `resultado_s2 = (huerfanos, posibles_tardios, monto_aprobado_huerfanos)` con el monto redondeado a 2.
""", ["Huérfanos: `left_anti` join de `pagos` con los ids de `PB`.",
      "`spark.table(PB).agg(F.max(\"id_pedido\")).first()[0]`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B15_evaluacion.pdf`).
""")
nb.code('''
for t in [CB, PB, PGB, CP, CQ, PP, tabla("b15e_pagos_plata"), tabla("b15e_pagos_cuarentena")]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
