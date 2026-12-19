"""Construye la guía teórica en PDF del Bloque 18 (Query Profile, Spark UI y caché)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_18 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(18) / "B18_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 18<br/>Query Profile, Spark UI y caché",
              "Diagnóstico, planes, pruning, joins, AQE, sesgo, spill y caché",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B18_teoria_optimizacion_consultas</b>, que lee planes con explain(), compara "
            "estrategias de join, mide el efecto de AQE y reparte una clave caliente con salting. Cubre los objetivos "
            "5.3, 5.5 y 8.1."))

el.append(P("1. Un método de diagnóstico", "h1"))
el.append(figura(fig["diagnostico"], "Figura 1. Cinco preguntas antes de cambiar nada.", 16))
el += tabla(["Síntoma", "Causa", "Solución"], [
    ["Se leen casi todos los archivos", "Sin pruning", "Liquid clustering, estadísticas, filtros sin funciones"],
    ["Mucho shuffle en un join", "Sort-merge con tabla pequeña", "Broadcast"],
    ["Una tarea tarda 50× la mediana", "Sesgo", "AQE skew join, separar la clave, salting"],
    ["Spill (Disk) alto", "Particiones grandes", "Más particiones, más memoria, filtrar antes"],
    ["Miles de tareas de milisegundos", "Demasiadas particiones", "AQE coalesce, OPTIMIZE"],
], anchos=[2.3, 2.0, 2.7])

el.append(SALTO())
el.append(P("2. Leer un plan", "h1"))
el.append(codigo('''
EXPLAIN FORMATTED SELECT id_cliente, SUM(monto) FROM ventas
WHERE fecha >= '2026-06-01' GROUP BY id_cliente;
-- Scan ... PushedFilters: [IsNotNull(fecha), GreaterThanOrEqual(fecha,2026-06-01)]
-- HashAggregate (parcial) -> Exchange hashpartitioning -> HashAggregate (final)
'''))
el += lista([
    "Se lee de abajo arriba. Exchange = shuffle; BroadcastExchange = broadcast" +
    L("EXPLAIN", DBX + "sql/language-manual/sql-ref-syntax-qry-explain") + ".",
    "AdaptiveSparkPlan isFinalPlan=false: el plan definitivo se decide al ejecutar (Query Profile / Spark UI).",
    "year(fecha) = 2026 solo empuja IsNotNull(fecha): usa fecha BETWEEN para no romper el pruning.",
])
el.append(P("En el notebook: los mismos datos en 12 archivos; desordenados, un día está en los 12; ordenados por "
            "fecha, en 1."))

el.append(P("3. Estrategias de join", "h1"))
el.append(figura(fig["joins"], "Figura 2. Broadcast evita mover la tabla grande; sort-merge mueve ambas.", 16))
el += tabla(["Estrategia", "Cuándo", "Pista"], [
    ["Broadcast hash", "Un lado pequeño (< autoBroadcastJoinThreshold, 10 MB en Spark)", "BROADCAST(t)"],
    ["Sort-merge", "Dos tablas grandes (por defecto)", "SHUFFLE_MERGE(t)"],
    ["Shuffle hash", "Un lado mediano, sin ordenar", "SHUFFLE_HASH(t)"],
    ["Broadcast nested loop", "Sin igualdad: evitar", "—"],
], anchos=[1.7, 3.4, 1.6])
el.append(codigo('''
SELECT /*+ BROADCAST(c) */ c.ciudad, SUM(v.monto)
FROM ventas v JOIN clientes c USING (id_cliente) GROUP BY c.ciudad;
'''))
el.append(P("Forzar broadcast sobre tablas grandes provoca errores de memoria" +
            L("Join hints", DBX + "sql/language-manual/sql-ref-syntax-qry-select-hints") + "."))

el.append(SALTO())
el.append(P("4. Shuffle y AQE", "h1"))
el += lista([
    "spark.sql.shuffle.partitions (200 por defecto; auto en Databricks) fija las particiones de shuffle.",
    "AQE (activo por defecto) usa tamaños reales: coalesce de particiones, cambio a broadcast y skew join" +
    L("AQE", DBX + "optimizations/aqe") + ".",
    "En el notebook: sin AQE, 200 particiones de 32-74 filas; con AQE, 1.",
])
el.append(P("5. Sesgo y spill", "h1"))
el.append(figura(fig["sesgo"], "Figura 3. El cliente 0 tiene la mitad de las filas; el salting la reparte.", 16))
el += lista([
    "Sesgo: una tarea mucho más lenta que la mediana (Spark UI: max frente a mediana de duración o shuffle read).",
    "Soluciones: AQE skew join → filtrar NULL → separar la clave caliente → salting (agregar en dos pasos).",
    "Spill: la partición no cabe en memoria y se escribe a disco. Más particiones, menos datos o más memoria.",
])
el.append(P("6. Caché", "h1"))
el += tabla(["", "Caché de disco", "Caché de Spark (cache/persist)"], [
    ["Guarda", "Copias locales de archivos Parquet", "Resultado de un DataFrame"],
    ["Activación", "Automática (warehouses, serverless, instancias compatibles)", "Manual"],
    ["Cambios en la tabla", "Se detectan", "No: datos viejos"],
    ["Serverless", "Sí", "No"],
], anchos=[1.5, 2.8, 2.7])
el.append(P("Los SQL warehouses añaden caché de resultados" + L("Disk cache", DBX + "optimizations/disk-cache") + "."))

el.append(P("7. Herramientas", "h1"))
el += lista([
    "Query Profile: tiempo, filas, files read/pruned, bytes, spill y shuffle por operador" +
    L("Query profile", DBX + "sql/user/queries/query-profile") + ".",
    "Spark UI: Jobs → Stages (mín/mediana/máx, shuffle, spill) → SQL/DataFrame → Executors → Storage.",
    "Logs del driver y ejecutores, event log del cluster y cluster log delivery.",
    "system.query.history: executed_by, total_duration_ms, read_bytes.",
])
el.append(caja("examen", "Exchange = shuffle · broadcast bajo el umbral y pistas · AQE coalesce/broadcast/skew · skew = "
                         "una tarea lenta · spill = no cabe en memoria · disk cache automática; cache() no en serverless."))
el.append(caja("bien", "Medir primero · filtros sin funciones · AQE activo · broadcast solo para tablas pequeñas."))
el.append(caja("mal", "Escalar sin diagnosticar · cache() por costumbre · BROADCAST de tablas grandes · collect() masivo."))
el += seccion_casos_pdf(18, 8)

el.append(SALTO())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Barajado", "Shuffle", "Redistribución de datos por clave entre ejecutores"],
    ["Sesgo", "Skew", "Una clave con muchas más filas que las demás"],
    ["Desbordamiento", "Spill", "Escritura a disco cuando no cabe en memoria"],
    ["Poda", "Pruning", "Saltar archivos o particiones que no pueden tener datos"],
    ["Ejecución adaptativa", "Adaptive Query Execution", "Reoptimización con tamaños reales"],
    ["Sal", "Salting", "Sufijo aleatorio para repartir una clave caliente"],
], anchos=[1.8, 2.0, 2.6])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Diagnose cost and performance issues using the Spark UI</i>. " +
    LK("docs.databricks.com", DBX + "optimizations/spark-ui-guide/"),
    "Databricks. <i>Adaptive query execution</i>. " + LK("docs.databricks.com", DBX + "optimizations/aqe"),
    "Databricks. <i>Query profile</i>. " + LK("docs.databricks.com", DBX + "sql/user/queries/query-profile"),
    "Databricks. <i>Optimize performance with caching</i>. " + LK("docs.databricks.com", DBX + "optimizations/disk-cache"),
])

construir(DESTINO, el, "Bloque 18 - Query Profile, Spark UI y caché", "Bloque 18 · Query Profile, Spark UI y caché")
