"""15장 연습문제 확인. [1]·[3]은 표준 라이브러리 계산, [2]·[4]는 DIGITAL_ROOT 의 저장 결과와 자료를 읽는다."""

import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
SB, SC, RHO = 0.0934, 0.7191, 0.3094


def pv(w, rho=RHO):
    v = (1 - w) ** 2 * SB ** 2 + w ** 2 * SC ** 2 + 2 * w * (1 - w) * rho * SB * SC
    return math.sqrt(v)


print("[문제 1] 점추정 변화가 0.5%p 에 닿는 가장 작은 비중(이분법)")
a, b = 0.0, 0.15
for _ in range(60):
    m = (a + b) / 2
    a, b = (m, b) if pv(m) - SB < 0.005 else (a, m)
print(f"  w = {b * 100:.2f}%  (그 비중의 변화 {(pv(b) - SB) * 100:+.3f}%p)")

print("\n[문제 3] 5% 비중에서 포트폴리오 분산 가운데 비트코인 몫")
w = 0.05
share = (w * w * SC ** 2 + w * (1 - w) * RHO * SB * SC) / pv(w) ** 2
print(f"  (w²σc² + w(1-w)ρσbσc) / σp² = {share:.3f}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\n환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없어 [2]·[4]는 건너뜁니다."
          " out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import v8  # noqa: E402

print("\n[문제 2] 잣대가 연 1%포인트였다면 어느 비중이 판정을 받나(저장 구간 아래 끝 기준)")
for wt in v8.W8:
    fn = os.path.join(ROOT_ENV, "results8", "main_v", "V3", v8.wtag(wt) + ".json")
    with open(fn, encoding="utf-8") as f:
        r = json.load(f)
    print(f"  {v8.wtag(wt):6s} 아래 끝 {r['lo'] * 100:+.3f}%p -> 잣대 0.5: {r['label']:+d},"
          f" 잣대 1.0: {'+1' if r['lo'] >= 0.01 else '+0'}")

print("\n[문제 4] 비트코인–주식 상관을 2020-03 앞뒤로 나누면")
p = v8.panel().loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna()
PARTS = (("2014-09~2020-02", p.loc[:"2020-02"]), ("2020-03~2026-06", p.loc["2020-03":]),
         ("2014-09~2020-07(엔진 전반)", p.iloc[:71]),
         ("2020-08~2026-06(엔진 후반)", p.iloc[-71:]))
for nm, part in PARTS:
    r = np.corrcoef(part["BTC"], part["US_EQ"])[0, 1]
    print(f"  {nm:26s} {len(part):3d}개월  상관 {r:+.3f}")
