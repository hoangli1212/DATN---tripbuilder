# -*- coding: utf-8 -*-
"""Chuyen script co o '# %%' thanh notebook Colab (.ipynb, bat GPU T4).
CHAY (tu thu muc tripbuilder\\colab):  python tao_notebook.py train_cosine_colab.py train_reranker_colab.py"""
import json
import sys


def chuyen(f_py):
    cells, cur, kind, title = [], [], None, None

    def flush():
        body = "\n".join(cur).strip("\n")
        if kind == "md":
            txt = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in body.split("\n"))
            cells.append(dict(cell_type="markdown", metadata={}, source=txt.splitlines(True)))
        elif kind == "code":
            if title:
                cells.append(dict(cell_type="markdown", metadata={}, source=[f"### {title}"]))
            if body.strip():
                cells.append(dict(cell_type="code", metadata={}, execution_count=None, outputs=[],
                                  source=body.splitlines(True)))

    for l in open(f_py, encoding="utf-8").read().split("\n"):
        if l.startswith("# %%"):
            if kind:
                flush()
            cur = []
            kind, title = ("md", None) if "[markdown]" in l else ("code", l[4:].strip() or None)
            continue
        if kind:
            cur.append(l)
    flush()
    nb = dict(nbformat=4, nbformat_minor=0, cells=cells,
              metadata=dict(accelerator="GPU", colab=dict(provenance=[], gpuType="T4"),
                            kernelspec=dict(name="python3", display_name="Python 3"), language_info=dict(name="python")))
    f_nb = f_py[:-3] + ".ipynb"
    json.dump(nb, open(f_nb, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f_nb, len(cells), "o")


for f in sys.argv[1:]:
    chuyen(f)
