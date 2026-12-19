"""7장 실제 자료: desc8.q7 의 단기국채 12개월 수익률(tb12)을 원본 표본에서 다시 계산하고,
저장된 Q7 서술 칸 12개(results8/main/Q7/none)와 대조한다. 단기국채 12개월 수익률의 역사도 찍는다.

desc8.q7 은 결과 파일을 쓰므로 부르지 않고, 같은 줄을 이 스크립트 안에 다시 적었다.
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import run8 as R  # noqa: E402
import desc8 as D  # noqa: E402

RES = os.path.join(ROOT_ENV, "results8", "main", "Q7", "none")

# 1) desc8.py:60-61 과 같은 계산
X, _, dt = R.sample("S1_BTC")
tb12 = float(np.prod(1 + X[-12:, 2]) - 1)
print(f"표본 S1_BTC: {dt[0]:%Y-%m} ~ {dt[-1]:%Y-%m}, {len(dt)}개월")
print(
    f"마지막 12개월({dt[-12]:%Y-%m} ~ {dt[-1]:%Y-%m}) 단기국채 복리 수익률 tb12 = {tb12:.6f}"
)
print("마지막 12개월 월 수익(%): " + " ".join(f"{v * 100:.3f}" for v in X[-12:, 2]))
Xe, _, de = R.sample("S1_ETH")
print(
    f"S1_ETH 로 계산하면: {float(np.prod(1 + Xe[-12:, 2]) - 1):.6f} (표본 끝이 같으므로 같다)"
)

# 2) 저장 칸 12개와 대조
names = [c.split("/")[-1] for c in D.DESC_CELLS if c.startswith("Q7/")]
print(f"\nDESC_CELLS 의 Q7 칸: {len(names)}개, 폴더의 파일: {len(os.listdir(RES))}개")
print(
    "칸 이름              p       L      p×L(저장)   p×L(재계산)  tb12 같음  tb12 보다 큼"
)
ok = 0
for nm in names:
    with open(os.path.join(RES, nm + ".json"), encoding="utf-8") as f:
        rec = json.load(f)
    p, L = rec["annual_depeg_probability"], rec["loss_given_depeg"]
    same = (
        abs(rec["expected_annual_loss"] - p * L) < 1e-15
        and rec["tbill_last_12m_return"] == tb12
    )
    ok += same
    print(
        f"{nm:18s} {p:6.3f}  {L:5.2f}   {rec['expected_annual_loss']:.5f}     {p * L:.5f}"
        f"      {str(rec['tbill_last_12m_return'] == tb12):5s}     {p * L > tb12}"
    )
print(f"저장값과 같은 칸: {ok}/{len(names)}")

# 3) 파일 이름의 :g 서식
print(
    "\n파일 이름 서식: "
    + ", ".join(f"{v}*100 = {v * 100!r} -> '{v * 100:g}'" for v in (0.005, 0.02, 0.1, 0.07))
)

# 4) 단기국채 12개월 수익률의 역사(패널 전체, 월말 기준 이동 12개월)
p = R.panel()
tb = p["TBILL"].dropna()
roll = (1 + tb).rolling(12).apply(np.prod, raw=True) - 1
roll = roll.dropna()
print(f"\n단기국채 열: {tb.index[0]:%Y-%m} ~ {tb.index[-1]:%Y-%m}, {len(tb)}개월")
for y in (1981, 2000, 2008, 2015, 2019, 2021, 2023, 2024, 2025, 2026):
    s = roll[roll.index.year == y]
    if len(s):
        print(f"  {y}년 마지막 달 12개월 수익률: {s.iloc[-1]:.2%}")
mx = roll.idxmax()
print(f"  최고 {roll.max():.2%}({mx:%Y-%m}), 최저 {roll.min():.2%}({roll.idxmin():%Y-%m})")
s1 = roll.loc["2014-09":"2026-06"]
print(
    f"  비트코인 표본 기간(2014-09~2026-06) 범위: {s1.min():.2%} ~ {s1.max():.2%}, 중앙값 {s1.median():.2%}"
)
print(f"  그 기간에 12개월 수익률이 0.5% 미만인 달: {(s1 < 0.005).sum()}개 / {len(s1)}개")
for L in (0.03, 0.10, 0.30, 0.90):
    print(
        f"  손실 {L:.0%}: 손익분기 확률 tb12/L = {tb12 / L:.1%}, 2021-12 수익률 기준 = "
        f"{s1.loc['2021-12'].iloc[0] / L:.2%}"
    )
