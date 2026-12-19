"""7장 민감도: (가) 단기국채 수익률을 재는 창 길이, (나) 시점에 따라 tb12 를 넘는 격자 칸 수,
(다) 여러 해를 들고 있을 때의 누적 기대 손실, (라) 깨진 뒤 일부 회복을 가정할 때.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다.
"""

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

PS = (0.005, 0.02, 0.05)
LS = (0.03, 0.10, 0.30, 0.90)
GRID = sorted(p * L for p in PS for L in LS)
X, _, dt = R.sample("S1_BTC")
tbm = X[:, 2]

print("(가) 단기국채 수익률을 재는 창(표본 끝 2026-06 기준, 연율)")
for k in (3, 6, 12, 24, 36):
    g = float(np.prod(1 + tbm[-k:]))
    ann = g ** (12 / k) - 1
    n = sum(1 for v in GRID if v > ann)
    print(f"  마지막 {k:2d}개월: 연율 {ann:.2%}, 이보다 큰 격자 칸 {n}개")

print("\n(나) 표본 기간의 각 달 말에 tb12 를 다시 쟀다면, 그보다 큰 격자 칸 수")
p = R.panel()
roll = ((1 + p["TBILL"]).rolling(12).apply(np.prod, raw=True) - 1).loc["2014-09":"2026-06"]
cnt = roll.apply(lambda v: sum(1 for g in GRID if g > v))
for k in sorted(cnt.unique()):
    months = cnt[cnt == k].index
    print(f"  {k:2d}칸: {len(months):3d}개월 (예: {months[0]:%Y-%m}, {months[-1]:%Y-%m})")
print("  격자 칸 값(작은 순): " + ", ".join(f"{g:.3%}" for g in GRID))

print("\n(다) 여러 해 들고 있을 때 누적 기대 손실 1 − (1 − p·L)^N 과 단순 합 N·p·L")
for pp, L in ((0.02, 0.10), (0.05, 0.90), (0.005, 0.90)):
    row = []
    for N in (1, 5, 10, 30):
        row.append(f"N={N}: {1 - (1 - pp * L) ** N:.2%} / {N * pp * L:.2%}")
    print(f"  p {pp:.1%} L {L:.0%}  " + "  ".join(row))
print(
    f"  같은 기간 단기국채 복리(tb12 고정): "
    + "  ".join(f"N={N}: {(1 + 0.03808) ** N - 1:.1%}" for N in (1, 5, 10, 30))
)

print("\n(라) 깨진 뒤 손실의 일부를 되찾는다면(최종 손실 = L × (1 − 회복률))")
for rec in (0.0, 0.5, 0.9):
    worst = max(pp * L * (1 - rec) for pp in PS for L in LS)
    n = sum(1 for pp in PS for L in LS if pp * L * (1 - rec) > 0.03808)
    print(f"  회복률 {rec:.0%}: 가장 나쁜 칸 {worst:.2%}, tb12 보다 큰 칸 {n}개")
