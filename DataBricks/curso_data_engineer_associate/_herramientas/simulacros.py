"""Utilidades comunes de los simulacros del Bloque 25."""

P, I, T, J, C, O, G = ("1. Databricks Intelligence Platform", "2. Data Ingestion and Loading",
                       "3. Data Transformation and Modeling", "4. Working with Lakeflow Jobs",
                       "5. Implementing CI/CD", "6. Troubleshooting, Monitoring and Optimization",
                       "7. Data Governance and Security")

# 45 preguntas repartidas según los pesos oficiales (6, 21, 22, 16, 10, 10, 15 %).
DISTRIBUCION = {P: 3, I: 9, T: 10, J: 7, C: 5, O: 4, G: 7}


def q(tema, en, es, opciones, codigo=None, resumen=None, fijar=False, verificar=None):
    """Pregunta bilingüe. La primera opción es la correcta (balancear la reubica).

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
    assert len(preguntas) == 45, len(preguntas)
    for tema, n in DISTRIBUCION.items():
        reales = sum(1 for p in preguntas if p["tema"] == tema)
        assert reales == n, (tema, reales, n)
    textos = [(p["pregunta_en"], p.get("codigo")) for p in preguntas]
    assert len(set(textos)) == len(textos), "preguntas repetidas"
    for p in preguntas:
        assert len(p["opciones"]) == 4, p["pregunta_en"]
        assert len({o[0] for o in p["opciones"]}) == 4, p["pregunta_en"]
