"""Utilidades comunes de los simulacros del Bloque 25 (guía oficial del 9 de octubre de 2026)."""

D, I, M, MO, O, S, G, DD, DM = (
    "1. Developing Code for Data Processing using Python and SQL", "2. Data Ingestion & Acquisition",
    "3. Data Manipulation", "4. Monitoring and Alerting", "5. Cost & Performance Optimization",
    "6. Ensuring Data Security and Compliance", "7. Data Governance", "8. Debugging and Deploying",
    "9. Data Modeling")

# 60 preguntas repartidas según los pesos oficiales (23, 12, 12, 10, 15, 8, 5, 10, 5 %).
DISTRIBUCION = {D: 14, I: 7, M: 7, MO: 6, O: 9, S: 5, G: 3, DD: 6, DM: 3}


def q(tema, en, es, opciones, codigo=None, resumen=None, fijar=False, verificar=None):
    """Pregunta bilingüe. La primera opción es la correcta (balancear la reubica).

    opciones: [(texto_en, texto_es, explicacion), ...]
    verificar: código opcional que reproduce el resultado; va al notebook de verificación.
    """
    d = {"tema": tema, "pregunta_en": en, "pregunta": es, "opciones": opciones, "correcta": 0,
         "resumen": resumen, "fijar_orden": fijar}
    if codigo:
        d["codigo"] = codigo.strip("\n")
    if verificar:
        d["verificar"] = verificar.strip("\n")
    return d


def comprobar(preguntas):
    """Comprueba la distribución y que no haya preguntas repetidas."""
    assert len(preguntas) == 60, len(preguntas)
    for tema, n in DISTRIBUCION.items():
        reales = sum(1 for p in preguntas if p["tema"] == tema)
        assert reales == n, (tema, reales, n)
    textos = [(p["pregunta_en"], p.get("codigo")) for p in preguntas]
    assert len(set(textos)) == len(textos), "preguntas repetidas"
    for p in preguntas:
        assert len(p["opciones"]) == 4, p["pregunta_en"]
        assert all(len(o) == 3 for o in p["opciones"]), p["pregunta_en"]
        assert len({o[0] for o in p["opciones"]}) == 4, p["pregunta_en"]
