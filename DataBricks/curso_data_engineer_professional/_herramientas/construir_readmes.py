"""Genera el README de cada bloque (1 a 24) a partir de bloques.py. Solo escribe los bloques que ya existen."""
from bloques import BLOQUES, SECCIONES, carpeta

PLANTILLA = """# Bloque {n} · {titulo}

**Objetivo:** {objetivo}

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`{nb}`]({nb}): teoría, ejemplos, referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B{n:02d}_guia_teorica.pdf`](B{n:02d}_guia_teorica.pdf): guía de lectura con diagramas, notas al pie, glosario y bibliografía | 1 h |
| 3 | 🏋️ [`B{n:02d}_ejercicios.ipynb`](B{n:02d}_ejercicios.ipynb): 7 ejercicios (medio, difícil, súper difícil) con pistas y comprobación automática, sin soluciones | 2-3 h |
| 4 | 📝 [`B{n:02d}_evaluacion.pdf`](B{n:02d}_evaluacion.pdf): 25 preguntas tipo examen | 50 min |
| 5 | ✅ [`B{n:02d}_evaluacion_solucionario.pdf`](B{n:02d}_evaluacion_solucionario.pdf): respuestas con explicación de cada opción | 30 min |

## Temas

{temas}

## Secciones del examen relacionadas

{secciones}

**Siguiente:** {siguiente}.
"""


def main():
    for n in range(1, 25):
        c = carpeta(n)
        if not c.exists():
            continue
        _, sufijo, titulo, _, objetivo, temas, objs = BLOQUES[n]
        sig = BLOQUES[n + 1]
        texto = PLANTILLA.format(
            n=n, titulo=titulo, objetivo=objetivo[0].upper() + objetivo[1:],
            nb=f"B{n:02d}_teoria_{sufijo}.ipynb",
            temas="\n".join(f"* {t}" for t in temas),
            secciones="\n".join(f"* *{SECCIONES[s][0]}* ({SECCIONES[s][1]} %): objetivos {o}." for s, o in objs.items()),
            siguiente=f"Bloque {n + 1} · {sig[2]}")
        (c / "README.md").write_text(texto, encoding="utf-8")
        print("README escrito:", c.name)


if __name__ == "__main__":
    main()
