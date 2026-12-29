"""Capítulo 24, sensibilidad: impuesto sobre retiros de 0 a 40% en
pasos más finos.

Vuelve a correr ch24_real.py con las tasas como argumentos e imprime
solo la tabla extra. Defina DIGITAL_ROOT como la carpeta
book8_digital_asset.
"""
import io
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
TAX = ["0.05", "0.15", "0.25", "0.3", "0.35", "0.4"]
HEAD = "prob. de quedarse sin dinero con otras tasas (%)"
buf = io.StringIO()
buf.reconfigure = lambda **k: None  # ch24_real llama reconfigure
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
