"""Build the self-contained Colab notebook from ``src/wdbc_ann.py`` and ``src/experiment.py``.

``experiment.py`` holds the narrative and the analysis. Its ``# %% [include] <name>`` cells are
replaced by the section of the same name from ``wdbc_ann.py``, so no code is written twice.

Usage: python tools/build_notebook.py [--execute]
"""

import argparse
import re
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "breast_cancer_ann_taguchi.ipynb"
CELL_MARKER = re.compile(r"^# %%(?: \[(?P<kind>[\w-]+)\])?(?: (?P<name>\w+))?$", re.MULTILINE)


def split_cells(source: str) -> list[tuple[str, str, str]]:
    """Split a percent-format script into ``(kind, name, body)`` cells."""
    markers = list(CELL_MARKER.finditer(source))
    ends = [m.start() for m in markers[1:]] + [len(source)]
    return [
        (marker["kind"] or "code", marker["name"] or "", source[marker.end() : end].strip())
        for marker, end in zip(markers, ends, strict=True)
    ]


def build() -> nbformat.NotebookNode:
    """Assemble the notebook in memory."""
    library = (ROOT / "src" / "wdbc_ann.py").read_text(encoding="utf-8")
    sections = {name: body for kind, name, body in split_cells(library) if kind == "section"}
    cells = []
    for kind, name, body in split_cells((ROOT / "src/experiment.py").read_text(encoding="utf-8")):
        if kind == "script-only":
            continue
        if kind == "markdown":
            text = re.sub(r"^# ?", "", body, flags=re.MULTILINE)
            cells.append(nbformat.v4.new_markdown_cell(text))
        else:
            cells.append(nbformat.v4.new_code_cell(sections[name] if kind == "include" else body))
    for number, cell in enumerate(cells):
        cell["id"] = f"cell-{number:02d}"
    metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "colab": {"provenance": []},
    }
    return nbformat.v4.new_notebook(cells=cells, metadata=metadata)


def main() -> None:
    """Write the notebook, optionally executing it so that the outputs are embedded."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="run every cell before saving")
    notebook = build()
    if parser.parse_args().execute:
        from nbclient import NotebookClient

        NotebookClient(notebook, timeout=None, resources={"metadata": {"path": ROOT}}).execute()
    nbformat.write(notebook, NOTEBOOK)
    print(f"wrote {NOTEBOOK.name}")


if __name__ == "__main__":
    main()
