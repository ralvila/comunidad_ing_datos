"""
Construye el notebook de verificación del Bloque 22: ejecuta en Spark el código de las preguntas de los simulacros
A y B para comprobar los resultados después de presentarlos.
"""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from construir_bloque_22_simulacros import SIMULACROS
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_22_simulacros" / "B22_verificacion_simulacros.ipynb"

nb = Notebook()
nb.md("""
# Bloque 22 · Verificación de los simulacros

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Cuándo usarlo:** **después** de presentar y corregir los simulacros A y B (este notebook revela resultados). El Simulacro C se revisa con su solucionario.
**Tiempo estimado:** 30 minutos

> ⚠️ **No lo abras antes de presentar el simulacro.** Aquí se ejecuta el código de las preguntas y se ve el resultado.

## 🎯 Para qué sirve

En el examen no hay Spark para probar: hay que **predecir** qué hace el código. Este notebook ejecuta el código de las
preguntas que lo permiten, para que compruebes con tus propios ojos por qué la respuesta correcta lo es y en qué se
equivocan las demás opciones. Si fallaste una de estas preguntas:

1. Lee de nuevo la pregunta en el PDF.
2. Ejecuta la celda y observa el resultado.
3. Modifica los datos de ejemplo (agrega nulos, repetidos, filas vacías) y predice el nuevo resultado **antes** de
   ejecutar. Esa es la habilidad que mide el examen.
4. Lee la explicación del solucionario.

Todas las celdas usan datos pequeños creados en el momento, así que funcionan igual en local y en Databricks serverless.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import functions as F
from pyspark.sql import Window
print("Spark", spark.version)
''')

VISTAS = []
for letra, preguntas in SIMULACROS.items():
    if not any(p.get("verificar") for p in preguntas):
        continue
    nb.md(f"## Simulacro {letra}")
    for n, p in enumerate(preguntas, start=1):
        if not p.get("verificar"):
            continue
        texto = p["pregunta_en"].replace("\\n", " ")
        cod = f"\n\n```python\n{p['codigo']}\n```" if p.get("codigo") else ""
        nb.md(f"### Simulacro {letra} · Pregunta {n}\n\n*{p['tema']}*\n\n> {texto}\n>\n> *{p['pregunta']}*{cod}")
        nb.code(p["verificar"])
        VISTAS += [v for v in ("orders_a", "sales_b") if v in p["verificar"]]

nb.md("""
## 🧹 Limpieza

Borramos las vistas temporales creadas por las celdas anteriores.
""")
nb.code("\n".join(f'spark.catalog.dropTempView("{v}")' for v in VISTAS) + '\nprint("✅ Vistas eliminadas")')

nb.md("""
## ✅ Siguiente paso

Anota en la tabla de la guía del Bloque 22 cuántas preguntas acertaste por sección. Si alguna sección queda por debajo
del 70 %, vuelve a su bloque (la tabla de la guía indica cuál) y repite el simulacro una semana después.
""")

if __name__ == "__main__":
    nb.guardar(DESTINO)
