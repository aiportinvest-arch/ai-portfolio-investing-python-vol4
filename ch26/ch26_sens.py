"""26장 민감도: 생활비 목표 S 를 은퇴 자산 중앙값의 3.5%·4%·4.5% 로 바꾸고,
안정 소득 25% 칸을 더해 부족 비중이 어떻게 움직이는지 본다.
원본 vi8.withdraw·vh8.port, 같은 씨앗(43,0,0,0)·2만 명, 세금 없음.
4%·소득 0 열은 책과 같아야 한다. 나머지 열은 이 판의 새 변형이다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch26_sens.py
"""
import os
import sys
import time

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH = 20000, 2500
CASES = [("S=3.5%", 0.035, 0.0), ("S=4%(책)", 0.04, 0.0),
         ("S=4.5%", 0.045, 0.0), ("S=4%,소득25%", 0.04, 0.25)]


def accumulate(r):
    W = np.zeros(r.shape[0])
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, k])
    return W


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    W0 = [accumulate(H.port(LV["equal"][IDX[a:a + CH]], np.zeros(720)))
          for a in range(0, N, CH)]
    med = float(np.median(np.concatenate(W0)))
    print(f"비트코인 없는 은퇴 자산 중앙값 {med:.2f}:"
          f" S = 3.5% {0.035 * med:.2f}, 4% {0.04 * med:.2f}, 4.5% {0.045 * med:.2f}")
    print("부족이 한 달이라도 있는 삶의 비중(세금 없음)")
    print("수준     비중 " + "".join(f"{c[0]:>14}" for c in CASES))
    for lv in ("below", "equal", "half", "history"):
        for w in (0.0, 0.05):
            acc = {c[0]: [] for c in CASES}
            for a in range(0, N, CH):
                r = H.port(LV[lv][IDX[a:a + CH]], np.full(720, w))
                W = accumulate(r)
                for nm, rate, inc in CASES:
                    S = rate * med
                    sh, _ = V.withdraw(W.copy(), r[:, 360:], "fixed", S, inc * S, 0.0, 360)
                    acc[nm].append((sh > 1e-12).any(1).mean())
            cols = "".join(f"{np.mean(acc[c[0]]):>14.1%}" for c in CASES)
            print(f"{lv:<8} {w:>4.0%} " + cols)
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
