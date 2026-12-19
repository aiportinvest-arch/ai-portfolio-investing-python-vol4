"""10장 민감도: (1) tax8_ph 의 세 변형(원래 책 부록 E 의 사후 분석 S4)을 파일 쓰기 없이 다시 돌린다,
(2) 비트코인 비중을 2%·10% 로 바꾼다, (3) 밴드 규칙의 60/40 기준선을 분기 리밸런싱 60/40 으로 바꿔 본다.
원본 폴더에는 쓰지 않는다. posthoc8.s4 는 결과 파일을 쓰므로 부르지 않고 같은 계산을 여기서 한다.
"""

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
import tax8_ph as TP  # noqa: E402


def main():
    t0 = time.time()
    X, cal, _ = R.sample("S1_BTC")
    S, names, pairs = T.q10_specs()
    i, j = np.array(pairs).T
    IDX = C.sb_index(len(X), R.B_MAIN, R.L_BLOCK, C.rng_for(10, 0, 0, 0))
    one = np.arange(len(X))[None, :]
    print(
        "(1) 사후 분석 변형(posthoc8.py:77-97 과 같은 계산). 열: 판정이 붙은 칸 수, 주"
        " 모형 대비 d 의 최대 변화(%p), T2_Q 의 d와 구간"
    )
    variants = {
        "main": 0,
        "a_terminal_split": 1,
        "b_dividends_interest_taxed": 2,
        "c_loss_deduction_cap": 4,
        "all_three": 7,
    }
    mainD = None
    for nm, fl in variants.items():
        a = np.empty((1, len(S)))
        TP.tax_batch_ph(X, one, cal, S, fl, a)
        Bm = np.empty((IDX.shape[0], len(S)))
        TP.tax_batch_ph(X, IDX, cal, S, fl, Bm)
        d, D = a[0, i] - a[0, j], Bm[:, i] - Bm[:, j]
        J = C.judge(d, D, R.QS["Q10"]["sesoi"])
        if mainD is None:
            mainD = d
        k = names.index("T2_Q")
        ch = np.abs(d - mainD)
        print(
            f"  {nm:<28} 판정 {int((J['label'] != 0).sum()):>2}칸  최대 변화"
            f" {ch.max() * 100:.3f}%p ({names[int(ch.argmax())]})  T2_Q"
            f" {d[k] * 100:.2f} [{(d[k] - J['c'] * J['s'][k]) * 100:.2f},"
            f" {(d[k] + J['c'] * J['s'][k]) * 100:.2f}]"
        )
    print("(2) 비중을 바꾼 점 추정(실제 표본 한 경로, 세후 연 성장률 차 %p)")
    for w in (0.02, 0.05, 0.10):
        row = []
        for rg in ("T0", "T2"):
            lt, st = T.REGIMES[rg]
            sp = np.array([[w, 1, 0.5, lt, st], [0.0, 1, 0.5, lt, st]])
            a = np.empty((1, 2))
            T.tax_batch(X, one, cal, sp, a)
            row.append((a[0, 0] - a[0, 1]) * 100)
        print(
            f"  비중 {w * 100:4.0f}%  분기 T0 {row[0]:6.2f}   분기 T2 {row[1]:6.2f}  "
            f" 세금이 깎은 몫 {row[0] - row[1]:5.2f}"
        )
    print("(3) 밴드 규칙의 기준선을 바꾸면(실제 표본 한 경로)")
    for rg in ("T0", "T2"):
        lt, st = T.REGIMES[rg]
        sp = np.array(
            [[0.05, 3, 0.5, lt, st], [0.0, 3, 0.5, lt, st], [0.0, 1, 0.5, lt, st]]
        )
        a = np.empty((1, 3))
        T.tax_batch(X, one, cal, sp, a)
        print(
            f"  {rg}: 밴드+5% {a[0, 0] * 100:.2f}%  기준선(보유 60/40)"
            f" {a[0, 1] * 100:.2f}% → 차 {(a[0, 0] - a[0, 1]) * 100:.2f}%p |"
            f" 기준선(분기 60/40) {a[0, 2] * 100:.2f}% → 차"
            f" {(a[0, 0] - a[0, 2]) * 100:.2f}%p"
        )
    print(f"걸린 시간 {time.time() - t0:.1f}초")


if __name__ == "__main__":
    main()
