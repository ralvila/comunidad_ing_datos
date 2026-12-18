"""
Construye el cuaderno de ejercicios del Bloque 5 (Change Data Feed, borrados y purga): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B05
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(5) / "B05_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b05.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('delete', 1), ('insert', 2), ('update_postimage', 4), ('update_preimage', 4)),
    'm2': (6, 3),
    'm3': (True, 6),
    'd1': ((1, 'Medellín'), (2, 'Quito'), (3, 'Lima'), (5, 'Bogotá'), (6, 'Medellín'), (7, 'Cali'), (8, 'Lima'),
 (9, 'Quito'), (10, 'Bogotá'), (11, 'Cali'), (12, 'Lima')),
    'd2': (40, 36, 7.5),
    's1': (9, 28, 12),
    's2': (6, 5, 2),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 5, """La preparación crea `CLIENTES` (10) y `PEDIDOS` (40, 4 por cliente) con CDF
activado (versión 0 = `CREATE`, versión 1 = carga inicial) y define `crear_tablas()`, `version(t)`, `RUTA_CHK` y
`reiniciar_bloque()`. Importa también `Window`. La celda siguiente aplica una serie fija de cambios: **haz los
ejercicios en orden**.""", "b05e", PREP_B05)
nb.code('''
ORO = tabla("b05e_oro_clientes")
COPIA = tabla("b05e_copia_pedidos")
NUEVA = tabla("b05e_sin_cdf")
SOLICITUDES = tabla("b05e_solicitudes")
for t in (ORO, COPIA, NUEVA, SOLICITUDES):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
# Cambios fijos en CLIENTES (versiones 2 a 5) y PEDIDOS (versiones 2 y 3)
spark.sql(f"UPDATE {CLIENTES} SET ciudad = 'Lima' WHERE id_cliente IN (2, 3)")                       # v2
spark.sql(f"DELETE FROM {CLIENTES} WHERE id_cliente = 4")                                            # v3
spark.createDataFrame([(5, "Cliente 5", "c5@nuevo.com", "Cali"), (11, "Cliente 11", "c11@correo.com", "Cali"),
                       (12, "Cliente 12", "c12@correo.com", "Lima")], "id_cliente INT, nombre STRING, email STRING, ciudad STRING") \\
     .createOrReplaceTempView("cambios_b05e")
spark.sql(f"""MERGE INTO {CLIENTES} t USING cambios_b05e s ON t.id_cliente = s.id_cliente
              WHEN MATCHED THEN UPDATE SET email = s.email
              WHEN NOT MATCHED THEN INSERT *""")                                                      # v4
spark.sql(f"UPDATE {CLIENTES} SET ciudad = 'Quito' WHERE id_cliente = 2")                            # v5
spark.sql(f"UPDATE {PEDIDOS} SET monto = monto * 2 WHERE id_pedido <= 5")                            # v2
spark.sql(f"DELETE FROM {PEDIDOS} WHERE id_cliente = 4")                                             # v3
print("Versiones actuales → clientes:", version(CLIENTES), "| pedidos:", version(PEDIDOS))
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Cambios por tipo", """
Lee el CDF de `CLIENTES` **desde la versión 2** y cuenta las filas de cada `_change_type`.

Guarda `resultado_m1` como tupla de tuplas `(_change_type, filas)` ordenada por `_change_type`.
""", ["`spark.read.option(\"readChangeFeed\", \"true\").option(\"startingVersion\", 2).table(CLIENTES)`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Un rango de versiones con table_changes", """
Con `table_changes` en SQL, toma los cambios de `CLIENTES` de las versiones **2 a 4** sin `update_preimage`.

Guarda `resultado_m2 = (clientes_distintos, version_del_borrado)`.
""", ["`SELECT * FROM table_changes('<tabla>', 2, 4)`.", "El borrado tiene `_change_type = 'delete'`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "CDF registra desde que se activa", """
1. Crea `NUEVA` **sin CDF** con `CREATE TABLE ... AS SELECT * FROM CLIENTES` (versión 0).
2. Actualiza la ciudad a `'Cali'` de los clientes 1 y 2 (versión 1).
3. Activa CDF con `ALTER TABLE ... SET TBLPROPERTIES` (versión 2).
4. Actualiza la ciudad a `'Bogotá'` de los clientes 1, 2 y 3 (versión 3).
5. Intenta leer el CDF desde la versión 0 (debe fallar) y léelo después desde la versión 2.

Guarda `resultado_m3 = (fallo_desde_0, filas_desde_2)` con `fallo_desde_0` booleano.
""", ["Envuelve la lectura desde la versión 0 en `try/except` y fuerza la ejecución con `.count()`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Propagar a oro con CDF en streaming", """
Crea `ORO (id_cliente INT, nombre STRING, ciudad STRING)` y mantenla con un stream del CDF de `CLIENTES`
(`startingVersion` 0, checkpoint `f"{RUTA_CHK}/oro"`, `availableNow`) y `foreachBatch`: sin `update_preimage`, último
cambio por clave y `MERGE` con borrado.

Guarda `resultado_d1` como tupla de tuplas `(id_cliente, ciudad)` ordenada por `id_cliente`.
""", ["Ordena por `_commit_version` descendente dentro de cada `id_cliente`.",
      "Encapsula el arranque del stream en una función: la usarás otra vez en el ejercicio s1."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Copiar ignorando cambios", """
Copia `PEDIDOS` en `COPIA` con un stream **normal** (sin CDF) desde la versión 0, ignorando los commits de `UPDATE` y
`DELETE` (checkpoint `f"{RUTA_CHK}/copia"`).

Guarda `resultado_d2 = (filas_copia, filas_pedidos, monto_del_pedido_1_en_la_copia)`.
""", ["`.option(\"skipChangeCommits\", \"true\").option(\"startingVersion\", 0)`.",
      "Sin `startingVersion`, el primer lote sería la foto actual de la tabla."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Derecho al olvido en cascada", """
Los clientes **6 y 8** piden que se borren sus datos. Crea `SOLICITUDES (id_cliente INT)` con ellos, bórralos de
`CLIENTES` y de `PEDIDOS` con `MERGE ... WHEN MATCHED THEN DELETE` y vuelve a ejecutar la propagación del ejercicio d1
para que el borrado llegue a oro.

Guarda `resultado_s1 = (clientes_en_oro, pedidos_restantes, filas_delete_en_el_cdf_de_pedidos)`.
""", ["El CDF de pedidos incluye también los borrados del cliente 4.",
      "No borres el checkpoint del ejercicio d1: así solo se procesan las versiones nuevas."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Auditoría: ¿dónde sigue el cliente 6?", """
Tras el borrado, el cliente 6 ya no está en la versión actual de `CLIENTES`. Averigua con *time travel* cuál es la
**última versión** de `CLIENTES` en la que todavía existe, y cuántas filas del cliente 6 hay en el CDF de `CLIENTES`.

Guarda `resultado_s2 = (version_actual, ultima_version_con_cliente_6, filas_cdf_cliente_6)`.
""", ["Recorre las versiones con `spark.read.option(\"versionAsOf\", v).table(CLIENTES)`.",
      "Esos datos seguirán ahí hasta `REORG ... APPLY (PURGE)` + `VACUUM` tras la retención."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B05_evaluacion.pdf`).
""")
nb.code('''
for t in (CLIENTES, PEDIDOS, ORO, COPIA, NUEVA, SOLICITUDES):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Tablas y checkpoints eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
