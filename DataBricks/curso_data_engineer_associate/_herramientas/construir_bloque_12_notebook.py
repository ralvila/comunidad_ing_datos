"""Construye el notebook de teoría del Bloque 12 · Databricks SQL."""
from pathlib import Path

from codigo_bloques import PREP_B12
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_databricks_sql" / "B12_teoria_databricks_sql.ipynb"
SQLREF = DBX + "sql/language-manual/"

nb = Notebook()
nb.md(f"""
# Bloque 12 · Databricks SQL: warehouses, parámetros, dashboards y alertas

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere el Bloque 11)
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Conocer las piezas de **Databricks SQL**: SQL warehouses, editor, historial, dashboards, alertas y Genie.
2. Elegir y configurar un **SQL warehouse** (tipo, tamaño, escalado, auto-stop) y entender su coste.
3. Escribir SQL reutilizable con **parámetros** (`:param`), `IDENTIFIER`, **variables** y `EXECUTE IMMEDIATE`.
4. Conocer el **SQL scripting** (bloques `BEGIN ... END`) y las cachés de consultas.
5. Publicar resultados en **dashboards de AI/BI** y vigilar métricas con **alertas**.

## 🧭 Relación con el examen

* Sección **1 · Databricks Intelligence Platform (6 %)**: elegir el cómputo adecuado (1.2).
* Sección **3 · Data Transformation and Modeling (22 %)**: servir objetos oro a los usuarios (3.6).
* Las consultas, dashboards y alertas sobre tablas oro aparecen en preguntas de casos prácticos.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Qué es Databricks SQL
3. SQL warehouses
4. Parámetros e `IDENTIFIER`
5. Variables, `EXECUTE IMMEDIATE` y SQL scripting
6. Cachés e historial de consultas
7. Dashboards, alertas y Genie
8. Acceso programático
9. Buenas prácticas, malas prácticas y tips para el examen
10. Ejercicios con soluciones explicadas
11. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea las mismas tablas plata del Bloque 11 con prefijo `b12_`: `TPE` (pedidos), `TIT` "
      "(ítems), `TCL` (clientes), `TPR` (productos) y `TTI` (tiendas).")
nb.code(PREP_B12)

# 2
nb.md(f"""
## 2. Qué es Databricks SQL

**Databricks SQL** (DBSQL) es el *data warehouse* de la plataforma: la experiencia para analistas y para servir
la capa oro{sup(1)}. Sus piezas:

| Pieza | Para qué |
|---|---|
| **SQL warehouse** | Cómputo optimizado para SQL (con Photon) que ejecuta las consultas |
| **SQL editor** | Escribir, ejecutar, guardar y compartir consultas; con autocompletado y asistente |
| **Query history / profile** | Ver qué se ejecutó, cuánto tardó y por qué (Bloque 20) |
| **Dashboards (AI/BI)** | Visualizaciones interactivas con filtros, publicables y programables |
| **Alerts** | Ejecutan una consulta con un horario y avisan si se cumple una condición |
| **Genie** | Preguntas en lenguaje natural sobre un conjunto de tablas |

Los notebooks también ejecutan SQL (en serverless o en un SQL warehouse). La diferencia está en el **cómputo**: un
SQL warehouse solo ejecuta SQL y está optimizado para muchas consultas concurrentes y cortas.
""" + refs([(1, "What is data warehousing on Databricks?", DBX + "sql/")]))

# 3
nb.md(f"""
## 3. SQL warehouses

| Tipo | Arranque | Funciones | Cuándo |
|---|---|---|---|
| **Serverless** | Segundos (el cómputo lo gestiona Databricks) | Todas: Photon, Predictive I/O, Intelligent Workload Management | Recomendado por defecto |
| **Pro** | Minutos (en tu cuenta cloud) | Photon, Predictive I/O, vistas materializadas | Requisitos de red propios |
| **Classic** | Minutos | Photon; sin Predictive I/O | Básico (no recomendado para nuevos) |

Configuración clave{sup(2)}:

* **Tamaño** (`2X-Small` a `4X-Large`): potencia de **cada** clúster. Más grande = consultas más rápidas.
* **Escalado** (mín./máx. de clústeres): más clústeres = más **concurrencia** (más usuarios a la vez).
* **Auto stop**: apaga el warehouse tras N minutos sin uso (en serverless, desde 1 minuto). Solo pagas mientras
  está encendido.
* **Canal** (*current* / *preview*) y etiquetas para atribuir costes.

> 🆓 En **Free Edition** tienes un único SQL warehouse serverless de tamaño `2X-Small`.

| Síntoma | Ajuste |
|---|---|
| Una consulta grande tarda mucho | Aumentar el **tamaño** |
| Muchas consultas esperan en cola en horas pico | Aumentar el **máximo de clústeres** |
| Se paga mucho tiempo ocioso | Reducir el **auto stop** |
""" + refs([(2, "SQL warehouse sizing, scaling, and queuing behavior", DBX + "compute/sql-warehouse/warehouse-behavior")]))

# 4
nb.md(f"""
## 4. Parámetros e `IDENTIFIER`

En el editor SQL, los dashboards y los notebooks se usan **marcadores de parámetro con nombre** (`:nombre`){sup(3)}:

```sql
SELECT canal, count(*) AS pedidos
FROM pedidos
WHERE fecha >= :desde AND canal = :canal
GROUP BY ALL;
```

El editor muestra un control para cada parámetro. Desde Python se pasan con `spark.sql(consulta, args={{...}})`:
el valor viaja como **dato**, no se concatena al texto, lo que evita la **inyección de SQL**. Para parametrizar un
**nombre** de tabla o columna se usa `IDENTIFIER(:tabla)`. (La sintaxis antigua `{{{{ parametro }}}}` de los
widgets ya no se recomienda).
""" + refs([(3, "Parameter markers", SQLREF + "sql-ref-parameter-marker")]))
nb.code('''
consulta = f"""
    SELECT canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
    FROM {TPE}
    WHERE estado = 'completado' AND fecha >= :desde AND canal = :canal
    GROUP BY ALL"""
display(spark.sql(consulta, args={"desde": "2025-01-10", "canal": "web"}))
''')
nb.code('''
for t in [TPE, TCL, TPR]:
    n = spark.sql("SELECT count(*) AS n FROM IDENTIFIER(:t)", args={"t": t}).first()["n"]
    print(f"{t}: {n} filas")
''')
nb.md("""
> ⚠️ Nunca construyas SQL concatenando texto que viene de un usuario (`f"... WHERE canal = '{entrada}'"`): con
> `entrada = "x' OR '1'='1"` la consulta devolvería todo. Usa parámetros.
""")

# 5
nb.md(f"""
## 5. Variables, `EXECUTE IMMEDIATE` y SQL scripting

* **Variables de sesión**{sup(4)}: `DECLARE [OR REPLACE] VARIABLE umbral DOUBLE DEFAULT 1000;`, se cambian con
  `SET VAR umbral = 2000;` y se usan como una columna más. Viven mientras dura la sesión.
* **`EXECUTE IMMEDIATE`**: ejecuta un texto SQL construido dinámicamente, con parámetros (`USING`) y guardando el
  resultado en variables (`INTO`).
* **SQL scripting** (Databricks): bloques `BEGIN ... END` con variables locales, `IF`, `CASE`, bucles (`WHILE`,
  `FOR`, `LOOP`) y manejo de errores, para lógica procedimental sin salir de SQL. También existen los
  **procedimientos almacenados** (`CREATE PROCEDURE` + `CALL`).
""" + refs([(4, "DECLARE VARIABLE", SQLREF + "sql-ref-syntax-ddl-declare-variable")]))
nb.code('''
spark.sql("DECLARE OR REPLACE VARIABLE umbral DOUBLE DEFAULT 1000")
contar = f"SELECT count(*) AS n FROM {TPE} WHERE total > umbral"
print("Pedidos > 1000:", spark.sql(contar).first()["n"])
spark.sql("SET VAR umbral = 2000")
print("Pedidos > 2000:", spark.sql(contar).first()["n"])

spark.sql("DECLARE OR REPLACE VARIABLE filas BIGINT")
spark.sql("DECLARE OR REPLACE VARIABLE sentencia STRING")
spark.sql("SET VAR sentencia = 'SELECT count(*) FROM ' || :t", args={"t": TCL})   # SQL dinámico
spark.sql("EXECUTE IMMEDIATE sentencia INTO filas")
print("Filas de clientes (EXECUTE IMMEDIATE):", spark.sql("SELECT filas").first()[0])
''')
nb.code('''
script = f"""
BEGIN
  DECLARE cancelados INT DEFAULT 0;
  DECLARE total INT DEFAULT 0;
  SET cancelados = (SELECT count(*) FROM {TPE} WHERE estado = 'cancelado');
  SET total = (SELECT count(*) FROM {TPE});
  IF cancelados * 100 / total > 5 THEN
    SELECT 'ALERTA' AS estado, cancelados, total;
  ELSE
    SELECT 'OK' AS estado, cancelados, total;
  END IF;
END"""
if EN_DATABRICKS:
    display(spark.sql(script))
else:
    print("ℹ️ El SQL scripting es de Databricks; en local solo mostramos el script:\\n", script)
''')

# 6
nb.md(f"""
## 6. Cachés e historial de consultas

| Caché | Qué guarda | Dónde |
|---|---|---|
| **Caché de resultados** (*query result cache*) | El resultado de una consulta idéntica (si los datos no cambiaron) | Warehouse y almacenamiento remoto |
| **Caché de disco** (*disk cache*) | Copias locales de los archivos Parquet leídos | SSD de los nodos |
| **Caché de la UI** | El último resultado de un dashboard o consulta guardada | Navegador / servicio |

Por eso la **segunda** ejecución de una consulta suele ser mucho más rápida. Para medir rendimiento real, cambia la
consulta o desactiva la caché de resultados (`SET use_cached_result = false`).

El **historial de consultas** (*Query history*) muestra quién ejecutó qué, en qué warehouse, la duración y el
**perfil de la consulta** (*query profile*) con el plan y las métricas de cada operador{sup(5)}. La tabla de sistema
`system.query.history` permite analizarlo con SQL.
""" + refs([(5, "Query history", DBX + "sql/user/queries/query-history")]))

# 7
nb.md(f"""
## 7. Dashboards, alertas y Genie

**Dashboards de AI/BI**{sup(6)}: se construyen sobre *datasets* (consultas SQL o tablas), con visualizaciones,
filtros y parámetros. Se **publican** (con las credenciales del autor o del lector), se programan para enviar
instantáneas por email y se versionan en Git como archivos `.lvdash.json` (también en Bundles, Bloque 19).

**Alertas**{sup(7)}: ejecutan una consulta con un **horario**, evalúan una **condición** sobre una columna del
resultado (por ejemplo, `ventas < 50000`) y notifican a **destinos** (email, Slack, Teams, webhook) cuando el
estado pasa a `TRIGGERED`. Estados: `OK`, `TRIGGERED`, `UNKNOWN` (sin datos o error).

**Genie**: un espacio de preguntas en lenguaje natural sobre tablas elegidas, con instrucciones y consultas de
ejemplo que guían al modelo.

### 🖱️ Práctica guiada en la interfaz (Free Edition)

1. **SQL Editor** → nueva consulta con la vista `b12_v_ventas_dia` que crea la siguiente celda → *Run*.
2. Añade `WHERE canal = :canal` y elige un valor en el control que aparece.
3. **Dashboards** → *Create dashboard* → pestaña *Data*: añade la consulta; pestaña *Canvas*: un gráfico de líneas
   (`fecha` en X, `ventas` en Y, color por `canal`) y un filtro de canal → *Publish*.
4. **Alerts** → *Create alert* con la consulta `SELECT min(ventas) AS minimo FROM b12_v_ventas_dia`, condición
   `minimo < 10000`, programada cada día.
""" + refs([(6, "AI/BI dashboards", DBX + "dashboards/"), (7, "Databricks SQL alerts", DBX + "sql/user/alerts/")]))
nb.code('''
VD = tabla("b12_v_ventas_dia")
spark.sql(f"""
    CREATE OR REPLACE VIEW {VD}
    COMMENT 'Ventas completadas por día y canal (fuente del dashboard del Bloque 12)'
    AS SELECT fecha, canal, count(*) AS pedidos, round(sum(total), 2) AS ventas
       FROM {TPE} WHERE estado = 'completado' GROUP BY ALL""")
display(spark.sql(f"SELECT min(ventas) AS minimo, max(ventas) AS maximo FROM {VD}"))
''')

# 8
nb.md(f"""
## 8. Acceso programático

| Vía | Para qué |
|---|---|
| **JDBC / ODBC** | Herramientas de BI (Power BI, Tableau, Excel) y aplicaciones |
| **Statement Execution API** (REST) | Ejecutar SQL en un warehouse desde cualquier lenguaje |
| **SDK de Python / CLI** | `WorkspaceClient().statement_execution`, `databricks warehouses list` |
| **Conectores SQL** | `databricks-sql-connector` (Python), Node.js, Go |
| **Partner Connect** | Conectar herramientas de terceros con pocos clics |

Para conectar hace falta el *hostname* del servidor y el *HTTP path* del warehouse (pestaña *Connection details*)
y una credencial (token personal u OAuth){sup(8)}.
""" + refs([(8, "Statement Execution API", DBX + "dev-tools/sql-execution-tutorial")]))
nb.code('''
if EN_DATABRICKS:
    try:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        almacenes = list(w.warehouses.list())
        for a in almacenes:
            print(f"🏭 {a.name} | tamaño {a.cluster_size} | estado {a.state} | auto stop {a.auto_stop_mins} min")
        if almacenes:
            r = w.statement_execution.execute_statement(
                warehouse_id=almacenes[0].id, statement=f"SELECT count(*) FROM {TPE}", wait_timeout="30s")
            print("Resultado vía Statement Execution API:", r.status.state, r.result.data_array if r.result else None)
    except Exception as e:
        print("ℹ️ No se pudo usar el SDK desde este notebook:", str(e).splitlines()[0][:200])
else:
    print("ℹ️ El SDK de Databricks necesita un workspace; en local se omite.")
''')

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Serverless con auto stop corto; tamaño según la consulta más pesada, clústeres según la concurrencia.
* Parámetros (`:param`, `IDENTIFIER`) en lugar de concatenar texto.
* Dashboards sobre tablas o vistas materializadas oro, no sobre bronce.
* Alertas con destinos de notificación compartidos (no emails personales sueltos).

### ❌ Malas prácticas

* Warehouses grandes encendidos todo el día "por si acaso".
* Subir el tamaño para resolver colas de concurrencia (hay que subir el máximo de clústeres).
* Medir rendimiento sin tener en cuenta la caché de resultados.

### 💡 Tips para el examen

* Tamaño = velocidad de cada consulta; nº de clústeres = concurrencia; auto stop = coste ocioso.
* Serverless: arranque en segundos y mejor opción por defecto.
* `:parametro` en el editor y en `spark.sql(args=...)`; `IDENTIFIER(:t)` para nombres de objetos.
* Alertas = consulta + condición + horario + destino.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Una consulta parametrizada

Cuenta los pedidos de un `metodo_pago` pasado como parámetro (`:metodo`). Prueba con `efectivo` y `billetera`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La misma consulta sirve para cualquier valor; el valor viaja como parámetro, no como texto concatenado.
</details>""")
nb.code('''
q = f"SELECT count(*) AS n FROM {TPE} WHERE metodo_pago = :metodo"
for m in ["efectivo", "billetera"]:
    print(m, spark.sql(q, args={"metodo": m}).first()["n"])
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Una inyección de SQL

Muestra qué pasa si la condición se arma concatenando texto con la entrada `x' OR '1'='1`, y compáralo con la versión
parametrizada.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Concatenando, la condición se convierte en `metodo_pago = 'x' OR '1'='1'`, que es verdadera para todas las filas. Con
el parámetro se busca literalmente el texto `x' OR '1'='1` y no hay coincidencias.
</details>""")
nb.code('''
entrada = "x' OR '1'='1"
print("Concatenando:", spark.sql(f"SELECT count(*) FROM {TPE} WHERE metodo_pago = '{entrada}'").first()[0])
print("Con parámetro:", spark.sql(q, args={"metodo": entrada}).first()[0])
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Contar filas de varias tablas en SQL

Con las variables `sentencia` y `filas` y `EXECUTE IMMEDIATE`, guarda en `filas` el número de filas de `TTI` y muéstralo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`EXECUTE IMMEDIATE ... INTO variable` guarda el resultado de una consulta de una fila en la variable.
</details>""")
nb.code('''
spark.sql("SET VAR sentencia = 'SELECT count(*) FROM ' || :t", args={"t": TTI})
spark.sql("EXECUTE IMMEDIATE sentencia INTO filas")
print("Tiendas:", spark.sql("SELECT filas").first()[0])
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · La consulta de una alerta

Escribe la consulta de una alerta que se dispare si algún día las ventas de un canal cayeron más de un 30 % respecto
al día anterior. Devuelve una sola fila con el número de caídas (la condición de la alerta sería `caidas > 0`).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`lag` por canal da las ventas del día anterior; la alerta solo necesita un número en una fila para evaluar la
condición. En el producto, la alerta se programa (por ejemplo, cada mañana) y notifica a un destino.
</details>""")
nb.code('''
display(spark.sql(f"""
    SELECT count_if(ventas < 0.7 * anterior) AS caidas
    FROM (SELECT canal, fecha, ventas,
                 lag(ventas) OVER (PARTITION BY canal ORDER BY fecha) AS anterior
          FROM {VD})"""))
''')

nb.md("Limpieza: borramos la vista y las tablas del bloque.")
nb.code('''
spark.sql(f"DROP VIEW IF EXISTS {VD}")
for t in [TPE, TIT, TCL, TPR, TTI]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Objetos del Bloque 12 eliminados")
''')

nb.md("""
## 11. Resumen

* Databricks SQL = SQL warehouses + editor + historial + dashboards + alertas + Genie.
* Warehouses: serverless (recomendado), pro, classic; tamaño (velocidad), clústeres (concurrencia), auto stop.
* Parámetros `:param` (seguros frente a inyección), `IDENTIFIER`, variables (`DECLARE`/`SET VAR`),
  `EXECUTE IMMEDIATE` y SQL scripting (`BEGIN ... END`).
* Cachés de resultados y de disco; historial y perfil de consultas.
* Dashboards de AI/BI y alertas (consulta + condición + horario + destino).

**Siguiente:** `B12_guia_teorica.pdf` → `B12_ejercicios.ipynb` → `B12_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
