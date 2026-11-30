"""Execute every chapter in order and replace its saved outputs after success."""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]


def execute_notebook(path, timeout):
    notebook = nbformat.read(path, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.execution_count = None
            cell.outputs = []
            cell.metadata.pop("execution", None)

    start = perf_counter()
    name = path.relative_to(ROOT)
    print(f"RUN {name}", flush=True)
    client = NotebookClient(
        notebook, timeout=timeout, kernel_name="hcmus-wids", allow_errors=False,
        record_timing=False, resources={"metadata": {"path": str(path.parent)}},
    )
    client.execute()
    cells = [cell for cell in notebook.cells if cell.cell_type == "code" and cell.source.strip()]
    if any(cell.execution_count is None or any(o.output_type == "error" for o in cell.outputs)
           for cell in cells):
        raise RuntimeError(f"Incomplete or failed execution in {name}")
    nbformat.validate(notebook)

    with NamedTemporaryFile(dir=path.parent, suffix=".ipynb", delete=False) as temporary:
        destination = Path(temporary.name)
    try:
        nbformat.write(notebook, destination)
        destination.chmod(path.stat().st_mode & 0o777)
        destination.replace(path)
    finally:
        destination.unlink(missing_ok=True)
    print(f"PASS {name} | {len(cells)} code cells | {perf_counter() - start:.1f}s", flush=True)


def main():
    chapters = [*sorted(ROOT.glob("book/tabular/0[1-7]_*.ipynb")),
                *sorted(ROOT.glob("book/text/0[1-4]_*.ipynb"))]
    if len(chapters) != 11:
        raise RuntimeError(f"Expected 11 notebooks, found {len(chapters)}")
    choices = [str(path.relative_to(ROOT)) for path in chapters]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=1800, help="Timeout per code cell (seconds)")
    parser.add_argument("--from", dest="first", choices=choices, help="Resume at this chapter")
    args = parser.parse_args()
    first = choices.index(args.first) if args.first else 0
    for chapter in chapters[first:]:
        execute_notebook(chapter, args.timeout)


if __name__ == "__main__":
    main()
