"""
Construye los simulacros del Bloque 25: tres exámenes completos (A, B y C) de 45 preguntas en inglés con traducción
al español, cada uno con su solucionario explicado. Distribución según los pesos de la guía oficial.
"""
from pathlib import Path

import preguntas_simulacro_a
import preguntas_simulacro_b
import preguntas_simulacro_c
from evaluacion import balancear, construir_evaluacion
from simulacros import comprobar

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "bloque_25_simulacros"

SIMULACROS = {
    "A": balancear(preguntas_simulacro_a.PREGUNTAS, semilla=251),
    "B": balancear(preguntas_simulacro_b.PREGUNTAS, semilla=252),
    "C": balancear(preguntas_simulacro_c.PREGUNTAS, semilla=2026),
}

INSTRUCCIONES = [
    "La distribución sigue los pesos de la guía oficial: Plataforma 3, Ingesta 9, Transformación 10, Lakeflow Jobs 7, "
    "CI/CD 5, Troubleshooting 4, Gobierno 7.",
    "El código está en SQL de Databricks y en Python (PySpark).",
    "Después de corregir los simulacros A y B, ejecuta el notebook <i>B25_verificacion_simulacros</i> para ver el "
    "resultado de las preguntas de código.",
    "Registra tu nota por sección en la tabla de la guía del Bloque 25 para saber qué repasar.",
]
NOTA = ("Preguntas originales escritas para este curso siguiendo los objetivos de la guía oficial (agosto 2026). "
        "No reproducen preguntas reales del examen ni de simuladores comerciales, y no se repiten entre los tres "
        "simulacros. Los resultados de código se verificaron con Apache Spark 4.0.1 + Delta Lake; las preguntas con "
        "sintaxis exclusiva de Databricks siguen la documentación oficial.")

if __name__ == "__main__":
    for letra, preguntas in SIMULACROS.items():
        comprobar(preguntas)
        construir_evaluacion(
            preguntas, CARPETA / f"B25_simulacro_{letra}",
            titulo=f"Simulacro {letra}" + (" · Examen final" if letra == "C" else ""),
            subtitulo="Bloque 25 · Simulacros · Databricks Certified Data Engineer Associate",
            encabezado=f"Bloque 25 · Simulacro {letra}", minutos=90,
            instrucciones_extra=INSTRUCCIONES, nota_origen=NOTA)
