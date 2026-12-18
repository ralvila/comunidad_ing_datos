"""Ayudas comunes para escribir los notebooks de teoría."""
DBX = "https://docs.databricks.com/aws/en/"
GUIA = ("https://www.databricks.com/sites/default/files/2026-10/"
        "Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf")
NOTA = ("Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen (9 de octubre de 2026) "
        "y el estilo de los simuladores públicos. En el examen real las preguntas están en inglés; por eso conservamos "
        "los términos técnicos en inglés.")


def q(tema, pregunta, *opciones, codigo=None, resumen=None):
    """Pregunta de evaluación de bloque. La primera opción es la correcta; cada opción es (texto, explicación)."""
    d = {"tema": tema, "pregunta": pregunta, "opciones": list(opciones), "correcta": 0}
    if codigo:
        d["codigo"] = codigo.strip("\n")
    if resumen:
        d["resumen"] = resumen
    for o in opciones:
        assert len(o) == 2, (pregunta, o)
    assert len(opciones) == 4 and len({o[0] for o in opciones}) == 4, pregunta
    return d


def sup(n):
    """Superíndice que enlaza con la referencia n de la sección "Para profundizar"."""
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


CODIGO_COMPROBAR = '''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")
'''


class CuadernoEjercicios:
    """Ayuda a escribir un cuaderno de ejercicios con pistas y comprobación por huella."""

    def __init__(self, nb):
        self.nb = nb

    def ejercicio(self, codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado):
        nb = self.nb
        nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
        nb.md("\n".join(f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
                        for i, p in enumerate(pistas, 1)))
        nb.code("# ✍️ Tu solución\n\n")
        nb.code(f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")')


def huella(valor):
    import hashlib
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]
