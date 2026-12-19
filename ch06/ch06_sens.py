"""6장 민감도: 전환 비용, 비교 대상(무작위 타이밍 대 항상 보유), 대조군 개수를 바꿔 추세 규칙을 다시 돌린다.

원래 책은 전환 비용 0.20% 하나로 계산했고, 0.10%·0.50% 민감도는 약속했다가 실행하지 않았다고 부록 C에 적는다.
아래는 이 판의 추가 실행이며 책의 판정을 바꾸지 않는다. DIGITAL_ROOT 필요, 원본 폴더에 쓰지 않는다.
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
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

SESOI = R.QS["Q6b"]["sesoi"]
Xb, _, _ = R.sample("S1_BTC")
Xe, _, _ = R.sample("S1_ETH")


def trend(cost, B=R.B_MAIN):
    """questions8.trend_stats 와 같되 비용을 인자로 받는다(같은 씨앗·같은 난수 줄기)."""
    rng = C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0)
    U = rng.random((B, max(len(Xb), len(Xe))))
    db, Db = Q.trend_one(Xb[:, 3], Xb[:, 2], 12, U[:, : len(Xb)], cost)
    de, De = Q.trend_one(Xe[:, 4], Xe[:, 2], 12, U[:, : len(Xe)], cost)
    return np.concatenate([db, de]), np.concatenate([Db, De], 1)


names = [f"BTC_{x}" for x in Q.TR_RULES] + [f"ETH_{x}" for x in Q.TR_RULES]
print("(가) 전환 비용별 d = 규칙 샤프 − 대조군 중앙값 (라벨은 잣대 0.10, 16규칙 동시 구간)")
rows = {}
for cost in (0.0, 0.001, 0.002, 0.005, 0.01):
    d, D = trend(cost)
    j = C.judge(d, D, SESOI)
    rows[cost] = (d, j)
print("규칙         " + "".join(f"  비용{c:.1%}" for c in rows))
for i, nm in enumerate(names):
    print(f"{nm:12s} " + "".join(f"   {rows[c][0][i]:+.3f}" for c in rows))
print("c           " + "".join(f"    {rows[c][1]['c']:.2f} " for c in rows))
print(
    "판정 수      "
    + "".join(f"      {int(np.abs(rows[c][1]['label']).sum())}   " for c in rows)
)

print(
    "\n(나) 비교 대상을 '항상 보유'로 바꾸면: 규칙 샤프 − 항상 보유 샤프 (비용 0.20%, 점추정만)"
)
for asset, X, col in (("BTC", Xb, 3), ("ETH", Xe, 4)):
    r, tb = X[:, col], X[:, 2]
    n = len(r)
    bh = Q._sh(Q._timed(r, tb, np.ones(n), 12, C.CCOST), tb, 12, n)
    out = []
    for kind, nm in ((0, "MA"), (1, "TSMOM")):
        for L in (3, 6, 9, 12):
            pos = Q._rule_pos(r, kind, L, 12)
            out.append(
                f"{nm}{L} {Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n) - bh:+.3f}"
            )
    print(f"{asset}(항상 보유 {bh:.3f}): " + ", ".join(out))

print("\n(다) 대조군 개수(봉인 1999) — c 와 BTC_MA6 의 구간")
for B in (499, 1999, 4999):
    d, D = trend(C.CCOST, B)
    j = C.judge(d, D, SESOI)
    print(
        f"B={B:5d}  c={j['c']:.3f}  BTC_MA6 d={d[1]:+.3f} [{d[1] - j['c'] * j['s'][1]:+.3f}, "
        f"{d[1] + j['c'] * j['s'][1]:+.3f}]"
    )

print(
    "\n(라) 무작위 보유의 샤프가 왜 항상 보유보다 낮은가: 보유 비율 pi 만 맞춘 독립 동전(전환 확률 무시)"
)
r, tb = Xb[:, 3], Xb[:, 2]
n = len(r)
rng = np.random.default_rng(1)
for pi in (0.25, 0.5, 0.75, 1.0):
    sh = []
    for b in range(1999):
        pos = (rng.random(n) < pi).astype(float)
        pos[:12] = 0
        sh.append(Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n))
    print(
        f"pi={pi:.2f}  샤프 중앙값 {np.median(sh):+.3f}   (항상 보유 × sqrt(pi) = "
        f"{1.017 * np.sqrt(pi):.3f})"
    )
