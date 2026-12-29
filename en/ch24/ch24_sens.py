"""Chapter 24, vary it: withdrawal tax from 0 to 40% in finer
steps.

Reruns ch24_real.py with tax arguments and prints only the extra
table. Set DIGITAL_ROOT to the book8_digital_asset folder.
"""
import io
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
TAX = ["0.05", "0.15", "0.25", "0.3", "0.35", "0.4"]
HEAD = "chance of running out at extra tax rates (%)"
buf = io.StringIO()
buf.reconfigure = lambda **k: None  # ch24_real calls reconfigure
sys.argv = ["ch24_real.py"] + TAX
code = 0
with redirect_stdout(buf):
    try:
        runpy.run_path(
            str(Path(__file__).with_name("ch24_real.py")),
            run_name="__main__")
    except SystemExit as e:
        code = e.code or 0
lines = buf.getvalue().splitlines()
print("\n".join(lines[:3]))
if HEAD in lines:
    rest = lines[lines.index(HEAD):]
    end = rest.index("") if "" in rest else len(rest)
    print("\n".join(rest[:end]))
sys.exit(code)
