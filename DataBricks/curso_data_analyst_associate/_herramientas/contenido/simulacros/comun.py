"""Utilidades de los tres simulacros (45 preguntas, pesos de la guía oficial del 8 de octubre de 2026)."""

from bloque import SECCIONES

S = {n: f"{n}. {t}" for n, (t, _) in SECCIONES.items()}
DISTRIBUCION = {1: 5, 2: 4, 3: 2, 4: 9, 5: 7, 6: 7, 7: 5, 8: 2, 9: 4}


def q(seccion, en, es, *opciones, codigo=None):
    """Pregunta bilingüe. La primera opción es la correcta; `balancear` la reubica.

    Cada opción es "texto en inglés ¦ texto en español ¦ explicación". Un "=" en el segundo campo repite el primero.
    """
    ops = []
    for o in opciones:
        a, b, c = (x.strip() for x in o.split("¦"))
        ops.append((a, a if b == "=" else b, c))
    d = {"tema": S[seccion], "seccion": seccion, "pregunta_en": en, "pregunta": es, "opciones": ops, "correcta": 0, "resumen": None}
    if codigo:
        d["codigo"] = codigo.strip("\n")
    return d


def comprobar(preguntas):
    assert len(preguntas) == 45, len(preguntas)
    for s, n in DISTRIBUCION.items():
        reales = sum(p["seccion"] == s for p in preguntas)
        assert reales == n, (s, reales, n)
    for p in preguntas:
        assert len(p["opciones"]) == 4 and len({o[0] for o in p["opciones"]}) == 4, p["pregunta_en"]
