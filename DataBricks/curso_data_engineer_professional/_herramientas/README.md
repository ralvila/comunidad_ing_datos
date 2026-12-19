# Herramientas (para quienes mantienen el curso)

Los notebooks y PDF del curso se **generan con código**, para poder corregirlos y regenerarlos fácilmente. Los
estudiantes no necesitan esta carpeta.

```bash
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 delta-spark==4.0.0 reportlab matplotlib nbformat "pandas>=2.2,<3" pyarrow \
            pytest setuptools wheel pyyaml

cd ..   # raíz del curso
python _herramientas/construir_configuracion.py           # 00_inicio/00_configuracion.ipynb
python _herramientas/construir_tutorial_free_edition.py   # 00_inicio/Tutorial_Databricks_Free_Edition.pdf
bash _herramientas/construir_bloque.sh 01 bloque_01_ingesta_bronce   # notebook, PDF, evaluación, ejercicios y pruebas
# ... lo mismo para los bloques 02 a 24
python _herramientas/construir_bloque_25_simulacros.py    # simulacros A, B y C + solucionarios (preguntas_simulacro_*.py)
python _herramientas/construir_bloque_25_notebook.py      # notebook de verificación de los simulacros
python _herramientas/construir_bloque_25_pdf.py           # guía del examen (usa figuras_bloque_25.py)
python _herramientas/construir_readmes.py                 # README general, de cada bloque y del Bloque 25
```

Piezas de cada bloque `NN`:

| Archivo | Genera |
|---|---|
| `construir_bloque_NN_notebook.py` | Notebook de teoría (usa `plantilla.py` y los casos hipotéticos de `casos.py`) |
| `construir_bloque_NN_pdf.py` + `figuras_bloque_NN.py` | Guía teórica en PDF con diagramas y tabla de casos |
| `construir_bloque_NN_ejercicios.py` | Cuaderno de ejercicios; `VALORES` lo rellena `calcular_valores.sh` |
| `construir_bloque_NN_evaluacion.py` | Evaluación de 25 preguntas y solucionario |
| `pruebas/resolver_ejercicios_bNN.py` | Soluciones de referencia (**no** compartir con estudiantes) |

## Módulos compartidos

| Archivo | Contenido |
|---|---|
| `bloques.py` | Catálogo de bloques: carpeta, título, temas y objetivos del examen |
| `casos.py` | Casos hipotéticos (sí / no / depende) de cada bloque, para el notebook y el PDF |
| `codigo_configuracion.py` | Celda de configuración que llevan todos los notebooks (`RUTA_DATOS`, `tabla()`…) |
| `codigo_bloques.py` | Celdas de preparación de cada bloque (datos deterministas y emuladores) |
| `comun.py`, `plantilla.py` | Referencias, cabeceras, ejercicios con huellas SHA-256 |
| `nb.py`, `pdf_estilos.py`, `evaluacion.py`, `figuras_comun.py` | Constructores de notebooks, PDF, evaluaciones y diagramas |
| `simulacros.py`, `preguntas_simulacro_*.py` | Distribución oficial y preguntas de los simulacros |

## Pruebas

```bash
cd ..   # raíz del curso
python _herramientas/probar_notebook.py bloque_04_cdc_scd/B04_teoria_cdc_scd.ipynb   # en local
bash _herramientas/probar_resuelto.sh 04 bloque_04_cdc_scd        # ejercicios con soluciones de referencia
bash _herramientas/calcular_valores.sh 04 bloque_04_cdc_scd       # recalcula los valores esperados
# En Databricks (variables DATABRICKS_HOST y DATABRICKS_TOKEN): sube y ejecuta en serverless
python _herramientas/probar_en_databricks.py [--resolver] bloque_04_cdc_scd/B04_ejercicios.ipynb
```

Lo exclusivo de Databricks se practica con emuladores; los valores que dependen de la plataforma real deben
revisarse ejecutando los notebooks en un workspace.
