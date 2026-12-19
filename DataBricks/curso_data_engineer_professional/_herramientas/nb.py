"""Utilidades mínimas para construir notebooks (.ipynb) compatibles con Databricks."""
import textwrap
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def _limpiar(texto: str) -> str:
    return textwrap.dedent(texto).strip("\n")


class Notebook:
    def __init__(self):
        self.celdas = []

    def md(self, texto: str):
        self.celdas.append(new_markdown_cell(_limpiar(texto)))
        return self

    def code(self, texto: str):
        self.celdas.append(new_code_cell(_limpiar(texto)))
        return self

    def guardar(self, ruta: Path):
        nb = new_notebook(cells=self.celdas)
        nb.metadata = {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
            # Databricks reconoce este metadato al importar el .ipynb
            "application/vnd.databricks.v1+notebook": {"language": "python",
                                                       "notebookName": Path(ruta).stem},
        }
        ruta = Path(ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        nbformat.write(nb, ruta)
        print(f"Notebook escrito: {ruta}")
