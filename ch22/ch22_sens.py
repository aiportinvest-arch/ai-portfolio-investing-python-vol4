"""22장 민감도: 모형의 RMD 나이 73 을 법이 1960년 이후 출생자에게 정한 75 로 바꿔 ch22_real.py 를 다시 돌린다.

모형의 저축자는 65세에 인출을 시작하고(START_AGE) 2026년에 65세면 1961년생 무렵이므로 법대로라면 75세다.
환경 변수 DIGITAL_ROOT 가 필요하다(ch22_real.py 와 같음).
"""
import runpy
import sys
from pathlib import Path

sys.argv = ["ch22_real.py", "75"]
runpy.run_path(str(Path(__file__).with_name("ch22_real.py")), run_name="__main__")
