"""Construye el notebook de teoría del Bloque 13 · OpenSharing (Delta Sharing) y Clean Rooms."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B13
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 13
nb = Notebook()
cabecera(nb, N, "2.5 horas", [
    "Explicar **OpenSharing** (antes Delta Sharing): proveedor, *share*, receptor y el modelo *zero-copy*.",
    "Elegir entre **Databricks-to-Databricks** y **Databricks-to-Open** y su autenticación.",
    "Crear *shares* con particiones, vistas, `CURRENT_RECIPIENT` y `WITH HISTORY` (streaming y CDF).",
    "Consumir datos compartidos desde Databricks y desde clientes abiertos.",
    "Colaborar sin exponer datos crudos con **Clean Rooms**.",
], [
    "Preparación del entorno",
    "OpenSharing: conceptos",
    "Del lado del proveedor",
    "Un share para varios receptores: particiones y CURRENT_RECIPIENT",
    "WITH HISTORY: viaje en el tiempo, streaming y CDF",
    "Del lado del receptor",
    "Clean Rooms",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b13", PREP_B13, """
OpenSharing necesita dos cuentas (proveedor y receptor) y las Clean Rooms dos workspaces con serverless, así que la
preparación **emula** esas piezas para poder practicar en cualquier entorno:

* `ventas`: 600 ventas particionadas por `region` (Norte, Sur, Centro) y con CDF activado.
* `RECEPTORES`: tres receptores con la propiedad `region`; `crear_share`, `agregar_tabla`, `conceder` y `revocar`
  imitan los comandos SQL; `leer_compartida` y `cambios_compartidos` muestran **lo que ve el receptor**.
* `clientes_tienda` y `clientes_banco`: dos empresas con clientes en común (por hash del correo) para la clean room.

En cada sección está el SQL real equivalente. En la emulación, `agregar_tabla` comparte **sin historia** salvo que
pidas `con_historia=True` (como `WITHOUT HISTORY` explícito), para ver la diferencia.
""")

# 2
nb.md(f"""
## 2. OpenSharing: conceptos

**OpenSharing** es el protocolo abierto de Databricks para compartir datos de forma segura; es la evolución de
**Delta Sharing** (2026), compatible con sus clientes y con el mismo flujo: crear un *share*, crear un receptor,
conceder acceso{sup(1)}.

| Pieza | Qué es |
|---|---|
| **Proveedor** | Quien comparte; necesita un workspace con Unity Catalog |
| **Share** | Objeto de Unity Catalog de **solo lectura** con tablas, particiones, vistas, volúmenes, modelos, notebooks… |
| **Receptor** (*recipient*) | Objeto que representa a la organización que recibe; ligado a un identificador o una credencial |
| **Provider** (en el receptor) | Objeto que el receptor ve para montar los shares que le llegan |

* ***Zero-copy***: los datos no se copian; el receptor lee los archivos del proveedor con credenciales temporales.
* El proveedor paga el almacenamiento; el receptor, su cómputo. Entre **regiones o nubes** hay costos de *egress*.
* Todo queda **auditado** en Unity Catalog (quién accedió a qué).

| | Databricks-to-Databricks | Databricks-to-Open |
|---|---|---|
| Receptor | Workspace con Unity Catalog | Cualquier cliente: Spark, pandas, Power BI, Tableau… |
| Autenticación | Identificador de *sharing* del metastore; sin tokens | **OIDC federation** (recomendado) o *bearer token* con caducidad |
| Activos | Tablas, vistas, volúmenes, modelos, notebooks, metric views | Tablas y vistas (no notebooks, volúmenes ni modelos) |
""" + refs([(1, "What is OpenSharing?", DBX + "opensharing/")]))
casos(nb, N, "compartir")

# 3
nb.md("""
## 3. Del lado del proveedor

```sql
CREATE SHARE ventas_distribuidores COMMENT 'Ventas por región para distribuidores';

ALTER SHARE ventas_distribuidores ADD TABLE main.comercial.ventas
  PARTITION (region = 'Norte') AS comercial.ventas_norte;        -- solo una partición, con alias

-- Databricks-to-Databricks: el identificador de sharing del metastore del receptor
CREATE RECIPIENT distribuidor_norte USING ID 'aws:us-east-1:<uuid-del-metastore>'
  PROPERTIES ('region' = 'Norte');
-- Databricks-to-Open: sin USING ID se genera un enlace de activación con token (u OIDC)
CREATE RECIPIENT consultora_externa PROPERTIES ('region' = 'Centro');

GRANT SELECT ON SHARE ventas_distribuidores TO RECIPIENT distribuidor_norte;
SHOW GRANTS ON SHARE ventas_distribuidores;
```

Permisos: `CREATE SHARE` y `CREATE RECIPIENT` sobre el metastore; para añadir una tabla, ser dueño del share y tener
`SELECT` (y `USE CATALOG`/`USE SCHEMA`) sobre ella. Revocar o borrar el receptor corta el acceso al instante.
""")
nb.code('''
crear_share("ventas_distribuidores")
agregar_tabla("ventas_distribuidores", T["ventas"], "comercial.ventas_norte", particion={"region": "Norte"})
conceder("ventas_distribuidores", "distribuidor_norte")

v = leer_compartida("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_norte")
print("Filas que ve el distribuidor del norte:", v.count())
v.groupBy("region").count().show()
try:
    leer_compartida("distribuidor_sur", "ventas_distribuidores", "comercial.ventas_norte")
except PermissionError as e:
    print("❌", e)
''')
nb.code('''
# Solo en Databricks: shares y receptores visibles para tu usuario (necesita permisos de OpenSharing)
if EN_DATABRICKS:
    for sql in ("SHOW SHARES", "SHOW RECIPIENTS", "SHOW PROVIDERS"):
        try:
            print(sql); spark.sql(sql).show(truncate=False)
        except Exception as e:
            print("  no disponible:", type(e).__name__)
else:
    print("En local seguimos con la emulación.")
''')

# 4
nb.md(f"""
## 4. Un share para varios receptores: particiones y CURRENT_RECIPIENT

Un share por distribuidor no escala. Con una **propiedad** en cada receptor y `CURRENT_RECIPIENT`, un solo share
entrega a cada uno su parte{sup(2)}:

```sql
ALTER SHARE ventas_distribuidores ADD TABLE main.comercial.ventas
  PARTITION (region = CURRENT_RECIPIENT().region) AS comercial.ventas_mi_region;

-- O una vista (también dinámica) que oculte columnas sensibles
CREATE VIEW main.comercial.v_ventas_publicas AS
SELECT id_venta, fecha, region, id_producto, monto FROM main.comercial.ventas
WHERE region = CURRENT_RECIPIENT('region');
ALTER SHARE ventas_distribuidores ADD VIEW main.comercial.v_ventas_publicas;
```

* No se pueden compartir tablas con **filtros de filas o máscaras de columnas** de Unity Catalog: usa vistas.
* Tablas: Delta o Iceberg gestionadas; no se combinan *liquid clustering* con filtros de partición.
""" + refs([(2, "Create and manage shares", DBX + "opensharing/create-share")]))
nb.code('''
agregar_tabla("ventas_distribuidores", T["ventas"], "comercial.ventas_mi_region",
              particion="CURRENT_RECIPIENT().region",
              columnas=["id_venta", "fecha", "region", "id_producto", "monto"])   # sin la columna margen
conceder("ventas_distribuidores", "distribuidor_sur")
for r in ("distribuidor_norte", "distribuidor_sur"):
    df = leer_compartida(r, "ventas_distribuidores", "comercial.ventas_mi_region")
    print(f"{r}: {df.count()} filas | regiones {[x.region for x in df.select('region').distinct().collect()]} "
          f"| ¿ve el margen? {'margen' in df.columns}")
''')
casos(nb, N, "historia")

# 5
nb.md("""
## 5. WITH HISTORY: viaje en el tiempo, streaming y CDF

Sin historia, el receptor solo ve la **versión actual**. `WITH HISTORY` comparte también el historial de la tabla:
el receptor puede usar `VERSION AS OF`, leerla como **stream** y leer su **CDF** (si está activado en la tabla).
Desde Databricks Runtime 16.2, `WITH HISTORY` es el **valor por defecto** (antes lo era `WITHOUT HISTORY`); los shares
de esquemas completos siempre llevan historia.

```sql
ALTER SHARE ventas_distribuidores ADD TABLE main.comercial.ventas AS comercial.ventas WITH HISTORY;
-- Receptor:
SELECT * FROM table_changes('compartido.comercial.ventas', 2);
spark.readStream.format("deltaSharing").table("compartido.comercial.ventas")   -- streaming (Python)
```
""")
nb.code('''
agregar_tabla("ventas_distribuidores", T["ventas"], "comercial.ventas_hist", con_historia=True,
              particion="CURRENT_RECIPIENT().region")
version_inicial = spark.sql(f"DESCRIBE HISTORY {T['ventas']}").agg(F.max("version")).first()[0]

# El proveedor corrige montos del norte y borra ventas anuladas
spark.sql(f"UPDATE {T['ventas']} SET monto = monto * 1.1 WHERE region = 'Norte' AND id_producto = 1")
spark.sql(f"DELETE FROM {T['ventas']} WHERE region = 'Norte' AND id_producto = 2")

ahora = leer_compartida("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_hist").count()
antes = leer_compartida("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_hist",
                        version=version_inicial).count()
print(f"Filas del norte: versión {version_inicial} = {antes} | actual = {ahora}")
(cambios_compartidos("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_hist", version_inicial + 1)
 .groupBy("_change_type").count().orderBy("_change_type").show())
''')
nb.code('''
try:
    leer_compartida("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_norte", version=0)
except PermissionError as e:
    print("❌", e)
''')

# 6
nb.md(f"""
## 6. Del lado del receptor

**Databricks-to-Databricks**: el receptor ve un **provider** y monta el share como catálogo{sup(3)}:

```sql
SHOW PROVIDERS;  SHOW SHARES IN PROVIDER empresa_proveedora;
CREATE CATALOG compartido USING SHARE empresa_proveedora.ventas_distribuidores;
GRANT USE CATALOG, USE SCHEMA, SELECT ON CATALOG compartido TO `analistas`;
```

Se necesita ser admin del metastore, o `CREATE CATALOG` y `USE PROVIDER` (o ser dueño del provider). Las tablas son de solo
lectura; para trabajar con ellas se copian o se usan en vistas y en pipelines.

**Databricks-to-Open**: el receptor descarga un **archivo de credenciales** (`config.share`) desde el enlace de
activación, o usa **OIDC federation** con su propio proveedor de identidad (sin secretos de larga vida):

```python
import delta_sharing                                   # pip install delta-sharing
perfil = "/ruta/config.share"
delta_sharing.load_as_pandas(f"{{perfil}}#ventas_distribuidores.comercial.ventas_mi_region")
spark.read.format("deltaSharing").load(f"{{perfil}}#ventas_distribuidores.comercial.ventas_mi_region")
```

* Los *bearer tokens* tienen caducidad configurable en el metastore y se pueden **rotar**; si se filtran, se rota o
  se borra el receptor.
* Una **lista de IP** en el receptor limita desde dónde se puede usar el token.
""" + refs([(3, "Read data shared using Databricks-to-Databricks sharing", DBX + "opensharing/read-data-databricks")]))
nb.code('''
revocar("ventas_distribuidores", "distribuidor_sur")
try:
    leer_compartida("distribuidor_sur", "ventas_distribuidores", "comercial.ventas_mi_region")
except PermissionError as e:
    print("❌ Tras revocar:", e)
''')

# 7
nb.md(f"""
## 7. Clean Rooms

Una **clean room** es un entorno aislado y gestionado por Databricks donde varias organizaciones analizan juntas datos
sensibles **sin ver los datos de las otras**{sup(4)}:

* Hasta **10 colaboradores**, todos en Databricks, con Unity Catalog, serverless y OpenSharing activados.
* Cada uno añade **tablas, vistas, volúmenes y notebooks**; los demás ven nombres y tipos de columnas, **no** los datos.
* Modelo *no-trust*: **todos** deben aprobar un notebook antes de que corra (ejecutarlo cuenta como aprobarlo; solo
  corre la última versión).
* Las **tablas de salida** se escriben en el metastore de quien ejecuta, de solo lectura, y se conservan 30 días.
* Corre en cómputo **serverless**; caso típico: medir superposición de clientes, atribución de campañas.

La tienda y el banco quieren saber cuántos clientes comparten por segmento, sin intercambiar listas:
""" + refs([(4, "What is Databricks Clean Rooms?", DBX + "clean-rooms/")]))
nb.code('''
def superposicion_por_segmento(t):
    """Notebook de la clean room: solo devuelve agregados, y oculta grupos con menos de 10 clientes."""
    cruce = t["tienda"].join(t["banco"], "email_hash")
    return (cruce.groupBy("segmento").agg(F.count("*").alias("clientes_comunes"),
                                          F.sum(F.col("tiene_tarjeta").cast("int")).alias("con_tarjeta"))
            .filter("clientes_comunes >= 10"))

try:
    ejecutar_en_clean_room(superposicion_por_segmento, "tienda")
except PermissionError as e:
    print("❌", e)
aprobar(superposicion_por_segmento, "banco")
ejecutar_en_clean_room(superposicion_por_segmento, "tienda").orderBy("segmento").show()
''')
nb.md("""
La salida tiene **tres filas de agregados**: ninguno ve los correos del otro. Un notebook que devolviera la lista de
hashes en común filtraría datos personales; por eso cada colaborador revisa el código antes de aprobarlo.
""")
casos(nb, N, "clean_room")

# 8
nb.md("""
## 8. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Un share con `CURRENT_RECIPIENT` y propiedades de receptor en lugar de un share por cliente.
* Vistas para ocultar columnas o filas; `WITH HISTORY` si el receptor necesita incrementalidad.
* OIDC federation para receptores abiertos; tokens con caducidad y listas de IP si no hay más remedio.
* Clean rooms con salidas agregadas y umbrales mínimos por grupo.

**❌ Malas prácticas**

* Exportar archivos para compartir datos.
* Compartir tablas con filtros de filas o máscaras esperando que se apliquen (no se puede: usa vistas).
* Tokens sin caducidad.
* Notebooks de clean room que devuelven filas individuales.

**🎯 Tips para el examen**

* `CREATE SHARE` → `ALTER SHARE ... ADD TABLE ... [PARTITION (...)] [WITH HISTORY] [AS alias]` →
  `CREATE RECIPIENT [USING ID ...]` → `GRANT SELECT ON SHARE ... TO RECIPIENT ...`.
* D2D: identificador de sharing, sin tokens, también notebooks, volúmenes y modelos. D2O: token u OIDC.
* Receptor D2D: `CREATE CATALOG ... USING SHARE proveedor.share`.
* `WITH HISTORY` = viaje en el tiempo, streaming y CDF para el receptor (por defecto desde DBR 16.2).
* Clean rooms: ≤ 10 colaboradores, todos aprueban, serverless, salidas de 30 días.
""")

# 9
nb.md("## 9. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Qué hay en el share?", """
Lista los activos del share `ventas_distribuidores` con su opción de historia y su filtro de partición, y sus
receptores.
""", """
`SHARES` hace de `SHOW ALL IN SHARE` y `SHOW GRANTS ON SHARE`.
""", '''
for alias, a in SHARES["ventas_distribuidores"]["activos"].items():
    print(f"{alias:30s} historia={a['historia']!s:5s} particion={a['particion']}")
print("Receptores:", sorted(SHARES["ventas_distribuidores"]["receptores"]))
''')
resuelto(nb, "🟡", 2, "Un share para la consultora", """
Crea el share `analitica` con la tabla de ventas filtrada por `CURRENT_RECIPIENT`, concédelo a `consultora_externa`
y cuenta lo que ve.
""", """
La consultora tiene la propiedad `region = Centro`, así que ve solo esa región. Al ser un receptor abierto,
en la realidad leería con el cliente `delta_sharing` o con Power BI.
""", '''
crear_share("analitica")
agregar_tabla("analitica", T["ventas"], "ventas", particion="CURRENT_RECIPIENT().region")
conceder("analitica", "consultora_externa")
leer_compartida("consultora_externa", "analitica", "ventas").groupBy("region").count().show()
''')
resuelto(nb, "🔴", 3, "Cambios desde la última lectura", """
El distribuidor del norte ya procesó hasta `version_inicial`. Con el CDF compartido, calcula cuánto cambió el monto
total de sus ventas desde entonces.
""", """
`update_postimage` suma, `update_preimage` y `delete` restan. Es la lógica de un consumidor incremental del CDF.
""", '''
c = cambios_compartidos("distribuidor_norte", "ventas_distribuidores", "comercial.ventas_hist", version_inicial + 1)
signo = (F.when(F.col("_change_type").isin("insert", "update_postimage"), 1)
         .when(F.col("_change_type").isin("delete", "update_preimage"), -1))
print("Variación del monto:", round(c.agg(F.sum(signo * F.col("monto"))).first()[0], 2))
''')
resuelto(nb, "🟣", 4, "Un notebook de clean room que no se aprobaría", """
Escribe un notebook que devuelva los hashes en común, haz que la tienda lo ejecute y comprueba que la clean room lo
detiene si el banco no lo aprueba.
""", """
El control está en la aprobación de **todos** los colaboradores: el banco, al revisar el código, vería que la salida
expone filas individuales y no lo aprobaría.
""", '''
def lista_de_comunes(t):
    return t["tienda"].join(t["banco"], "email_hash").select("email_hash")

try:
    ejecutar_en_clean_room(lista_de_comunes, "tienda")
except PermissionError as e:
    print("❌", e)
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "OpenSharing (antes Delta Sharing) comparte sin copiar: proveedor → share → receptor, con auditoría.",
    "D2D sin tokens y con más activos; D2O con OIDC o token para cualquier cliente.",
    "Particiones, vistas y `CURRENT_RECIPIENT` filtran por receptor; `WITH HISTORY` da streaming y CDF.",
    "El receptor D2D monta el share con `CREATE CATALOG ... USING SHARE`.",
    "Clean rooms: análisis conjunto sin ver los datos del otro, con notebooks aprobados por todos.",
])
nb.guardar(notebook_teoria(N))
