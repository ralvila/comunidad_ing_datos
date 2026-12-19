"""Genera el README general del curso y el de cada bloque (1 a 25) a partir de bloques.py. Solo escribe los bloques
que ya existen."""
from bloques import BLOQUES, RAIZ, SECCIONES, carpeta

PLANTILLA = """# Bloque {n} · {titulo}

**Objetivo:** {objetivo}

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📓 [`{nb}`]({nb}): teoría, ejemplos ejecutables, **casos hipotéticos** (✅ sí aplica / ❌ no aplica / ⚠️ depende), referencias y 4 ejercicios resueltos | 3 h |
| 2 | 📘 [`B{n:02d}_guia_teorica.pdf`](B{n:02d}_guia_teorica.pdf): guía de lectura con diagramas, tabla de casos hipotéticos, notas al pie, glosario y bibliografía | 1 h |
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


B25 = """# Bloque 25 · Simulacros y examen final

**Objetivo:** medir la preparación con tres exámenes completos con el formato del examen real y cerrar los huecos
antes de presentarlo. Este bloque no trae teoría nueva: trae práctica, verificación y estrategia. El **Simulacro C es
el examen final del curso** 🏁.

| Orden | Archivo | Tiempo |
|---|---|---|
| 1 | 📘 [`B25_guia_examen.pdf`](B25_guia_examen.pdf): el examen en cifras, qué se evalúa, estrategia de tiempo, trampas frecuentes, plan de dos semanas, registro de resultados y vocabulario en inglés | 45 min |
| 2 | 📝 [`B25_simulacro_A.pdf`](B25_simulacro_A.pdf): 60 preguntas en inglés con traducción | 120 min |
| 3 | ✅ [`B25_simulacro_A_solucionario.pdf`](B25_simulacro_A_solucionario.pdf): por qué cada opción es correcta o incorrecta | 60 min |
| 4 | 🔬 [`B25_verificacion_simulacros.ipynb`](B25_verificacion_simulacros.ipynb): ejecuta el código de {n_ver} preguntas de los tres simulacros. **Abre cada sección solo después de presentar ese simulacro** | 30 min |
| 5 | 📝 [`B25_simulacro_B.pdf`](B25_simulacro_B.pdf): otras 60 preguntas, una semana después | 120 min |
| 6 | ✅ [`B25_simulacro_B_solucionario.pdf`](B25_simulacro_B_solucionario.pdf) | 60 min |
| 7 | 🏁 [`B25_simulacro_C.pdf`](B25_simulacro_C.pdf): **examen final del curso** | 120 min |
| 8 | ✅ [`B25_simulacro_C_solucionario.pdf`](B25_simulacro_C_solucionario.pdf) | 60 min |

## Formato

* 60 preguntas por simulacro, 120 minutos, una sola respuesta correcta (como el examen real).
* Distribución según los pesos de la guía oficial (9 de octubre de 2026): Desarrollo de código 14, Ingesta 7,
  Manipulación 7, Monitoreo 6, Optimización 9, Seguridad 5, Gobierno 3, Depuración y despliegue 6, Modelado 3.
* Preguntas originales: no se repiten entre los tres simulacros y no reproducen preguntas reales ni de simuladores
  comerciales.

## Orden recomendado

1. Simulacro A → corrección → verificación → repaso de las secciones débiles.
2. Simulacro B una semana después, con el mismo ciclo.
3. Simulacro C (examen final). Con 80 % o más en los tres, programa el examen real.
"""

RAIZ_README = """# Curso: Databricks Certified Data Engineer Professional

Material de estudio, en español, para preparar la certificación **Databricks Certified Data Engineer Professional**.
Es la continuación del [curso Associate](../curso_data_engineer_associate/): da por sabidos sus temas (Delta Lake,
Auto Loader, pipelines declarativos, jobs, Unity Catalog básico) y se centra en lo que pide el nivel Professional:
diseño de producción, streaming con estado, CDC, optimización, pruebas, despliegue con bundles, seguridad fina,
privacidad y modelado.

Cada bloque trae estas piezas:

| Pieza | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** (`Bxx_teoria_*.ipynb`) | Explicación detallada, ejemplos ejecutables, **casos hipotéticos** para saber cuándo aplicar cada técnica y cuándo no (✅ sí / ❌ no / ⚠️ depende), buenas y malas prácticas, tips de examen, referencias y ejercicios de 4 niveles (🟢 🟡 🔴 🟣) **con** soluciones explicadas. |
| 📘 **Guía teórica** (`Bxx_guia_teorica.pdf`) | La misma teoría para leer y repasar, con diagramas, la tabla de casos hipotéticos, glosario español-inglés, notas al pie con enlaces y bibliografía. |
| 🏋️ **Cuaderno de ejercicios** (`Bxx_ejercicios.ipynb`) | 7 ejercicios de nivel medio, difícil y súper difícil, con pistas y comprobación automática, **sin** soluciones. |
| 📝 **Evaluación** (`Bxx_evaluacion.pdf`) | 25 preguntas tipo examen con hoja de respuestas. |
| ✅ **Solucionario** (`Bxx_evaluacion_solucionario.pdf`) | La respuesta correcta y por qué cada opción incorrecta no lo es. |

Al final hay tres **simulacros** de 60 preguntas en **inglés con traducción al español**, con solucionario
explicado; el último es el examen final.

## 🚀 Cómo empezar

1. Lee [`00_inicio/README.md`](00_inicio/README.md) y el [tutorial](00_inicio/Tutorial_Databricks_Free_Edition.pdf):
   cuenta gratuita, importar el repositorio y ejecutar el primer notebook.
2. Sigue los bloques **en orden**. Dentro de cada bloque:
   notebook de teoría → guía PDF → cuaderno de ejercicios → evaluación → solucionario.
3. Al terminar, presenta los simulacros del **Bloque 25**.

## 📋 Sobre el examen (guía oficial del 9 de octubre de 2026)

* 60 preguntas puntuadas de opción múltiple (puede haber preguntas sin puntaje) · 120 minutos · 200 USD.
* En inglés, japonés, portugués de Brasil y coreano; el código aparece sobre todo en **Python y SQL**.
* Sin requisitos previos; se recomienda formación relacionada y experiencia práctica. Vigencia de 2 años.

| Sección del examen | Peso | Bloques del curso |
|---|---|---|
{tabla_secciones}

Fuente: [página oficial de la certificación](https://www.databricks.com/learn/certification/data-engineer-professional)
y su guía del examen.

## 🗺️ Plan de estudios

| # | Bloque | Temas |
|---|---|---|
{tabla_bloques}

## 📁 Estructura de carpetas

```
curso_data_engineer_professional/
├── README.md                  ← estás aquí
├── 00_inicio/                 ← cómo empezar, tutorial y notebook de configuración
├── bloque_01_ingesta_bronce/
│   ├── README.md
│   ├── B01_teoria_ingesta_bronce.ipynb
│   ├── B01_guia_teorica.pdf
│   ├── B01_ejercicios.ipynb
│   ├── B01_evaluacion.pdf
│   └── B01_evaluacion_solucionario.pdf
├── ...                        ← bloques 02 a 24, con la misma estructura
├── bloque_25_simulacros/      ← simulacros A, B y C (examen final), solucionarios y guía del examen
└── _herramientas/             ← scripts que generan notebooks y PDF (para mantenedores)
```

## ℹ️ Notas

* Las preguntas de evaluación y de los simulacros son **originales**: siguen los objetivos de la guía oficial, pero
  no reproducen preguntas reales del examen.
* El curso **no trae archivos de datos**: cada bloque genera datos sintéticos y deterministas en su celda de
  preparación, así cada notebook funciona aunque se importe suelto.
* Todo se crea en el esquema `workspace.curso_dep`; cada notebook borra al final lo que crea.
* Todos los notebooks y cuadernos de ejercicios se probaron en local con Spark 4.0.1 + Delta Lake 4.0. Las
  funciones exclusivas de Databricks (Unity Catalog, ABAC, bundles, pipelines declarativos, tablas del sistema,
  metric views, vistas materializadas, columnas IDENTITY…) se explican con su sintaxis real y se practican con
  **emuladores** en Python; las celdas que usan la funcionalidad real van protegidas con `EN_DATABRICKS` y una
  variable (`USAR_UC_REAL`, `USAR_API_REAL`…) que por defecto es `False`.
"""


def readme_raiz():
    import preguntas_simulacro_a
    import preguntas_simulacro_b
    import preguntas_simulacro_c
    secc = {s: [] for s in SECCIONES}
    for n, b in BLOQUES.items():
        for s in b[-1]:
            secc[s].append(str(n))
    tabla_s = "\n".join(f"| {s}. {SECCIONES[s][0]} | {SECCIONES[s][1]} % | {', '.join(secc[s])} |" for s in SECCIONES)
    filas = []
    for n, b in BLOQUES.items():
        filas.append(f"| {n:02d} | [{b[2]}]({b[0]}/) | {b[3]} |")
    (RAIZ / "README.md").write_text(RAIZ_README.format(tabla_secciones=tabla_s, tabla_bloques="\n".join(filas)),
                                    encoding="utf-8")
    n_ver = sum(1 for m in (preguntas_simulacro_a, preguntas_simulacro_b, preguntas_simulacro_c)
                for p in m.PREGUNTAS if p.get("verificar"))
    c25 = carpeta(25)
    if c25.exists():
        (c25 / "README.md").write_text(B25.replace("{n_ver}", str(n_ver)), encoding="utf-8")
    print("README general y del Bloque 25 escritos")


if __name__ == "__main__":
    main()
    readme_raiz()
