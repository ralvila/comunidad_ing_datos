"""Construye el notebook de teoría del Bloque 7 · VARIANT y funciones de IA."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B07
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 7
nb = Notebook()
SQL = DBX + "sql/language-manual/"
cabecera(nb, N, "3 horas", [
    "Guardar datos semiestructurados con el tipo **`VARIANT`** y saber cuándo preferirlo a `STRING` o `STRUCT`.",
    "Consultar `VARIANT` con la sintaxis **`:`**, `variant_get` y `try_variant_get`, y convertir con `::`.",
    "Explorar estructuras desconocidas con `schema_of_variant(_agg)` y desanidar con `variant_explode`.",
    "Pasar de `VARIANT` (bronce) a columnas tipadas (plata).",
    "Enriquecer datos con **funciones de IA** (`ai_classify`, `ai_extract`, `ai_mask`, `ai_query`) con criterio de costo.",
], [
    "Preparación del entorno",
    "¿Qué es VARIANT?",
    "De texto a VARIANT: parse_json y try_parse_json",
    "Consultar VARIANT",
    "Explorar y desanidar",
    "De bronce VARIANT a plata tipada",
    "Funciones de IA",
    "ai_query y el costo de la IA en lotes",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b07", PREP_B07, """
La preparación guarda en `CRUDOS` 31 eventos JSON **como texto**: visitas, compras (con un arreglo de `items`) y
reseñas (con texto libre). No todos traen los mismos campos: el dispositivo falta en algunos, un evento trae un
`cupon` nuevo, un precio llega como texto (`"12.5"`) y el último JSON está **roto**.
""")

# 2
nb.md(f"""
## 2. ¿Qué es VARIANT?

`VARIANT` es un tipo de columna que guarda **cualquier valor semiestructurado** (objetos, arreglos, números,
textos) en un formato binario eficiente, sin fijar un esquema{sup(1)}.

| Opción | Esquema | Lectura de un campo | Cambios de forma | Cuándo |
|---|---|---|---|---|
| `STRING` con JSON | Ninguno | Se vuelve a parsear el texto **en cada consulta** | Sin problema | Solo para guardar tal cual |
| `STRUCT` | Fijo | Rápida (columnar) | Hay que evolucionar el esquema | Forma estable y conocida |
| `VARIANT` | Flexible | Rápida (binario + *shredding*) | Sin problema | Forma cambiante o desconocida (bronce, eventos, APIs) |

> 🎯 Databricks recomienda `VARIANT` sobre JSON en `STRING` para datos semiestructurados: es más rápido de consultar
> y conserva la flexibilidad. En Databricks, el *shredding* guarda los campos frecuentes como columnas internas para
> leerlos casi tan rápido como un `STRUCT`.
""" + refs([(1, "Query variant data", DBX + "semi-structured/variant")]))

# 3
nb.md(f"""
## 3. De texto a VARIANT: `parse_json` y `try_parse_json`

* `parse_json(texto)` falla si un JSON está mal formado.
* `try_parse_json(texto)` devuelve `NULL` en ese caso: ideal para bronce, donde un registro roto no debe parar la carga
  (y se envía a cuarentena).
* Con Auto Loader o `read_files`, la opción `singleVariantColumn` carga cada registro JSON completo en una columna
  `VARIANT`{sup(2)}.
""" + refs([(2, "Ingest data as semi-structured variant type", DBX + "ingestion/variant")]))
nb.code('''
EVENTOS = tabla("b07_eventos")
try:
    spark.sql(f"SELECT parse_json(json) FROM {CRUDOS}").collect()
except Exception as e:
    print("❌ parse_json con un JSON roto:", error_corto(e))
spark.sql(f"""CREATE OR REPLACE TABLE {EVENTOS} AS
              SELECT id_fila, try_parse_json(json) AS datos FROM {CRUDOS}""")
print("Filas:", spark.table(EVENTOS).count(), "| JSON rotos:", spark.table(EVENTOS).filter("datos IS NULL").count())
spark.sql(f"DESCRIBE {EVENTOS}").show()
''')
casos(nb, N, "variant")

# 4
nb.md(f"""
## 4. Consultar VARIANT

| Expresión | Resultado |
|---|---|
| `datos:usuario.pais` | `VARIANT` con el país (sintaxis `:` de Databricks) |
| `datos:items[0].sku` | Primer elemento de un arreglo |
| `datos:usuario.pais::string` | Conversión a `STRING` (falla si no se puede convertir) |
| `variant_get(datos, '$.usuario.pais', 'string')` | Lo mismo, con ruta JSONPath (también en Spark OSS) |
| `try_variant_get(datos, '$.items[0].precio', 'double')` | `NULL` si no se puede convertir |
| `is_variant_null(v)` | Distingue el `null` de JSON del `NULL` de SQL |

Un campo que **no existe** devuelve `NULL` (no es un error): por eso `VARIANT` tolera bien los cambios de forma{sup(3)}.
""" + refs([(3, "variant_get function", SQL + "functions/variant_get")]))
nb.code('''
if EN_DATABRICKS:
    spark.sql(f"""SELECT id_fila, datos:tipo::string AS tipo, datos:usuario.pais::string AS pais,
                         datos:dispositivo.so::string AS so, datos:items[0].sku::string AS primer_sku
                  FROM {EVENTOS} ORDER BY id_fila LIMIT 6""").show()
# Forma portable (también en Spark OSS): variant_get con rutas JSONPath
spark.sql(f"""SELECT id_fila, variant_get(datos, '$.tipo', 'string') AS tipo,
                     variant_get(datos, '$.usuario.pais', 'string') AS pais,
                     variant_get(datos, '$.dispositivo.so', 'string') AS so,
                     variant_get(datos, '$.items[0].sku', 'string') AS primer_sku
              FROM {EVENTOS} ORDER BY id_fila LIMIT 6""").show()
''')
nb.md("""
El evento 4 no tiene dispositivo y los que no son compras no tienen `items`: ambos dan `NULL` sin error. Ahora, el
precio que llegó como texto:
""")
nb.code('''
spark.sql(f"""SELECT id_fila,
                     variant_get(datos, '$.items[0].precio', 'string') AS como_texto,
                     try_variant_get(datos, '$.items[0].precio', 'double') AS como_double
              FROM {EVENTOS} WHERE id_fila IN (2, 7)""").show()
try:
    spark.sql(f"SELECT variant_get(datos, '$.usuario', 'int') FROM {EVENTOS}").collect()
except Exception as e:
    print("❌ variant_get de un objeto a INT:", error_corto(e), "→ usa try_variant_get si puede pasar")
''')
nb.md("""
El texto `"12.5"` **sí** se convierte a `double` (las conversiones entre texto y número funcionan como un `CAST`).
Lo que no se puede convertir, como un objeto a `INT`, falla con `variant_get` y da `NULL` con `try_variant_get`.
""")

# 5
nb.md(f"""
## 5. Explorar y desanidar

* `schema_of_variant(v)`: el esquema de **un** valor.
* `schema_of_variant_agg(v)`: el esquema que abarca **todas** las filas (descubrir la forma de un bronce
  desconocido); un campo con tipos distintos aparece como `VARIANT`.
* `variant_explode(v)` (función de tabla, con `LATERAL`): una fila por elemento de un arreglo o por campo de un
  objeto, con columnas `pos`, `key` y `value`{sup(4)}.
""" + refs([(4, "variant_explode table-valued function", SQL + "functions/variant_explode")]))
nb.code('''
print(spark.sql(f"SELECT schema_of_variant_agg(datos) AS esquema FROM {EVENTOS}").first()["esquema"])
ITEMS = tabla("b07_compras_items")
spark.sql(f"""CREATE OR REPLACE TABLE {ITEMS} AS
SELECT e.id_fila, i.pos,
       variant_get(i.value, '$.sku', 'string')     AS sku,
       try_variant_get(i.value, '$.precio', 'double') AS precio,
       variant_get(i.value, '$.cantidad', 'int')   AS cantidad
FROM {EVENTOS} e, LATERAL variant_explode(variant_get(e.datos, '$.items', 'variant')) AS i""")
spark.table(ITEMS).orderBy("id_fila", "pos").show(6)
print("Líneas de compra:", spark.table(ITEMS).count())
''')
nb.md("""
En el esquema agregado, `precio` aparece como `VARIANT` porque llega con dos tipos (número y texto) y `cupon` aparece
aunque solo lo trae un evento. En Databricks puedes escribir `variant_explode(e.datos:items)`.
""")

# 6
nb.md("""
## 6. De bronce VARIANT a plata tipada

El patrón habitual:

* **Bronce**: el registro completo como `VARIANT` (no se pierde nada aunque cambie la forma).
* **Plata**: los campos estables y consultados a menudo, **extraídos y tipados** (`id`, `tipo`, `ts`, `pais`...),
  más una columna `VARIANT` con el resto (`extras`) para campos raros o nuevos.
* **Calidad**: los que no se pueden convertir (`try_*` = `NULL`) se cuentan o se mandan a cuarentena (Bloque 3).
""")
nb.code('''
PLATA = tabla("b07_eventos_plata")
spark.sql(f"""CREATE OR REPLACE TABLE {PLATA} AS
SELECT variant_get(datos, '$.id', 'int')                      AS id_evento,
       variant_get(datos, '$.tipo', 'string')                 AS tipo,
       try_variant_get(datos, '$.ts', 'timestamp')            AS ts,
       variant_get(datos, '$.usuario.id', 'int')              AS id_usuario,
       variant_get(datos, '$.usuario.pais', 'string')         AS pais,
       variant_get(datos, '$.dispositivo.so', 'string')       AS so,
       variant_get(datos, '$.estrellas', 'int')               AS estrellas,
       variant_get(datos, '$.texto', 'string')                AS texto,
       datos                                                  AS extras
FROM {EVENTOS} WHERE datos IS NOT NULL""")
spark.table(PLATA).groupBy("tipo").count().orderBy("tipo").show()
spark.sql(f"DESCRIBE {PLATA}").show()
''')
casos(nb, N, "plata")

# 7
nb.md(f"""
## 7. Funciones de IA

Databricks ofrece funciones SQL que llaman a modelos de lenguaje alojados, sin gestionar *endpoints*{sup(5)}:

| Función | Para qué | Ejemplo |
|---|---|---|
| `ai_classify(texto, array('a', 'b'))` | Clasificar en etiquetas fijas | Enrutar reseñas a `envío`, `pago`, `producto`, `app` |
| `ai_extract(texto, array('producto', 'fecha'))` | Extraer entidades o campos | Producto y número de pedido de un correo |
| `ai_mask(texto, array('email', 'phone'))` | Ocultar datos personales | Reseñas sin correos ni teléfonos antes de compartirlas |
| `ai_analyze_sentiment(texto)` | Sentimiento | `positive`, `negative`, `neutral`, `mixed` |
| `ai_summarize`, `ai_translate`, `ai_fix_grammar` | Resumir, traducir, corregir | |
| `ai_query(endpoint, prompt, ...)` | Cualquier modelo o *prompt* propio | Respuesta estructurada en JSON |

Las versiones más nuevas de `ai_classify`, `ai_extract` y `ai_mask` se piden con `map('version', ...)` y devuelven
un **`VARIANT`** con la respuesta, los errores y metadatos: se leen justo con lo aprendido en este bloque
(`resultado:response...`).

> ⚠️ En local no hay modelos: la celda siguiente registra **simulaciones** con reglas simples y los mismos nombres,
> para que el SQL sea idéntico. En Databricks se usan las funciones reales.
""" + refs([(5, "AI Functions on Databricks", DBX + "large-language-models/ai-functions")]))
nb.code('''
if not EN_DATABRICKS:
    import re

    def _clasificar(texto, etiquetas):
        reglas = {"envío": ["envío", "caja", "llegó"], "pago": ["factura", "cobro", "reembolso"],
                  "app": ["app", "sesión", "error"], "producto": ["producto", "calidad", "funciona"]}
        t = (texto or "").lower()
        for etiqueta in etiquetas:
            if any(p in t for p in reglas.get(etiqueta, [])):
                return etiqueta
        return etiquetas[-1]

    def _enmascarar(texto, etiquetas):
        texto = re.sub(r"[\\w.]+@[\\w.]+", "[MASKED]", texto or "")
        return re.sub(r"\\b\\d{3} \\d{3} \\d{4}\\b", "[MASKED]", texto)

    def _sentimiento(texto):
        t = (texto or "").lower()
        return "positive" if any(p in t for p in ("excelente", "buena", "recomiendo")) else "negative"

    spark.udf.register("ai_classify", _clasificar)
    spark.udf.register("ai_mask", _enmascarar)
    spark.udf.register("ai_analyze_sentiment", _sentimiento)
    print("⚠️ Simulación local de ai_classify, ai_mask y ai_analyze_sentiment (reglas, no un modelo)")
''')
nb.code('''
RESENAS = tabla("b07_resenas")
spark.sql(f"""CREATE OR REPLACE TABLE {RESENAS} AS
SELECT id_evento, estrellas, texto,
       ai_classify(texto, array('envío', 'pago', 'app', 'producto'))   AS tema,
       ai_analyze_sentiment(texto)                                     AS sentimiento,
       ai_mask(texto, array('email', 'phone'))                         AS texto_sin_pii
FROM {PLATA} WHERE tipo = 'reseña'""")
spark.table(RESENAS).select("id_evento", "tema", "sentimiento", "texto_sin_pii").orderBy("id_evento").show(10, truncate=60)
''')
casos(nb, N, "ia")

# 8
nb.md("""
## 8. `ai_query` y el costo de la IA en lotes

```sql
SELECT id_evento,
       ai_query('system.ai.<modelo>',
                'Devuelve JSON con "motivo" y "urgencia" (alta|media|baja) para: ' || texto,
                responseFormat => '{"type": "json_object"}',
                failOnError    => false)            AS respuesta   -- STRUCT<response, errorMessage>
FROM resenas
```

Reglas para producción:

* **Prefiere la función específica** (`ai_classify`, `ai_extract`...) a `ai_query`: es más simple y barata.
* **`failOnError => false`** en lotes: una fila con error no tumba la consulta; revisa `errorMessage`.
* **Procesa solo lo nuevo**: en una *streaming table* o con CDF, para no volver a pagar por filas ya enriquecidas.
* **Filtra antes**: llama al modelo solo para las filas que lo necesitan (p. ej. reseñas de 1 o 2 estrellas).
* **Guarda el resultado** en una tabla: no lo recalcules en cada consulta del tablero.
* El usuario necesita permiso para consultar el modelo (`EXECUTE` en el servicio o `CAN QUERY` en el endpoint).
""")
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql(f"""SELECT id_evento, ai_query('system.ai.meta-llama-3-3-70b-instruct',
                        'Resume en 5 palabras: ' || texto, failOnError => false) AS r
                      FROM {RESENAS} LIMIT 2""").show(truncate=80)
    except Exception as e:
        print("ai_query no está disponible en este workspace:", error_corto(e))
else:
    print("ai_query necesita Databricks: en local solo mostramos el SQL de la celda anterior.")
''')

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Bronce semiestructurado en `VARIANT` con `try_parse_json` (o `singleVariantColumn`).
* Plata con campos estables tipados y una columna `VARIANT` de extras.
* `try_variant_get` cuando un tipo puede variar; contar los `NULL` resultantes.
* Funciones de IA específicas, solo sobre filas nuevas y filtradas, con `failOnError => false`.

**❌ Malas prácticas**

* JSON en `STRING` consultado con `get_json_object` en cada consulta de un tablero.
* `STRUCT` rígido para una API que añade campos cada semana.
* `ai_query` sobre toda la tabla en cada ejecución (costo que crece sin aportar nada).
* Mandar datos personales a un modelo sin necesidad: enmascara primero.

**🎯 Tips para el examen**

* `v:campo.sub[0]::tipo` en Databricks; `variant_get(v, '$.ruta', 'tipo')` es la forma funcional.
* Campo inexistente → `NULL`; conversión imposible → error con `variant_get`/`::`, `NULL` con `try_variant_get`.
* `schema_of_variant_agg` descubre el esquema de todas las filas.
* `variant_explode` + `LATERAL` desanida arreglos u objetos.
* `failOnError => false` devuelve un `STRUCT` con `response` y `errorMessage`.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Eventos por país y tipo", """
Cuenta los eventos válidos por país y tipo directamente sobre `EVENTOS` (la tabla `VARIANT`).
""", """
`variant_get` (o `:` en Databricks) dentro del `GROUP BY`. No hace falta crear la tabla de plata para explorar.
""", '''
spark.sql(f"""SELECT variant_get(datos, '$.usuario.pais', 'string') AS pais,
                     variant_get(datos, '$.tipo', 'string') AS tipo, COUNT(*) AS eventos
              FROM {EVENTOS} WHERE datos IS NOT NULL GROUP BY ALL ORDER BY pais, tipo""").show()
''')
resuelto(nb, "🟡", 2, "Importe de cada compra", """
Calcula el importe total de cada compra (`Σ precio × cantidad` de sus `items`) y la compra más grande.
""", """
Desanidar con `variant_explode` (ya está en `ITEMS`), multiplicar y agrupar. Con `try_variant_get`, el precio en texto
se convirtió bien; si no se pudiera, la línea daría `NULL` y habría que vigilarla.
""", '''
compras = spark.table(ITEMS).groupBy("id_fila").agg(F.round(F.sum(F.col("precio") * F.col("cantidad")), 2).alias("importe"))
compras.orderBy(F.desc("importe")).show(3)
print("Líneas con precio no convertible:", spark.table(ITEMS).filter("precio IS NULL").count())
''')
resuelto(nb, "🔴", 3, "Detectar campos nuevos", """
Encuentra qué claves de primer nivel aparecen en **menos del 10 %** de los eventos: candidatas a quedarse en `extras`.
""", """
`variant_explode` sobre el objeto completo devuelve una fila por clave; contar eventos por clave y comparar con el
total.
""", '''
total = spark.table(EVENTOS).filter("datos IS NOT NULL").count()
claves = spark.sql(f"""SELECT k.key AS clave, COUNT(*) AS eventos
                       FROM {EVENTOS} e, LATERAL variant_explode(e.datos) AS k GROUP BY k.key""")
claves.withColumn("pct", F.round(100 * F.col("eventos") / total, 1)).orderBy("pct").show()
''')
resuelto(nb, "🟣", 4, "Enriquecer solo lo necesario", """
Clasifica el tema **solo** de las reseñas con 1 o 2 estrellas y cuenta cuántas llamadas al modelo te ahorras frente a
clasificar todas.
""", """
Filtrar antes de llamar a la función de IA. En una tabla de millones de filas, esta decisión es la mayor palanca de
costo.
""", '''
todas = spark.table(PLATA).filter("tipo = 'reseña'")
malas = todas.filter("estrellas <= 2")
malas.selectExpr("id_evento", "estrellas", "ai_classify(texto, array('envío', 'pago', 'app', 'producto')) AS tema").show()
print("Llamadas al modelo:", malas.count(), "en lugar de", todas.count())
''')

nb.md("Limpieza:")
nb.code('''
limpiar_bloque()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "`VARIANT`: flexible como el JSON y rápido como una columna; mejor que JSON en `STRING`.",
    "`try_parse_json` en bronce; `:`/`variant_get` para leer; `try_variant_get` cuando el tipo puede variar.",
    "`schema_of_variant_agg` para descubrir, `variant_explode` + `LATERAL` para desanidar.",
    "Plata: campos estables tipados + `VARIANT` de extras.",
    "IA: función específica, solo filas nuevas y filtradas, `failOnError => false`, resultado guardado.",
])
nb.guardar(notebook_teoria(N))
