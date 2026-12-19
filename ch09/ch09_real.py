"""9장 실제 자료: desc8.q9 의 계산을 파일을 쓰지 않고 다시 돌려 저장 결과(results8/main/Q9)와 대조한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다
(numba 캐시는 임시 폴더로 돌린다). desc8.q9 자체는 결과 파일을 쓰므로 부르지 않고, 같은 줄을 여기서 다시 쓴다.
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
import desc8 as Dq  # noqa: E402


def run_q9(npaths=20000, T=120, seed=(9, 0, 0, 0), scen=None):
    """desc8.py:96-104 와 같은 순서로 난수를 뽑는다(그래야 저장 결과와 같은 값이 나온다)."""
    X, _, dates = R.sample("S1_BTC")
    rng = C.rng_for(*seed)
    IDX = C.sb_index(T, npaths, R.L_BLOCK, rng, total=len(X))
    U = rng.random((npaths, T))
    cal = np.arange(T, dtype=np.int64) % 12
    W = {}
    for k, (fee, cc, pf, lf) in (scen or Dq.Q9_SCEN).items():
        W[k] = np.array(
            [Dq._q9_path(X, IDX[b], cal, fee, cc, pf, lf, U[b]) for b in range(npaths)]
        )
    return W, U, X, dates


def main():
    t0 = time.time()
    W, U, X, dates = run_q9()
    print(
        f"표본 S1_BTC: {dates[0]:%Y-%m} ~ {dates[-1]:%Y-%m}, {len(X)}개월. 경로"
        " 20,000개 x 120개월"
    )
    base = os.path.join(ROOT_ENV, "results8", "main", "Q9", "S1_BTC")
    print("시나리오  중앙 비율  5% 비율   중앙 끝자산  5% 끝자산   저장값과 최대 차이")
    for k in Dq.Q9_SCEN:
        ratio = W[k] / W["E1"]
        rec = {
            "median_ratio_vs_E1": float(np.median(ratio)),
            "p05_ratio_vs_E1": float(np.quantile(ratio, 0.05)),
            "median_terminal_wealth": float(np.median(W[k])),
            "p05_terminal_wealth": float(np.quantile(W[k], 0.05)),
        }
        saved = json.load(open(os.path.join(base, k + ".json"), encoding="utf-8"))
        diff = max(abs(rec[x] - saved[x]) for x in rec)
        print(
            f"{k:<8} {rec['median_ratio_vs_E1']:9.4f} {rec['p05_ratio_vs_E1']:9.4f}"
            f" {rec['median_terminal_wealth']:10.3f} {rec['p05_terminal_wealth']:9.3f} "
            f"  {diff:.1e}"
        )
    # 실패 횟수별 분해(D2, D4). 실패는 U[b,t] < pf/12 인 달이다(경로 안에서의 위치와 무관하게 센다).
    for k in ("D2", "D4"):
        pf = Dq.Q9_SCEN[k][2]
        nf = (U < pf / 12).sum(axis=1)
        ratio = W[k] / W["E1"]
        print(f"{k} 실패 횟수별(연 확률 {pf * 100:g}%):")
        for n in range(0, 4):
            m = nf == n
            if m.any():
                print(
                    f"  {n}회  경로 {m.mean() * 100:5.2f}%  중앙 비율"
                    f" {np.median(ratio[m]):.4f}  최저 {ratio[m].min():.4f}"
                )
    r4 = W["D4"] / W["E1"]
    print(
        f"D4 비율이 0.95 아래인 경로: {np.mean(r4 < 0.95) * 100:.2f}%, 0.90 아래:"
        f" {np.mean(r4 < 0.90) * 100:.2f}%"
    )
    print(
        f"D3와 D4 중앙 비율이 같은가: {np.median(W['D3'] / W['E1']) == np.median(r4)}"
    )
    print(f"걸린 시간 {time.time() - t0:.1f}초")


if __name__ == "__main__":
    main()
