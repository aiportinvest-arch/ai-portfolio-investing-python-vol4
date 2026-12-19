"""28장 민감도: (가) 표본을 셋으로 나눠(47·47·48개월) 한 토막만 쓰면 답이 어떻게 갈리는지,
(나) 같은 생성기(평균 블록 6, 전체 표본)에서 씨앗만 바꾸면 얼마나 흔들리는지 본다.
원본 vh8.port·vi8.withdraw, 2만 명, 세금 0, 생활비 S 는 책과 같은 값.
씨앗 rng_for(43, 20+j, 0, 0)·rng_for(43, 30+j, 0, 0) 은 이 판이 새로 정한 것이다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch28_sens.py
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
S = 3.20329408933592


def cell(Z, w):
    shorts, Ws = [], []
    for a in range(0, N, CH):
        r = H.port(Z[a:a + CH], np.full(720, w))
        Wc = np.zeros(r.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        sh, _ = V.withdraw(Wc.copy(), r[:, 360:], "fixed", S, 0.0, 0.0, 360)
        shorts.append((sh > 1e-12).any(1).mean())
        Ws.append(Wc)
    return float(np.mean(shorts)), float(np.median(np.concatenate(Ws)))


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    cuts = [0, 47, 94, n]
    print("(가) 표본 세 토막, 평균 블록 6. 부족 있는 삶 / 비트코인 없는 은퇴 자산 중앙값")
    print("토막(개월)     주식 평균   같음 w0      같음 w5      역사 w5   은퇴자산")
    for j in range(3):
        a, b = cuts[j], cuts[j + 1]
        IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 20 + j, 0, 0), total=b - a) + a
        p0, med = cell(LV["equal"][IDX], 0.0)
        p5, _ = cell(LV["equal"][IDX], 0.05)
        ph, _ = cell(LV["history"][IDX], 0.05)
        eq = LV["history"][a:b, 0].mean()
        print(f"{a:>3}~{b - 1:<3}      {eq:>+8.3%} {p0:>9.2%} {p5:>12.2%}"
              f" {ph:>12.2%} {med:>9.1f}")
    print("\n(나) 평균 블록 6·전체 표본에서 씨앗만 바꿈: 같음 w0 부족 있는 삶")
    vals = []
    for j in range(5):
        IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 30 + j, 0, 0), total=n)
        p0, _ = cell(LV["equal"][IDX], 0.0)
        vals.append(p0)
        print(f"  씨앗 (43, {30 + j}, 0, 0): {p0:.2%}")
    print(f"  다섯 씨앗의 범위 {min(vals):.2%} ~ {max(vals):.2%}")
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
