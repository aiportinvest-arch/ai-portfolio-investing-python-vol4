"""Capítulo 22, sensibilidad: cambiar la edad de 73 del modelo por 75,
la que la ley fija para los nacidos en 1960 o después, y volver a
correr ch22_real.py.

El ahorrador del modelo empieza a retirar a los 65 (START_AGE). Quien
tiene 65 en 2026 nació hacia 1961, así que la edad legal sería 75.
Requiere DIGITAL_ROOT, como ch22_real.py.
"""
import runpy
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.argv = ["ch22_real.py", "75"]
runpy.run_path(str(Path(__file__).with_name("ch22_real.py")),
               run_name="__main__")
