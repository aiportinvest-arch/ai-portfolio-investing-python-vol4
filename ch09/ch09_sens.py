"""9장 민감도: 실패 확률·손실, 직접 보유 비용, ETF 쪽 실패 위험, 난수 씨앗을 바꿔 desc8._q9_path 를 다시 돌린다.

모든 비교는 같은 경로·같은 실패 난수를 쓰고, 기준은 E1(연 보수 0.25%, 실패 없음)이다. 원본 폴더에는 쓰지 않는다.
"""

import os
import sys
import tempfile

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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
from ch09_real import run_q9  # noqa: E402

E1 = (0.0025, 0.0002, 0.0, 0.0)


def table(title, scen, seed=(9, 0, 0, 0), npaths=20000):
    W, U, _, _ = run_q9(npaths=npaths, seed=seed, scen=dict({"E1": E1}, **scen))
    print(title)
    print("  시나리오                       중앙 비율  5% 비율   1% 비율")
    for k in scen:
        r = W[k] / W["E1"]
        print(
            f"  {k:<28} {np.median(r):9.4f} {np.quantile(r, 0.05):9.4f}"
            f" {np.quantile(r, 0.01):9.4f}"
        )


def main():
    # (1) 실패 확률 x 손실 (직접 보유 비용 0.5%)
    s1 = {}
    for pf in (0.0, 0.005, 0.01, 0.02, 0.05):
        for lf in (0.5, 1.0):
            if pf == 0 and lf == 0.5:
                continue
            s1[f"연 {pf * 100:g}% 실패, 손실 {lf * 100:g}%"] = (0.0, 0.005, pf, lf)
    table("(1) 직접 보유: 연 실패 확률 x 실패 시 손실", s1)
    for pf in (0.005, 0.01, 0.02, 0.05):
        print(
            f"  연 {pf * 100:g}%: 10년에 한 번 이상 실패할 이론 확률"
            f" {(1 - (1 - pf / 12) ** 120) * 100:.1f}%"
        )
    # (2) 직접 보유의 편도 비용
    s2 = {
        f"직접 보유, 편도 {c * 100:g}%": (0.0, c, 0.0, 0.0)
        for c in (0.001, 0.005, 0.01, 0.02)
    }
    table("(2) 직접 보유의 편도 거래 비용(실패 없음)", s2)
    # (3) ETF 쪽에도 실패 위험을 준다(원래 비교가 빼놓은 비대칭)
    s3 = {
        "ETF 연 0.1% 실패, 손실 100%": (0.0025, 0.0002, 0.001, 1.0),
        "ETF 연 0.5% 실패, 손실 100%": (0.0025, 0.0002, 0.005, 1.0),
        "직접 D2(연 0.5%, 100%)": (0.0, 0.005, 0.005, 1.0),
    }
    table("(3) ETF 에도 실패 확률을 주면(같은 실패 난수)", s3)
    # (4) 난수 씨앗을 바꿔 D4 의 5% 비율이 얼마나 흔들리는지
    print("(4) 씨앗별 D4 5% 비율(경로 20,000개)")
    vals = []
    for rep in range(0, 6):
        W, _, _, _ = run_q9(
            seed=(9, 0, 0, rep), scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)}
        )
        v = np.quantile(W["D4"] / W["E1"], 0.05)
        vals.append(v)
        print(f"  씨앗 (9,0,0,{rep}): {v:.4f}" + ("  <- 책의 씨앗" if rep == 0 else ""))
    print(f"  범위 {min(vals):.4f} ~ {max(vals):.4f}")
    print("(5) 경로 수별 D4 5% 비율(책의 씨앗)")
    for n in (2000, 5000, 10000, 20000):
        W, _, _, _ = run_q9(npaths=n, scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)})
        print(f"  {n:>6}개: {np.quantile(W['D4'] / W['E1'], 0.05):.4f}")


if __name__ == "__main__":
    main()
