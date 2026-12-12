"""
Construye el notebook de ejercicios del Bloque 4 (DataFrames y datos distribuidos): niveles medio, difícil
y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_dataframes" / "B04_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h("struct<id_cliente:int,nombre:string,apellido:string,email:string,edad:int,pais:string,ciudad:string,"
            "segmento:string,fecha_registro:date>"),
    "m2": h(("tienda", "billetera_digital", 3)),
    "m3": h(["bigint", "bigint", "int", "string", "decimal(38,18)", "double"]),
    "d1": h((11, "popular")),
    "d2": h([("Argentina", 15, 114.58), ("Chile", 13, 97.48), ("México", 10, 365.31), ("Colombia", 8, 171.32),
             ("España", 7, 96.6), ("Perú", 7, 464.99)]),
    "s1": h([("activo", "boolean", "(falta)"), ("id_producto", "bigint", "int"),
             ("precio_unitario", "double", "decimal(10,2)"), ("proveedor.telefono", "(falta)", "string")]),
    "s2": h((11, 6)),
}

nb = Notebook()
nb.md("""
# Bloque 4 · Cuaderno de ejercicios: DataFrames y datos distribuidos

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

## Cómo trabajar

1. Ejecuta la celda de configuración y la de utilidades.
2. Escribe tu código en **✍️ Tu solución**.
3. Abre las pistas una por una si te atascas.
4. Ejecuta **✅ Comprobación**: te dice si acertaste sin revelar la respuesta.
5. Si no sale, repasa `B04_teoria_dataframes` o `B04_guia_teorica.pdf`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
from decimal import Decimal
from pyspark.sql import Row, functions as F
from pyspark.sql.types import ArrayType, StringType, StructField, StructType


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
print("Listo: ventas, clientes y productos cargados.")
''')


def ejercicio(codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado):
    nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
    nb.md("\n".join(
        f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
        for i, p in enumerate(pistas, 1)))
    nb.code("# ✍️ Tu solución\n\n")
    nb.code(f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")')


nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "Schema DDL para clientes",
          """
Escribe un schema en formato **DDL** para `csv/clientes.csv` con estos tipos: `id_cliente` y `edad` como
`INT`, `fecha_registro` como `DATE` y el resto como `STRING`, en el **mismo orden** del archivo.

Lee el archivo con `spark.read.schema(tu_ddl)` (con encabezado) y guarda:
`resultado_m1 = df.schema.simpleString()`.

Luego verifica que ninguna `fecha_registro` quedó en `null` (si hubiera nulos, el tipo no encajaría).
""",
          ["Mira el encabezado del CSV con `spark.read.text(ruta).first()` para conocer el orden de las columnas.",
           "El formato DDL es `\"col1 TIPO, col2 TIPO, ...\"`.",
           "`simpleString()` devuelve algo como `struct<a:int,b:string>`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Trabajar con Row",
          """
Obtén la fila de `ventas` cuyo `id_venta` es **100** como un objeto `Row` y extrae `canal` (por nombre),
`metodo_pago` (como atributo) y `cantidad` (por posición).

Guarda: `resultado_m2 = (canal, metodo_pago, cantidad)`.
""",
          ["Filtra y usa `first()` para obtener un `Row`.",
           "`fila[\"canal\"]`, `fila.metodo_pago`. Para la posición, `ventas.columns.index(\"cantidad\")` te dice "
           "el índice.",
           "La tupla debe tener exactamente `(str, str, int)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "¿Qué tipo infiere Spark?",
          """
Averigua, **con código**, el tipo (como lo muestra `df.dtypes`) de la única columna o de la columna indicada
en cada caso, y guarda la lista en este orden:

1. `spark.range(3)` (columna `id`)
2. `spark.createDataFrame([(1,)], ["x"])`
3. `spark.createDataFrame([1], "int")`
4. La columna `edad` del resultado de `clientes.describe("edad")`
5. `spark.createDataFrame([(Decimal("1.5"),)], ["d"])`
6. `spark.createDataFrame([(1.5,)], ["f"])`

`resultado_m3 = [tipo1, tipo2, ..., tipo6]` (strings).
""",
          ["`df.dtypes` devuelve una lista de tuplas `(nombre, tipo)`.",
           "Para el caso 4, la columna `edad` es la segunda de `describe`: `dtypes[1][1]`.",
           "Antes de ejecutar, intenta predecirlo: es lo que pregunta el examen."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Arrays de etiquetas",
          """
Con `productos`:

1. Cuenta los productos que tienen **al menos 2 etiquetas** y entre ellas la etiqueta `"eco"`.
2. Encuentra la etiqueta **más frecuente** entre los productos de la categoría `"Tecnología"` (en caso de
   empate, la primera en orden alfabético).

Guarda: `resultado_d1 = (cantidad_productos, etiqueta)`.
""",
          ["`F.size(\"etiquetas\")` da el número de elementos y `F.array_contains(\"etiquetas\", \"eco\")`, si contiene "
           "un valor. Combina condiciones con `&`.",
           "Para contar etiquetas necesitas una fila por etiqueta: `F.explode`.",
           "Agrupa por la etiqueta, cuenta y ordena con `orderBy(F.desc(\"count\"), \"etiqueta\")`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Campos de un struct",
          """
Agrupa `productos` por el **país del proveedor** (campo `pais` del struct `proveedor`) y calcula el número de
productos y el precio promedio redondeado a 2 decimales (con `F.round`).

Guarda `resultado_d2` como lista de tuplas `(pais, productos, precio_promedio)` ordenada por número de
productos descendente y país ascendente. `precio_promedio` debe ser `float`.
""",
          ["Accede al campo con `F.col(\"proveedor.pais\")` o agrupando por `\"proveedor.pais\"`.",
           "`agg(F.count(\"*\").alias(\"n\"), F.round(F.avg(\"precio_unitario\"), 2).alias(\"m\"))`.",
           "Al agrupar por `\"proveedor.pais\"` la columna resultante se llama `pais`. Convierte con "
           "`(r[0], r[1], float(r[2]))`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · describe frente a summary (sin comprobación automática)

1. Ejecuta `clientes.describe()` y `clientes.summary()` sin argumentos. ¿Qué columnas incluye cada uno? ¿Qué
   estadísticas adicionales da `summary`?
2. ¿Por qué `count` de `edad` es menor que el número de clientes?
3. ¿Por qué `min` y `max` de `email` son textos? ¿Qué orden usan?
4. ¿Qué tipo tienen las columnas del resultado? ¿Qué implica si quieres hacer cálculos con esos números?

Responde en Markdown.
""")
nb.md("""<details><summary>💡 Pista 1</summary>

`count` en `describe` cuenta valores **no nulos**.

</details>

<details><summary>💡 Pista 2</summary>

El mínimo y el máximo de un texto usan orden lexicográfico. Todas las columnas del resultado son `string`.

</details>
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Comparador de schemas",
          """
El equipo de datos propone este schema para productos:

```python
propuesto = StructType.fromDDL(
    "id_producto INT, nombre STRING, categoria STRING, precio_unitario DECIMAL(10,2), "
    "proveedor STRUCT<nombre: STRING, pais: STRING, telefono: STRING>, etiquetas ARRAY<STRING>")
```

Escribe una función `diferencias(esquema_a, esquema_b)` que compare dos `StructType` **incluyendo campos
anidados en structs** (usa la ruta con punto, por ejemplo `proveedor.pais`) y devuelva una lista **ordenada**
de tuplas `(campo, tipo_en_a, tipo_en_b)` solo para los campos cuyo tipo difiere o que faltan en un lado. Usa
el texto `"(falta)"` para un campo ausente y `dataType.simpleString()` para los tipos. Los arrays y maps se
comparan como un todo.

Guarda: `resultado_s1 = diferencias(productos.schema, propuesto)`.
""",
          ["Escribe primero una función recursiva que convierta un schema en un diccionario `{ruta: tipo}`.",
           "Si `isinstance(campo.dataType, StructType)`, baja un nivel con el prefijo `ruta + \".\"`.",
           "Recorre la **unión** de las claves de ambos diccionarios y usa `dict.get(clave, \"(falta)\")`. Termina con "
           "`sorted(...)`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Un map por segmento",
          """
Construye un DataFrame con **una fila por `segmento`** de cliente y una columna `paises` de tipo
`MAP<STRING, BIGINT>` que asocie cada país con el número de clientes de ese segmento en ese país.

Después, a partir de ese DataFrame (no del original), obtén:

1. Cuántos clientes del segmento `"Oro"` hay en `"México"`.
2. Cuántos países (claves del map) tiene el segmento `"Platino"`.

Guarda: `resultado_s2 = (oro_mexico, paises_platino)`.
""",
          ["Primero cuenta por `segmento` y `pais`; después vuelve a agrupar por `segmento`.",
           "`F.map_from_entries(F.collect_list(F.struct(\"pais\", \"count\")))` crea el map a partir de pares.",
           "Para leer el map: `fila[\"paises\"][\"México\"]` (en Python es un `dict`) y `F.size(\"paises\")` o "
           "`len(...)` para el número de claves."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

* Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B04_evaluacion.pdf`).
* Comparte tus respuestas de D3 con tu instructor.
""")

nb.guardar(DESTINO)
