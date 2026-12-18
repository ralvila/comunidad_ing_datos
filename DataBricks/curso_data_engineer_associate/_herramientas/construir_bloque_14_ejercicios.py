"""
Construye el cuaderno de ejercicios del Bloque 14 (pipelines declarativos): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B14
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_pipelines_declarativos" / "B14_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b14.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (1733, 1685, 120),
    'm2': (22, 2),
    'm3': (109, 4, 'Santiago'),
    'd1': (114, 109, 5, 4),
    'd2': (71, False, 'actualizado327.2@correo.example'),
    's1': ('2025-01-14', 'tienda', 47411.89, 284230.24),
    's2': (114, 0),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 14 · Cuaderno de ejercicios: pipelines declarativos

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Vas a ejecutar el pipeline del bloque y a analizar sus tablas.

1. Ejecuta las celdas de preparación (definen `ENTRADA`, `llegan_archivos(origen, patron)`, `codigo_pipeline()`,
   `ejecutar_pipeline()`, `borrar_pipeline()` y el diccionario `T` con los nombres de las tablas).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B14_teoria_pipelines_declarativos`.

> ℹ️ En Databricks, `ejecutar_pipeline()` crea y ejecuta un pipeline real (tarda unos minutos). En local lo emula.
> Hazlos en orden: todos usan las tablas del pipeline del ejercicio M1.

> 💡 Reto opcional (sin comprobación): abre en **Jobs & Pipelines** el pipeline `curso_de_b14e`, mira su grafo y
> sus expectativas, y añade al archivo `transformaciones.sql` una vista materializada nueva.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b14e"')
nb.code(PREP_B14)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Ejecutar el pipeline", """
Simula la llegada de **todos** los pedidos (14 archivos) y de los **3** lotes CDC, y ejecuta el pipeline con
`ejecutar_pipeline()`.

Guarda `resultado_m1 = (filas_pedidos_bronce, filas_pedidos_plata, filas_clientes_cdc_bronce)`.
""", ["`llegan_archivos(\"pedidos\", \"pedidos_*.json\")` y `llegan_archivos(\"clientes_cdc\", \"*.csv\")`.",
      "Las tablas están en `T[\"pedidos_bronce\"]`, `T[\"pedidos_plata\"]`, ..."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Efecto de las expectativas", """
Calcula cuántos pedidos **distintos** de bronce descartó la expectativa `cliente_informado` y cuántos pedidos de plata
**incumplen** `total_positivo` (que es solo de aviso).

Guarda `resultado_m2 = (descartados, incumplen_total_positivo)`.
""", ["Descartados = pedidos distintos en bronce − filas en plata.",
      "Una expectativa sin `ON VIOLATION` deja pasar las filas: búscalas con `total <= 0`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "SCD tipo 1", """
Calcula cuántos clientes hay en `clientes_scd1`, cuántos clientes con algún `DELETE` en bronce CDC **no** están en
la SCD 1, y la ciudad con más clientes en `oro_clientes_ciudad` (en caso de empate, la primera alfabéticamente).

Guarda `resultado_m3 = (clientes_scd1, borrados_ausentes, ciudad_top)`.
""", ["`left_anti` join entre los ids con `operacion = 'DELETE'` y la SCD 1.",
      "`orderBy(F.desc(\"clientes\"), \"ciudad\").first()`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "SCD tipo 2", """
En `clientes_scd2`, calcula el total de filas, las versiones **vigentes**, las **cerradas** y cuántos clientes tienen
**más de una** versión.

Guarda `resultado_d1 = (filas, vigentes, cerradas, clientes_con_varias_versiones)`.
""", ["Vigente: `__END_AT IS NULL`.",
      "`groupBy(\"id_cliente\").count().filter(\"count > 1\").count()`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Foto al final del lote 2", """
El lote CDC 2 termina en la secuencia **80**. Con la SCD 2, obtén la foto de clientes en ese momento: cuántos clientes
existían, si existía el cliente 239 y el email del cliente 327.

Guarda `resultado_d2 = (clientes, existe_239, email_327)`.
""", ["Vigente en *s*: `__START_AT <= s AND (__END_AT > s OR __END_AT IS NULL)`.",
      "El cliente 239 se borró en la secuencia 60."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Lo mejor de oro", """
En `oro_ventas_diarias`, encuentra la combinación día y canal con **más ventas** y la suma total de ventas del canal
`web`.

Guarda `resultado_s1 = (fecha_como_texto, canal, ventas, total_web)` con las ventas redondeadas a 2.
""", ["`orderBy(F.desc(\"ventas\")).first()`; la fecha con `str(fila.fecha)`.",
      "`round(sum(ventas), 2)` filtrando `canal = 'web'`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "AUTO CDC a mano", """
Reproduce **sin el pipeline** la tabla SCD 2 a partir de `clientes_cdc_bronce`: una fila por cambio que no sea
`DELETE`, con `__START_AT` = su secuencia y `__END_AT` = la secuencia del **siguiente** cambio del mismo cliente
(de cualquier tipo, `NULL` si no hay). Compárala con `clientes_scd2` (columnas `id_cliente`, `email`,
`__START_AT`, `__END_AT`).

Guarda `resultado_s2 = (filas_de_tu_tabla, filas_distintas_en_las_dos_direcciones)`.
""", ["`F.lead(\"secuencia\").over(Window.partitionBy(\"id_cliente\").orderBy(\"secuencia\"))`, antes de filtrar "
      "los `DELETE`.",
      "Diferencias: `a.exceptAll(b).count() + b.exceptAll(a).count()` (debe ser 0)."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el pipeline (y sus tablas) y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B14_evaluacion.pdf`).
""")
nb.code('''
borrar_pipeline()
print("🧹 Pipeline, tablas y archivos de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
