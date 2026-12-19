"""Construye el notebook de teoría del Bloque 23 · Privacidad, PII y gobierno de metadatos."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B23
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 23
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Distinguir **anonimización** y **seudonimización** y elegir la técnica adecuada.",
    "Aplicar **hash con sal**, **tokenización**, **supresión** y **generalización**, y medir el **k-anonimato**.",
    "**Detectar y enmascarar PII** con reglas, `ai_mask` y la clasificación de datos, en lotes y en streaming.",
    "Atender el **derecho al olvido** en tablas Delta.",
    "Documentar y gobernar los datos con **comentarios** y **etiquetas** de Unity Catalog.",
], [
    "Preparación del entorno",
    "Anonimizar o seudonimizar",
    "Hash con sal y tokenización",
    "Supresión, generalización y k-anonimato",
    "Detección y enmascaramiento de PII",
    "PII en streaming",
    "Derecho al olvido",
    "Comentarios y etiquetas",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b23", PREP_B23, """
La preparación crea `clientes` (8 personas con email, teléfono, cédula, edad, código postal y un diagnóstico) y las
herramientas del bloque: `hash_con_sal`, `tokenizar` / `detokenizar` (con una bóveda de tokens en una tabla),
`PATRONES`, `detectar` y `enmascarar_texto` (reglas), `k_anonimato`, y `escribir_mensajes` + `procesar_stream` para
enmascarar mensajes de soporte en streaming.

La **sal** del hash debería venir de un secreto (`dbutils.secrets`); en local se usa un valor de demostración.
""")

# 2
nb.md(f"""
## 2. Anonimizar o seudonimizar

| | Seudonimización | Anonimización |
|---|---|---|
| Qué hace | Sustituye identificadores por seudónimos | Elimina la posibilidad de identificar a la persona |
| ¿Reversible? | Sí, con información adicional (sal, bóveda) | No |
| ¿Sigue siendo dato personal? | **Sí** (GDPR, Ley 1581 en Colombia…) | No |
| Permite unir tablas por persona | Sí | No (o solo agregados) |
| Técnicas | Hash con sal, tokenización, cifrado | Supresión, generalización, agregación, ruido |

Clasifica cada columna antes de decidir{sup(1)}:

* **Identificadores directos**: nombre, email, teléfono, cédula → seudonimizar o suprimir.
* **Cuasi-identificadores**: edad, código postal, ciudad, fecha de nacimiento → combinados identifican: generalizar.
* **Atributos sensibles**: salud, religión, ingresos → proteger con permisos, máscaras o agregación.
""" + refs([(1, "Data privacy best practices", DBX + "lakehouse-architecture/security-compliance-and-privacy/best-practices")]))
nb.code('''
spark.table(T["clientes"]).show(truncate=False)
''')

# 3
nb.md("""
## 3. Hash con sal y tokenización

**Hash con sal**: `sha2(concat(sal, valor), 256)`. El mismo valor da siempre el mismo seudónimo (se puede unir y
contar), pero no se puede revertir sin la sal. **Sin sal**, los dominios pequeños (cédulas, teléfonos) se revierten
calculando el hash de todos los valores posibles.

**Tokenización**: cada valor se sustituye por un token aleatorio o secuencial y la correspondencia se guarda en una
**bóveda** (una tabla con acceso muy restringido). Es reversible para quien tiene acceso a la bóveda, y borrar la
fila de la bóveda "olvida" a la persona en todas las tablas que usan el token.
""")
nb.code('''
seud = (spark.table(T["clientes"])
        .withColumn("id_persona", hash_con_sal("cedula"))
        .drop("nombre", "cedula"))
seud.select("id", F.substring("id_persona", 1, 16).alias("id_persona (16 primeros)"), "ciudad").show(3, truncate=False)

# Sin sal, un atacante calcula los hashes de las cédulas candidatas y encuentra la coincidencia
objetivo = spark.table(T["clientes"]).filter("id = 1").select(F.sha2("cedula", 256).alias("h")).first().h
candidatas = spark.range(1023456780, 1023456800).select(F.col("id").cast("string").alias("cedula"))
print("Sin sal, revertido:", candidatas.filter(F.sha2("cedula", 256) == objetivo).first())
print("Con sal, revertido:", candidatas.filter(F.sha2(F.concat(F.lit("otra-sal"), "cedula"), 256) ==
                                               seud.filter("id = 1").first().id_persona).first())
''')
nb.code('''
tok = tokenizar(spark.table(T["clientes"]).select("id", "email", "ciudad"), "email")
tok.orderBy("id").show(4, truncate=False)
print("Bóveda (acceso restringido):")
spark.table(T["tokens"]).orderBy("token").show(3, truncate=False)
print("Detokenizado:", detokenizar(tok, "email").filter("id = 1").first().email)
''')

# 4
nb.md("""
## 4. Supresión, generalización y k-anonimato

* **Supresión**: quitar la columna o el valor (nombre, email, cédula).
* **Generalización**: hacer el valor menos preciso: edad → rango (`30-39`), código postal → primeros dígitos,
  fecha → mes o año.
* **k-anonimato**: cada combinación de cuasi-identificadores debe repetirse al menos **k** veces, para que nadie sea
  único en el conjunto publicado. Si un grupo tiene una sola persona, quien conozca su edad y código postal sabrá su
  diagnóstico.
""")
nb.code('''
c = spark.table(T["clientes"])
print("k con (edad, cod_postal) originales:", k_anonimato(c, ["edad", "cod_postal"]))
anon = (c.drop("nombre", "email", "telefono", "cedula")
        .withColumn("rango_edad", F.concat((F.floor(F.col("edad") / 20) * 20).cast("int"), F.lit("+")))
        .withColumn("zona", F.substring("cod_postal", 1, 2))
        .drop("edad", "cod_postal"))
print("k con (rango_edad, zona):", k_anonimato(anon, ["rango_edad", "zona"]))
anon.groupBy("rango_edad", "zona").agg(F.count("*").alias("personas"), F.collect_list("diagnostico").alias("diagnosticos")).show(truncate=False)
anon2 = anon.withColumn("rango_edad", F.when(F.col("rango_edad") == "20+", "<40").otherwise("40+")).drop("zona")
print("k con rango_edad (<40 / 40+) y sin zona:", k_anonimato(anon2, ["rango_edad"]))
''')
nb.md("""
Con 8 personas, generalizar edad y código postal todavía deja grupos de una persona (k = 1): quien sepa que Carlos
tiene 52 años y vive en Cali conocería su diagnóstico. Hay que generalizar más (rangos más amplios) o **suprimir** la
zona, a costa de perder detalle: con dos rangos de edad y sin zona, k = 4. Es el compromiso entre privacidad y
utilidad.
""")
casos(nb, N, "tecnica")

# 5
nb.md(f"""
## 5. Detección y enmascaramiento de PII

| Método | Cuándo | Cómo |
|---|---|---|
| **Reglas** (regex) | Formatos fijos: email, teléfono, tarjeta, documento | `regexp_replace`, `rlike` |
| **`ai_mask`** | Entidades en lenguaje natural (nombres, direcciones) | `ai_mask(texto, array('NAME','EMAIL_ADDRESS'), options => map('version','2.0'))`{sup(2)} |
| **Clasificación de datos** | Descubrir columnas sensibles en todo un catálogo | Escaneo incremental que aplica etiquetas `class.*` (por ejemplo `class.email_address`){sup(3)} |

* El orden de las reglas importa: primero lo más específico (una tarjeta contiene números que parecen cédulas).
* `ai_mask` versión 2.0 devuelve un VARIANT con `response` (texto con `[NAME]`, `[EMAIL_ADDRESS]`…); la 1.0 devuelve
  el texto con `[MASKED]`. Requiere DBR 15.4+ o serverless en regiones con AI Functions.
* La clasificación de datos guarda sus resultados en `system.data_classification.results` y desde ahí se pueden crear
  políticas ABAC (Bloque 22) sobre las etiquetas detectadas.
""" + refs([(2, "ai_mask function", DBX + "sql/language-manual/functions/ai_mask"),
            (3, "Data Classification", DBX + "data-governance/unity-catalog/data-classification")]))
nb.code('''
escribir_mensajes(1)
escribir_mensajes(2)
m = spark.table(T["mensajes"])
m.select("id", detectar("texto").alias("pii"), enmascarar_texto("texto").alias("texto")).orderBy("id").show(truncate=False)
''')
nb.code('''
USAR_AI = False   # True en Databricks (región con AI Functions) para probar ai_mask
if EN_DATABRICKS and USAR_AI:
    spark.sql(f"""SELECT id, ai_mask(texto, array('person', 'email', 'phone number')) AS texto
                  FROM {T['mensajes']}""").show(truncate=False)
else:
    print("ai_mask('Hola, soy Laura, mi correo es laura@x.com', array('person', 'email'))")
    print("  → 'Hola, soy [MASKED], mi correo es [MASKED]'   (versión 1.0)")
''')
nb.md("""
Las reglas encuentran email, teléfono, tarjeta y cédula, pero el nombre **"Laura"** sigue en el mensaje 1: para
nombres hace falta `ai_mask` o un modelo de reconocimiento de entidades.
""")
casos(nb, N, "deteccion")

# 6
nb.md("""
## 6. PII en streaming

Lo ideal es enmascarar **en la ingesta**, antes de que el dato llegue a tablas que lee mucha gente. Las mismas
funciones sirven en un `readStream`: cada micro-lote se enmascara al escribir la tabla limpia. En un pipeline
declarativo sería una streaming table con la transformación (y la tabla bronce con acceso restringido).
""")
nb.code('''
spark.sql(f"DELETE FROM {T['mensajes']}")    # empezamos con la fuente vacía
escribir_mensajes(1)
procesar_stream()
print("Tras el lote 1:", spark.table(T["mensajes_limpios"]).count(), "mensajes limpios")
escribir_mensajes(2)
procesar_stream()                             # solo procesa lo nuevo (checkpoint)
spark.table(T["mensajes_limpios"]).orderBy("id").show(truncate=False)
''')

# 7
nb.md(f"""
## 7. Derecho al olvido

Cuando una persona pide que se borren sus datos{sup(4)}:

1. `DELETE FROM tabla WHERE id_persona = ...` en todas las tablas donde aparece (el linaje del Bloque 16 ayuda).
2. Los datos **siguen en versiones anteriores** (time travel) hasta que `VACUUM` borre los archivos tras la retención
   (`delta.deletedFileRetentionDuration`, 7 días por defecto). Con deletion vectors, `REORG TABLE ... APPLY (PURGE)`
   reescribe los archivos antes del `VACUUM`.
3. Revisa el **Change Data Feed** y las copias (clones, tablas compartidas, exportaciones).

Patrón recomendado: los datos personales en una **tabla de identidad** separada y el resto con un seudónimo; olvidar
a alguien es borrar su fila (o su token de la bóveda).
""" + refs([(4, "GDPR and CCPA compliance with Delta Lake", DBX + "security/privacy/gdpr-delta")]))
nb.code('''
t = T["clientes"]
spark.sql(f"DELETE FROM {t} WHERE id = 3")
print("Filas actuales:", spark.table(t).count())
print("¿Sigue en la versión 0?", spark.read.option("versionAsOf", 0).table(t).filter("id = 3").count() == 1)
print("Operaciones:", [r.operation for r in spark.sql(f"DESCRIBE HISTORY {t}").orderBy("version").collect()])
''')
casos(nb, N, "olvido")

# 8
nb.md(f"""
## 8. Comentarios y etiquetas

Los metadatos hacen que los datos se puedan **descubrir** y **gobernar**:

```sql
COMMENT ON TABLE crm.clientes IS 'Clientes activos. Fuente: CRM. Contiene PII.';
ALTER TABLE crm.clientes ALTER COLUMN email COMMENT 'Email del cliente (PII)';
ALTER TABLE crm.clientes SET TAGS ('dominio' = 'clientes', 'sensibilidad' = 'alta');
ALTER TABLE crm.clientes ALTER COLUMN email SET TAGS ('pii' = 'email');
SELECT * FROM system.information_schema.column_tags WHERE tag_name = 'pii';
```

* Los **comentarios** explican qué es el dato; Unity Catalog puede sugerir comentarios generados con IA.
* Las **etiquetas** clasifican (dominio, sensibilidad, PII) y, si son *governed tags*, alimentan las políticas ABAC.
* Se consultan en `information_schema` (`table_tags`, `column_tags`) y en el Catalog Explorer{sup(5)}.
""" + refs([(5, "Apply tags to Unity Catalog securable objects", DBX + "database-objects/tags")]))
nb.code('''
spark.sql(f"COMMENT ON TABLE {t} IS 'Clientes del curso. Contiene PII: ver etiquetas.'")
spark.sql(f"ALTER TABLE {t} ALTER COLUMN email COMMENT 'Email del cliente (PII)'")
print("Comentario de la tabla:", spark.sql(f"DESCRIBE TABLE EXTENDED {t}").filter("col_name = 'Comment'").first().data_type)
print("Comentario de email:", spark.sql(f"DESCRIBE TABLE {t}").filter("col_name = 'email'").first().comment)
USAR_UC_REAL = False   # True en Databricks con Unity Catalog para aplicar etiquetas reales
if EN_DATABRICKS and USAR_UC_REAL:
    spark.sql(f"ALTER TABLE {t} ALTER COLUMN email SET TAGS ('pii' = 'email')")
    spark.sql(f"SELECT * FROM system.information_schema.column_tags WHERE table_name = '{t.split('.')[-1]}'").show()
''')

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Clasificar columnas (identificadores, cuasi-identificadores, sensibles) y elegir técnica por tipo.
* Hash **con sal** guardada en un secreto; tokenización con bóveda restringida cuando hace falta revertir.
* Enmascarar en la ingesta (también en streaming) y restringir la capa bronce.
* Tabla de identidad separada para facilitar el olvido; `VACUUM` planificado.
* Comentarios y etiquetas en todas las tablas con PII.

**❌ Malas prácticas**

* Hash sin sal de dominios pequeños; sal en el código.
* Considerar anónimo un conjunto solo seudonimizado.
* `DELETE` sin `VACUUM` para el derecho al olvido.
* Regex para nombres de personas.

**🎯 Tips para el examen**

* Seudonimizado = sigue siendo dato personal; anonimizado = irreversible.
* `sha2(concat(sal, col), 256)`; tokenización = bóveda reversible.
* Generalización + k-anonimato para cuasi-identificadores.
* `ai_mask` para entidades en texto; clasificación de datos → etiquetas `class.*`.
* Olvido: `DELETE` + `VACUUM` (y `REORG ... PURGE` con deletion vectors).
* `COMMENT ON`, `SET TAGS`, `information_schema.column_tags`.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Seudónimo estable", """
Comprueba que `hash_con_sal` da el mismo valor para la misma cédula en dos DataFrames distintos y valores distintos
con otra sal.
""", """
El seudónimo es determinista para una sal dada: por eso permite unir tablas. Cambiar la sal cambia todos los
seudónimos (rotación).
""", '''
a = spark.createDataFrame([("80123456",)], "cedula STRING").select(hash_con_sal("cedula").alias("h")).first().h
b = spark.table(T["clientes"]).filter("cedula = '80123456'").select(hash_con_sal("cedula").alias("h")).first().h
c2 = spark.createDataFrame([("80123456",)], "cedula STRING").select(hash_con_sal("cedula", "otra").alias("h")).first().h
print("Misma sal:", a == b, "| otra sal:", a == c2)
''')
resuelto(nb, "🟡", 2, "Generalizar la ciudad", """
¿Qué k se obtiene con `(rango_edad, ciudad)` en lugar de `(rango_edad, zona)`?
""", """
La ciudad y la zona (dos primeros dígitos del código postal) agrupan igual en estos datos, así que k sigue en 1:
cambiar un cuasi-identificador por otro equivalente no protege más.
""", '''
print(k_anonimato(anon.join(spark.table(T["clientes"]).select("id"), "id"), ["rango_edad", "ciudad"]))
''')
resuelto(nb, "🔴", 3, "Un patrón nuevo", """
Añade a `PATRONES` un patrón `PLACA` para placas de vehículo colombianas (`ABC123` o `ABC 123`), con más prioridad que
`CEDULA`, y enmascara `"Mi carro es el ABC 123 y mi cédula 1023456789"`.
""", """
Los diccionarios de Python conservan el orden de inserción: para dar prioridad, se construye uno nuevo con el
patrón al principio.
""", '''
pat = {"PLACA": r"\\b[A-Z]{3} ?\\d{3}\\b", **PATRONES}
df = spark.createDataFrame([("Mi carro es el ABC 123 y mi cédula 1023456789",)], "t STRING")
print(df.select(enmascarar_texto("t", pat).alias("t")).first().t)
''')
resuelto(nb, "🟣", 4, "Olvidar desde la bóveda", """
Con la tabla tokenizada `tok`, borra de la bóveda el token del email de Laura y comprueba que al detokenizar su email
queda vacío, mientras el resto de su fila sigue para los análisis.
""", """
La fila de Laura conserva el token, pero sin la correspondencia nadie puede recuperar el email: es el patrón de
"olvido por bóveda" (crypto-shredding con claves funciona igual).
""", '''
tk = spark.table(T["tokens"]).filter("valor LIKE 'laura%'").first().token
spark.sql(f"DELETE FROM {T['tokens']} WHERE token = '{tk}'")
detokenizar(tok, "email").filter("id = 1").show()
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Seudonimizar (hash con sal, tokens) mantiene el dato personal; anonimizar (suprimir, generalizar) lo elimina.",
    "k-anonimato para cuasi-identificadores; atributos sensibles con permisos, máscaras o agregados.",
    "Reglas para formatos fijos, ai_mask para texto libre y clasificación de datos para descubrir columnas.",
    "Enmascarar en la ingesta, también en streaming; olvido con DELETE + VACUUM o borrando de la bóveda.",
    "Comentarios y etiquetas documentan y alimentan la gobernanza (ABAC).",
])
nb.guardar(notebook_teoria(N))
