"""Construye la guía teórica en PDF del Bloque 10 (limpieza bronce → plata)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_10 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_bronce_plata" / "B10_guia_teorica.pdf"
SQLREF = DBX + "sql/language-manual/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 10<br/>Limpieza bronce → plata", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B10_teoria_bronce_plata</b>. Cubre los objetivos 3.1 (limpieza bronce → "
            "plata), 3.2 (joins y uniones), 3.3 (columnas, filas y estructura) y 3.4 (deduplicar)."))

el.append(P("1. De bronce a plata", "h1"))
el.append(figura(fig["flujo"], "Figura 1. El camino de bronce a plata, con cuarentena.", 16))
el += tabla(["", "Bronce", "Plata"], [
    ["Contenido", "Tal como llega + metadatos", "Limpio, tipado, sin duplicados"],
    ["Esquema", "Flexible (texto, VARIANT)", "Explícito y validado"],
    ["Calidad", "Sin reglas", "Reglas; errores a cuarentena"],
], anchos=[1.4, 2.3, 2.3])
el.append(P("Bronce nunca se corrige: es la copia fiel para auditar y reprocesar" +
            L("Medallion architecture", DBX + "lakehouse/medallion") + "."))

el.append(P("2. Perfilar", "h1"))
el.append(codigo('''
df.summary("count", "min", "max").show()
df.select([F.count_if(F.col(c).isNull()).alias(c) for c in df.columns])
SELECT count(*), count(email), count(DISTINCT id), count_if(edad IS NULL) FROM t;
'''))
el.append(caja("alerta", "count(columna) ignora los NULL; count(*) cuenta todas las filas."))

el.append(SALTO())
el.append(P("3. Texto, tipos, fechas y nulos", "h1"))
el += tabla(["Necesidad", "Función"], [
    ["Espacios y mayúsculas", "trim · lower · upper · initcap"],
    ["Texto a número sin error", "try_cast(x AS INT)"],
    ["Texto a fecha tolerante", "to_date(try_to_timestamp(x, 'dd/MM/yyyy'))"],
    ["Varios formatos", "coalesce(formato_1, formato_2)"],
    ["Primer no nulo / vacío a NULL", "coalesce · nvl · nullif(x, '')"],
    ["Rellenar / quitar nulos", "fillna({...}) · dropna(subset=[...])"],
    ["Reglas", "CASE WHEN · F.when().otherwise()"],
], anchos=[2.4, 3.6])
el.append(P("Con el modo ANSI (serverless) CAST('abc' AS INT) falla: en limpieza se usan las funciones try_" +
            L("ANSI compliance", SQLREF + "sql-ref-ansi-compliance") + ". Cualquier comparación con NULL da NULL "
            "(falso en un WHERE)" + L("NULL semantics", SQLREF + "sql-ref-null-semantics") + "."))

el.append(P("4. Duplicados", "h1"))
el.append(codigo('''
df.distinct()                                   -- filas idénticas
df.dropDuplicates(["id"])                       -- una por clave (cualquiera)
SELECT * FROM t                                 -- la más reciente por clave
QUALIFY row_number() OVER (PARTITION BY id ORDER BY fecha DESC) = 1;
'''))

el.append(SALTO())
el.append(P("5. Joins", "h1"))
el.append(figura(fig["joins"], "Figura 2. Tipos de join (A = izquierda, B = derecha).", 16))
el += lista([
    "<b>LEFT ANTI</b>: huérfanos y claves inválidas. <b>LEFT SEMI</b>: equivale a EXISTS.",
    "<b>Null-safe</b>: a.k <=> b.k (SQL) o a.k.eqNullSafe(b.k): NULL coincide con NULL" +
    L("JOIN", SQLREF + "sql-ref-syntax-qry-select-join") + ".",
    "<b>Broadcast</b>: F.broadcast(df) o /*+ BROADCAST(t) */ copia la tabla pequeña a todos los nodos y evita el "
    "shuffle de la grande.",
    "<b>CROSS JOIN</b>: todas las combinaciones (calendarios); el tamaño es filas_A × filas_B.",
])
el.append(caja("mal", "Una clave repetida en la dimensión multiplica las filas del join y duplica las sumas."))

el.append(P("6. Uniones y conjuntos", "h1"))
el += tabla(["Operación", "Qué hace"], [
    ["UNION ALL / union()", "Apila por posición, con repetidos"],
    ["UNION", "Apila y quita repetidos"],
    ["unionByName(..., allowMissingColumns=True)", "Apila por nombre; NULL en lo que falta"],
    ["INTERSECT / EXCEPT", "Comunes / del primero que no están en el segundo"],
], anchos=[3.0, 3.0])

el.append(SALTO())
el.append(P("7. Estructura de las tablas", "h1"))
el.append(codigo('''
ALTER TABLE t ADD COLUMNS (canal_norm STRING COMMENT 'canal en minúsculas');
ALTER TABLE t ALTER COLUMN edad SET NOT NULL;
ALTER TABLE t RENAME COLUMN segmento TO nivel;      -- requiere column mapping
ALTER TABLE t DROP COLUMN _archivo;                 -- requiere column mapping
'''))
el.append(P("Renombrar o borrar sin reescribir requiere 'delta.columnMapping.mode' = 'name'" +
            L("ALTER TABLE", SQLREF + "sql-ref-syntax-ddl-alter-table") + ". En DataFrames: withColumn(s), "
            "withColumnRenamed, withColumnsRenamed, drop, selectExpr."))

el.append(P("8. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Perfilar antes de limpiar · funciones try_ · row_number con un orden claro · cuarentena en "
                       "lugar de borrar · unionByName · broadcast de dimensiones pequeñas."))
el.append(caja("mal", "= NULL · dropDuplicates sin pensar qué fila queda · claves repetidas en la dimensión · "
                      "corregir bronce."))
el.append(caja("examen", "<=> null-safe · LEFT ANTI / SEMI · CROSS · BROADCAST · UNION vs UNION ALL · try_cast · "
                         "QUALIFY."))

el.append(SALTO())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Perfilado", "Data profiling", "Estadísticas para conocer los datos"],
    ["Cuarentena", "Quarantine", "Tabla con los registros que fallan reglas"],
    ["Deduplicar", "Deduplicate", "Quitar repetidos"],
    ["Igualdad segura con nulos", "Null-safe equality", "NULL <=> NULL es verdadero"],
    ["Unión por nombre", "Union by name", "Apilar emparejando columnas por nombre"],
    ["Difusión", "Broadcast", "Copiar una tabla pequeña a todos los nodos"],
], anchos=[2.1, 2.0, 1.9])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Medallion architecture</i>. " + LK("docs.databricks.com", DBX + "lakehouse/medallion"),
    "Databricks. <i>JOIN</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-syntax-qry-select-join"),
    "Databricks. <i>NULL semantics</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-null-semantics"),
    "Databricks. <i>QUALIFY clause</i>. " + LK("docs.databricks.com", SQLREF + "sql-ref-syntax-qry-select-qualify"),
])

construir(DESTINO, el, "Bloque 10 - Limpieza bronce a plata", "Bloque 10 · Limpieza bronce → plata")
