"""25장 민감도: 원래 책이 시험하지 않은 글라이드 경로를 원본 vh8.port 로 돌린다.

감소 기간 5·10·15년, 은퇴 뒤 2% 남기기. 같은 씨앗(43,0,0,0)·2만 명, 인출 세금 없음.
10년 감소·은퇴 뒤 0 줄은 책의 glide10 과 같아야 한다. 나머지 줄은 이 판이 새로 정한 변형이다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch25_sens.py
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

N, CH = 20000, 2500


def glide(w0, years, floor):
    """은퇴(360개월) years 년 전부터 w0 에서 floor 로 직선 감소, 은퇴 뒤 floor 유지."""
    s = 360 - 12 * years

    def f(t):
        down = floor + (w0 - floor) * (360 - t) / (12.0 * years)
        return np.where(t < s, w0, np.where(t < 360, down, floor))
    return f


VARIANTS = [("10% 고정(비교)", lambda t: 0.10 + 0.0 * t),
            ("10%→0, 5년 감소", glide(0.10, 5, 0.0)),
            ("10%→0, 10년 감소(책)", glide(0.10, 10, 0.0)),
            ("10%→0, 15년 감소", glide(0.10, 15, 0.0)),
            ("10%→2%, 10년 감소", glide(0.10, 10, 0.02))]


def run(R4, IDX, w):
    Ws, ru, dds = [], [], []
    for a in range(0, N, CH):
        r = H.port(R4[IDX[a:a + CH]], w)
        W = np.zeros(r.shape[0])
        for k in range(360):
            W = (W + 1.0 / 12.0) * (1 + r[:, k])
        idxr = np.cumprod(1 + r[:, 300:360], 1)
        dds.append((idxr / np.maximum.accumulate(idxr, 1) - 1).min(1))
        wd = 0.04 / 12.0 * W
        Wf = W.copy()
        ruin = np.zeros(r.shape[0], bool)
        for k in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, k])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        Ws.append(W)
        ru.append(ruin)
    W, ru, dd = np.concatenate(Ws), np.concatenate(ru), np.concatenate(dds)
    return np.median(W), np.quantile(W, 0.1), ru.mean(), (dd < -0.30).mean()


def main():
    t0 = time.time()
    n, scen = H.scenarios()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    t = np.arange(720)
    print("인출 세금 없음, 은퇴 자산의 4% 고정 인출, 2만 명")
    for sn, R4 in scen.items():
        print(f"\n[{sn}] 경로               은퇴자산 중앙 하위10%  바닥남  은퇴전 낙폭>30%")
        for nm, f in VARIANTS:
            med, p10, ruin, dd30 = run(R4, IDX, np.asarray(f(t), float))
            print(f"  {nm:<20} {med:>8.1f} {p10:>8.1f} {ruin:>8.2%} {dd30:>9.1%}")
    print(f"\n걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
