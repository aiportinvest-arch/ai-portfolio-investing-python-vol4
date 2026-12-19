"""10장 실제 자료: tax8.tax_stats 와 core8.judge 를 실제 자료(S1_BTC)로 다시 돌려 저장 결과(results8/main/Q10)와 대조한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 쓰지 않는다(numba 캐시는 임시 폴더).
run8.stats 의 Q10 분기와 같은 씨앗·같은 순서(rng_for(10,0,0,0) → sb_index(142, 1999, 6))를 쓴다.
"""

import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (환경 변수 DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import tax8 as T  # noqa: E402

SESOI = R.QS["Q10"]["sesoi"]  # 0.0025


def main():
    t0 = time.time()
    X, cal, dates = R.sample("S1_BTC")
    rng = C.rng_for(R.QS["Q10"]["qi"], 0, 0, 0)
    IDX = C.sb_index(len(X), R.B_MAIN, R.L_BLOCK, rng)
    d, D, names = T.tax_stats(X, cal, IDX)
    J = C.judge(d, D, SESOI)
    print(
        f"표본 {dates[0]:%Y-%m}~{dates[-1]:%Y-%m}, {len(X)}개월, 재표집"
        f" {IDX.shape[0]}개, 잣대 ±{SESOI * 100:.2f}%p, c = {J['c']:.4f}"
    )
    base = os.path.join(ROOT_ENV, "results8", "main", "Q10", "S1_BTC")
    print("칸          추정 d     구간 [d-cs, d+cs]        라벨  저장 d 와 차이")
    worst = 0.0
    for i, nm in enumerate(names):
        sv = json.load(open(os.path.join(base, nm + ".json"), encoding="utf-8"))
        lo, hi = d[i] - J["c"] * J["s"][i], d[i] + J["c"] * J["s"][i]
        diff = max(abs(d[i] - sv["d"]), abs(J["s"][i] - sv["s"]))
        worst = max(worst, diff)
        print(
            f"{nm:<10} {d[i] * 100:7.2f}%p  [{lo * 100:6.2f}, {hi * 100:6.2f}]%p  "
            f" {int(J['label'][i]):>2}   {diff:.1e}"
        )
    print(
        f"저장 결과와 d·s 최대 차이 {worst:.1e}, c 저장값과 차이"
        f" {abs(J['c'] - sv['c']):.1e}"
    )
    # 수준: 실제 표본 한 경로에서 60/40 과 +5% 의 세후 연 성장률
    S, names2, pairs = T.q10_specs()
    a = np.empty((1, len(S)))
    T.tax_batch(X, np.arange(len(X))[None, :], cal, S, a)
    print("실제 표본 한 경로의 세후 연 성장률(%): 60/40 → 60/40+BTC5%")
    for k, (i, j) in zip(names2, pairs):
        print(f"  {k:<10} {a[0, j] * 100:6.2f} → {a[0, i] * 100:6.2f}")
    # 세금이 가져간 몫: T0 대비 T2 의 성장률 하락
    print("T2 가 T0 대비 깎은 연 성장률(%p): 규칙, 60/40, 60/40+BTC5%")
    idx = {k: n for n, k in enumerate(names2)}
    for r in T.TAX_RULES:
        i0, j0 = pairs[idx["T0_" + r]]
        i2, j2 = pairs[idx["T2_" + r]]
        print(
            f"  {r:<7} {(a[0, j0] - a[0, j2]) * 100:5.2f} "
            f" {(a[0, i0] - a[0, i2]) * 100:5.2f}"
        )
    b0 = S[pairs[idx["T2_BAND50"]][1]]
    b1 = S[pairs[idx["T2_BH"]][1]]
    print(
        "BAND50 의 60/40 기준선이 BH 60/40 과 같은가:",
        a[0, pairs[idx["T2_BAND50"]][1]] == a[0, pairs[idx["T2_BH"]][1]],
        "(w=0 이면 밴드가 발동하지 않는다)",
        b0[:2],
        b1[:2],
    )
    print(f"걸린 시간 {time.time() - t0:.1f}초")


if __name__ == "__main__":
    main()
