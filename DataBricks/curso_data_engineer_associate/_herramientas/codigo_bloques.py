"""Celdas de preparación de cada bloque (compartidas entre el notebook de teoría y el de ejercicios)."""

PREP_B01 = '''
# 🧰 Preparación del Bloque 1
from pyspark.sql import functions as F


def listar_archivos(ruta):
    """Lista una carpeta: dbutils.fs.ls en Databricks; os.scandir en local. Devuelve (nombre, bytes, es_carpeta)."""
    if EN_DATABRICKS:
        return [(f.name.rstrip("/"), f.size, f.isDir()) for f in dbutils.fs.ls(ruta)]  # noqa: F821
    return sorted((e.name, e.stat().st_size if e.is_file() else 0, e.is_dir()) for e in os.scandir(ruta))


print("✅ Bloque 1 listo. Carpetas de la landing:", [n for n, _, d in listar_archivos(RUTA_LANDING) if d])
'''

PREP_B02 = '''
# 🧰 Preparación del Bloque 2
import json
import math


def leer_conf(clave, defecto="(no disponible)"):
    """Lee una configuración de Spark sin fallar si el cómputo no la expone (serverless limita muchas)."""
    try:
        return spark.conf.get(clave)
    except Exception:
        return defecto


# Tarifas FICTICIAS en USD por DBU, solo para practicar cálculos (las reales dependen de la nube, la región y el
# plan; consulta https://www.databricks.com/product/pricing).
TARIFA_DBU = {"all_purpose": 0.55, "jobs": 0.15, "sql_pro": 0.55, "sql_serverless": 0.70,
              "serverless_jobs": 0.35, "serverless_notebooks": 0.75}
print("✅ Bloque 2 listo. Tarifas de práctica (USD/DBU, ficticias):", TARIFA_DBU)
'''

DATOS_EJ_B02 = r"""
# 🧰 Datos de los ejercicios del Bloque 2 (no modificar)
COSTO_VM_USD_HORA = 4.0     # costo ficticio de las máquinas virtuales de un cluster clásico (pagado a la nube)

CONFIGS = [(2, 16, 128), (8, 4, 32), (4, 8, 64), (16, 4, 16), (1, 64, 512)]   # (workers, cores c/u, GB c/u)

ONDAS = [(200, 2, 4), (8, 4, 2), (1000, 10, 8), (64, 4, 16), (9, 2, 4)]        # (particiones, workers, cores c/u)

CLUSTERS = [
    {"spark_version": "18.0.x-scala2.13", "autoscale": {"min_workers": 1, "max_workers": 4},
     "autotermination_minutes": 20, "data_security_mode": "USER_ISOLATION"},
    {"spark_version": "18.0.x-cpu-ml-scala2.13", "num_workers": 8, "autotermination_minutes": 0,
     "data_security_mode": "SINGLE_USER"},
    {"spark_version": "18.0.x-scala2.13", "num_workers": 2, "data_security_mode": "NONE",
     "spark_conf": {"spark.executor.memory": "20g"}},
    {"spark_version": "17.3.x-scala2.13", "autoscale": {"min_workers": 2, "max_workers": 6},
     "autotermination_minutes": 60, "data_security_mode": "NONE"},
    {"spark_version": "18.0.x-gpu-ml-scala2.13", "autoscale": {"min_workers": 1, "max_workers": 2},
     "spark_conf": {"spark.executor.memory": "8g", "spark.sql.shuffle.partitions": "64"}},
]

CARGAS = [
    {"tipo": "interactivo"},
    {"tipo": "job", "puede_esperar": True},
    {"tipo": "job", "puede_esperar": False},
    {"tipo": "bi"},
    {"tipo": "pipeline"},
    {"tipo": "interactivo", "necesita_rdd_o_r": True},
    {"tipo": "job", "puede_esperar": True, "necesita_rdd_o_r": True},
    {"tipo": "bi", "necesita_rdd_o_r": False},
]

PENDIENTES = [3, 10, 30, 40, 40, 12, 4, 0, 0, 22, 5, 0]    # tareas pendientes en cada minuto

JOB_JSON = '''
{"name": "ventas_diarias",
 "job_clusters": [{"job_cluster_key": "etl", "new_cluster": {"spark_version": "18.0.x-scala2.13", "num_workers": 4}}],
 "environments": [{"environment_key": "default", "spec": {"environment_version": "4"}}],
 "tasks": [
   {"task_key": "ingestar", "notebook_task": {"notebook_path": "/etl/ingestar"}, "job_cluster_key": "etl"},
   {"task_key": "limpiar", "depends_on": [{"task_key": "ingestar"}],
    "notebook_task": {"notebook_path": "/etl/limpiar"}, "existing_cluster_id": "0101-abc"},
   {"task_key": "agregar", "depends_on": [{"task_key": "limpiar"}],
    "notebook_task": {"notebook_path": "/etl/agregar"}},
   {"task_key": "exportar", "depends_on": [{"task_key": "agregar"}],
    "spark_python_task": {"python_file": "/etl/exportar.py"}, "environment_key": "default"},
   {"task_key": "reporte", "depends_on": [{"task_key": "agregar"}],
    "notebook_task": {"notebook_path": "/etl/reporte"}, "existing_cluster_id": "0202-xyz"},
   {"task_key": "refrescar_dashboard", "depends_on": [{"task_key": "agregar"}],
    "sql_task": {"warehouse_id": "wh-1", "query": {"query_id": "q-9"}}}
 ]}
'''
print("Listo: COSTO_VM_USD_HORA, CONFIGS, ONDAS, CLUSTERS, CARGAS, PENDIENTES, JOB_JSON")
"""
