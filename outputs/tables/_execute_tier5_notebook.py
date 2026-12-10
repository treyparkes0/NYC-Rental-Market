"""Execute a notebook without nbclient and store text, HTML, and figure outputs."""

import base64
import io
import sys
import traceback
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
import pandas as pd
from nbformat.v4 import new_output

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "notebooks" / "05_exploratory_analysis.ipynb"
current = {"events": []}


def display(obj):
    if isinstance(obj, pd.DataFrame):
        current["events"].append(
            ("html", obj.to_html(), obj.to_string())
        )
    elif isinstance(obj, pd.Series):
        current["events"].append(("text", obj.to_string()))
    else:
        current["events"].append(("text", str(obj)))


def capturing_show(*args, **kwargs):
    for num in plt.get_fignums():
        fig = plt.figure(num)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=120, bbox_inches="tight")
        current["events"].append(("png", buffer.getvalue()))


plt.show = capturing_show

def events_to_outputs(events):
    outputs = []
    text_chunks = []

    def flush_text():
        if text_chunks:
            outputs.append(
                new_output(output_type="stream", name="stdout", text="".join(text_chunks))
            )
            text_chunks.clear()

    for event in events:
        kind = event[0]
        if kind == "stdout":
            text_chunks.append(event[1])
        elif kind == "text":
            flush_text()
            outputs.append(
                new_output(
                    output_type="display_data",
                    data={"text/plain": event[1]},
                    metadata={},
                )
            )
        elif kind == "html":
            flush_text()
            outputs.append(
                new_output(
                    output_type="display_data",
                    data={"text/plain": event[2], "text/html": event[1]},
                    metadata={},
                )
            )
        elif kind == "png":
            flush_text()
            encoded = base64.b64encode(event[1]).decode("ascii")
            outputs.append(
                new_output(
                    output_type="display_data",
                    data={"image/png": encoded, "text/plain": "<Figure>"},
                    metadata={"image/png": {"width": 720}},
                )
            )
    flush_text()
    return outputs


def notebook_print(*args, **kwargs):
    sep = kwargs.get("sep", " ")
    end = kwargs.get("end", "\n")
    current["events"].append(("stdout", sep.join(str(arg) for arg in args) + end))


def main():
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    namespace = {"__name__": "__main__", "print": notebook_print}
    exec_count = 0
    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue
        exec_count += 1
        current["events"] = []
        stderr = io.StringIO()
        try:
            with redirect_stderr(stderr):
                exec(cell.source, namespace)
        except Exception:
            print(f"Cell {exec_count} failed")
            print(cell.source[:800])
            traceback.print_exc()
            raise
        events = list(current["events"])
        if stderr.getvalue():
            events.append(("stdout", stderr.getvalue()))
        cell.outputs = events_to_outputs(events)
        cell.execution_count = exec_count
        print(f"cell {exec_count} outputs {len(cell.outputs)}")
    nbformat.write(notebook, NOTEBOOK)
    print("saved", NOTEBOOK)


if __name__ == "__main__":
    main()
