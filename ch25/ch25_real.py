"""25장 실제 자료로 돌려 보기.

원본 engine8 의 vh8.port·vh8.PATHS·vh8.scenarios 와 core8.sb_index 를 읽기 전용으로 불러,
책과 같은 씨앗(43, 0, 0, 0)·2만 명으로 다섯 비중 경로를 다시 계산하고
저장된 X_vh.json 과 대조한다.
메모리를 아끼려고 삶을 2,500명씩 나눠 계산한다(삶끼리 독립이므로 결과는 같다).
원본 폴더에는 아무것도 쓰지 않는다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch25_real.py
"""
import json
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
TAUS = {"t0": 0.0, "t22": 0.22}
NAMES = {"fixed0": "없음", "fixed5": "5% 고정", "glide5": "5%→0",
         "fixed10": "10% 고정", "glide10": "10%→0"}


def one_path(R4, IDX, w):
    """한 비중 경로: 은퇴 자산 W, 은퇴 전 60개월 최악 낙폭, 세율별 바닥남(삶마다)."""
    Ws, dds, ruins = [], [], {tn: [] for tn in TAUS}
    for a in range(0, N, CH):
        Z = R4[IDX[a:a + CH]]
        r = H.port(Z, w)                                   # vh8.py:45-54 그대로
        W = np.zeros(Z.shape[0])
        for k in range(360):                               # vh8.py:89-91 적립
            W = (W + 1.0 / 12.0) * (1 + r[:, k])
        idxr = np.cumprod(1 + r[:, 300:360], 1)            # vh8.py:92 은퇴 전 5년
        dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
        for tn, tau in TAUS.items():                       # vh8.py:94-101 고정 4% 인출
            wd = 0.04 / 12.0 * W / (1.0 - tau)
            Wf = W.copy()
            ruin = np.zeros(Z.shape[0], bool)
            for k in range(360, 720):
                Wf = (Wf - wd) * (1 + r[:, k])
                ruin |= Wf <= 0
                Wf = np.where(ruin, 0.0, Wf)
            ruins[tn].append(ruin)
        Ws.append(W)
        dds.append(dd)
    W = np.concatenate(Ws)
    dd = np.concatenate(dds)
    cell = {"w360_p10": float(np.quantile(W, 0.10)), "w360_med": float(np.median(W)),
            "dd_mean": float(dd.mean()), "dd_gt30": float((dd < -0.30).mean())}
    for tn in TAUS:
        cell["ruin_" + tn] = float(np.concatenate(ruins[tn]).mean())
    return cell, W


def main():
    t0 = time.time()
    n, scen = H.scenarios()                # 142개월 실질 수익(주식·채권·단기채·비트코인)
    hist = scen["history"]
    print(f"표본 {n}개월, 실질 월평균: 비트코인 {hist[:, 3].mean():.4%},"
          f" 주식 {hist[:, 0].mean():.4%}")
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)    # 책과 같은 2만 명
    t = np.arange(720)
    g = np.asarray(H.PATHS["glide10"](t), float)
    print("glide10 비중: 0개월 %.3f | 239개월 %.3f | 300개월 %.3f"
          " | 359개월 %.5f | 360개월 %.3f" % (g[0], g[239], g[300], g[359], g[360]))
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)["paths"]
    worst = 0.0
    keep = {}
    for sname, R4 in scen.items():
        print(f"\n[{sname}] 경로     바닥남 세0  세22%  하위10% 중앙값 낙폭평균 낙폭>30%")
        for pn in ("fixed0", "fixed5", "glide5", "fixed10", "glide10"):
            cell, W = one_path(R4, IDX, np.asarray(H.PATHS[pn](t), float))
            keep[(sname, pn)] = W
            worst = max(worst, max(abs(cell[k] - saved[sname][pn][k]) for k in cell))
            print(f"  {NAMES[pn]:<9} {cell['ruin_t0']:>8.2%} {cell['ruin_t22']:>7.2%}"
                  f" {cell['w360_p10']:>7.1f} {cell['w360_med']:>6.1f}"
                  f" {cell['dd_mean']:>7.1%} {cell['dd_gt30']:>7.1%}")
    print(f"\n저장된 X_vh.json 과의 최대 차이: {worst:.2e}")
    # 인출액이 W 에 비례하므로 바닥남은 W 크기와 무관하다
    a, b = keep[("history", "glide10")], keep[("history", "fixed0")]
    print(f"history: glide10 이 fixed0 보다 은퇴 자산이 큰 삶 {np.mean(a > b):.1%},"
          f" 은퇴 자산 비(중앙) {np.median(a / b):.2f}배")
    print("vh8.check() (저장된 JSON 끼리의 대조, 읽기만):", end=" ")
    H.check()
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
