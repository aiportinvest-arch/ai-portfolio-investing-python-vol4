"""24장 바꿔 돌리기: 인출 세율을 0~40% 로 촘촘히 바꿔 바닥날 확률을 잰다.

ch24_real.py 를 세율 인자와 함께 다시 돌리고, 추가 세율 표만 골라 찍는다.
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다.
"""
import io
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
TAX = ["0.05", "0.15", "0.25", "0.3", "0.35", "0.4"]
buf = io.StringIO()
buf.reconfigure = lambda **k: None          # ch24_real 의 reconfigure 호출을 받아 준다
sys.argv = ["ch24_real.py"] + TAX
code = 0
with redirect_stdout(buf):
    try:
        runpy.run_path(str(Path(__file__).with_name("ch24_real.py")), run_name="__main__")
    except SystemExit as e:
        code = e.code or 0
lines = buf.getvalue().splitlines()
print("\n".join(lines[:3]))
if "추가 세율의 바닥날 확률(%)" in lines:
    rest = lines[lines.index("추가 세율의 바닥날 확률(%)"):]
    print("\n".join(rest[:rest.index("")] if "" in rest else rest))
sys.exit(code)
