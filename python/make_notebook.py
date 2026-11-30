"""Builds notebooks/berka_colab.ipynb (Stages 6-8 and 13) from the stage scripts. No Jupyter needed to build it."""
import json, re, pathlib
def cell(kind, text):
    base = {"cell_type": kind, "metadata": {}, "source": text.splitlines(True)}
    return base | ({"outputs": [], "execution_count": None} if kind == "code" else {})
def body(path):
    s = pathlib.Path(path).read_text(); return re.sub(r'^""".*?"""\n', "", s, count=1, flags=re.S).strip() + "\n"
cells = [cell("markdown", "# Berka bank project - Stages 6-8 and 13 (Colab notebook)\nRun the cells top to bottom. Each stage is also a script in `python/`."),
 cell("markdown", "## Setup\nReplace the URL with your GitHub repository (or upload the repository folder to Colab and `%cd` into it)."),
 cell("code", "# !git clone https://github.com/<your-user>/berka_project.git\n# %cd berka_project\nimport os; print(os.getcwd(), os.listdir('.'))\n")]
for title, f, note in [("Stage 8 - cleaning (raw -> clean)", "python/stage8_cleaning.py", "Run this first: it creates `data/clean/*.csv` from the dirty `data/raw/*.csv`."),
                       ("Stage 6 - pure Python (no pandas)", "python/stage6_pure_python.py", "Risk bands with csv, dicts, loops and functions."),
                       ("Stage 7 - NumPy and Pandas", "python/stage7_numpy_pandas.py", "Import, head/info/describe, loc/iloc, new columns, vectorised calculation."),
                       ("Stage 13 - integrated analysis (needs data/berka.db from `python sql/run_sql.py`)", "python/stage13_integrated_analysis.py", "Which segment has the highest bad-loan risk?")]:
    cells += [cell("markdown", f"## {title}\n{note}"), cell("code", body(f))]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open("notebooks/berka_colab.ipynb", "w"), indent=1); print("cells:", len(cells))
