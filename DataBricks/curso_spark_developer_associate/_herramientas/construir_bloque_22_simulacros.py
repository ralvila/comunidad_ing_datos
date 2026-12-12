"""
Construye los simulacros adicionales del Bloque 22: tres exámenes completos (A, B y C) de 45 preguntas en inglés con
traducción al español, cada uno con su solucionario explicado. Misma distribución que la guía oficial.
"""
from pathlib import Path

import preguntas_simulacro_a
import preguntas_simulacro_b
import preguntas_simulacro_c
from evaluacion import balancear, construir_evaluacion
from simulacros import comprobar

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "bloque_22_simulacros"

SIMULACROS = {
    "A": balancear(preguntas_simulacro_a.PREGUNTAS, semilla=221),
    "B": balancear(preguntas_simulacro_b.PREGUNTAS, semilla=222),
    "C": balancear(preguntas_simulacro_c.PREGUNTAS, semilla=2026),   # antiguo examen final
}

INSTRUCCIONES = [
    "La distribución de preguntas sigue la guía oficial: Arquitectura 9, Spark SQL 9, API de DataFrames 14, "
    "Troubleshooting y Tuning 4, Structured Streaming 5, Spark Connect 2, Pandas API on Spark 2.",
    "En el código, <i>F</i> es <i>pyspark.sql.functions</i>, <i>Window</i> es <i>pyspark.sql.Window</i> y "
    "<i>ps</i> es <i>pyspark.pandas</i>.",
    "Después de corregir, ejecuta el notebook <i>B22_verificacion_simulacros</i> para ver en Spark el resultado de "
    "las preguntas de código.",
    "Registra tu nota por sección en la tabla de la guía del Bloque 22 para saber qué repasar.",
]
NOTA = ("Preguntas originales escritas para este curso siguiendo los objetivos de la guía oficial (agosto 2026). "
        "No reproducen preguntas reales del examen ni de simuladores comerciales, y no se repiten entre los tres "
        "simulacros. Los resultados de código se verificaron con Apache Spark 4.0.1 y en Databricks serverless.")

if __name__ == "__main__":
    for letra, preguntas in SIMULACROS.items():
        comprobar(preguntas)
        construir_evaluacion(
            preguntas, CARPETA / f"B22_simulacro_{letra}",
            titulo=f"Simulacro {letra}" + (" · Examen final" if letra == "C" else ""),
            subtitulo="Bloque 22 · Simulacros adicionales · Databricks Certified Associate Developer for Apache Spark",
            encabezado=f"Bloque 22 · Simulacro {letra}", minutos=90,
            instrucciones_extra=INSTRUCCIONES, nota_origen=NOTA)
