"""27장 민감도: GK 변형 가드레일의 두 손잡이를 바꿔 본다.
(가) 필수생활비 하한 FLOOR_SHARE: 없음·60%·75%(책)·90%
(나) 띠 GK_BAND: 15%·20%(책)·25% (하한 없음)
원본 vk8.withdraw_gk, 같은 2만 명(씨앗 43,0,0,0), 출발 자산 80, 세금·안정 소득 없음.
띠는 모듈 상수를 메모리에서만 바꿔 부르고 끝나면 되돌린다(파일은 고치지 않는다).
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch27_sens.py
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
import vk8 as K  # noqa: E402

N, CH = 20000, 2500
S = 3.20329408933592
CASES = [("equal", 0.0, "비트코인 없음"), ("equal", 0.05, "5%, 주식만큼"),
         ("history", 0.05, "5%, 과거만큼")]
VARIANTS = [("하한 없음", None, 0.20), ("하한 60%", 0.60, 0.20), ("하한 75%(책)", 0.75, 0.20),
            ("하한 90%", 0.90, 0.20), ("띠 15%", None, 0.15), ("띠 25%", None, 0.25)]


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    cpi_all = K.cpi_months()
    band0 = K.GK_BAND
    print("누적 부족액 / 부족 있는 삶 / 바닥난 삶 (출발 자산 80, 세금·안정 소득 없음)")
    print(f"{'변형':<12}" + "".join(f"{c[2]:>20}" for c in CASES))
    res = {v[0]: [] for v in VARIANTS}
    for lv, w, _ in CASES:
        acc = {v[0]: ([], [], []) for v in VARIANTS}
        for a in range(0, N, CH):
            ix = IDX[a:a + CH]
            r = H.port(LV[lv][ix], np.full(720, w))[:, 360:]
            cpi = cpi_all[ix][:, 360:]
            for name, fs, band in VARIANTS:
                K.GK_BAND = band
                fl = None if fs is None else fs * S
                sh, Wf = K.withdraw_gk(np.full(len(ix), V.W0_B), r, cpi, S, 0.0, 0.0, 360, fl)
                K.GK_BAND = band0
                acc[name][0].append(sh.sum(1).mean())
                acc[name][1].append((sh > 1e-12).any(1).mean())
                acc[name][2].append((Wf <= 1e-12).mean())
        for name in acc:
            res[name].append(tuple(np.mean(x) for x in acc[name]))
    for name, *_ in VARIANTS:
        cols = "".join(f"{c:>8.2f}/{p:>4.0%}/{q:>5.1%}" for c, p, q in res[name])
        print(f"{name:<12}" + cols)
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
