"""
Construye los simulacros del Bloque 25: tres exámenes completos (A, B y C) de 60 preguntas en inglés con traducción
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
    "A": balancear(preguntas_simulacro_a.PREGUNTAS, semilla=2501),
    "B": balancear(preguntas_simulacro_b.PREGUNTAS, semilla=2502),
    "C": balancear(preguntas_simulacro_c.PREGUNTAS, semilla=2503),
}

INSTRUCCIONES = [
    "La distribución sigue los pesos de la guía oficial: Desarrollo de código 14, Ingesta 7, Manipulación 7, "
    "Monitoreo 6, Optimización 9, Seguridad 5, Gobierno 3, Depuración y despliegue 6, Modelado 3.",
    "El código está en SQL de Databricks y en Python (PySpark).",
    "Después de corregir cada simulacro, ejecuta el notebook <i>B25_verificacion_simulacros</i> para ver el resultado "
    "de las preguntas de código.",
    "Registra tu nota por sección en la tabla de la guía del Bloque 25 para saber qué repasar.",
]
NOTA = ("Preguntas originales escritas para este curso siguiendo los objetivos de la guía oficial (9 de octubre de "
        "2026). No reproducen preguntas reales del examen ni de simuladores comerciales, y no se repiten entre los tres "
        "simulacros. Los resultados de código se verificaron con Apache Spark 4.0.1 + Delta Lake 4.0; las preguntas con "
        "sintaxis exclusiva de Databricks siguen la documentación oficial.")

if __name__ == "__main__":
    for letra, preguntas in SIMULACROS.items():
        comprobar(preguntas)
        construir_evaluacion(
            preguntas, CARPETA / f"B25_simulacro_{letra}",
            titulo=f"Simulacro {letra}" + (" · Examen final" if letra == "C" else ""),
            subtitulo="Bloque 25 · Simulacros · Databricks Certified Data Engineer Professional",
            encabezado=f"Bloque 25 · Simulacro {letra}", minutos=120,
            instrucciones_extra=INSTRUCCIONES, nota_origen=NOTA)
