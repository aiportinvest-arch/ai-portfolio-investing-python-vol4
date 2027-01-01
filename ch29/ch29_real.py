"""29장 실제 자료로 돌려 보기: vj8 충격 시점 실험(b)를 다시 계산해 대조한다.

원본 engine8 의 vi8.level_returns, vh8.port, vi8.withdraw, core8.rng_for,
core8.sb_index 를 읽기 전용으로 쓴다. 원본 폴더에는 아무것도 쓰지 않는다.
메모리를 줄이려고 2만 개 삶을 2,000개씩 나눠 계산한다
(삶끼리 독립이라 결과는 같다).
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch29_real.py
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요(DIGITAL_ROOT 미지정).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vj8 as J  # noqa: E402

N, CH = 20000, 2000
NAMES = {"none": "충격 없음", "m300": "5년 전(300)",
         "m366": "은퇴 첫해(366)", "m480": "10년차(480)"}


def cell(LVlv, IDX, w, S, shocks):
    """vj8.cell_A 와 같은 계산을 덩어리로.

    shocks: [(달, 열, 값)]. 세율 0·22% 를 함께 낸다.
    """
    acc = {t: {"p": 0, "ruin": 0, "cum": 0.0} for t in V.TAUS}
    W360 = []
    for a in range(0, N, CH):
        Z = LVlv[IDX[a:a + CH]].copy()
        for m, col, val in shocks:
            Z[:, m, col] = val
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(Z.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        W360.append(Wc.copy())
        for tn, tau in V.TAUS.items():
            rr = r[:, 360:720]
            sh, Wf = V.withdraw(Wc.copy(), rr, "fixed", S, 0.0, tau, 360)
            acc[tn]["p"] += int((sh > 1e-12).any(1).sum())
            acc[tn]["ruin"] += int((Wf <= 1e-12).sum())
            acc[tn]["cum"] += float(sh.sum())
    med = float(np.median(np.concatenate(W360)))
    out = {}
    for tn in V.TAUS:
        a = acc[tn]
        out[tn] = {"p_short": a["p"] / N, "ruin": a["ruin"] / N,
                   "cum_short": a["cum"] / N, "w360_med": med}
    return out


def show(tab, tn):
    print("충격            종류      E 0%    E 5%    H 0%    H 5%")
    for sn in J.SHOCK_MONTHS:
        for kind in ("btc", "joint"):
            if (sn, kind, "equal", 0.0) not in tab:
                continue
            v = [tab[(sn, kind, lv, w)][tn]["p_short"] * 100
                 for lv in ("equal", "history") for w in (0.0, 0.05)]
            cells = "".join(f"{x:>7.1f}%" for x in v)
            print(f"{NAMES[sn]:<14}{kind:<7}" + cells)


def main():
    t0 = time.time()
    n, LV, e_hist = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    vj = json.loads(open(path, encoding="utf-8").read())
    S = vj["S"]
    print(f"표본 {n}개월, 비트코인 역사 초과 월수익 {e_hist:.4f},"
          f" 생활비 S = {S:.4f}")
    Hh = LV["history"]
    lo = [Hh[:, k].min() * 100 for k in (3, 0, 1)]
    print(f"142개월 실질 월수익의 최저: 비트코인 {lo[0]:.1f}%,"
          f" 미국 주식 {lo[1]:.1f}%, 채권 {lo[2]:.1f}%")
    b30, e10 = Hh[:, 3] < -0.30, Hh[:, 0] < -0.10
    nb, ne, nn = int(b30.sum()), int(e10.sum()), int((b30 & e10).sum())
    print(f"비트코인 -30% 아래 {nb}개월, 주식 -10% 아래 {ne}개월,"
          f" 같은 달 둘 다 {nn}개월")
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    print("충격 설정(vj8.py:23-25):", J.SHOCK_MONTHS)
    print("  비트코인", J.BTC_SHOCK, "주식", J.STOCK_SHOCK)
    maxdiff, tab = 0.0, {}
    for sn, m in J.SHOCK_MONTHS.items():
        for kind in ("btc", "joint"):
            if m is None and kind == "joint":
                continue
            sh = [] if m is None else [(m, 3, J.BTC_SHOCK)]
            if kind == "joint":
                sh.append((m, 0, J.STOCK_SHOCK))
            for lv in ("equal", "history"):
                for w in (0.0, 0.05):
                    res = cell(LV[lv], IDX, w, S, sh)
                    for tn in V.TAUS:
                        sv = vj["shock"][sn][kind][lv][J.wtag(w)][tn]
                        for key in res[tn]:
                            d = abs(res[tn][key] - sv[key])
                            maxdiff = max(maxdiff, d)
                    tab[(sn, kind, lv, w)] = res
    print(f"계산 끝 ({time.time() - t0:.0f}초).")
    print(f"저장 결과와의 최대 차이: {maxdiff:.2e}")
    print("\n부족이 있는 삶의 비중(세금 0%, 안정 소득 0) — 이 판의 실행")
    show(tab, "t0")
    print("\n같은 표, 인출 세율 22%")
    show(tab, "t22")
    print("\nE, 세금 0%: 은퇴 시점 자산 중앙값(med)과 평균 누적 부족액(cum)")
    for (sn, kind, lv, w), res in tab.items():
        if lv == "equal":
            r = res["t0"]
            med, cum = r["w360_med"], r["cum_short"]
            print(f"  {NAMES[sn]:<14}{kind:<6}{w * 100:>3.0f}%:"
                  f" med {med:6.2f}  cum {cum:5.2f}")
    same = all(abs(r[t]["p_short"] - r[t]["ruin"]) < 1e-12
               for r in tab.values() for t in V.TAUS)
    print("\n모든 칸에서 '부족이 있는 삶' = '잔액이 0이 된 삶':", same)
    Z = LV["equal"][IDX[:CH]].copy()
    base = H.port(Z, np.full(720, 0.05))[:, 366]
    Z[:, 366, 3] = J.BTC_SHOCK
    sb = H.port(Z, np.full(720, 0.05))[:, 366]
    Z[:, 366, 0] = J.STOCK_SHOCK
    sj = H.port(Z, np.full(720, 0.05))[:, 366]

    def q(x):
        qs = np.quantile(x, [0.1, 0.5, 0.9])
        return " ".join(f"{v * 100:6.2f}%" for v in qs)
    print("366번째 달 포트폴리오 수익(첫 2,000개 삶, 10%·50%·90% 분위):")
    print("  충격 없음   ", q(base))
    print("  비트코인만  ", q(sb))
    print("  주식 동반   ", q(sj))
    db, dj = np.median(sb - base) * 100, np.median(sj - base) * 100
    print(f"  충격이 바꾼 크기(중앙값): 비트코인만 {db:.2f}%p,"
          f" 주식 동반 {dj:.2f}%p")
    print(f"끝 ({time.time() - t0:.0f}초)")


if __name__ == "__main__":
    main()
