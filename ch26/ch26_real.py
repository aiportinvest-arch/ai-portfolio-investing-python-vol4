"""26장 실제 자료로 돌려 보기.

원본 vi8.level_returns·vi8.withdraw·vi8.shortfall_stats·vh8.port 와 core8.sb_index 를
읽기 전용으로 불러, 책과 같은 씨앗·2만 명으로 실험 A(같은 저축·같은 생활비)와
은퇴 기간 민감도를 다시 계산하고 저장된 X_vi.json 과 대조한다.
삶을 2,500명씩 나눠 계산한다(평균은 같은 크기 조각 평균의 평균, 중앙값은 전체를 모아서).
2만 명 전부를 돌리므로 2분 남짓 걸린다. 원본 폴더에는 쓰지 않는다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch26_real.py
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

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
KEYS = ("i0_t0", "i0_t22", "i50_t0", "i50_t22")


def accumulate(r):
    W = np.zeros(r.shape[0])
    for k in range(360):                                   # vi8.py:96-98
        W = (W + 1.0 / 12.0) * (1 + r[:, k])
    return W


def combos(years):
    if years is None:
        return [(inm + "_" + tn, I, tau, 360)
                for inm, I in V.INCOME.items() for tn, tau in V.TAUS.items()]
    return [("y%d" % y, 0.0, 0.0, 12 * y) for y in years]


def cell_A(R, IDX, w, S, T=720, years=None):
    """한 수준·한 비중: 은퇴 자산(전체), 조합마다 부족 통계(조각 평균)."""
    Ws, stats = [], {}
    for a in range(0, N, CH):
        r = H.port(R[IDX[a:a + CH]], np.full(T, w))
        Wc = accumulate(r)
        Ws.append(Wc)
        for key, I, tau, TT in combos(years):
            sh, Wf = V.withdraw(Wc.copy(), r[:, 360:360 + TT], "fixed",
                                S, I * S, tau, TT)          # vi8.py:103
            st = V.shortfall_stats(sh, None)
            st["ruin"] = float((Wf <= 1e-12).mean())
            for k2, v in st.items():
                stats.setdefault(key, {}).setdefault(k2, []).append(v)
    W = np.concatenate(Ws)
    out = {"w360_med": float(np.median(W)), "w360_p10": float(np.quantile(W, 0.10))}
    for key, d in stats.items():
        out[key] = {k2: float(np.mean(v)) for k2, v in d.items()}
    return out


def main():
    t0 = time.time()
    n, LV, e_hist = V.level_returns()
    eq, bt = LV["history"][:, 0].mean(), LV["history"][:, 3].mean()
    print(f"표본 {n}개월. 역사의 초과분 {e_hist:.4%}/월 (비트코인 {bt:.4%} − 주식 {eq:.4%})")
    for lv, f in V.LEVELS.items():
        b = LV[lv][:, 3]
        print(f"  수준 {lv:<8} f={f:+.1f}: 비트코인 평균 {b.mean():+.4%}/월,"
              f" 가장 나쁜 달 {b.min():+.1%}, 표준편차 {b.std():.2%}")
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    W0 = np.concatenate([accumulate(H.port(LV["equal"][IDX[a:a + CH]], np.zeros(720)))
                         for a in range(0, N, CH)])
    S = V.S_RULE * float(np.median(W0))                    # vi8.py:86-90
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    print(f"생활비 S = 4% × 비트코인 없는 은퇴 자산 중앙값 {np.median(W0):.4f}"
          f" = {S:.6f} (저장값 {saved['S']:.6f})")
    worst = 0.0
    print("\n부족이 한 달이라도 있는 삶의 비중")
    print("(가: 소득0·세0, 나: 소득0·세22%, 다: 소득50%·세22%), 누적 부족·바닥남은 가 조건")
    print("수준     비중  은퇴자산중앙     가      나      다  누적부족  바닥남")
    for lv in V.LEVELS:
        for w in V.WEIGHTS:
            c = cell_A(LV[lv], IDX, w, S)
            s = saved["A"][lv][V.wtag(w)]
            for key in KEYS:
                for k2 in ("p_short", "cum_short", "ruin", "months_short"):
                    worst = max(worst, abs(c[key][k2] - s[key][k2]))
            worst = max(worst, abs(c["w360_med"] - s["w360_med"]))
            a0, a22, b22 = c["i0_t0"], c["i0_t22"], c["i50_t22"]
            print(f"{lv:<8} {w:>4.0%} {c['w360_med']:>10.1f} {a0['p_short']:>8.1%}"
                  f" {a22['p_short']:>6.1%} {b22['p_short']:>6.1%}"
                  f" {a0['cum_short']:>8.2f} {a0['ruin']:>7.1%}")
    print(f"\n저장된 X_vi.json(실험 A)과의 최대 차이: {worst:.2e}")
    # 은퇴 기간: 씨앗을 (43,1,0,0)으로 바꿔 840개월을 새로 뽑는다(vi8.py:113-125)
    IDX2 = C.sb_index(840, N, 6.0, C.rng_for(43, 1, 0, 0), total=n)
    print("\n은퇴 기간(따로 뽑은 2만 명, 안정 소득·세금 없음): 30년 35년 40년")
    worst2 = 0.0
    for lv in ("equal", "history"):
        for w in (0.0, 0.05):
            c = cell_A(LV[lv], IDX2, w, S, T=840, years=(30, 35, 40))
            s = saved["len"][lv][V.wtag(w)]
            ps = [c["y%d" % y]["p_short"] for y in (30, 35, 40)]
            worst2 = max(worst2, max(abs(p - s["y%d" % y]["p_short"])
                                     for p, y in zip(ps, (30, 35, 40))))
            print(f"  {lv:<8} {w:>4.0%} " + " ".join(f"{p:>6.1%}" for p in ps))
    print(f"저장된 X_vi.json(len)과의 최대 차이: {worst2:.2e}")
    A = saved["A"]
    same = [A[lv][wt][k]["p_short"] == A[lv][wt][k]["ruin"]
            for lv in A for wt in A[lv] for k in KEYS]
    print(f"저장값에서 고정 인출의 p_short 와 ruin 이 같은 칸: {sum(same)}/{len(same)}")
    print("vi8.check() (저장된 JSON 끼리의 대조, 읽기만):", end=" ")
    V.check()
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
