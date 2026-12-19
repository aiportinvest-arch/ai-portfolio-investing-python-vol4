"""28장 연습문제 풀이 확인: 원본 core8.sb_index·vi8.level_returns 를 읽기 전용으로 불러 본다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch28_ex.py
"""
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vi8 as V  # noqa: E402

n = 142
# 문제 1: 뒤 절반 생성기의 지수는 모두 71~141 안에 있는가
IDX = C.sb_index(720, 2000, 6.0, C.rng_for(43, 15, 0, 0), total=n - n // 2) + n // 2
print(f"문제 1  뒤 절반 지수의 최솟값 {IDX.min()}, 최댓값 {IDX.max()}")

# 문제 2: 평균 블록 L 이면 한 삶 720개월에 새 블록이 몇 번 시작하나
#         (이어 붙인 곳 = 지수가 +1 이 아닌 곳)
for L in (1.0, 3.0, 6.0, 12.0):
    I = C.sb_index(720, 2000, L, C.rng_for(43, 99, 0, 0), total=n)
    jumps = (np.diff(I, axis=1) % n != 1).sum(1).mean() + 1
    print(f"문제 2  L={L:>4}: 새 블록 평균 {jumps:6.1f}번 (손계산 약 720/L = {720 / L:.0f})")

# 문제 3: 두 절반의 실질 월평균(주식, 비트코인 같음·역사 수준)
_, LV, _ = V.level_returns()
for nm, sl in (("앞 절반", slice(0, 71)), ("뒤 절반", slice(71, n))):
    print(f"문제 3  {nm}: 주식 {LV['history'][sl, 0].mean():+.3%},"
          f" 채권 {LV['history'][sl, 1].mean():+.3%},"
          f" 비트코인(같음) {LV['equal'][sl, 3].mean():+.3%}")
