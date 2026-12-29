"""Chapter 22, sensitivity: replace the model's RMD age 73 with 75,
the age the law sets for people born in 1960 or later, and rerun
ch22_real.py.

The model's saver starts withdrawing at 65 (START_AGE). Someone 65
in 2026 was born around 1961, so the legal age would be 75.
Needs DIGITAL_ROOT, like ch22_real.py.
"""
import runpy
import sys
from pathlib import Path

sys.argv = ["ch22_real.py", "75"]
runpy.run_path(str(Path(__file__).with_name("ch22_real.py")),
               run_name="__main__")
