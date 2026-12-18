#!/bin/bash
# Construye y prueba en local todas las piezas de un bloque.
# Uso (desde la raíz del curso): bash _herramientas/construir_bloque.sh 04 bloque_04_cdc_scd
set -e
B=$1; D=$2
python _herramientas/construir_bloque_${B}_notebook.py
python _herramientas/construir_bloque_${B}_pdf.py
python _herramientas/construir_bloque_${B}_evaluacion.py
python _herramientas/probar_notebook.py $D/B${B}_teoria_*.ipynb 2>&1 | sed 's/.*\r//' | grep -E "^Traceback|Error|✅ Todas" | grep -v WARN | head -5
bash _herramientas/calcular_valores.sh $B $D 2>&1 | sed 's/.*\r//' | grep -E "Ejercicio|VALORES|Todas|Assert"
python _herramientas/construir_readmes.py > /dev/null
