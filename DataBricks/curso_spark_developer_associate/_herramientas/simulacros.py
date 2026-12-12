"""Utilidades comunes de los simulacros adicionales (Bloque 22)."""

A, S, D, T, ST, C, PD = ("1. Architecture and Components", "2. Using Spark SQL",
                         "3. DataFrame/Dataset API", "4. Troubleshooting and Tuning",
                         "5. Structured Streaming", "6. Spark Connect", "7. Pandas API on Spark")

DISTRIBUCION = {A: 9, S: 9, D: 14, T: 4, ST: 5, C: 2, PD: 2}


def q(tema, en, es, opciones, codigo=None, resumen=None, fijar=False, verificar=None):
    """Pregunta bilingüe. La primera opción es la correcta (balancear la reubica).

    verificar: código opcional que reproduce el resultado; va al notebook de verificación.
    """
    d = {"tema": tema, "pregunta_en": en, "pregunta": es, "opciones": opciones, "correcta": 0,
         "resumen": resumen, "fijar_orden": fijar}
    if codigo:
        d["codigo"] = codigo
    if verificar:
        d["verificar"] = verificar.strip("\n")
    return d


def comprobar(preguntas):
    """Comprueba la distribución oficial y que no haya preguntas repetidas."""
    assert len(preguntas) == 45, len(preguntas)
    for tema, n in DISTRIBUCION.items():
        reales = sum(1 for p in preguntas if p["tema"] == tema)
        assert reales == n, (tema, reales, n)
    textos = [p["pregunta_en"] for p in preguntas]
    assert len(set(textos)) == len(textos), "preguntas repetidas"
    for p in preguntas:
        assert len(p["opciones"]) == 4, p["pregunta_en"]
