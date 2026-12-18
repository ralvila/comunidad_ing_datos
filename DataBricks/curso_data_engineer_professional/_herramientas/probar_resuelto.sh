#!/bin/bash
# Uso (desde la raíz del curso): bash _herramientas/probar_resuelto.sh 01 bloque_01_plataforma_workspace
set -e
B=$1; D=$2
python _herramientas/pruebas/resolver_ejercicios_b$B.py $D/B${B}_ejercicios.ipynb > /dev/null
cp /tmp/B${B}_ejercicios_resuelto.ipynb $D/_tmp.ipynb
python _herramientas/probar_notebook.py $D/_tmp.ipynb 2>&1 | grep -E "Ejercicio|VALORES|Error|Traceback|✅ Todas" | grep -v WARN || true
rm -f $D/_tmp.ipynb
