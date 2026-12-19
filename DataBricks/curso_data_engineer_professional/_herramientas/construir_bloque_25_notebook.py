"""
Construye el notebook de verificación del Bloque 25: ejecuta el código de las preguntas de los simulacros A, B y C para
comprobar los resultados después de presentarlos.
"""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from construir_bloque_25_simulacros import SIMULACROS
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_25_simulacros" / "B25_verificacion_simulacros.ipynb"

nb = Notebook()
nb.md("""
# Bloque 25 · Verificación de los simulacros

**Curso:** Preparación para *Databricks Certified Data Engineer Professional*
**Cuándo usarlo:** **después** de presentar y corregir cada simulacro (este notebook revela resultados). Ejecuta solo
la sección del simulacro que ya presentaste.
**Tiempo estimado:** 30 minutos

> ⚠️ **No lo abras antes de presentar el simulacro.** Aquí se ejecuta el código de las preguntas y se ve el resultado.

## 🎯 Para qué sirve

En el examen no hay Databricks para probar: hay que **predecir** qué hace el código. Este notebook ejecuta el código
de las preguntas que lo permiten. Si fallaste una de ellas:

1. Lee de nuevo la pregunta en el PDF.
2. Ejecuta la celda y observa el resultado.
3. Cambia los datos (agrega nulos, repetidos, valores inválidos) y predice el nuevo resultado **antes** de ejecutar.
4. Lee la explicación del solucionario.

Las celdas usan datos pequeños creados en el momento y borran las tablas que crean, así que funcionan en Databricks
Free Edition y en local.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)

for letra in ("A", "B", "C"):
    preguntas = SIMULACROS[letra]
    nb.md(f"## Simulacro {letra}")
    for n, p in enumerate(preguntas, start=1):
        if not p.get("verificar"):
            continue
        leng = "python" if "spark." in p.get("codigo", "") or "F." in p.get("codigo", "") else "sql"
        cod = f"\n\n```{leng}\n{p['codigo']}\n```" if p.get("codigo") else ""
        nb.md(f"### Simulacro {letra} · Pregunta {n}\n\n*{p['tema']}*\n\n> {p['pregunta_en']}\n>\n> *{p['pregunta']}*{cod}")
        nb.code(p["verificar"])

nb.md("""
## ✅ Siguiente paso

Anota en la tabla de la guía del Bloque 25 cuántas preguntas acertaste por sección. Si alguna sección queda por debajo
del 70 %, vuelve a sus bloques (la guía indica cuáles) y repite el simulacro una semana después.
""")

if __name__ == "__main__":
    nb.guardar(DESTINO)
