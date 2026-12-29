"""Run each playground in its own kernel, leaving the notebook files unchanged."""
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient


def check(path):
    book = nbformat.read(path, as_version=4)
    nbformat.validate(book)
    # The standard Python kernel launches from the active virtual environment.
    print(f"Running {path.parent.name}", flush=True)
    client = NotebookClient(book, timeout=120, kernel_name="python3")
    client.execute(cwd=str(path.parent))
    plots = 0
    for cell in book.cells:
        for output in cell.get("outputs", []):
            if output.output_type == "stream" and output.name == "stdout":
                print(output.text.rstrip())
            if "image/png" in output.get("data", {}):
                plots += 1
    if plots < 2:
        raise RuntimeError(f"Expected loss and probe plots in {path}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for folder in sys.argv[1:] or ("rnn", "cnn", "attention", "transformer"):
        check(root / folder / "playground.ipynb")
