"""Piezas repetidas de los notebooks: cabecera, configuración, ejercicios resueltos y cierre."""
from bloques import BLOQUES, secciones_md
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import GUIA


def cabecera(nb, n, tiempo, objetivos, contenido, nivel="Avanzado"):
    """Título, objetivos, relación con el examen y tabla de contenido del notebook de teoría."""
    objetivos_md = "\n".join(f"{i}. {o}" for i, o in enumerate(objetivos, 1))
    contenido_md = "\n".join(f"{i}. {c}" for i, c in enumerate(contenido, 1))
    nb.md(f"""
# Bloque {n} · {BLOQUES[n][2]}

**Curso:** Preparación para *Databricks Certified Data Engineer Professional*
**Nivel:** {nivel}
**Tiempo estimado:** {tiempo}

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"** de cada sección.

---

## 🎯 Objetivos del bloque

{objetivos_md}

## 🧭 Relación con el examen

{secciones_md(n)}

Guía oficial: [Exam Guide, 9 de octubre de 2026]({GUIA}).

## 📚 Contenido

{contenido_md}
""")


def configuracion(nb, prefijo, prep, texto_prep):
    """Celda de configuración + celda de preparación del bloque."""
    nb.md("## 1. Preparación del entorno")
    nb.md(MD_CONFIG)
    nb.code(CODIGO_CONFIG)
    nb.md(texto_prep)
    nb.code(f'PREFIJO = "{prefijo}"')
    nb.code(prep)


def resuelto(nb, nivel, numero, titulo, enunciado, explicacion, codigo):
    """Ejercicio de la teoría: enunciado, celda vacía, solución explicada plegada y código de la solución."""
    nombres = {"🟢": "fácil", "🟡": "medio", "🔴": "difícil", "🟣": "súper difícil"}
    nb.md(f"### {nivel} Ejercicio {numero} ({nombres[nivel]}) · {titulo}\n\n{enunciado.strip()}")
    nb.code("# ✍️ Tu solución aquí\n\n")
    nb.md(f"<details><summary><b>👀 Ver solución explicada</b></summary>\n\n{explicacion.strip()}\n</details>")
    nb.code(codigo)


def cierre(nb, n, resumen):
    """Resumen final y siguiente paso."""
    puntos = "\n".join(f"* {r}" for r in resumen)
    nb.md(f"""
## Resumen

{puntos}

**Siguiente:** `B{n:02d}_guia_teorica.pdf` → `B{n:02d}_ejercicios.ipynb` → `B{n:02d}_evaluacion.pdf`.
""")


def cabecera_ejercicios(nb, n, utilidades, prefijo, prep, nombres_md=""):
    """Cabecera estándar del cuaderno de ejercicios (sin soluciones)."""
    from comun import CODIGO_COMPROBAR
    nb.md(f"""
# Bloque {n} · Cuaderno de ejercicios: {BLOQUES[n][2]}

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de configuración y preparación. {utilidades.strip()}
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B{n:02d}_teoria_{BLOQUES[n][1]}`.

> ⚠️ Resuelve los ejercicios **en orden**: algunos reutilizan tablas de los anteriores.
{nombres_md}
""")
    nb.md(MD_CONFIG)
    nb.code(CODIGO_CONFIG)
    nb.code(f'PREFIJO = "{prefijo}"')
    nb.code(prep)
    return CODIGO_COMPROBAR


SIMBOLOS = {"si": "✅ Sí", "no": "❌ No", "depende": "⚠️ Depende"}


def casos(nb, n, clave):
    """Inserta los casos hipotéticos `casos.CASOS[n][clave]`: situación, ¿aplica? y por qué."""
    from casos import CASOS
    titulo, lista = CASOS[n][clave]
    partes = [f"#### 🧪 Casos hipotéticos: {titulo}\n\nAntes de abrir la respuesta, decide tú: ¿aplica o no?"]
    for i, (situacion, veredicto, porque) in enumerate(lista, 1):
        partes.append(f"**Caso {i}.** {situacion}\n\n<details><summary>Respuesta</summary>\n\n"
                      f"**{SIMBOLOS[veredicto]}.** {porque}\n\n</details>")
    nb.md("\n\n".join(partes))
