"""The committed notebook must contain exactly the code of the source files."""

import build_notebook
import nbformat


def test_notebook_is_in_sync_with_the_sources():
    committed = nbformat.read(build_notebook.NOTEBOOK, as_version=4)
    expected = build_notebook.build()
    assert [(c.cell_type, c.source) for c in committed.cells] == [
        (c.cell_type, c.source) for c in expected.cells
    ]


def test_notebook_code_is_valid_python():
    for cell in build_notebook.build().cells:
        if cell.cell_type == "code":
            compile(cell.source, cell.id, "exec", dont_inherit=True)
