"""
Construye el cuaderno de ejercicios del Bloque 24 (modelado dimensional, vistas materializadas y metric views):
niveles medio, difícil y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B24
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(24) / "B24_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b24.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (7, 6, 4, 0),
    'm2': (90, 26, 20260214, 3),
    'm3': (720000, 357500, 28),
    'd1': ((('Accesorios', 1353000), ('Bebidas', 1086000), ('Equipos', 4920000)), 3, 0),
    'd2': (7, 0, 1643000),
    's1': ((),
 (('Desconocido', 442000, 1, 442000), ('mayorista', 2649000, 14, 189214), ('minorista', 4268000, 26, 164154))),
    's2': (2, 3, 240000, 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 24, """La preparación crea los orígenes `T['clientes_crm']` (6 clientes),
`T['productos_erp']` (5 productos) y `T['pedidos_crudos']` (83 líneas de 41 pedidos; el pedido 41 es del cliente
`C99`, que no está en el CRM). Deja `cargar_dimension(df, tabla, clave_natural, sk, desconocido)`,
`dimension_fecha(inicio, fin)`, `construir_hechos(crudos)`, `construir_estrella()`, `verificar_pk`, `verificar_fk`,
`crear_vista_materializada(nombre, sql)`, `refrescar(nombre)`, `crear_metric_view(nombre, yaml)` y
`consultar_metricas(nombre, dimensiones, medidas, filtro)`. Las tablas están en `T`.""", "b24e", PREP_B24)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Dimensión cliente con miembro desconocido", """
Borra `T['dim_cliente']` si existe y cárgala desde `clientes_crm` con clave sustituta `sk_cliente` y el miembro
desconocido (`id_cliente = '?'`, nombre `'Desconocido'`, ciudad `'Desconocida'`, segmento `'Desconocido'`). Después
vuelve a cargarla con los mismos datos.

Guarda `resultado_m1 = (filas_de_la_dimension, sk_maximo, sk_de_C04, filas_nuevas_en_la_segunda_carga)`.
""", ["`cargar_dimension` devuelve cuántas filas añadió."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Dimensión fecha", """
Genera con `dimension_fecha` el primer trimestre de 2026 (1 de enero a 31 de marzo).

Guarda `resultado_m2 = (dias, dias_de_fin_de_semana, sk_fecha_del_14_de_febrero, meses_distintos)`.
""", ["`from datetime import date` ya está importado en la preparación."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "El grano del envío", """
En `pedidos_crudos`, el envío es del pedido pero se repite en cada línea.

Guarda `resultado_m3 = (envio_sumado_por_linea, envio_real_una_vez_por_pedido, pedidos_con_mas_de_una_linea)`.
""", ["`groupBy('id_pedido')` y `F.first` o `F.max` del envío."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Consultar la estrella", """
Ejecuta `construir_estrella()` y, uniendo `fact_ventas` con `dim_producto`, calcula los ingresos (`importe`) por
categoría. Cuenta también las filas del hecho con `sk_cliente = -1` y los huérfanos de `sk_producto`.

Guarda `resultado_d1 = (tupla_ordenada_por_categoria_de_(categoria, ingresos), filas_con_menos_1, huerfanos)`.
""", ["`verificar_fk(T['fact_ventas'], 'sk_producto', T['dim_producto'])`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "La dimensión llega tarde", """
Con la estrella construida (d1), llega el cliente `('C99', 'Gina Rojas', 'Cali', 'mayorista')`. **Sin modificar**
`clientes_crm`, cárgalo en `dim_cliente` (une `clientes_crm` con un DataFrame de esa fila) y actualiza con `MERGE`
las filas de `fact_ventas` que tenían `sk_cliente = -1`.

Guarda `resultado_d2 = (sk_de_C99, filas_con_menos_1_al_final, ingresos_de_Cali)`.
""", ["`construir_hechos()` vuelve a buscar las claves en la dimensión ya actualizada.",
      "`MERGE ... ON id_pedido AND linea WHEN MATCHED AND t.sk_cliente = -1 THEN UPDATE ...`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Una metric view por segmento", """
Ejecuta `construir_estrella()` (desde cero) y crea la metric view `"metricas_s1"` sobre `fact_ventas` con un join a
`dim_cliente` (nombre del join: `cliente`), la dimensión `segmento` y las medidas `ingresos = SUM(importe)`,
`pedidos = COUNT(DISTINCT id_pedido)` y `ticket = ROUND(MEASURE(ingresos) / MEASURE(pedidos))`. Consulta las tres
medidas por segmento.

Guarda `resultado_s1 = (errores_de_crear_metric_view, tupla_ordenada_de_(segmento, ingresos, pedidos, ticket))`.
""", ["Copia la estructura del YAML del notebook de teoría.", "Convierte `ticket` a `int` al construir la tupla."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Vista materializada desactualizada", """
Ejecuta `construir_estrella()` y crea la vista materializada `T['oro_ventas_mes']` con los ingresos por `anio_mes`
(join con `dim_fecha`). Inserta en `fact_ventas` la línea `(42, 1, 20260315, 1, 4, 2, 240000, 160000)`.

Guarda `resultado_s2 = (filas_mv_antes_del_refresco, filas_mv_despues, ingresos_de_marzo_en_la_mv, refrescos)`,
donde `refrescos` es el contador de `VISTAS_MAT`.
""", ["`crear_vista_materializada` ya cuenta como primer refresco."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B24_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
